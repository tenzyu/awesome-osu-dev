#!/usr/bin/env python3
"""Canonical registry storage, migration-compatible views and validation."""
from __future__ import annotations
import copy, hashlib, json, re, os, tempfile
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit
from datetime import datetime, timezone
from collections import Counter
from jsonschema import Draft202012Validator, FormatChecker
from identity import SHA, identity_errors, review_evidence, valid_path
ROOT=Path(__file__).resolve().parents[1]
LEVEL={'discovered':0,'documented':1,'source-verified':2,'execution-verified':3}
ID=re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
FACETS={'native-ruleset','native-runtime','file-read','file-write','storage-read','storage-write','telemetry','semantic-reference','semantic-parity','upstream-derived','client-independent','other'}
OUTCOMES={'supported','partial','unsupported','unknown','not-applicable'}

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
def dumps(x): return json.dumps(x,ensure_ascii=False,indent=2,sort_keys=False)+'\n'
def canonical(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def digest(x): return hashlib.sha256(canonical(x)).hexdigest()
def read(p):
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result: raise ValueError('duplicate JSON key: '+k)
            result[k]=v
        return result
    return json.loads(Path(p).read_text(encoding='utf-8'),object_pairs_hook=unique)
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=p.parent,delete=False) as f:
        f.write(dumps(x));name=f.name
    os.chmod(name,0o644);os.replace(name,p)
def date(s): return s[:10] if s else None
def timestamp(s):
    if not isinstance(s,str): raise ValueError('invalid date')
    v=datetime.fromisoformat(s.replace('Z','+00:00'))
    if len(s)>10 and v.tzinfo is None: raise ValueError('timestamp requires offset')
    return v.replace(tzinfo=timezone.utc) if v.tzinfo is None else v

def observed(value,at,receipt): return {'value':value,'observed_at':at,'receipt':receipt}
def obs(repo,key): return repo.get('observations',{}).get(key,{}).get('value')

def load_candidates(root):
    path = Path(root) / 'discovery/candidates.json'
    return read(path) if path.exists() else {}


# Public state is a projection of the private packet, never the packet itself.
PUBLIC_LEDGER = Path('discovery/triage-preparation.json')
FAILURE_REASONS = frozenset({
    'request-budget-or-transport-blocked', 'source-unavailable',
    'identity-or-publicity-unconfirmed', 'canonical-name-changed-review-required',
    'default-branch-unknown', 'invalid-commit-id', 'unsupported-readme-representation',
    'invalid-readme-content', 'readme-blob-integrity-failure', 'readme-size-mismatch', 'source-validation-failed',
})
MAX_README = 128 * 1024


def valid_readme_path(path):
    return (isinstance(path, str) and bool(path) and not PurePosixPath(path).is_absolute()
            and '..' not in PurePosixPath(path).parts and '\\' not in path
            and all(ord(c) >= 32 and ord(c) != 127 for c in path))


def validate_lineage(cid, candidate, source, observation):
    """Historical exact-tree comparison, not a decision or semantic equivalence."""
    if not isinstance(observation,dict) or set(observation)!={
            'observed_at','parent','child_revision','parent_revision'}:
        raise ValueError('invalid lineage receipt')
    timestamp(observation['observed_at'])
    parent=observation['parent']
    if (not isinstance(parent,dict) or set(parent)!={'provider_id','name','branch'}
            or not isinstance(parent['provider_id'],str)
            or not re.fullmatch(r'[0-9]+',parent['provider_id'])
            or cid=='github:'+parent['provider_id']
            or not valid_path(parent['name'])
            or parent['name'].casefold()==candidate['name'].casefold()
            or not isinstance(parent['branch'],str) or not parent['branch']
            or len(parent['branch'])>1024
            or any(ord(c)<32 or ord(c)==127 for c in parent['branch'])):
        raise ValueError('invalid public fork parent')
    for k in ('child_revision','parent_revision'):
        rev=observation[k]
        if (not isinstance(rev,dict) or set(rev)!={'sha','tree'}
                or any(not isinstance(v,str) or not SHA.fullmatch(v) for v in rev.values())):
            raise ValueError('invalid lineage revision')
    if observation['child_revision']['sha']!=source['commit_sha']:
        raise ValueError('lineage does not bind prepared revision')
    if (observation['child_revision']['sha']==observation['parent_revision']['sha']
            and observation['child_revision']['tree']!=observation['parent_revision']['tree']):
        raise ValueError('same commit has conflicting tree hashes')
    return observation


