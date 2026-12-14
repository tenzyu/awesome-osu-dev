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
from identity import admission_evidence, candidate_binding, pinned_primary, resource_key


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
    if c['state'] not in ('unresolved', 'accepted') or (
            c['state'] == 'accepted' and decision not in ('accept', 'associate')):
        raise ValueError('candidate is terminal or conflicting; explicit reconciliation required')
    prep = preparations.get(cid,{}).get('source')
    if not prep:
        raise ValueError('candidate requires prepared primary evidence')
    if decision == 'defer':
        if set(d)!={'candidate_id','decision','reason'}:
            raise ValueError('unexpected deferred decision fields')
        c['deferred']={'digest':digest(d),'preparation_sha256':prep['sha256'],'reason':reason}
        return
    fields = {'candidate_id','decision','reason','evidence'}
    if decision == 'accept':
        fields.add('resource')
    elif decision == 'associate':
        fields.add('resource_id')
    elif decision != 'reject':
        raise ValueError('invalid review decision')
    if set(d) != fields:
        raise ValueError('unexpected canonical decision fields')
    if not isinstance(d['evidence'],list) or not d['evidence']:
        raise ValueError('review requires primary evidence')
    evidence = d['evidence']
    if not all(admission_evidence(e) for e in evidence):
        raise ValueError('new GitHub reviews require retrieved, revision-pinned primary evidence')
    if not any(pinned_primary(e) and e['url']==prep['url'] and
               e['blob_sha']==prep['blob_sha'] for e in evidence):
        raise ValueError('review does not bind prepared evidence')
    binding = candidate_binding(evidence,c,prep)
    if decision == 'reject' and binding:
        raise ValueError('package identity association requires a resource')
    if decision == 'associate' and not binding:
        raise ValueError('association requires package identity evidence')
    if c['state'] == 'accepted' and decision == 'accept' and not binding:
        # An accepted repository is not a closed set of components. Additional
        # unbound projects cannot piggyback on repository acceptance.
        r = d['resource']
        if (r.get('kind') != 'component' or r.get('parent') not in c['resource_ids'] or
                reg.resources.get(r.get('parent'), {}).get('relevance') != 'accepted'):
            raise ValueError('additional resource requires published package proof or explicit component parent')
    ev_ids = [reg.add_evidence(e) for e in evidence]
    if len(set(ev_ids)) != len(ev_ids):
        raise ValueError('duplicate review evidence')
    if decision == 'reject':
        if c['resource_ids']:
            raise ValueError('cannot reject an indexed candidate automatically')
        c['state'] = 'rejected'
    else:
        known = reg.by_provider(c['provider_id'])
        if binding:
            for requested,path in binding.resolutions:
                repo = reg.resolve_repo(path,binding.provider_id,requested=requested)
        else:
            repo = reg.resolve_repo(known[0]['path'] if known else c['name'],c['provider_id'],requested=c['name'])
        if decision == 'associate':
            old = reg.resources.get(d['resource_id'])
            if not old:
                raise ValueError('unknown association resource '+d['resource_id'])
            if old['relevance'] != 'accepted' or resource_key(reg,old) != binding.key:
                raise ValueError('association target has a different package identity')
            if old['repository_id'] not in (None,repo['id']):
                raise ValueError('conflicting association repository identity')
            r = copy.deepcopy(old)
            r['repository_id'] = repo['id']
            r['evidence_ids'] = sorted(set(old['evidence_ids'])|set(ev_ids))
            r['last_checked'] = max([old['last_checked'], *(e['checked_at'] for e in evidence)])
        else:
            r = copy.deepcopy(d['resource'])
            if 'repository_id' in r or 'evidence_ids' in r or 'relevance' in r:
                raise ValueError('admission owns repository, evidence and relevance links')
            r.update(repository_id=repo['id'],evidence_ids=ev_ids,relevance='accepted')
            old = reg.resources.get(r['id'])
            if old:
                if old['repository_id'] != repo['id'] or old['url'] != r['url']:
                    raise ValueError('resource identity conflict '+r['id'])
                if old['relevance'] == 'accepted':
                    raise ValueError('already accepted resource requires explicit association or revision')
                r['evidence_ids'] = sorted(set(old['evidence_ids'])|set(ev_ids))
                r['origins'] = sorted(set(old['origins'])|set(r['origins']))
                if not all(a in r['assertions'] for a in old['assertions']):
                    raise ValueError('cannot discard existing assertions')
        reg.save('resources',r)
        sync_candidate(reg,cs,cid)
    c.pop('deferred',None)
    c['decision'] = None
    c.setdefault('reviews', []).append({
        'digest':digest(d), 'evidence_ids':ev_ids, 'preparation_sha256':prep['sha256'],
        'reason':reason, 'resource_id':None if decision == 'reject' else r['id']})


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
        def replayed(d):
            c = cs.get(d['candidate_id'], {})
            return digest(d) in {r['digest'] for r in c.get('reviews', [])} or (
                c.get('deferred', {}).get('digest') == digest(d))
        if all(replayed(d) for d in decisions):
            return {'applied':0,'replayed':len(decisions)}
        if changeset['base']!=base(proposal):raise ValueError('stale admission base')
        preparations=load_public(proposal.root,cs)['items']
        fresh = [d for d in decisions if not replayed(d)]
        for d in fresh:
            canonical_decision(proposal,cs,d,preparations)
        write(proposal.root/'discovery/candidates.json',cs)
        return {'applied':len(fresh),'replayed':len(decisions)-len(fresh)}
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
