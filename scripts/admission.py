"""Staged canonical admission. No network, no generated claims, no remote writes.

The validated changeset is the unit of work. Git commits/review PRs are the
publication boundary; this local single-writer operation is not a database
transaction across process death or machine failure.
"""
from pathlib import Path
import copy
import shutil
import tempfile

from registry import Registry, add_resource, digest, load_candidates, read, write, sync_candidate


def base(reg):
    from triage import load_public
    cs = load_candidates(reg.root)
    return digest({'repos': reg.repos, 'resources': reg.resources,
                   'evidence': reg.evidence, 'candidates': cs,
                   'preparation': load_public(reg.root, cs),
                   'taxonomy': reg.taxonomy, 'vocabulary': reg.vocabulary, 'policy':reg.policy})


def validate(reg):
    from catalog import validate as validate_view
    errors = reg.validate()
    if not errors:
        errors = validate_view(reg.taxonomy,
                               read(reg.root/'schemas/legacy-projection.json'), reg.view())
    if errors:
        raise ValueError('; '.join(errors))


def staged(reg, mutate):
    """Validate before writing any live data. Restore on ordinary I/O failure."""
    original_base = base(Registry(reg.root))
    if original_base != base(reg):
        raise ValueError('stale in-memory registry')
    with tempfile.TemporaryDirectory(prefix='registry-admission-') as td:
        root = Path(td)
        for part in ('registry', 'discovery', 'schemas'):
            if (reg.root/part).exists():
                shutil.copytree(reg.root/part, root/part)
        proposal = Registry(root)
        validate(proposal)
        result = mutate(proposal)
        validate(proposal)
        if base(Registry(reg.root)) != original_base:
            raise ValueError('stale admission snapshot during validation')
        changes = []
        for part in ('registry','discovery'):
            for path in sorted((root/part).rglob('*.json')):
                dst = reg.root/path.relative_to(root)
                old = dst.read_bytes() if dst.exists() else None
                new = path.read_bytes()
                if old != new:
                    changes.append((dst, old, read(path)))
        applied = []
        try:
            for dst, old, value in changes:
                # Record before write, so even a write raising after replace is restored.
                applied.append((dst,old))
                write(dst,value)
        except BaseException:
            for dst,old in reversed(applied):
                if old is None:
                    dst.unlink(missing_ok=True)
                else:
                    # Same-directory atomic replacement; restore exact original bytes.
                    with tempfile.NamedTemporaryFile(dir=dst.parent,delete=False) as tmp:
                        tmp.write(old)
                    Path(tmp.name).chmod(0o644)
                    Path(tmp.name).replace(dst)
            raise
        reg.repos, reg.resources, reg.evidence = proposal.repos, proposal.resources, proposal.evidence
        return result