def tree_relation(observation):
    return ('same-tree' if observation['child_revision']['tree']==observation['parent_revision']['tree']
            else 'different-tree')


def validate_public(ledger, candidates):
    if (not isinstance(ledger, dict) or set(ledger) != {'schema_version', 'items'}
            or ledger['schema_version'] != 1 or not isinstance(ledger['items'], dict)):
        raise ValueError('invalid public triage ledger')
    for cid, r in ledger['items'].items():
        if cid not in candidates or not re.fullmatch(r'github:[0-9]+', cid):
            raise ValueError('unknown public triage candidate: ' + cid)
        if not isinstance(r, dict) or r.get('state') not in ('prepared', 'unresolved'):
            raise ValueError('invalid public triage state')
        expected = {'observed_at', 'state', 'statuses',
                    'source' if r['state'] == 'prepared' else 'reason'}
        if r['state']=='prepared' and 'lineage' in r:
            expected.add('lineage')
        if set(r) != expected:
            raise ValueError('unexpected public triage fields')
        timestamp(r['observed_at'])
        statuses = r['statuses']
        if (not isinstance(statuses, list) or not 1 <= len(statuses) <= 3
                or any(v is not None and (type(v) is not int or
                                          not (v == 0 or 100 <= v <= 599)) for v in statuses)):
            raise ValueError('invalid triage request statuses')
        if r['state'] == 'unresolved':
            if r['reason'] not in FAILURE_REASONS:
                raise ValueError('unrecognized public triage failure')
            continue
        src = r['source']
        if (statuses != [200, 200, 200] or not isinstance(src, dict)
                or set(src) != {'url', 'commit_sha', 'blob_sha', 'size', 'sha256'}
                or not isinstance(src['commit_sha'], str) or not SHA.fullmatch(src['commit_sha'])
                or not isinstance(src['blob_sha'], str) or not SHA.fullmatch(src['blob_sha'])
                or not isinstance(src['sha256'], str) or not re.fullmatch(r'[0-9a-f]{64}', src['sha256'])
                or type(src['size']) is not int or not 0 <= src['size'] <= MAX_README
                or not isinstance(src['url'], str)):
            raise ValueError('invalid public triage source')
        url = urlsplit(src['url'])
        parts = url.path.split('/', 5)
        if (url.scheme != 'https' or url.netloc != 'github.com' or url.query or url.fragment
                or len(parts) != 6 or parts[0] or not valid_path('/'.join(parts[1:3]))
                or '/'.join(parts[1:3]).casefold() != candidates[cid]['name'].casefold()
                or parts[3] != 'blob' or parts[4] != src['commit_sha']):
            raise ValueError('invalid pinned triage URL')
        path = unquote(parts[5])
        if not valid_readme_path(path) or quote(path, safe='/') != parts[5]:
            raise ValueError('invalid pinned triage path')
        if 'lineage' in r:
            validate_lineage(cid,candidates[cid],src,r['lineage'])
    return ledger


def load_public(root, candidates):
    path = root / PUBLIC_LEDGER
    return validate_public(read(path) if path.exists() else
                           {'schema_version': 1, 'items': {}}, candidates)


def public_counts(candidates, ledger):
    items = ledger['items']
    states = {'unattempted': 0, 'prepared': 0, 'unresolved': 0}
    for cid, c in candidates.items():
        if c['state'] == 'unresolved':
            states[items[cid]['state'] if cid in items else 'unattempted'] += 1
    return states


def candidate_links(reg):
    links = {}
    for resource in reg.resources.values():
        repo = reg.repos.get(resource['repository_id'])
        if repo and repo['provider_id']:
            links.setdefault('github:'+repo['provider_id'], set()).add(resource['id'])
    return links


def sync_candidate(reg, cs, cid, links=None):
    """Materialize inverse links from canonical repository/resource ownership."""
    c = cs[cid]
    c['resource_ids'] = sorted((candidate_links(reg) if links is None else links).get(cid, set()))
    if c['state'] not in ('rejected','conflict'):
        c['state'] = ('accepted' if any(reg.resources[r]['relevance']=='accepted'
                                       for r in c['resource_ids']) else 'unresolved')
    if c['state'] != 'unresolved':
        c.pop('deferred',None)


def sync_candidates(reg):
    cs = load_candidates(reg.root)
    before = digest(cs)
    links = candidate_links(reg)
    for cid in cs:
        sync_candidate(reg, cs, cid, links)
    if digest(cs) != before:
        write(reg.root/'discovery/candidates.json', cs)


