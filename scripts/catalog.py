#!/usr/bin/env python3
"""Validate the source catalog; generate its public, deterministic projections."""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit, urlunsplit
from jsonschema import Draft202012Validator, FormatChecker
from discovery_round import render_round
from registry import Registry, obs, digest, dumps, read as read_json, LEVEL
import hashlib, os, tempfile, base64

ROOT = Path(__file__).resolve().parents[1]
RELATED = [
    ('cl8n/awesome-osu', 'https://github.com/cl8n/awesome-osu', 'Historical general-purpose list.'),
    ('CirclePeople/osu-list', 'https://github.com/CirclePeople/osu-list', 'Community projects and developer libraries.'),
    ('osu! Game Resources', 'https://resources.osucord.moe/', 'Community-facing tools and guides.'),
    ('Osuck Tools', 'https://tools.osuck.net/', 'General tool discovery directory.'),
    ('Awesome osu! tournaments', 'https://awesome-osu.subject.moe/', 'Tournament-specific resources.')]

def canonical_url(url):
    p = urlsplit(url)
    if p.scheme != 'https' or not p.hostname or p.username or p.password or p.port not in (None, 443):
        raise ValueError(f'not a public HTTPS URL: {url}')
    path = p.path.rstrip('/')
    if p.hostname.lower() == 'github.com':
        parts = path.split('/')
        if len(parts) >= 3:
            parts[1:3] = [x.lower() for x in parts[1:3]]
            if len(parts) == 3:
                parts[2] = parts[2].removesuffix('.git')
        path = '/'.join(parts)
    return urlunsplit(('https', p.hostname.lower(), path, p.query, p.fragment))

def load(root=ROOT):
    reg=Registry(root)
    errors=reg.validate()
    if errors:raise ValueError('\n'.join(errors))
    return reg.taxonomy,read_json(root/'schemas/legacy-projection.json'),reg.view()

def validate(taxonomy, schema, entries):
    errors = []
    v = Draft202012Validator(schema, format_checker=FormatChecker())
    if set(schema['properties']['category']['enum']) != set(taxonomy):
        errors.append('taxonomy/schema categories differ')
    ids = {}; urls = {}; aliases = {}
    for e in entries:
        if not isinstance(e, dict):
            errors.append('record must be an object'); continue
        eid = e.get('id', '?')
        es = list(v.iter_errors(e))
        if es:
            errors += [f"{eid}/{'.'.join(map(str, er.absolute_path))}: {er.message}" for er in es]
            continue
        if eid in ids:
            errors.append(f'duplicate ID: {eid}')
        ids[eid] = e
        try:
            u = canonical_url(e['url'])
            if u in urls:
                errors.append(f'duplicate resource URL: {eid}, {urls[u]}')
            urls[u] = eid
            for ev in e['evidence']:
                canonical_url(ev['url'])
        except ValueError as ex:
            errors.append(f'{eid}: {ex}')
        for alias in e['aliases']:
            a = alias.casefold().strip()
            if a in aliases and aliases[a] != eid:
                errors.append(f'duplicate explicit alias: {eid}, {aliases[a]} ({alias})')
            aliases[a] = eid
        level = LEVEL[e['verification']]
        if (level == 0) != (e['last_verified'] is None):
            errors.append(f'{eid}: last_verified must reflect verification')
        if e['last_verified'] and e['last_verified'] > e['last_checked']:
            errors.append(f'{eid}: verified date exceeds checked date')
        support = [ev for ev in e['evidence'] if ev['access'] == 'retrieved' and LEVEL[ev['level']] >= level and ev['source_type'] not in {'directory','inherited-ledger','repository-metadata'}]
        if level and not support:
            errors.append(f'{eid}: no primary evidence at claimed verification level')
        if level == 2 and not any(ev['source_type'] == 'source-code' and ev['locator'] and ev['blob_sha'] for ev in support):
            errors.append(f'{eid}: source verification requires code, locator and blob hash')
        if level == 3 and not any(ev['source_type'] == 'execution-report' and ev['locator'] for ev in support):
            errors.append(f'{eid}: execution verification requires reproducible execution report')
        if e['curated'] and (not level or not support or e['status'] in {'archived','discontinued'}):
            errors.append(f'{eid}: ineligible curated record')
        if e['kind'] == 'component' and not e['parent']:
            errors.append(f'{eid}: component without parent')
        if e['parent'] and not any(r['target'] == e['parent'] and r['type'] in {'component-of','produced-by','package-of'} for r in e['relations']):
            errors.append(f'{eid}: parent relation missing')
        for ev in e['evidence']:
            if ev['checked_at'] > e['last_checked']:
                errors.append(f'{eid}: evidence date exceeds checked date')
        if any('\n' in e[k] or '\r' in e[k] for k in ('name','description')):
            errors.append(f'{eid}: name/description must be a single line')
        if e['repository_metadata'] and e['repository_metadata']['archived'] and e['curated']:
            errors.append(f'{eid}: archived repository cannot be in curated view')
    for eid, e in ids.items():
        if e['parent'] and e['parent'] not in ids:
            errors.append(f'{eid}: missing parent {e["parent"]}')
        for r in e['relations']:
            if r['target'] not in ids or r['target'] == eid:
                errors.append(f'{eid}: invalid relation {r}')
        seen = {eid}; p = e['parent']
        while p in ids:
            if p in seen:
                errors.append(f'{eid}: component parent cycle'); break
            seen.add(p); p = ids[p]['parent']
    return errors