def canonical_decision(reg, cs, d, preparations):
    cid = d['candidate_id']
    c = cs[cid]
    decision = d['decision']
    reason = d['reason']
    if not isinstance(reason,str) or not reason.strip():
        raise ValueError('review requires reason')
    if c['state'] != 'unresolved':
        raise ValueError('candidate is terminal or conflicting; explicit reconciliation required')
    prep = preparations.get(cid,{}).get('source')
    if not prep:
        raise ValueError('candidate requires prepared primary evidence')
    if decision == 'defer':
        if set(d)!={'candidate_id','decision','reason'}:
            raise ValueError('unexpected deferred decision fields')
        c['deferred']={'digest':digest(d),'preparation_sha256':prep['sha256'],'reason':reason}
        return
    if decision not in ('accept','reject'):
        raise ValueError('invalid review decision')
    if set(d) != ({'candidate_id','decision','reason','evidence','resource'} if decision=='accept'
                  else {'candidate_id','decision','reason','evidence'}):
        raise ValueError('unexpected canonical decision fields')
    if not isinstance(d['evidence'],list) or not d['evidence']:
        raise ValueError('review requires primary evidence')
    evidence = d['evidence']
    if not all(e.get('access')=='retrieved' and
               e.get('source_type') not in ('directory','repository-metadata','inherited-ledger')
               and e.get('url') and e.get('blob_sha') and e.get('locator') for e in evidence):
        raise ValueError('new GitHub reviews require retrieved, revision-pinned primary evidence')
    if not any(e['url']==prep['url'] and e['blob_sha']==prep['blob_sha'] for e in evidence):
        raise ValueError('review does not bind prepared evidence')
    ev_ids = [reg.add_evidence(e) for e in evidence]
    if len(set(ev_ids)) != len(ev_ids):
        raise ValueError('duplicate review evidence')
    if decision == 'reject':
        if c['resource_ids']:
            raise ValueError('cannot reject an indexed candidate automatically')
        c['state'] = 'rejected'
    else:
        r = copy.deepcopy(d['resource'])
        if 'repository_id' in r or 'evidence_ids' in r or 'relevance' in r:
            raise ValueError('admission owns repository, evidence and relevance links')
        known = reg.by_provider(c['provider_id'])
        repo = reg.resolve_repo(known[0]['path'] if known else c['name'],c['provider_id'],requested=c['name'])
        r.update(repository_id=repo['id'],evidence_ids=ev_ids,relevance='accepted')
        # An existing discovered lead can be upgraded, but never silently replace
        # another identity or discard prior evidence/claims.
        old = reg.resources.get(r['id'])
        if old:
            if old['repository_id'] != repo['id'] or old['url'] != r['url']:
                raise ValueError('resource identity conflict '+r['id'])
            if old['relevance'] == 'accepted':
                raise ValueError('already accepted resource requires explicit revision')
            r['evidence_ids'] = sorted(set(old['evidence_ids'])|set(ev_ids))
            r['origins'] = sorted(set(old['origins'])|set(r['origins']))
            if not all(a in r['assertions'] for a in old['assertions']):
                raise ValueError('cannot discard existing assertions')
        reg.save('resources',r)
        sync_candidate(reg,cs,cid)
    c.pop('deferred',None)
    c['decision'] = reason
    c['review'] = {'digest':digest(d),'evidence_ids':ev_ids,
                   'preparation_sha256':prep['sha256'] if prep else None}


def apply(reg, changeset):
    from triage import load_public
    if not isinstance(changeset,dict) or set(changeset)!={'base','decisions'}:
        raise ValueError('expected a snapshot-bound canonical admission changeset; see docs/triage.md')
    decisions=changeset['decisions']
    if not isinstance(decisions,list) or not decisions:raise ValueError('empty admission batch')
    ids=[d['candidate_id'] for d in decisions]
    if len(set(ids))!=len(ids):raise ValueError('duplicate candidate in batch')
    def mutate(proposal):
        cs=load_candidates(proposal.root)
        if all((cs.get(d['candidate_id'],{}).get('review') or cs.get(d['candidate_id'],{}).get('deferred') or {}).get('digest')==digest(d) for d in decisions):
            return {'applied':0,'replayed':len(decisions)}
        if changeset['base']!=base(proposal):raise ValueError('stale admission base')
        preparations=load_public(proposal.root,cs)['items']
        for d in decisions:
            canonical_decision(proposal,cs,d,preparations)
        write(proposal.root/'discovery/candidates.json',cs)
        return {'applied':len(decisions),'replayed':0}
    return staged(reg,mutate)


def add_legacy(reg, entry):
    def mutate(proposal):
        from catalog import validate as validate_view
        errors=validate_view(proposal.taxonomy,read(proposal.root/'schemas/legacy-projection.json'),proposal.view()+[entry])
        if errors:raise ValueError('; '.join(errors))
        r=add_resource(proposal,entry)
        cs=load_candidates(proposal.root)
        repo=proposal.repos.get(r['repository_id'],{})
        cid='github:'+str(repo.get('provider_id'))
        if cid in cs or (entry.get('repository') and any(c['name'].casefold()==entry['repository'].casefold() for c in cs.values())):
            raise ValueError('indexed candidate must use canonical admission')
    return staged(reg,mutate)
