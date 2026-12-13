// Shared deterministic query engine for the static site and Node CLI. No I/O.
const stop=new Set('a an the to for with of in and or on by is can i want how using from that my which need find could does'.split(' '));
const cmp=(a,b)=>a<b?-1:a>b?1:0;
export const norm=v=>String(v??'').normalize('NFKC').toLowerCase().trim();
const words=s=>norm(s).match(/[\p{L}\p{N}]+/gu)?.filter(x=>!stop.has(x))??[];
export const value=(r,k)=>r.repository_info?.observations?.[k]?.value??null;
export function freshness(r,field,asOf=new Date().toISOString()){
 const ob=r.repository_info?.observations?.[field];if(!r.repository_info)return {state:'not-applicable',value:null};
 const ep=field==='latest_release'?'release':field.startsWith('default_branch_')?'commit':'repository';const last=r.repository_info.attempts?.[ep]??null;
 if(!ob)return {state:'unknown',value:null,last_attempt:last};
 const age=(Date.parse(asOf)-Date.parse(ob.observed_at))/86400000;const unconfirmed=last&&['ok','not-modified'].includes(last.state)&&Date.parse(last.at)>=Date.parse(ob.observed_at)&&!last.fields?.includes(field);
 return {state:unconfirmed||age>(ep==='release'?14:7)?'stale':'fresh',value:ob.value,observed_at:ob.observed_at,last_attempt:last};
}
const level={'discovered':0,'documented':1,'source-verified':2,'execution-verified':3};
const triAnd=xs=>xs.includes('no')?'no':xs.includes('unknown')?'unknown':'yes';
const triOr=xs=>xs.includes('yes')?'yes':xs.includes('unknown')?'unknown':'no';
const contains=(a,b)=>norm(a).includes(norm(b));
const supported=a=>a.outcome==='supported'||a.outcome==='partial';
function selectValue(v,choices,unknowns=['unknown','']){if(v===null||unknowns.includes(v))return 'unknown';return choices.some(x=>norm(x)===norm(v))?'yes':'no'}
function setFilter(xs,requested){if(!requested?.length)return 'yes';if(xs.includes('agnostic')||xs.includes('all')&&requested.some(x=>['std','taiko','catch','mania','all'].includes(x)))return 'yes';if(requested.some(x=>xs.includes(x)))return 'yes';return xs.includes('unknown')||!xs.length?'unknown':'no'}
// Compare literal exact versions. Numeric ranges are intentionally NOT guessed across schemes.
function versionMatch(v,want){if(!want)return 'yes';if(v.kind==='unspecified'||v.kind==='range')return 'unknown';return String(v.value)===String(want)?'yes':'no'}
function scopeMatch(a,c){if(!c)return 'yes';const s=a.scope;return triAnd([c.target?selectValue(s.target,[c.target]):'yes',c.facet?selectValue(s.facet,[c.facet]):'yes',versionMatch(s.target_version,c.target_version),versionMatch(s.subject_version,c.subject_version),c.rulesets?.length?setFilter(s.rulesets,c.rulesets):'yes',c.platforms?.length?setFilter(s.platforms,c.platforms):'yes'])}
function matchCapability(r,cap,c,allowPartial){
 const all=r.assertions.filter(a=>(!cap||a.capability===cap)&&a.disposition==='current');
 let matches=[],near=[],reasons=[];let exactNo=false,unknown=false;
 for(const a of all){const m=scopeMatch(a,c);if(m==='no')continue;if(m==='unknown'){unknown=true;if(supported(a))near.push(a);continue;}if(a.outcome==='unsupported'){exactNo=true;reasons.push(a.id);continue;}if(a.outcome==='unknown'||a.outcome==='not-applicable'){unknown=true;continue;}if(a.outcome==='partial'&&!allowPartial){unknown=true;near.push(a);continue;}if(supported(a)){matches.push(a);reasons.push(a.id)}}
 // No cross-assertion join. Contradictory scoped observations must not be positive.
 if(matches.length&&exactNo)return {state:'unknown',matches:[],reasons:['conflicting scoped assertions',...reasons]};
 if(matches.length)return {state:'yes',matches,reasons};
 if(exactNo&&!unknown)return {state:'no',matches:[],reasons};
 // A different observed facet/version is not proof that the requested one is unsupported.
 return {state:'unknown',matches:[],near,reasons:[`unverified ${cap??'compatibility'} scope`]};
}
const SORTS=['relevance','stars-desc','stars-asc','pushed-desc','pushed-asc','release-desc','name'];
const FILTERS=['category','language','rulesets','license','repository_license','verification','archived','curated','relevance','stars_min','stars_max','pushed_after','compatibility'];
function assertObject(x,label){if(!x||typeof x!=='object'||Array.isArray(x))throw Error(label+' must be object')}
function checkKeys(x,allowed,label){for(const k of Object.keys(x))if(!allowed.includes(k))throw Error('unknown '+label+' key: '+k)}
export function validateQuery(plan,snap){
 assertObject(plan,'plan');checkKeys(plan,['text','capabilities','filters','unknown_policy','allow_partial','sort','limit','cursor','group_by'],'plan');
 if(plan.text!=null&&typeof plan.text!=='string')throw Error('text must be string');if(plan.text?.length>8192)throw Error('text too long');
 if(plan.capabilities!=null&&(!Array.isArray(plan.capabilities)||plan.capabilities.some(c=>!Object.hasOwn(snap.vocabulary,c))))throw Error('unknown capability');
 const f=plan.filters??{};assertObject(f,'filters');checkKeys(f,FILTERS,'filter');
 for(const k of ['category','language','rulesets','license','repository_license','verification','relevance'])if(f[k]!=null&&(!Array.isArray(f[k])||!f[k].length||f[k].some(x=>typeof x!=='string')))throw Error('invalid '+k);
 for(const k of ['archived','curated'])if(f[k]!=null&&typeof f[k]!=='boolean')throw Error('invalid '+k);
 for(const k of ['stars_min','stars_max'])if(f[k]!=null&&(!Number.isInteger(f[k])||f[k]<0))throw Error('invalid '+k);
 if(f.stars_min!=null&&f.stars_max!=null&&f.stars_min>f.stars_max)throw Error('inverted star range');
 if(f.pushed_after!=null&&!/^\d{4}-\d{2}-\d{2}$/.test(f.pushed_after))throw Error('invalid date');
 if(f.compatibility){assertObject(f.compatibility,'compatibility');checkKeys(f.compatibility,['target','facet','target_version','subject_version','rulesets','platforms'],'compatibility');for(const k of ['target','facet','target_version','subject_version'])if(f.compatibility[k]!=null&&typeof f.compatibility[k]!=='string')throw Error('invalid scope');for(const k of ['rulesets','platforms'])if(f.compatibility[k]!=null&&(!Array.isArray(f.compatibility[k])||f.compatibility[k].some(x=>typeof x!=='string')))throw Error('invalid scope list')}
 if(plan.unknown_policy!=null&&!['exclude','include','separate'].includes(plan.unknown_policy))throw Error('invalid unknown policy');
 if(plan.allow_partial!=null&&typeof plan.allow_partial!=='boolean')throw Error('invalid allow_partial');
 if(plan.sort!=null&&!SORTS.includes(plan.sort))throw Error('invalid sort');if(plan.group_by!=null&&!['resource','repository'].includes(plan.group_by))throw Error('invalid grouping');
 if(plan.limit!=null&&(!Number.isInteger(plan.limit)||plan.limit<1||plan.limit>500))throw Error('limit must be 1..500');
 return {...plan,text:plan.text??'',capabilities:[...new Set(plan.capabilities??[])].sort(),filters:f,unknown_policy:plan.unknown_policy??'separate',allow_partial:plan.allow_partial??true,sort:plan.sort??'relevance',limit:plan.limit??20,group_by:plan.group_by??'resource'};
}
function filterRecord(r,p){const f=p.filters;const checks=[];const reasons=[];let assertions=[],near=[];
 const add=(state,key)=>{checks.push(state);if(state!=='yes')reasons.push(`${key}: ${state}`)};
 for(const [k,v] of [['category',r.category],['language',value(r,'language')],['license',r.license.code],['repository_license',value(r,'detected_license')],['verification',r.verification],['relevance',r.relevance]])if(f[k])add(selectValue(v,f[k]),k);
 if(f.rulesets)add(setFilter(r.rulesets,f.rulesets),'rulesets (resource-level)');
 if(f.curated!=null)add(r.curated===f.curated?'yes':'no','curated');
 if(f.archived!=null){let v=value(r,'archived');add(v===null?'unknown':v===f.archived?'yes':'no','archived')}
 const stars=value(r,'stars');if(f.stars_min!=null)add(stars===null?'unknown':stars>=f.stars_min?'yes':'no','stars_min');if(f.stars_max!=null)add(stars===null?'unknown':stars<=f.stars_max?'yes':'no','stars_max');
 if(f.pushed_after){const v=value(r,'pushed_at');add(v===null?'unknown':String(v).slice(0,10)>=f.pushed_after?'yes':'no','pushed_after')}
 if(p.capabilities.length||f.compatibility){for(const cap of p.capabilities.length?p.capabilities:[null]){const m=matchCapability(r,cap,f.compatibility,p.allow_partial);add(m.state,cap??'compatibility');reasons.push(...m.reasons);assertions.push(...m.matches);near.push(...(m.near??[]))}}
 return {state:triAnd(checks),reasons,assertions:[...new Map(assertions.map(a=>[a.id,a])).values()],near:[...new Map(near.map(a=>[a.id,a])).values()]};
}
const canon=o=>o===null||typeof o!=='object'?JSON.stringify(o):Array.isArray(o)?'['+o.map(canon).join(',')+']':'{'+Object.keys(o).sort().map(k=>JSON.stringify(k)+':'+canon(o[k])).join(',')+'}';
// Cursor is bound to the complete query and immutable snapshot; not a security token.
function queryKey(plan){let x={...plan};delete x.cursor;return canon(x)}
function encodeCursor(o){const b=new TextEncoder().encode(JSON.stringify(o));return btoa(String.fromCharCode(...b)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')}
function decodeCursor(s){if(typeof s!=='string'||s.length>32768)throw Error('invalid cursor');try{return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),x=>x.charCodeAt(0))))}catch{throw Error('invalid cursor')}}
function lexicalTerms(text,vocab){const tokens=new Set(words(text));const n=norm(text);const expanded=[];for(const [k,v] of Object.entries(vocab))if(v.synonyms.some(s=>/[\u3000-\u9fff]/u.test(s)&&n.includes(norm(s)))){expanded.push(k);for(const w of words(v.label_en))tokens.add(w);for(const w of words(v.synonyms.filter(s=>!/[\u3000-\u9fff]/u.test(s)).join(' ')))tokens.add(w)}return {tokens:[...tokens],expanded}}
export function createEngine(snapshot){
 const rows=snapshot.records;const byId=new Map(rows.map(r=>[r.id,r]));const weights=[3,1,2,1,.5];const k1=1.2,b=.75;
 const docs=rows.map(r=>{const caps=r.assertions.filter(a=>supported(a)&&a.disposition==='current').map(a=>snapshot.vocabulary[a.capability]).filter(Boolean);const fields=[[r.id,r.name,r.repository,r.url,...r.aliases].join(' '),r.description,[r.category,r.kind,...r.tags,...r.rulesets,...r.legacy_clients].join(' '),caps.map(c=>[c.label_en,c.label_ja,...c.synonyms].join(' ')).join(' '),r.evidence.filter(e=>e.access==='retrieved').map(e=>e.claim+' '+(e.locator??'')).join(' ')];const counts=fields.map(f=>{let m=new Map();for(const w of words(f))m.set(w,(m.get(w)||0)+1);return m});return {r,counts,len:counts.reduce((a,c,i)=>a+weights[i]*[...c.values()].reduce((s,n)=>s+n,0),0)}});
 const df=new Map();for(const d of docs)for(const t of new Set(d.counts.flatMap(c=>[...c.keys()])))df.set(t,(df.get(t)||0)+1);const avg=docs.reduce((s,d)=>s+d.len,0)/Math.max(docs.length,1)||1;
 function score(d,terms){let s=0;const matched=[];for(const t of terms.tokens){const tf=d.counts.reduce((sum,c,i)=>sum+weights[i]*(c.get(t)||0),0);if(!tf)continue;matched.push(t);const n=df.get(t)||0;s+=Math.log(1+(docs.length-n+.5)/(n+.5))*tf*(k1+1)/(tf+k1*(1-b+b*d.len/avg))}return {score:s,matched}}
 function resolve(key){const n=norm(key);if(!n)return {status:'no-match-in-snapshot',matches:[]};const exact=byId.get(n);if(exact)return {status:'resolved',matches:[exact]};const urlkey=v=>{try{const u=new URL(v);if(u.protocol!=='https:')return null;let path=u.pathname.replace(/\/$/,'');if(u.hostname.toLowerCase()==='github.com'){let x=path.split('/');if(x.length>=3){x[1]=x[1].toLowerCase();x[2]=x[2].toLowerCase();if(x.length===3)x[2]=x[2].replace(/\.git$/,'');path=x.join('/')}}return u.origin+path+u.search+u.hash}catch{return null}};const u=urlkey(key);const matches=rows.filter(r=>u?[r.url,...r.aliases,...(r.repository_info?[r.repository,...r.repository_info.aliases].map(x=>'https://github.com/'+x):[])].some(x=>urlkey(x)===u):[r.name,r.repository,...r.aliases,...(r.repository_info?.aliases??[])].some(x=>norm(x)===n));return {status:matches.length===1?'resolved':matches.length?'ambiguous':'no-match-in-snapshot',matches}}
 function get(id){return byId.get(id)??null}
 function compare(a,b,sort){let delta=0;const nv=(v,w,d)=>v===null&&w===null?0:v===null?1:w===null?-1:d(v,w);if(sort.startsWith('stars'))delta=nv(value(a.r,'stars'),value(b.r,'stars'),(x,y)=>sort.endsWith('desc')?y-x:x-y);else if(sort.startsWith('pushed'))delta=nv(value(a.r,'pushed_at'),value(b.r,'pushed_at'),(x,y)=>sort.endsWith('desc')?cmp(y,x):cmp(x,y));else if(sort==='release-desc')delta=nv(value(a.r,'latest_release')?.published_at??null,value(b.r,'latest_release')?.published_at??null,(x,y)=>cmp(y,x));else if(sort==='name')delta=cmp(norm(a.r.name),norm(b.r.name));else delta=(b.state==='unknown'&&a.state==='unknown'?b.near.length-a.near.length:0)||b.score-a.score;return delta||cmp(a.r.id,b.r.id)}
 function search(plan={}){const p=validateQuery(plan,snapshot);const terms=lexicalTerms(p.text,snapshot.vocabulary);const confirmed=[],possible=[];const exactText=norm(p.text);
  for(const d of docs){if(d.r.relevance==='rejected')continue;const f=filterRecord(d.r,p);if(f.state==='no')continue;let s=score(d,terms);const exact=exactText&&[d.r.name,d.r.id,d.r.repository,...d.r.aliases].some(x=>norm(x)===exactText);if(exact)s.score+=100;
   if(p.text&&!s.score&&!exact&&!f.assertions.length&&!f.near.length)continue;
   // Unconfirmed hard constraints are not ranked as supported; unknown candidates need lexical relevance if a capability is queried.
   // With no text, unknown capability candidates remain visible in the possible partition.
   const result={r:d.r,score:s.score,matched:s.matched,assertions:f.assertions,near:f.near,reasons:f.reasons,state:f.state};(f.state==='yes'?confirmed:possible).push(result)}
  confirmed.sort((a,b)=>compare(a,b,p.sort));possible.sort((a,b)=>compare(a,b,p.sort));
  const group=arr=>{if(p.group_by!=='repository')return arr;const m=new Map();for(const x of arr){let id=x.r.repository_id??x.r.id;if(!m.has(id))m.set(id,{...x,group_members:[]});m.get(id).group_members.push(x.r.id)}return [...m.values()]};
  const good=group(confirmed),unknown=group(possible);const all=p.unknown_policy==='exclude'?good:p.unknown_policy==='include'?[...good,...unknown].sort((a,b)=>compare(a,b,p.sort)):[...good,...unknown];
  const k=queryKey(p);let offset=0;if(p.cursor){const c=decodeCursor(p.cursor);if(c.snapshot!==snapshot.snapshot_id||c.query!==k||!Number.isInteger(c.offset)||c.offset<0||c.offset>all.length)throw Error('cursor mismatch');offset=c.offset}
  const page=all.slice(offset,offset+p.limit),next=offset+page.length;
  const summary=x=>({resource_id:x.r.id,name:x.r.name,url:x.r.url,repository:x.r.repository,repository_id:x.r.repository_id,description:x.r.description,category:x.r.category,kind:x.r.kind,verification:x.r.verification,curated:x.r.curated,relevance:x.r.relevance,score:x.score,match_state:x.state,matched_terms:x.matched,matching_assertions:x.assertions,near_scope_assertions:x.near,missing_constraints:x.state==='unknown'?x.reasons:[],evidence:[...new Map([...x.r.evidence.filter(e=>[...x.assertions,...x.near].some(a=>a.evidence_ids.includes(e.id))),...x.r.evidence.filter(e=>e.access==='retrieved').slice(0,3)].map(e=>[e.id,e])).values()],limitations:x.r.limitations,stars:freshness(x.r,'stars'),last_push:freshness(x.r,'pushed_at'),group_members:x.group_members??[x.r.id]});
  return {snapshot_id:snapshot.snapshot_id,status:good.length?'ok':unknown.length?'possible-only':'no-match-in-snapshot',notice:'No match in this snapshot is not proof that no implementation exists. Positive compatibility is scoped to assertions; legacy client labels are hints.',query:p,expanded_capabilities:terms.expanded,confirmed_count:good.length,possible_count:unknown.length,total:all.length,ordered_ids:page.map(x=>x.r.id),matches:page.filter(x=>x.state==='yes').map(summary),possible:page.filter(x=>x.state==='unknown').map(summary),next_cursor:next<all.length?encodeCursor({snapshot:snapshot.snapshot_id,query:k,offset:next}):null}
 }
 function explain(id,plan){let r=get(id);if(!r)return {status:'no-match-in-snapshot',resource_id:id};let p=validateQuery(plan,snapshot),f=filterRecord(r,p),d=docs.find(x=>x.r.id===id),s=score(d,lexicalTerms(p.text,snapshot.vocabulary));return {resource_id:id,state:f.state,reasons:f.reasons,matching_assertions:f.assertions,matched_terms:s.matched,score:s.score,lexical_match:!p.text||s.score>0,notice:'Explain is pre-pagination and does not prove absence.'}}
 return {search,get,resolve,explain,coverage:()=>snapshot.coverage};
}