def candidate_errors(reg):
    """Check the whole discovery/identity/resource graph, including reverse links."""
    cs = load_candidates(reg.root)
    if not isinstance(cs, dict):
        return ['candidate ledger must be an object']
    validator = Draft202012Validator(read(reg.root/'schemas/candidate.json'))
    links = candidate_links(reg)
    errors = []
    receipts = {}
    for cid, c in cs.items():
        structural = list(validator.iter_errors(c))
        if structural:
            errors.extend('candidate '+cid+': '+e.message for e in structural)
            continue
        if cid != 'github:'+c['provider_id'] or not valid_path(c['name']):
            errors.append('invalid candidate identity '+cid)
        if set(c['resource_ids']) != links.get(cid, set()):
            errors.append('candidate/resource identity links disagree '+cid)
        accepted = any(reg.resources.get(r, {}).get('relevance') == 'accepted'
                       for r in c['resource_ids'])
        if c['state'] != 'conflict' and (c['state'] == 'accepted') != accepted:
            errors.append('candidate acceptance disagrees with resources '+cid)
        for o in c['observations']:
            try:
                timestamp(o['observed_at'])
                rel = o['receipt']
                if rel not in receipts:
                    receipts[rel] = read(reg.root/rel)
                receipt = receipts[rel]
                # The one historical connector receipt stores multiple pages.
                pages = receipt.get('queries', [receipt])
                if not any(p.get('query') == o['query'] and p.get('page') == o['page']
                           and any(str(i.get('id') if isinstance(i, dict) else i[1]) == c['provider_id']
                                   for i in p.get('items', [])) for p in pages):
                    errors.append('candidate observation not in receipt '+cid)
            except (OSError, ValueError, TypeError, KeyError, IndexError):
                errors.append('invalid candidate observation receipt '+cid)
        reviews = c.get('reviews', [])
        if len({r['digest'] for r in reviews}) != len(reviews):
            errors.append('duplicate review digest '+cid)
        for rev in reviews:
            evidence = [reg.evidence.get(e, {}) for e in rev['evidence_ids']]
            if (not all(review_evidence(e) for e in evidence) or
                    not any(e.get('source_type') != 'repository-metadata' for e in evidence)):
                errors.append('review lacks retrieved primary evidence '+cid)
            rid = rev['resource_id']
            if c['state'] == 'accepted':
                if rid not in c['resource_ids'] or reg.resources.get(rid, {}).get('relevance') != 'accepted' or not set(rev['evidence_ids']) <= set(
                        reg.resources.get(rid, {}).get('evidence_ids', [])):
                    errors.append('accepted review evidence outside target resource '+cid)
            elif c['state'] == 'rejected' and (rid is not None or len(reviews) != 1):
                errors.append('rejected candidate has resource or multiple reviews '+cid)
    # Preparation records are independently strict; bind new review provenance
    # to the captured bytes rather than asserting that a mutable URL is current.
    if not errors:
        try:
            ledger = load_public(reg.root, cs)['items']
            for cid, c in cs.items():
                deferred = c.get('deferred')
                if deferred and ledger.get(cid,{}).get('source',{}).get('sha256') != deferred['preparation_sha256']:
                    errors.append('deferred review preparation mismatch '+cid)
                for review in c.get('reviews', []):
                    if review['preparation_sha256'] is None:
                        continue
                    src = ledger.get(cid, {}).get('source', {})
                    if (src.get('sha256') != review['preparation_sha256'] or
                        not any(reg.evidence[e]['url'] == src.get('url') and
                                reg.evidence[e]['blob_sha'] == src.get('blob_sha')
                                for e in review['evidence_ids'])):
                        errors.append('review preparation evidence mismatch '+cid)
        except (OSError, ValueError, TypeError, KeyError) as e:
            errors.append('invalid preparation ledger: '+str(e))
    return errors


def repo_id(path): return 'gh-'+hashlib.sha256(path.lower().encode()).hexdigest()[:20]
def new_repo(path,provider_id=None):
    if not valid_path(path): raise ValueError('invalid GitHub path')
    return {'id':repo_id(path),'provider':'github','host':'github.com','provider_id':str(provider_id) if provider_id is not None else None,'path':path,'aliases':[],'resolution':'resolved' if provider_id is not None else 'provisional','fork_of':None,'observations':{},'attempts':{}}

