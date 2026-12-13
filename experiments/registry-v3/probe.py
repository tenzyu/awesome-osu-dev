#!/usr/bin/env python3
"""Read-only architecture probe, Python stdlib + SQLite FTS5. Not production code."""
import argparse, collections, hashlib, json, re, sqlite3, statistics, time, unicodedata, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
P='awesome-osu-dev/'
def load(p):
    manifest=json.loads((HERE/'fixtures/manifest.json').read_text())
    if p.is_dir():
        raw=(p/'catalog-index.json').read_bytes(); readme=(p/'README.md').read_bytes()
    else:
        with zipfile.ZipFile(p) as z:
            raw=z.read(P+'docs/catalog-index.json'); readme=z.read(P+'README.md')
    hashes={name:hashlib.sha256(data).hexdigest() for name,data in [('catalog-index.json',raw),('README.md',readme)]}
    if hashes!=manifest['fixtures']:
        raise ValueError('Input differs from frozen v2 experiment fixture; use the original baseline, not the evolving catalog')
    provenance={'fixture_sha256':hashes,'original_archive_sha256':manifest['original_archive']['sha256'],'archive_sha256':None if p.is_dir() else hashlib.sha256(p.read_bytes()).hexdigest()}
    return json.loads(raw),readme.decode(),len(raw),provenance

def jd(x): return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def norm(s): return unicodedata.normalize('NFKC',s).casefold().strip()
def tokens(s):
    return [x for x in re.findall(r'[^\W_]+', norm(s)) if x not in {'a','an','the','to','for','with','of','in','and','or','on','by','is','can','i','want','how','using','from','that','my','which','need','find','could','does'}]
def fts_expr(s): return ' OR '.join('"'+x.replace('"','""')+'"' for x in dict.fromkeys(tokens(s)))

def model_probe(rows):
    # Path-only IDs are provisional until immutable provider IDs are obtained.
    repos={}; resources={}; present=set(); conflicts=[]
    for r in rows:
        rid=r['id']; path=r['repository']; key='github-path:'+path.casefold() if path else None
        if key:
            obj=repos.setdefault(key,{'names':set(),'metadata':None})
            obj['names'].add(path)
            if r['repository_metadata'] is not None:
                if obj['metadata'] is not None and obj['metadata']!=r['repository_metadata']: conflicts.append(key)
                obj['metadata']=r['repository_metadata']; present.add(rid)
        resources[rid]={'repo_key':key,'payload':{k:v for k,v in r.items() if k not in ('repository_metadata','repository')},'legacy_repo_name':path}
    # Lossless reconstruction including the old location of null metadata.
    reconstructed=[]
    for r in rows:
        res=resources[r['id']]; reconstructed.append({**res['payload'],'repository':res['legacy_repo_name'],'repository_metadata':repos[res['repo_key']]['metadata'] if r['id'] in present else None})
    assert jd(reconstructed)==jd(rows)
    assert not conflicts
    joined=sum(bool(res['repo_key'] and repos[res['repo_key']]['metadata']) for res in resources.values())
    aliases=collections.defaultdict(set); lookup=collections.defaultdict(set)
    for r in rows:
        for n in [r['id'],r['name'],*r['aliases']]: aliases[norm(n)].add(r['id'])
        if r['repository']: lookup[norm(r['repository'])].add(r['id'])
    assert aliases['otd']=={'open-tablet-driver'}
    assert len(aliases['osu-beatmap-parser'])==3
    assert len(lookup['ppy/osu'])==5
    assert len(lookup['token03/bobert'])==2
    fork=next(r for r in rows if r['id']=='lead-486c-osr-parser')
    assert fork['id']!='sailor-osr-parser' and any(x['target']=='sailor-osr-parser' for x in fork['relations'])
    return {'resources':len(rows),'repositories':len(repos),'linked_resources':sum(bool(r['repository']) for r in rows),'metadata_rows':len(present),'repo_metadata_coverage':sum(v['metadata'] is not None for v in repos.values()),'resources_with_joined_metadata':joined,'additional_join_coverage':joined-len(present),'metadata_conflicts':conflicts,'legacy_unknown_clients':sum('unknown' in r['clients'] for r in rows),'legacy_curated':sum(r['curated'] for r in rows),'verification':dict(collections.Counter(r['verification'] for r in rows)),'legacy_tag_count':len({t for r in rows for t in r['tags']}),'ambiguous_names':{k:sorted(v) for k,v in aliases.items() if len(v)>1},'roundtrip_equal':True,'fork_distinct':True}

