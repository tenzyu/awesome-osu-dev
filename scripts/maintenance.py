#!/usr/bin/env python3
"""Bounded public GitHub discovery, identity/metadata enrichment, and reviewed admission.
Never executes discovered code. No write calls to external services. Credentials via environment only.
"""
from __future__ import annotations
import argparse, csv, datetime as dt, hashlib, json, os, re, sys, time
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode,urlsplit,urljoin,quote
from registry import *
BASE='https://api.github.com'
REPO_FIELDS={'stars':'stargazers_count','forks':'forks_count','created_at':'created_at','pushed_at':'pushed_at','archived':'archived','language':'language','default_branch':'default_branch'}
ENDPOINT_FIELDS={'repository':set(REPO_FIELDS)|{'detected_license'},'release':{'latest_release'},'commit':{'default_branch_head','default_branch_commit_at'}}
class BudgetExhausted(Exception):pass
class APIBlocked(Exception):pass
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
class GitHub:
    def __init__(self,budget=60,token=None,timeout=15):
        self.remaining=budget;self.used=0;self.token=token if token is not None else os.environ.get('GITHUB_TOKEN','');self.timeout=timeout;self.opener=build_opener(NoRedirect());self.blocked=False
    def get(self,path,etag=None):
        url=BASE+path if path.startswith('/') else path
        for _ in range(4):
            p=urlsplit(url)
            if p.scheme!='https' or p.netloc!='api.github.com' or not re.fullmatch(r'/(?:repos/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/releases/latest|/commits/[^/?]+|/readme)?|repositories/[0-9]+|search/repositories)',p.path) or any(s in ('.','..') for s in p.path.split('/')):raise ValueError('non-allowlisted API endpoint')
            if self.remaining<=0:raise BudgetExhausted()
            if self.blocked:raise APIBlocked('rate limit or transport blocked')
            self.remaining-=1;self.used+=1
            h={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'awesome-osu-dev-registry/1.0'}
            if self.token:h['Authorization']='Bearer '+self.token
            if etag:h['If-None-Match']=etag
            try:
                with self.opener.open(Request(url,headers=h,method='GET'),timeout=self.timeout) as res:
                    status=res.status;headers=dict((k.lower(),v) for k,v in res.headers.items());raw=res.read(16*1024*1024+1)
            except HTTPError as e:
                status=e.code;headers=dict((k.lower(),v) for k,v in e.headers.items());raw=e.read(128*1024)
            except (URLError,TimeoutError,OSError) as e:
                self.blocked=True;return 0,None,{},'transport failure: '+type(e).__name__
            if status in (301,302,307,308):
                url=urljoin(url,headers.get('location',''));etag=None;continue
            if status==304:return status,None,headers,None
            if status in (403,429) and (status==429 or headers.get('retry-after') or headers.get('x-ratelimit-remaining')=='0' or b'rate limit' in raw.lower()):self.blocked=True;return 429,None,headers,'rate limit; resume after reset'
            if status==401:self.blocked=True
            if status!=200:return status,None,headers,f'HTTP {status}'
            if len(raw)>16*1024*1024:return 0,None,headers,'response exceeds limit'
            try:return status,json.loads(raw),headers,None
            except (ValueError,UnicodeError):return 0,None,headers,'invalid JSON'
        return 0,None,{},'redirect limit'

def attempt(repo,endpoint,state,at,source,etag=None,detail=None,fields=None):
    if endpoint in repo['attempts'] and timestamp(at)<timestamp(repo['attempts'][endpoint]['at']):return
    repo['attempts'][endpoint]={'state':state,'at':at,'source':source,'etag':etag,'detail':detail,'fields':sorted(fields or [])}

def receipt(reg,url,claim,at,locator=None):
    return reg.add_evidence({'url':url,'claim':claim,'level':'documented','blob_sha':None,'locator':locator,'checked_at':date(at),'source_type':'repository-metadata','access':'retrieved'})