class Registry:
    def __init__(self,root=ROOT):
        self.root=Path(root); self.dir=self.root/'registry'
        self.taxonomy=read(self.dir/'taxonomy.json')
        self.vocabulary=read(self.dir/'capabilities.json')
        self.policy=read(self.root/'schemas/metadata-policy.json')
        self.field_endpoints={field:endpoint for endpoint,rule in self.policy['endpoints'].items()
                              for field in rule['fields']}
        if len(self.field_endpoints)!=sum(len(r['fields']) for r in self.policy['endpoints'].values()):
            raise ValueError('duplicate metadata policy field')
        self.repos=self.load_dir('repositories');self.resources=self.load_dir('resources');self.evidence=self.load_dir('evidence')
    def load_dir(self,part):
        rows={}
        for p in sorted((self.dir/part).glob('*.json')):
            x=read(p)
            if x.get('id')!=p.stem or p.stem in rows: raise ValueError('id/filename mismatch '+str(p))
            rows[p.stem]=x
        return rows
    def save(self,part,item):
        if not ID.fullmatch(item['id']): raise ValueError('invalid id')
        getattr(self,{'repositories':'repos','resources':'resources','evidence':'evidence'}[part])[item['id']]=item
        write(self.dir/part/(item['id']+'.json'),item)
    def add_evidence(self,ev):
        eid='ev-'+digest(ev)[:24]; item={'id':eid,**ev}
        if eid in self.evidence and self.evidence[eid]!=item: raise ValueError('evidence hash collision')
        if eid not in self.evidence:self.save('evidence',item)
        return eid
    def by_path(self,path):
        return [r for r in self.repos.values() if path.casefold() in {r['path'].casefold(),*(a.casefold() for a in r['aliases'])}]
    def by_provider(self,pid):return [r for r in self.repos.values() if pid is not None and r['provider_id']==str(pid)]
    def resolve_repo(self,path,pid=None,requested=None):
        if not valid_path(path) or requested is not None and not valid_path(requested): raise ValueError('invalid repo path')
        byid=self.by_provider(pid);bypath=self.by_path(path);byrequest=self.by_path(requested) if requested else []
        matches={r['id']:r for r in byid+bypath+byrequest}
        if len(matches)>1 or any(pid is not None and r['provider_id'] not in (None,str(pid)) for r in matches.values()):
            raise ValueError('identity conflict: '+path+'; manual reconciliation required')
        r=copy.deepcopy(next(iter(matches.values()))) if matches else new_repo(path,pid)
        if pid is not None:
            r['provider_id']=str(pid);r['resolution']='resolved'
            if r['path']!=path:r['aliases']=sorted(set(r['aliases']+[r['path']])-{path});r['path']=path
            if requested and requested!=path:r['aliases']=sorted(set(r['aliases']+[requested])-{path})
        self.save('repositories',r);return r
    def view(self):
        # The old projection contract remains a generated compatibility view, not a second source.
        entries=[]
        for r in self.resources.values():
            e=copy.deepcopy(r);repo=self.repos.get(e.pop('repository_id'));e['repository']=repo['path'] if repo else None
            e['clients']=e.pop('legacy_clients');e['evidence']=[{k:v for k,v in self.evidence[eid].items() if k not in ('id','identity')} for eid in e.pop('evidence_ids')]
            for key in ('relevance','assertions'):e.pop(key)
            # Historical v2 field shape; latest provider observations are separate in site data.
            e['repository_metadata']=None
            if repo and isinstance(obs(repo,'archived'),bool):
                m=repo['observations'];e['repository_metadata']={'license':obs(repo,'detected_license') or 'unknown','archived':obs(repo,'archived'),'pushed_at':date(obs(repo,'pushed_at')),'language':obs(repo,'language'),'branch':obs(repo,'default_branch'),'checked_at':date(m['archived']['observed_at'])}
                if obs(repo,'archived'):e['curated']=False
            entries.append(e)
        return sorted(entries,key=lambda r:r['id'])
    def resource_evidence(self,r):return [self.evidence[x] for x in r['evidence_ids']]
    def validate(self):
        schemas=Path(self.root/'schemas');errors=[]
        for kind,rows in [('repository',self.repos),('resource',self.resources),('evidence',self.evidence)]:
            schema=read(schemas/(kind+'.json')); Draft202012Validator.check_schema(schema);v=Draft202012Validator(schema,format_checker=FormatChecker())
            for i,r in rows.items():
                errors += [f'{kind} {i}: {"/".join(map(str,e.absolute_path))}: {e.message}' for e in v.iter_errors(r)]
        if errors:return errors
        keys={};paths={}
        for i,r in self.repos.items():
            if r['provider_id']:
                key=(r['host'],r['provider'],r['provider_id'])
                if key in keys:errors.append('duplicate provider key '+str(key))
                keys[key]=i
            if r['resolution']=='resolved' and not r['provider_id']:errors.append('resolved without provider ID '+i)
            for path in [r['path'],*r['aliases']]:
                if not valid_path(path):errors.append('invalid repo path '+path)
                k=path.casefold()
                if k in paths and paths[k]!=i:errors.append('ambiguous repository path '+path)
                paths[k]=i
            if r['fork_of'] and (r['fork_of'] not in self.repos or r['fork_of']==i):errors.append('invalid repository fork '+i)
            for field,ob in r['observations'].items():
                try: timestamp(ob['observed_at'])
                except (ValueError,TypeError):errors.append('bad observation date '+i)
                if field not in self.field_endpoints:errors.append('unknown observation field '+field)
                if ob['receipt'] not in self.evidence:errors.append('missing observation receipt '+i)
                value=ob['value']
                if field in {'stars','forks'} and (type(value) is not int or value<0):errors.append('invalid count '+i)
                if field=='archived' and type(value) is not bool:errors.append('invalid archived '+i)
                if field in {'created_at','pushed_at','default_branch_commit_at'}:
                    try: timestamp(value)
                    except (ValueError,TypeError):errors.append('bad timestamp '+i)
                if field in {'language','default_branch','detected_license','default_branch_head'} and not isinstance(value,str):errors.append('invalid field '+field)
                if field=='latest_release' and not (isinstance(value,dict) and isinstance(value.get('tag'),str) and isinstance(value.get('published_at'),str)):errors.append('invalid release '+i)
        for i in self.repos:
            seen=set();node=i
            while node in self.repos and self.repos[node]['fork_of']:
                if node in seen:errors.append('repository fork cycle '+i);break
                seen.add(node);node=self.repos[node]['fork_of']
        assertion_ids=set()
        for i,r in self.resources.items():
            if r['repository_id'] and r['repository_id'] not in self.repos:errors.append('dangling repository '+i)
            if r['relevance']!='accepted' and r['curated']:errors.append('nonaccepted curation '+i)
            if any(e not in self.evidence for e in r['evidence_ids']):errors.append('missing resource evidence '+i)
            for a in r['assertions']:
                if a['id'] in assertion_ids:errors.append('duplicate assertion '+a['id'])
                assertion_ids.add(a['id'])
                if a['capability'] not in self.vocabulary:errors.append('unknown capability '+a['capability'])
                if any(e not in r['evidence_ids'] for e in a['evidence_ids']):errors.append('assertion evidence outside resource '+a['id'])
                if a['outcome'] not in {'unknown','not-applicable'}:
                    support=[self.evidence.get(e,{}) for e in a['evidence_ids']]
                    if not any(e.get('access')=='retrieved' and e.get('source_type') not in {'directory','repository-metadata','inherited-ledger'} and LEVEL.get(e.get('level'),-1)>=LEVEL[a['verification']] for e in support) or LEVEL[a['verification']]<1:errors.append('unsupported assertion '+a['id'])
                    if a['verification']=='source-verified' and not any(e.get('source_type')=='source-code' and e.get('locator') and e.get('blob_sha') for e in support):errors.append('assertion source proof missing '+a['id'])
                    if a['verification']=='execution-verified' and not any(e.get('source_type')=='execution-report' and e.get('locator') for e in support):errors.append('assertion execution proof missing '+a['id'])
        for eid,e in self.evidence.items():
            if eid!='ev-'+digest({k:v for k,v in e.items() if k!='id'})[:24]:errors.append('evidence content hash mismatch '+eid)
        return errors + identity_errors(self) + candidate_errors(self)
    def metadata_quality(self, repos):
        # Deterministic report as of the most recent stored observation/attempt.
        # The interactive engine evaluates individual fields against wall time.
        dates=[timestamp(o['observed_at']) for r in repos for o in r['observations'].values()]+[timestamp(a['at']) for r in repos for a in r['attempts'].values()]
        cutoff=max(dates,default=datetime(1970,1,1,tzinfo=timezone.utc));counts={k:{'fresh':0,'stale':0,'unknown':0} for k in self.field_endpoints}
        for r in repos:
            for k in self.field_endpoints:
                o=r['observations'].get(k);ep=self.field_endpoints[k];a=r['attempts'].get(ep)
                if o is None:state='unknown'
                else:
                    unconfirmed=a and a['state'] in ('ok','not-modified') and timestamp(a['at'])>=timestamp(o['observed_at']) and k not in a['fields']
                    state='stale' if unconfirmed or (cutoff-timestamp(o['observed_at'])).total_seconds()>86400*self.policy['endpoints'][ep]['days'] else 'fresh'
                counts[k][state]+=1
        return {'as_of':cutoff.isoformat().replace('+00:00','Z'),'fields':counts}
    def coverage(self):
        rows=list(self.resources.values());used={r['repository_id'] for r in rows if r['repository_id']};repos=[self.repos[i] for i in sorted(used)]
        cs=load_candidates(self.root)
        return {'resources':len(rows),'repositories':len(repos),'selected':sum(e['curated'] and not obs(self.repos.get(e['repository_id'],{}),'archived') for e in rows),'verification':dict(Counter(r['verification'] for r in rows)), 'metadata_known':{k:sum(k in r['observations'] for r in repos) for k in self.field_endpoints},'metadata_quality':self.metadata_quality(repos),'zero_star_repositories':sum(obs(r,'stars')==0 for r in repos),'resolved_repositories':sum(r['provider_id'] is not None for r in repos),'compatibility_asserted_resources':sum(bool(r['assertions']) for r in rows),'assertions':sum(len(r['assertions']) for r in rows),'candidate_states':dict(Counter(c['state'] for c in cs.values())),'coverage_limit':'Bounded sources; unresolved and unseen resources may exist. No global absence or saturation claim.'}
    def snapshot(self):
        rows=[]
        for r in self.resources.values():
            e=copy.deepcopy(r);repo=self.repos.get(r['repository_id']);e['repository']=repo['path'] if repo else None;e['repository_info']=repo
            e['evidence']=self.resource_evidence(r)
            e['metadata_evidence']=[self.evidence[x] for x in sorted({o['receipt'] for o in (repo or {}).get('observations',{}).values()})]
            if repo and obs(repo,'archived'):e['curated']=False
            rows.append(e)
        rows.sort(key=lambda r:r['id']);obj={'schema_version':3,'query_engine_sha256':hashlib.sha256((self.root/'site/search.mjs').read_bytes()).hexdigest(),'taxonomy':self.taxonomy,'vocabulary':self.vocabulary,'query_schema':read(self.root/'schemas/query.json'),'metadata_policy':self.policy,'records':rows,'repositories':sorted(self.repos.values(),key=lambda x:x['id']),'coverage':self.coverage()}
        return {'snapshot_id':digest(obj),**obj}