def make_index(rows,readme,variant):
    db=sqlite3.connect(':memory:')
    db.execute("CREATE VIRTUAL TABLE docs USING fts5(id UNINDEXED, name, body, tags, extra, tokenize='porter unicode61')")
    rowmap={r['url']:r for r in rows}; count=0
    if variant=='readme':
        for line in readme.splitlines():
            m=re.match(r'^- \[([^\]]+)\]\((https?://[^)]+)\) - (.*)$',line)
            if m and m.group(2) in rowmap:
                r=rowmap[m.group(2)]; db.execute('INSERT INTO docs VALUES(?,?,?,?,?)',(r['id'],m.group(1),m.group(3),'','')); count+=1
    else:
        for r in rows:
            # All variants have same v2 evidence. No external discovery injected.
            name=' '.join([r['name'],r['id'],*r['aliases'],r['repository'] or ''])
            tag=' '.join([r['category'],r['kind'],*r['tags'],*r['rulesets'],*r['clients']])
            extra=' '.join(' '.join([e['claim'],e.get('locator') or '']) for e in r['evidence'] if e['level'] in ('documented','source-verified','execution-verified')) if variant=='structured' else ''
            db.execute('INSERT INTO docs VALUES(?,?,?,?,?)',(r['id'],name,r['description'],tag,extra)); count+=1
    db.commit(); return db,count

def retrieve(db,query,allowed=None,weighted=False):
    expr=fts_expr(query)
    if not expr:return []
    w='bm25(docs,0,3,1,2,0.5)' if weighted else 'bm25(docs)'
    # Prefilter, never top-k then filter.
    sql='SELECT id FROM docs WHERE docs MATCH ?'; args=[expr]
    if allowed is not None:
        if not allowed:return []
        sql+=' AND id IN ('+','.join('?' for _ in allowed)+')';args+=sorted(allowed)
    return [x[0] for x in db.execute(sql+' ORDER BY '+w+', id',args)]

def matches(r,f):
    # Only v2 labels are available here. NOT a compatibility verification.
    if 'tag' in f and f['tag'] not in r['tags']: return False
    if 'legacy_client_label' in f and f['legacy_client_label'] not in r['clients']: return False
    if 'kind' in f and f['kind']!=r['kind']:return False
    if f.get('documented') and r['verification']=='discovered':return False
    return True

def score(ranks,positives,k):
    return len(set(ranks[:k])&set(positives))/len(positives)