def anchor(title):
    return re.sub(r'[^a-z0-9 -]', '', title.lower()).replace(' ', '-')

def inline(s):
    return s.replace('\\','\\\\').replace('[','\\[').replace(']','\\]').replace('|','\\|')

def link(name, url):
    return f'[{inline(name)}]({url.replace("(", "%28").replace(")", "%29")})'

def sentence(s):
    return s.rstrip('. ') + '.'

def status_label(e):
    return {'historical':' (Historical reference.)','experimental':' (Experimental.)'}.get(e['status'],'')

def markdown_readme(t, entries):
    curated = [x for x in entries if x['curated']]
    sections = [(k,n) for k,n in t.items() if any(x['category']==k for x in curated)]
    out = ['# Awesome Osu! Developer and Research Resources [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)', '',
           '> Curated resources for developing and studying the osu! ecosystem, with an emphasis on reusable implementations and offline research.', '',
           f'{len(curated)} selected resources across {len(sections)} categories. See the [complete discovery catalog](docs/catalog.md), [machine-readable index](docs/catalog-index.json), [coverage and evidence policy](docs/coverage.md), and [index usage examples](docs/usage.md).', '',
           f'**Registry { (ROOT / "VERSION").read_text().strip() }.** Open the [public catalog](https://tenzyu.github.io/awesome-osu-dev/), or the generated `site/catalog.html` directly in a browser (offline). Agents can query `node scripts/osu-index.mjs search replay`. See [public repository operations](docs/operations.md), [current quality status](docs/status.md) and the [architecture RFC](docs/architecture/registry-v3.md). Not a certified census or LLM-verified release.', '',
           'Development: `nix develop` (or use the pinned Python requirements and Node 22), then `python scripts/verify.py`. Scheduled [Registry maintenance](https://github.com/tenzyu/awesome-osu-dev/actions/workflows/maintenance.yml) prepares bounded updates for review. See [candidate triage](docs/triage.md) for evidence-backed admission.', '',
           'Selection means documented technical relevance, not independent execution, endorsement, maintenance assurance, or permission to reuse. Experimental and historical entries are explicitly marked. Use alternative clients and input experiments only in isolated offline environments; broadcasting integrations must not give competitive assistance.', '', '## Contents', '']
    out += [f'- [{n}](#{anchor(n)})' for _,n in sections] + ['']
    for k,n in sections:
        out += [f'## {n}', '']
        for x in sorted((x for x in curated if x['category']==k), key=lambda x:(x['name'].casefold(),x['id'])):
            out.append(f'- {link(x["name"],x["url"])} - {sentence(inline(x["description"]))}{status_label(x)}')
        out.append('')
    out += ['## Related Lists','']+[f'- {link(n,u)} - {d}' for n,u,d in RELATED]+['','## Contributing','','Follow [CONTRIBUTING.md](CONTRIBUTING.md) to update a resource, add new evidence and regenerate this list.','','Original index annotations and maintenance code: [CC0 1.0](LICENSE). Third-party software, data, model weights, game assets and source documents retain their own terms. This is an unofficial research index and is not affiliated with ppy Pty Ltd.','']
    return '\n'.join(out)