def apply_repo_body(reg,requested,body,at,etag=None,locator=None):
    name=body['full_name'];pid=body['id']
    if body.get('private') or body.get('visibility','public')!='public':raise ValueError('non-public repository excluded')
    if type(pid) not in (int,str) or not str(pid).isdigit():raise ValueError('invalid provider ID')
    known=reg.by_provider(pid)
    if known and timestamp(known[0]['attempts'].get('repository',{}).get('at',at))>timestamp(at):return known[0]
    repo=reg.resolve_repo(name,pid,requested);fields={k:body.get(v) for k,v in REPO_FIELDS.items()};fields['detected_license']=(body.get('license') or {}).get('spdx_id')
    fields={k:v for k,v in fields.items() if v is not None and v not in ('','NOASSERTION','unknown')}
    if 'stars' in fields and (type(fields['stars']) is not int or fields['stars']<0):raise ValueError('invalid stars')
    if 'forks' in fields and (type(fields['forks']) is not int or fields['forks']<0):raise ValueError('invalid forks')
    if 'archived' in fields and type(fields['archived']) is not bool:raise ValueError('invalid archive state')
    source=BASE+'/repos/'+requested
    ev=receipt(reg,source,'Repository metadata projection: '+json.dumps({'provider_id':str(pid),'full_name':name,**fields,'parent':body.get('parent') and not body['parent'].get('private') and body['parent'].get('visibility','public')=='public' and {k:body['parent'].get(k) for k in ('id','full_name')} or None},sort_keys=True),at,locator)
    for k,v in fields.items():
        if k not in repo['observations'] or timestamp(at)>=timestamp(repo['observations'][k]['observed_at']):repo['observations'][k]=observed(v,at,ev)
    parent=body.get('parent')
    if parent and parent.get('id') and parent.get('full_name') and not parent.get('private') and parent.get('visibility','public')=='public':
        par=reg.resolve_repo(parent['full_name'],parent['id']);repo['fork_of']=par['id']
    # Do not assert no parent if the connector/search response omitted parent.
    attempt(repo,'repository','ok',at,source,etag,fields=fields);reg.save('repositories',repo);return repo

def import_initial(reg):
    root=reg.root;count=0;errors=[]
    with (root/'discovery/receipts/initial-metadata.tsv').open() as f:
        for d in csv.DictReader(f,delimiter='|'):
            if not d['provider_id']:continue
            try:
                b={'full_name':d['name'],'id':d['provider_id'],'stargazers_count':int(d['stars']),'forks_count':int(d['forks']),'created_at':d['created_at'],'pushed_at':d['pushed_at'],'license':{'spdx_id':d['license']},'archived':d['archived']=='true','language':d['language'] or None,'default_branch':d['branch']}
                if d['parent'] and d['parent_id']:b['parent']={'full_name':d['parent'],'id':d['parent_id']}
                apply_repo_body(reg,d['requested'],b,'2026-12-13',locator='discovery/receipts/initial-metadata.tsv');count+=1
            except ValueError as e:errors.append(str(e))
    rp=root/'discovery/receipts/initial-releases.json'
    if rp.exists():
        for d in read(rp):
            rr=reg.by_path(d['repo']);
            if len(rr)!=1:continue
            r=rr[0];url=BASE+'/repos/'+d['repo']+'/releases/latest';at='2026-12-13'
            if timestamp(r['attempts'].get('release',{}).get('at',at))>timestamp(at):continue
            if d.get('tag') and d.get('published_at'):
                val={'tag':d['tag'],'published_at':d['published_at']};eid=receipt(reg,url,'Latest public release: '+json.dumps(val,sort_keys=True),at,'discovery/receipts/initial-releases.json');r['observations']['latest_release']=observed(val,at,eid);attempt(r,'release','ok',at,url,fields=['latest_release'])
            else:attempt(r,'release','not-found-or-hidden' if d.get('status')==404 else 'transient-failure',at,url,detail='No retrievable latest release; not proof of no releases')
            reg.save('repositories',r)
    cp=root/'discovery/receipts/initial-commits.json'
    if cp.exists():
        for d in read(cp):
            rr=reg.by_path(d['repo'])
            if len(rr)!=1:continue
            r=rr[0];at='2026-12-13';url=BASE+'/repos/'+d['repo']+'/commits/'+quote(d['branch'],safe='')
            if obs(r,'default_branch')!=d['branch'] or timestamp(r['attempts'].get('commit',{}).get('at',at))>timestamp(at):continue
            fields={'default_branch_head':d['sha'],'default_branch_commit_at':d['date']}
            ev=receipt(reg,url,'Default branch commit projection: '+json.dumps(fields,sort_keys=True),at,'discovery/receipts/initial-commits.json')
            for k,v in fields.items():r['observations'][k]=observed(v,at,ev)
            attempt(r,'commit','ok',at,url,fields=fields);reg.save('repositories',r)
    cand=read(root/'discovery/receipts/connector-search.json');candidates=load_candidates(root)
    for q in cand['queries']:
        for name,pid in q['items']:capture_candidate(reg,candidates,name,pid,q['query'],1,cand['observed_at'],'discovery/receipts/connector-search.json')
    write(root/'discovery/candidates.json',candidates)
    print(json.dumps({'repository_get_receipts':count,'conflicts':errors,'unique_connector_candidates':len(candidates)},ensure_ascii=False));return not errors