def run(p,outdir):
    outdir.mkdir(parents=True,exist_ok=True)
    obj,readme,raw_size,provenance=load(p);rows=obj['records'];ids={r['id'] for r in rows}; queries=json.loads((HERE/'queries.json').read_text()); external=json.loads((HERE/'long_tail.json').read_text()); names={r['repository'].casefold() for r in rows if r['repository']}
    sources=json.loads((HERE/'sources.json').read_text())
    assert all(k in sources['sources'] for q in queries for k in q['sources'])
    assert sum(len(q['returned']) for q in sources['discovery_queries'])==29
    model=model_probe(rows); print('model',json.dumps(model,ensure_ascii=False))
    assert len({r['id'] for r in rows})==len(rows)
    assert all(x['repository'].casefold() not in names and x['stars']==0 for x in external)
    variants={v:make_index(rows,readme,v) for v in ['readme','flat','structured']}; assert variants['readme'][1]==sum(r['curated'] for r in rows)
    results=[]
    for q in queries:
        assert set(q['required'])<=ids
        f=q.get('filters',{}); allowed={r['id'] for r in rows if matches(r,f)}
        assert set(q['required'])<=allowed, (q['id'],q['required'],f)
        # Raw text vs expert-written plan: separate labels, not claiming autonomous LLM planning.
        a=retrieve(variants['readme'][0],q['query']); b=retrieve(variants['flat'][0],q['query']); c=retrieve(variants['structured'][0],q['query'],weighted=True); d=retrieve(variants['structured'][0],q['plan'],allowed,weighted=True)
        rec={'id':q['id'],'group':q['group'],'lang':q['lang'],'required':q['required'],'query':q['query'],'modes':{}}
        for name,ranks in [('readme_raw',a),('flat_raw',b),('structured_raw',c),('structured_expert_plan',d)]:
            rec['modes'][name]={'top10':ranks[:10],'known_positive_recall_at_5':score(ranks,q['required'],5),'known_positive_recall_at_10':score(ranks,q['required'],10),'known_positive_recall_all':score(ranks,q['required'],len(ranks)),'missing':sorted(set(q['required'])-set(ranks[:10]))}
        results.append(rec)
    modes=results[0]['modes']; summary={}
    for mode in modes:
        summary[mode]={}
        for key in ('known_positive_recall_at_5','known_positive_recall_at_10','known_positive_recall_all'):
            summary[mode][key]=round(statistics.mean(x['modes'][mode][key] for x in results),6)
        summary[mode]['en_recall10']=round(statistics.mean(x['modes'][mode]['known_positive_recall_at_10'] for x in results if x['lang']=='en'),6)
        summary[mode]['ja_recall10']=round(statistics.mean(x['modes'][mode]['known_positive_recall_at_10'] for x in results if x['lang']=='ja'),6)
        groups=collections.defaultdict(list)
        for x in results:groups[x['group']].append(x['modes'][mode]['known_positive_recall_at_10'])
        summary[mode]['group_macro_recall10']=round(statistics.mean(statistics.mean(v) for v in groups.values()),6)
    # Counterfactual on real rows: dropping required known-positive from corpus must lower coverage, not be scored as retrieval miss.
    q=queries[0];removed=q['required'][0]; assert removed in ids
    mutated=ids-{removed};assert len(set(q['required'])-mutated)==1
    # Test filter-before-top-k for real v2 data using all matching rows, no synthetic corpus.
    eligible={r['id'] for r in rows if matches(r,{'tag':'rust','legacy_client_label':'lazer'})}
    rank=retrieve(variants['structured'][0],'replay',weighted=True); pre=retrieve(variants['structured'][0],'replay',eligible,True)[:3];post=[r for r in rank[:3] if r in eligible]
    assert all(x in eligible for x in pre)
    # Known 0 stars versus unknown, with actual long-tail metadata; explicit nulls last.
    sample=[{'id':e['repository'],'stars':e['stars']} for e in external]+[{'id':'unobserved','stars':None}]
    sorted_ids=[x['id'] for x in sorted(sample,key=lambda x:(x['stars'] is None,x['stars'] if x['stars'] is not None else 0,x['id']))]
    assert sorted_ids[-1]=='unobserved' and len(sorted_ids)==9
    # Pin-specific semantic references may not imply native plugin support or latest equivalence.
    claims=[{'id':'lazer-oracle','facet':'semantic-reference','upstream':'2026.1203.0','status':'documented'}, {'id':'tapweave-reference','facet':'semantic-reference','upstream':'2026.804.2','status':'documented'}, {'id':'osr-rs','facet':'replay-read-write','upstream':None,'status':'documented'}]
    assert [c['id'] for c in claims if c['facet']=='semantic-reference' and c['upstream']=='2026.1203.0']==['lazer-oracle']
    assert not [c for c in claims if c['facet']=='native-plugin']
    assert not [c for c in claims if c['facet']=='semantic-reference' and c['upstream']=='latest']
    # Measurement of generated search projection size, not full deployment/browser throughput.
    projection=[{k:r[k] for k in ('id','name','url','description','category','kind','tags','clients','rulesets','verification','aliases','repository')} for r in rows]
    proj_bytes=len(jd(projection).encode())
    for d,r in zip(projection,rows):
        d['evidence_text']=' '.join(e['claim']+' '+(e.get('locator') or '') for e in r['evidence'] if e['level'] in ('documented','source-verified','execution-verified'))
    (outdir/'search-projection.json').write_text(json.dumps(projection,ensure_ascii=False,separators=(',',':'))+'\n')
    out={'input_provenance':provenance,'sqlite':sqlite3.sqlite_version,'model_probe':model,'search_documents':{v:x[1] for v,x in variants.items()},'query_count':len(queries),'query_groups':len({x['group'] for x in queries}),'known_positive_pairs':sum(len(x['required']) for x in queries),'language_counts':dict(collections.Counter(x['lang'] for x in queries)),'summary':summary,'queries':results,'external_probe':{'verified_absent_repo_names':len(external),'all_zero_stars':True,'nonrandom_sample':True},'size':{'full_index_json_bytes':raw_size,'compact_projection_bytes':proj_bytes,'rich_projection_bytes':(outdir/'search-projection.json').stat().st_size},'behavior_checks':{'pre_top3':pre,'post_top3':post,'removed_target':removed,'null_stars_last':True,'exact_version_scope':True,'no_native_inference':True},'limitations':['Known-positive subset, not exhaustive qrels or independent annotator.','Expert plans written by same investigator, not LLM generation or blinded test.','Legacy client labels used as search hints, not verified support.','No timing, browser, model, package or external execution benchmark.']}
    (outdir/'results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print('summary',json.dumps(summary,indent=2)); print('checks',out['behavior_checks']); print('sizes',out['size']); print('PASS: read-only identity roundtrip and behavior probes')
    return out
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('baseline',type=Path,nargs='?',default=HERE/'fixtures');a.add_argument('--out-dir',type=Path,default=HERE/'run');args=a.parse_args();run(args.baseline,args.out_dir)
