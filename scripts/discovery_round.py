"""Audit bounded discovery logs; distinguish returned tokens from inspected records."""
from collections import defaultdict

def audit_round(log, records):
    baseline={x['id']:x for x in log['baseline']}
    current={x['id']:x for x in records}
    if len(baseline)!=log['baseline_records'] or len(baseline)!=len(log['baseline']):
        raise ValueError('baseline count or IDs inconsistent')
    new=set(current)-set(baseline)
    if set(log['diff']['new_ids'])!=new:
        raise ValueError('new IDs differ from baseline')
    if set(baseline)-set(current):
        raise ValueError('baseline IDs removed without migration')
    promotions={i for i in baseline if baseline[i]['verification']=='discovered' and current[i]['verification']!='discovered'}
    if set(log['diff']['promoted_ids'])!=promotions:
        raise ValueError('promotion set inconsistent')
    if not set(log['diff']['modified_ids'])<=set(baseline):
        raise ValueError('modified IDs not present in baseline')
    known={x['repository'].lower() for x in baseline.values() if x['repository']}
    seen=set(known); bycat=defaultdict(lambda:dict(tokens=set(),ids=set(),raw=0,novel=0,queries=0))
    all_tokens=set(); all_ids=set(); raw=0
    for q in log['query_results']:
        pairs=list(zip(q['results'],q['record_ids']))
        if len(pairs)!=q['raw_count'] or len(q['results'])!=len(q['record_ids']) or q['raw_count']>q['per_page']:
            raise ValueError('query count inconsistent')
        c=bycat[q['category']]; c['queries']+=1; c['raw']+=len(pairs); raw+=len(pairs); novel=0
        for repo,i in pairs:
            token=repo.lower()
            if i not in current or (current[i]['repository'] or '').lower()!=token:
                raise ValueError('query resource identity inconsistent: '+repo)
            if token not in seen:novel+=1
            seen.add(token); all_tokens.add(token); all_ids.add(i);c['tokens'].add(token);c['ids'].add(i)
        if q['new_repo_tokens_vs_baseline_and_previous_queries']!=novel:
            raise ValueError('marginal discovery count inconsistent')
        c['novel']+=novel
        if q['verified_records']!=sum(current[i]['verification']!='discovered' for _,i in pairs):
            raise ValueError('query verification count inconsistent')
    for r in log['primary_retrievals']:
        if r['resource'] not in current or not any(e['url']==r['source'] and e['blob_sha']==r['blob_sha'] for e in current[r['resource']]['evidence']):
            raise ValueError('unlinked primary retrieval '+r['resource'])
    return dict(new=len(new),promotions=len(promotions),baseline=len(baseline),raw=raw,distinct=len(all_tokens),novel=len(all_tokens-known),verified=sum(current[i]['verification']!='discovered' for i in all_ids),bycat=bycat)

def render_round(log,records,taxonomy):
    # Historical counts are immutable even as later rounds extend the live catalog.
    snapshot=log['end_snapshot']
    s=audit_round(log,snapshot); current={x['id']:x for x in snapshot}
    out=['## Round v2: bounded capability-query audit','',f'Baseline: {s["baseline"]} records. Added {s["new"]} records; promoted {s["promotions"]} existing discovered records. No baseline ID was removed.', '',f'{s["raw"]} returned repository occurrences, {s["distinct"]} distinct owner/name tokens, {s["novel"]} not represented by repository token in the baseline. {s["verified"]} distinct query-result records are documented or source-verified at the end of this pass. This is a bounded top-k return, not a measure of search recall. A newly linked token may be an existing package or fork, not a new product.', '', '| Search domain | Queries | Returned occurrences | Unique repo tokens | First-seen tokens in pass | Verified distinct records |', '| --- | ---: | ---: | ---: | ---: | ---: |']
    for cat,v in s['bycat'].items():
        out.append(f'| {taxonomy[cat]} | {v["queries"]} | {v["raw"]} | {len(v["tokens"])} | {v["novel"]} | {sum(current[i]["verification"]!="discovered" for i in v["ids"])} |')
    out += ['', 'Zero-result searches are not evidence of nonexistence. For example the tapping-trainer query returned zero, but a subsequent author forum post identified Strain. Forks and package/repository identity merges are recorded separately.', '', 'Full returned lists, baseline identities, retrieval failures and reconciled IDs: [round-v2.json](research/round-v2.json). The baseline ZIP digest is recorded there. Domain-wide saturation remains unestablished.', '']
    return '\n'.join(out)
