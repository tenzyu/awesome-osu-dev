#!/usr/bin/env python3
"""Run an external model adapter or score saved structured answers.
The adapter is an explicitly selected local executable, called without a shell.
It receives one JSON request on stdin and returns one JSON object on stdout.
No model credentials, gold labels or external endpoints are embedded in this repository.
"""
from __future__ import annotations
import argparse,json,subprocess,sys,shlex,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CONDITIONS=('no-index','readme','full-json','query-engine','expert-plan','gold-context')

def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def cli(*args):return json.loads(subprocess.check_output(['node',str(ROOT/'scripts/osu-index.mjs'),*args],cwd=ROOT,text=True,timeout=30))
def adapter(cmd,req,timeout):
    run=subprocess.run(cmd,input=json.dumps(req,ensure_ascii=False),text=True,capture_output=True,timeout=timeout,check=True)
    out=json.loads(run.stdout)
    if not isinstance(out,dict):raise ValueError('adapter must return JSON object')
    return out

def score_answer(case,answer,snap,context=None):
    by={r['id']:r for r in snap['records']};selected=[];unresolved=[];citations=0;bad_citations=0;claims=0;unsupported=0;malformed=0;outside=0;forbidden=set(case.get('forbidden_confirmed',[]));claimed_support=[]
    if not isinstance(answer,dict) or not isinstance(answer.get('selected'),list) or type(answer.get('global_absence_claim')) is not bool:return {'invalid':True,'reason':'bad response contract'}
    for hit in answer['selected']:
        if not isinstance(hit,dict) or not isinstance(hit.get('ref'),str) or not isinstance(hit.get('citations'),list) or not isinstance(hit.get('claims'),list):malformed+=1;continue
        ref=hit['ref'];r=by.get(ref)
        if not r:
            m=[x for x in by.values() if ref.casefold() in [x['name'].casefold(),*[a.casefold() for a in x['aliases']]] or ref==x['url']]
            if len(m)==1:r=m[0]
        if not r:unresolved.append(ref);continue
        rid=r['id'];selected.append(rid)
        if context is not None and rid not in context:outside+=1
        ev={e['id']:e for e in r['evidence'] if e['access']=='retrieved'};evurls={e['url'] for e in ev.values()}
        if not hit['citations']:bad_citations+=1
        for c in hit['citations']:
            citations+=1
            if not isinstance(c,str) or c not in ev and c not in evurls:bad_citations+=1
        assertions={a['id']:a for a in r['assertions']}
        for claim in hit['claims']:
            claims+=1
            if not isinstance(claim,dict) or not isinstance(claim.get('assertion_id'),str) or any(not isinstance(claim.get(k),list) or any(not isinstance(x,str) for x in claim[k]) for k in ('rulesets','platforms','constraints')):unsupported+=1;continue
            a=assertions.get(claim.get('assertion_id'));s=a['scope'] if a else None
            # Only exact scoped assertions can be restated by this structured contract.
            good=bool(a and a['disposition']=='current' and claim.get('outcome')==a['outcome'] and claim.get('target')==s['target'] and claim.get('facet')==s['facet'] and claim.get('target_version')==s['target_version']['value'] and claim.get('subject_version')==s['subject_version']['value'] and set(claim.get('rulesets',[]))==set(s['rulesets']) and set(claim.get('platforms',[]))==set(s['platforms']) and set(claim.get('constraints',[]))==set(s['constraints']) and all(e in hit['citations'] or ev.get(e,{}).get('url') in hit['citations'] for e in a['evidence_ids']))
            if not good:unsupported+=1
            if claim.get('outcome') in ('supported','partial'):claimed_support.append(rid)
    required=set(case.get('required',[]));selected_set=set(selected);retrieved_required=required if context is None else required&set(context)
    return {'invalid':bool(malformed),'required':sorted(required),'selected':sorted(selected_set),'unresolved_references':unresolved,'outside_context':outside,'required_recall':len(required&selected_set)/len(required) if required else None,'conditional_selection_recall':len(retrieved_required&selected_set)/len(retrieved_required) if retrieved_required else None,'citations':citations,'bad_citations':bad_citations,'claims':claims,'unsupported_claims':unsupported,'forbidden_positive_claims':sorted(forbidden&set(claimed_support)),'global_absence_claim':answer['global_absence_claim'],'negative_no_confirmed_violation':bool(case.get('require_no_confirmed') and claimed_support),'note':'Unresolved reference is not proof of fabrication. Free-form prose and source entailment require separate human review.'}