def load_candidates(root):
    p=root/'discovery/candidates.json';return read(p) if p.exists() else {}
def capture_candidate(reg,candidates,name,pid,query,page,at,source,description=None):
    if not valid_path(name) or not str(pid).isdigit():raise ValueError('invalid candidate identity')
    k='github:'+str(pid);entry=candidates.setdefault(k,{'provider':'github','provider_id':str(pid),'name':name,'state':'unresolved','resource_ids':[],'observations':[],'decision':None})
    hit={'query':query,'page':page,'observed_at':at,'receipt':source}
    if hit not in entry['observations']:entry['observations'].append(hit)
    if description is not None:entry['description']=description
    try:
        matches=reg.by_path(name)+reg.by_provider(pid);ids={r['id'] for r in matches}
        if ids:
            known=reg.by_provider(pid)
            repo=reg.resolve_repo(known[0]['path'] if known else name,pid,requested=name);rids=sorted(r['id'] for r in reg.resources.values() if r['repository_id']==repo['id'])
            entry['resource_ids']=rids
            if rids and entry['state']!='rejected':entry['state']='accepted' if any(reg.resources[x]['relevance']=='accepted' for x in rids) else 'unresolved'
    except ValueError as e:entry['state']='conflict';entry['decision']=str(e)
    return entry

def split_task(task):
    a=dt.date.fromisoformat(task['start']);b=dt.date.fromisoformat(task['end']);
    if a>=b:return []
    m=a+(b-a)//2
    return [{'query':task['query'],'start':str(l),'end':str(h),'page':1,'state':'pending'} for l,h in [(a,m),(m+dt.timedelta(days=1),b)]]

def discover(reg,api,queries,start,end,checkpoint,at=None):
    at=at or now();root=reg.root;checkpoint=Path(checkpoint);candidates=load_candidates(root)
    plan={'queries':queries,'start':start,'end':end,'per_page':100};key=digest(plan)
    if checkpoint.exists():
        log=read(checkpoint)
        if log['plan_hash']!=key:raise ValueError('checkpoint belongs to a different discovery plan; choose a new path')
    else:log={'plan_hash':key,'plan':plan,'tasks':[{'query':q,'start':start,'end':end,'page':1,'state':'pending'} for q in queries],'receipts':[]}
    while True:
        t=next((t for t in log['tasks'] if t['state']=='pending'),None)
        if not t:break
        q=t['query']+' created:'+t['start']+'..'+t['end'];page=t['page'];path='/search/repositories?'+urlencode({'q':q,'sort':'created','order':'asc','per_page':100,'page':page})
        try:status,data,headers,err=api.get(path)
        except (BudgetExhausted,APIBlocked):break
        stamp=now() if at is None else at; record={'query':q,'page':page,'observed_at':stamp,'status':status,'total_count':data.get('total_count') if isinstance(data,dict) else None,'incomplete_results':data.get('incomplete_results') if isinstance(data,dict) else None,'items':[],'error':err}
        if status!=200 or not isinstance(data,dict) or not isinstance(data.get('items'),list):
            log['receipts'].append(record);write(checkpoint,log);break
        for item in data['items']:
            if item.get('private') or item.get('visibility','public')!='public' or not valid_path(item.get('full_name')) or not str(item.get('id','')).isdigit():continue
            record['items'].append({'name':item['full_name'],'id':str(item['id']),'description':item.get('description'),'stars':item.get('stargazers_count'),'archived':item.get('archived'),'fork':item.get('fork')})
        rname='search-'+digest(record)[:24]+'.json';rel='discovery/receipts/'+rname;write(root/rel,record)
        for row in record['items']:capture_candidate(reg,candidates,row['name'],row['id'],q,page,stamp,rel,row['description'])
        # Save candidates before checkpoint: replay of a page is idempotent.
        write(root/'discovery/candidates.json',candidates);log['receipts'].append({**record,'receipt':rel})
        total=record['total_count'];inc=record['incomplete_results'];n=len(data['items'])
        if not isinstance(total,int) or inc is not False or total>1000:
            children=split_task(t);t['state']='split' if children else 'censored';log['tasks'].extend(children)
        elif page*100>=total and n==max(0,min(100,total-(page-1)*100)):t['state']='complete'
        elif n<100 or page>=10:t['state']='censored'
        else:t['page']+=1
        write(checkpoint,log)
    write(checkpoint,log);return {'tasks':dict(Counter(t['state'] for t in log['tasks'])),'requests':getattr(api,'used',None),'candidate_count':len(candidates),'checkpoint':str(checkpoint.relative_to(root)) if checkpoint.is_relative_to(root) else checkpoint.name,'coverage':'Search partitions only; global coverage unknown'}