def add_resource(reg,entry,pid=None):
    e=copy.deepcopy(entry);repo=reg.resolve_repo(e.pop('repository'),pid) if e.get('repository') else None
    if not repo:e.pop('repository',None)
    meta=e.pop('repository_metadata',None);evs=e.pop('evidence');ids=[reg.add_evidence(ev) for ev in evs]
    if meta and repo:
        # Only fields actually observed in legacy metadata are backfilled; original evidence is retained.
        ev=next((eid for eid in ids if reg.evidence[eid]['source_type']=='repository-metadata'),None)
        if ev is None:ev=reg.add_evidence({'url':'https://api.github.com/repos/'+repo['path'],'claim':'Legacy metadata snapshot retained from v2: '+json.dumps(meta,sort_keys=True),'level':'documented','blob_sha':None,'locator':None,'checked_at':meta['checked_at'],'source_type':'repository-metadata','access':'historical-not-rechecked'})
        for dest,source in [('detected_license','license'),('archived','archived'),('pushed_at','pushed_at'),('language','language'),('default_branch','branch')]:
            val=meta.get(source)
            if val is None or val in ('','unknown','NOASSERTION'):continue
            old=repo['observations'].get(dest)
            if old is None or timestamp(old['observed_at'])<timestamp(meta['checked_at']):repo['observations'][dest]=observed(val,meta['checked_at'],ev)
            elif old['value']!=val and timestamp(old['observed_at'])==timestamp(meta['checked_at']):raise ValueError('conflicting legacy observation '+repo['path']+' '+dest)
        reg.save('repositories',repo)
    e['repository_id']=repo['id'] if repo else None;e['legacy_clients']=e.pop('clients');e['evidence_ids']=ids;e['relevance']='unresolved' if e['verification']=='discovered' else 'accepted';e['assertions']=[]
    reg.save('resources',e);return e