def markdown_catalog(t, entries):
    out=['# Discovery catalog','','This catalog includes unverified leads, historical references and resources with unresolved terms. Open a record for limitations, tags and relationships. Look up its `evidence_ids` in [registry/evidence](../registry/evidence/) or use `node scripts/osu-index.mjs get <resource-id>` from the repository root.','', 'Do not interpret a lead as an endorsement, or a missing entry as proof that no implementation exists.','']
    for k,n in t.items():
        out += [f'## {n}', '', '| Resource | Verification | State | Rulesets / clients | Code license | Scope |', '| --- | --- | --- | --- | --- | --- |']
        for x in sorted((x for x in entries if x['category']==k),key=lambda x:(x['name'].casefold(),x['id'])):
            label = 'Selected' if x['curated'] else 'Catalog only'
            name = link(x['name'],x['url'])+f' ([record](../registry/resources/{x["id"]}.json))'
            out.append('| '+' | '.join([name, x['verification'], x['status'], ', '.join(x['rulesets'])+' / '+', '.join(x['clients']), inline(x['license']['code']), label+': '+sentence(inline(x['description']))])+' |')
        out.append('')
    return '\n'.join(out)

def coverage(t, entries, root=ROOT):
    ref=read_json(root/'docs/research/reference-links.json')
    seen=set(); rr=[]
    for key,d in ref.items():
        s=set(d['links']); rr.append((key,len(s),len(s-seen)));seen |= s
    seed=read_json(root/'docs/research/seed-ledger.json'); seed_ids={s['id'] for s in seed['sources']}
    linked={o[5:] for x in entries for o in x['origins'] if o.startswith('seed:')}
    if not linked <= seed_ids: raise ValueError('unresolved seed origin: '+str(linked-seed_ids))
    directory=lambda x:any(o.startswith('directory:') for o in x['origins'])
    cnt=Counter(x['verification'] for x in entries); kinds=Counter(x['kind'] for x in entries)
    c=sum(x['curated'] for x in entries); nonseed=sum(not any(o.startswith('seed:') for o in x['origins']) for x in entries)
    out=['# Coverage and evidence report','', f'Research snapshot: **{max(x["last_checked"] for x in entries)}**. This is a bounded discovery pass, not a census or a proof of novelty. Counts are computed from retained records. A component, paper or package is a record, not necessarily a distinct project.','', '| Metric | Count |','| --- | ---: |',f'| Catalog records | {len(entries)} |',f'| Selected for README | {c} |',f'| Catalog only | {len(entries)-c} |',f'| Distinct repository names (including leads) | {len({x["repository"].casefold() for x in entries if x["repository"]})} |',f'| Component records | {kinds["component"]} |',f'| Records with repository metadata | {sum(x["repository_metadata"] is not None for x in entries)} |',f'| Records with directory-origin evidence | {sum(directory(x) for x in entries)} |',f'| Records without an attached seed ID (not proof of global novelty) | {nonseed} |',f'| Original seed evidence records retained | {len(seed_ids)} |',f'| Seed IDs linked to catalog records | {len(linked)} |',f'| Seed IDs retained as contextual evidence only | {len(seed_ids-linked)} |','']
    out += ['## Verification levels','','| Level | Count |','| --- | ---: |']+[f'| {k} | {cnt[k]} |' for k in LEVEL]+['','## Category coverage','','| Category | Records | Selected | Discovered | Documented | Source verified | Execution verified |','| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for k,n in t.items():
        s=[x for x in entries if x['category']==k]; sc=Counter(x['verification'] for x in s)
        out.append(f'| {n} | {len(s)} | {sum(x["curated"] for x in s)} | '+' | '.join(str(sc[v]) for v in LEVEL)+' |')
    out += ['', '## Retained record origin coverage by category', '', 'These counts measure the incremental contents of this index relative to the attached seed, not search recall or discovery saturation. Directory and seed origins can overlap.', '', '| Category | Has seed origin | No seed origin | Has directory origin | Verified with no seed origin |', '| --- | ---: | ---: | ---: | ---: |']
    for k,n in t.items():
        subset=[x for x in entries if x['category']==k]
        has_seed=lambda x:any(o.startswith('seed:') for o in x['origins'])
        out.append(f'| {n} | {sum(has_seed(x) for x in subset)} | {sum(not has_seed(x) for x in subset)} | {sum(directory(x) for x in subset)} | {sum(not has_seed(x) and x["verification"]!="discovered" for x in subset)} |')
    out+=['','## Directory overlap and marginal discovery yield','','Repository URL tokens extracted from four complete retrieved list files, normalized to lowercase owner/name. These counts include aliases and non-project links; they are not counts of recommended projects. The order is fixed for reproducibility, not a live chronological crawl.','','| Source | Unique repo links | Added beyond earlier lists |','| --- | ---: | ---: |']+[f'| {k} | {n} | {added} |' for k,n,added in rr]+[f'| Union | {len(seen)} | — |','','A nonzero marginal yield is a reason to keep searching. Web-only directory links, repository aliases, and component-level coverage require separate treatment. The original sets are in [reference-links.json](research/reference-links.json).','','## Evidence and remaining gaps','', (root/'docs/research/coverage-notes.md').read_text().strip(),'']
    round_path=root/'docs/research/round-v2.json'
    if round_path.exists():
        out.extend([render_round(read_json(round_path),entries,t),''])
    return '\n'.join(out)

def offline_html(root,snap):
    # A generated self-contained static projection, using the same engine and renderer.
    template=(root/'site/index.html').read_text(encoding='utf-8')
    engine=(root/'site/search.mjs').read_text(encoding='utf-8')
    app=(root/'site/app.mjs').read_text(encoding='utf-8')
    css=(root/'site/style.css').read_text(encoding='utf-8')
    app=re.sub(r"^import \{[^\n]+\} from '\./search\.mjs';\n",'',app,count=1)
    a=app.index("const res=await fetch('./data.json');")
    b=app.index('engine=createEngine(snapshot);',a)
    app=app[:a]+"snapshot=JSON.parse(document.getElementById('embedded-snapshot').textContent);"+app[b:]
    # Escape HTML closing-tag syntax in JSON (no source data is executable).
    data=json.dumps(snap,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    script=re.sub(r'^export ', '',engine,flags=re.M)+'\n'+app
    if '</script' in script.lower() or '</style' in css.lower():raise ValueError('unexpected closing tag in offline assets')
    sha=lambda s:base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
    csp=f"default-src 'none'; script-src 'sha256-{sha(script)}'; style-src 'sha256-{sha(css)}'; object-src 'none'; base-uri 'none'; form-action 'none'"
    template=re.sub(r'(<meta http-equiv="Content-Security-Policy" content=")[^"]+("\s*/?>)',lambda m:m[1]+csp+m[2],template,count=1)
    template=template.replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>')
    template=template.replace('<script type="module" src="app.mjs"></script>','<script type="application/json" id="embedded-snapshot">'+data+'</script><script type="module">'+script+'</script>')
    return template

def projections(t, entries, root=ROOT):
    from maintenance import load_candidates
    from triage import load_public, public_counts
    reg=Registry(root);snap=reg.snapshot();cov=snap['coverage']
    candidates=load_candidates(root)
    preparation=load_public(root,candidates)
    triage_counts=public_counts(candidates,preparation)
    from triage import tree_relation
    lineage_counts={'same-tree':0,'different-tree':0}
    for cid,item in preparation['items'].items():
        if candidates[cid]['state']=='unresolved' and 'lineage' in item:
            lineage_counts[tree_relation(item['lineage'])]+=1
    deferred_count=sum(c['state']=='unresolved' and 'deferred' in c for c in candidates.values())
    # One self-contained query snapshot; compatibility JSON is generated only, never edited.
    readme=markdown_readme(t,entries)
    md=markdown_catalog(t,entries)
    extra=['','## Registry operational coverage','',f"Snapshot ID: `{snap['snapshot_id']}`",'',f"Resolved repository identities: {cov['resolved_repositories']}/{cov['repositories']}. Confirmed zero-star repositories: {cov['zero_star_repositories']}. Scoped assertions: {cov['assertions']} across {cov['compatibility_asserted_resources']} resources.",'','| Repository metadata field | Known | Denominator |','| --- | ---: | ---: |']
    extra += [f"| {k} | {v} | {cov['repositories']} |" for k,v in cov['metadata_known'].items()]
    quality=cov['metadata_quality']
    extra += ['',f"Freshness evaluated at the stored snapshot cutoff `{quality['as_of']}` (not a live service). Failed attempts do not erase observations. Browser/CLI show individual field age relative to the current date.",'','| Field | Fresh | Stale | Unknown |','| --- | ---: | ---: | ---: |']
    extra += [f"| {k} | {v['fresh']} | {v['stale']} | {v['unknown']} |" for k,v in quality['fields'].items()]
    extra += ['', 'Candidate decision states: `'+json.dumps(cov['candidate_states'],sort_keys=True)+'`. These are bounded discovery receipts, not a global recall estimate. Compatibility is assertion-level; legacy client hints are not positive assertions.','']
    extra += ['Pending candidate evidence preparation: '+json.dumps(triage_counts,sort_keys=True)+'. Prepared means a commit-pinned public README was retrieved and verified, not that the candidate is relevant or admitted. See [triage](triage.md).',f'Prepared candidates with recorded semantic review blockers: {deferred_count}.','Pending fork comparisons at captured child/parent revisions: '+json.dumps(lineage_counts,sort_keys=True)+'. Equal tracked trees are not a decision; different trees are not a functional difference claim.','']
    out={'README.md':readme,'docs/catalog.md':md,'docs/catalog-index.json':json.dumps({'schema_version':1,'taxonomy':t,'records':sorted(entries,key=lambda x:x['id'])},ensure_ascii=False,indent=2)+'\n','docs/coverage.md':coverage(t,entries,root)+'\n'.join(extra),'site/data.json':dumps(snap),'site/catalog.html':offline_html(root,snap)}
    assets={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'site').glob('*')) if p.is_file() and p.name not in {'data.json','manifest.json','catalog.html'}}
    assets.update({k:hashlib.sha256(v.encode()).hexdigest() for k,v in out.items()})
    cutoff=max((o['observed_at'] for r in reg.repos.values() for o in r['observations'].values()),default=None)
    out['site/manifest.json']=dumps({'schema_version':3,'snapshot_id':snap['snapshot_id'],'metadata_observation_cutoff':cutoff,'vocabulary_sha256':digest(reg.vocabulary),'query_engine_sha256':assets.get('site/search.mjs'),'files':assets})
    return out

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['build','check']);args=p.parse_args(argv)
    try:
        t,s,e=load(); errors=validate(t,s,e)
        if errors:
            print('\n'.join(errors),file=sys.stderr);return 1
        for name,content in projections(t,e).items():
            f=ROOT/name
            if args.command=='build':
                f.parent.mkdir(parents=True,exist_ok=True)
                with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=f.parent,delete=False) as tmp:tmp.write(content);name=tmp.name
                os.chmod(name,0o644);os.replace(name,f)
            elif not f.exists() or f.read_text(encoding='utf-8')!=content:
                print(f'stale generated output: {name}; run build',file=sys.stderr);return 1
        print(f'{args.command}: {len(e)} records; {sum(x["curated"] for x in e)} selected; schema, evidence, relations and projections OK')
        return 0
    except (OSError,ValueError) as ex:
        print(ex,file=sys.stderr);return 1

if __name__=='__main__':
    raise SystemExit(main())