def is_due(repo,endpoint,at,force=False):
    if force:return True
    ob=repo['attempts'].get(endpoint)
    if not ob:return True
    age=(timestamp(at)-timestamp(ob['at'])).total_seconds()/86400
    if ob['state'] not in ('ok','not-modified','not-found-or-hidden','not-applicable'):return age>=1
    if endpoint=='repository':return age>=7 or any(k not in repo['observations'] for k in ('stars','archived','pushed_at')) and age>=1
    return age>=14 if endpoint=='release' else age>=7

def refresh(reg,api,only=None,force=False,limit=None,at=None):
    used={r['repository_id'] for r in reg.resources.values() if r['repository_id']};names=[r for r in reg.repos.values() if r['id'] in used and (not only or r['path'].casefold() in {x.casefold() for x in only} or r['id'] in only)]
    # Prefer unresolved and unobserved; then oldest attempt, deterministic tie-break.
    names.sort(key=lambda r: (obs(r,'stars') is not None,r['attempts'].get('repository',{}).get('at',''),r['id']))
    counts=Counter();at=at or now()
    for r in names[:limit] if limit else names:
        for endpoint in ('repository','release','commit'):
            r=reg.repos[r['id']]
            if not is_due(r,endpoint,at,force):continue
            path='/repos/'+r['path'];branch=obs(r,'default_branch')
            if endpoint=='release':path+='/releases/latest'
            elif endpoint=='commit':
                if not branch:continue
                path+='/commits/'+quote(branch,safe='')
            previous=r['attempts'].get(endpoint,{});etag=previous.get('etag') if previous.get('state') in ('ok','not-modified') and previous.get('source')==BASE+path else None
            try:status,data,headers,err=api.get(path,etag)
            except (BudgetExhausted,APIBlocked):return dict(counts)
            stamp=at;src=BASE+path;tag=headers.get('etag') or etag
            if status==304 and etag:
                fields=set(previous.get('fields',[]))&ENDPOINT_FIELDS[endpoint]&r['observations'].keys();prior={k:r['observations'][k]['receipt'] for k in fields};ev=receipt(reg,src,'Conditional 304 confirmation of prior receipts: '+json.dumps(prior,sort_keys=True),stamp)
                for k in fields:r['observations'][k]['observed_at']=stamp;r['observations'][k]['receipt']=ev
                attempt(r,endpoint,'not-modified',stamp,src,tag,fields=fields);counts['not-modified']+=1;reg.save('repositories',r);continue
            if status==200 and isinstance(data,dict):
                try:
                    if endpoint=='repository':r=apply_repo_body(reg,r['path'],data,stamp,tag)
                    else:
                        fields={'latest_release':{'tag':data['tag_name'],'published_at':data['published_at']}} if endpoint=='release' else {'default_branch_head':data['sha'],'default_branch_commit_at':data['commit']['committer']['date']}
                        if endpoint=='release' and (data.get('draft') or data.get('prerelease') or not data.get('published_at')):raise ValueError('not a published non-prerelease release')
                        ev=receipt(reg,src,endpoint+' projection: '+json.dumps(fields,sort_keys=True),stamp)
                        for k,v in fields.items():r['observations'][k]=observed(v,stamp,ev)
                        attempt(r,endpoint,'ok',stamp,src,tag,fields=fields);reg.save('repositories',r)
                    counts['ok']+=1;continue
                except (KeyError,TypeError,ValueError) as e:status=0;err=str(e);state='conflict' if 'identity conflict' in err else 'transient-failure'
            else:state={404:'not-found-or-hidden',403:'access-denied',401:'access-denied',429:'rate-limited'}.get(status,'transient-failure')
            attempt(r,endpoint,state,stamp,src,detail=err);reg.save('repositories',r);counts[state]+=1
            if status in (0,401,429) and getattr(api,'blocked',False):return dict(counts)
            if endpoint=='repository':break
    return dict(counts)