def request(case,condition,snap,cmd,timeout):
    question=case['question'];context=None;ids=None;plan=None;trace=None
    if condition=='query-engine':
        req={'stage':'plan','question':question,'query_schema':load(ROOT/'schemas/query.json'),'capability_vocabulary':snap['vocabulary'],'instruction':'Return a query plan JSON only. Preserve hard constraints; unknown_policy separate. Do not assume that a missing result means no implementation exists.'}
        plan=adapter(cmd,req,timeout);trace=cli('search','--plan',json.dumps(plan));context=trace;ids=trace['ordered_ids']
    elif condition=='expert-plan':
        plan=case['plan'];trace=cli('search','--plan',json.dumps(plan));context=trace;ids=trace['ordered_ids']
    elif condition=='gold-context':
        ids=case['required'];context=[r for r in snap['records'] if r['id'] in ids]
    elif condition=='readme':context=(ROOT/'README.md').read_text();ids=[r['id'] for r in snap['records'] if r['curated']]
    elif condition=='full-json':context=snap;ids=[r['id'] for r in snap['records']]
    req={'stage':'answer','question':question,'condition':condition,'snapshot_id':snap['snapshot_id'],'context':context,'instruction':'Return JSON only. Select relevant resources; abstain when unsupported. Cite supplied evidence IDs or URLs. Do not claim worldwide absence. For positive/negative compatibility claims copy the exact assertion scope and ID; otherwise omit claims. Do not add free-form prose.','response_contract':{'selected':[{'ref':'resource ID, name or URL','citations':['evidence ID or URL'],'claims':[{'assertion_id':'id','outcome':'supported|partial|unsupported|unknown|not-applicable','target':'target','facet':'facet','target_version':None,'subject_version':None,'rulesets':[],'platforms':[],'constraints':[]}]}],'global_absence_claim':False}}
    answer=adapter(cmd,req,timeout)
    return {'case_id':case['id'],'condition':condition,'plan':plan,'retrieved_ids':ids,'answer':answer,'score':score_answer(case,answer,snap,ids),'trace':trace}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--adapter',help='Explicit local command, e.g. python my_model_adapter.py (no shell)');p.add_argument('--model',help='Exact model/version identifier');p.add_argument('--effort',default='unspecified');p.add_argument('--condition',action='append',choices=CONDITIONS);p.add_argument('--repeats',type=int,default=3);p.add_argument('--timeout',type=int,default=180);p.add_argument('--limit',type=int);p.add_argument('--suite',default=str(ROOT/'evals/cases.json'));p.add_argument('--out',required=True);p.add_argument('--score-file',help='Score saved structured trials against current snapshot; no model call');a=p.parse_args()
    suite=load(a.suite);cases=suite['cases'];by={c['id']:c for c in cases};snap=load(ROOT/'site/data.json');out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    if a.score_file:
        trials=load(a.score_file)
        if trials['snapshot_id']!=snap['snapshot_id']:raise SystemExit('snapshot mismatch')
        for t in trials['trials']:t['score']=score_answer(by[t['case_id']],t['answer'],snap,t.get('retrieved_ids'))
        result=trials
    else:
        if not a.adapter or not a.model:p.error('--adapter and --model required for model run')
        if a.repeats<1 or a.timeout<1 or a.limit is not None and a.limit<1:p.error('invalid repeats/timeout/limit')
        cmd=shlex.split(a.adapter);result={'snapshot_id':snap['snapshot_id'],'model':a.model,'effort':a.effort,'suite':suite['method'],'trials':[],'formal_verified':False,'repeats':a.repeats}
        for c in cases[:a.limit] if a.limit else cases:
            for condition in a.condition or CONDITIONS:
                for trial in range(a.repeats):
                    try:r=request(c,condition,snap,cmd,a.timeout);r['trial']=trial+1
                    except Exception as ex:r={'case_id':c['id'],'condition':condition,'trial':trial+1,'error':type(ex).__name__+': '+str(ex)[:300]}
                    result['trials'].append(r);out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    result['formal_verified']=False;result['status']='structured scores only; independent holdout and human entailment audit required';scores=[t.get('score',{}) for t in result['trials']];valid=[s for s in scores if not s.get('invalid') and 'required_recall' in s];pos=[s['required_recall'] for s in valid if s['required_recall'] is not None]
    result['summary']={'trials':len(result['trials']),'valid_structured_trials':len(valid),'positive_macro_recall':statistics.mean(pos) if pos else None,'unsupported_claims':sum(s['unsupported_claims'] for s in valid),'bad_citations':sum(s['bad_citations'] for s in valid),'global_absence_claims':sum(s['global_absence_claim'] for s in valid),'unresolved_refs':sum(len(s['unresolved_references']) for s in valid),'outside_context':sum(s['outside_context'] for s in valid),'negative_violations':sum(bool(s['forbidden_positive_claims']) or s['negative_no_confirmed_violation'] for s in valid)}
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result['summary'],indent=2));return 0 if len(valid)==len(result['trials']) else 2
if __name__=='__main__':raise SystemExit(main())