def admit(reg,decisions):
    """Accept/reject an explicit review receipt. No automatic claims from search titles."""
    cs=load_candidates(reg.root)
    for d in decisions:
        c=cs[d['candidate_id']];decision=d['decision'];reason=d['reason']
        if not isinstance(reason,str) or not reason.strip():raise ValueError('review requires reason')
        if decision=='reject':
            if c['resource_ids']:raise ValueError('cannot reject already indexed candidate automatically')
            c['state']='rejected';c['decision']=reason;continue
        if decision!='accept':raise ValueError('invalid review decision')
        e=d['record']
        if c['state']=='accepted' and e['id'] in c['resource_ids']:
            continue  # Replaying an accepted review must not overwrite later edits.
        if e['repository'].casefold()!=c['name'].casefold():raise ValueError('decision repository mismatch')
        # Validate proposed entry and all existing graph references before canonical mutation.
        import catalog
        schema=read(reg.root/'schemas/legacy-projection.json');errs=catalog.validate(reg.taxonomy,schema,reg.view()+[e])
        if errs:raise ValueError('; '.join(errs))
        r=add_resource(reg,e,c['provider_id']);r['relevance']='accepted';reg.save('resources',r);c['state']='accepted';c['resource_ids']=[r['id']];c['decision']=reason
    write(reg.root/'discovery/candidates.json',cs)

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    s=sub.add_parser('discover');s.add_argument('--query',action='append');s.add_argument('--start',default='2008-01-01');s.add_argument('--end',default=str(dt.datetime.now(dt.timezone.utc).date()));s.add_argument('--checkpoint',default='discovery/checkpoints/initial.json');s.add_argument('--budget',type=int,default=20)
    s=sub.add_parser('refresh');s.add_argument('--budget',type=int,default=60);s.add_argument('--repo',action='append');s.add_argument('--limit',type=int);s.add_argument('--force',action='store_true')
    s=sub.add_parser('admit');s.add_argument('review',type=Path)
    s=sub.add_parser('add-resource');s.add_argument('record',type=Path)
    sub.add_parser('import-initial');a=p.parse_args();r=Registry()
    if a.command=='import-initial':return 0 if import_initial(r) else 1
    if a.command=='admit':admit(r,read(a.review));print('review decisions recorded');return 0
    if a.command=='add-resource':
        import catalog
        entry=read(a.record);errors=catalog.validate(r.taxonomy,read(ROOT/'schemas/legacy-projection.json'),r.view()+[entry])
        if errors:raise ValueError('; '.join(errors))
        add_resource(r,entry);print('Resource added. Rebuild and check.');return 0
    if a.budget<1 or a.budget>5000:p.error('budget must be 1..5000')
    api=GitHub(a.budget)
    if a.command=='discover':
        queries=a.query or read(ROOT/'discovery/queries.json')['queries']
        if dt.date.fromisoformat(a.start)>dt.date.fromisoformat(a.end):p.error('start after end')
        result=discover(r,api,queries,a.start,a.end,ROOT/a.checkpoint)
    else:
        if a.limit is not None and a.limit<1:p.error('limit must be positive')
        result={'attempts':refresh(r,api,a.repo,a.force,a.limit),'requests':api.used}
    print(json.dumps(result,indent=2));print('Run python scripts/catalog.py build then check. No remote writes.')
    return 2 if api.blocked or api.remaining==0 or (a.command=='discover' and any(k in result['tasks'] for k in ('pending','censored'))) or (a.command=='refresh' and any(k not in ('ok','not-modified') for k in result['attempts'])) else 0
if __name__=='__main__':raise SystemExit(main())
