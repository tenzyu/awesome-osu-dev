// Read-only candidate prototype. No production changes or external runtime.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const dir=path.dirname(fileURLToPath(import.meta.url));
const outDir=process.argv[2]?path.resolve(process.argv[2]):path.join(dir,'run');
const rows=JSON.parse(fs.readFileSync(path.join(outDir,'search-projection.json'),'utf8'));
const cases=JSON.parse(fs.readFileSync(path.join(dir,'queries.json'),'utf8'));
const stop=new Set('a an the to for with of in and or on by is can i want how using from that my which need find could does'.split(' '));
const words=s=>String(s??'').normalize('NFKC').toLowerCase().match(/[\p{L}\p{N}]+/gu)?.filter(x=>!stop.has(x))??[];
const weights=[3,1,2,0.5],k1=1.2,b=.75;
const docs=rows.map(r=>{
  const fields=[ [r.name,r.id,...r.aliases,r.repository].join(' '),r.description,[r.category,r.kind,...r.tags,...r.rulesets,...r.clients].join(' '),r.evidence_text];
  const counts=fields.map(f=>{let c=new Map();for(const w of words(f))c.set(w,(c.get(w)||0)+1);return c});
  return {r,counts,len:counts.reduce((a,c,i)=>a+weights[i]*[...c.values()].reduce((s,n)=>s+n,0),0)};
});
const df=new Map();for(const d of docs){for(const t of new Set(d.counts.flatMap(c=>[...c.keys()])))df.set(t,(df.get(t)||0)+1)}
const avg=docs.reduce((s,d)=>s+d.len,0)/docs.length;
function rank(text,filters={}){
 const ts=[...new Set(words(text))];
 return docs.filter(({r})=>(!filters.tag||r.tags.includes(filters.tag))&&(!filters.legacy_client_label||r.clients.includes(filters.legacy_client_label))&&(!filters.documented||r.verification!=='discovered')).map(d=>{
  let score=0;
  for(const t of ts){let tf=d.counts.reduce((s,c,i)=>s+weights[i]*(c.get(t)||0),0);if(!tf)continue;
   let n=df.get(t)||0;score+=Math.log(1+(docs.length-n+.5)/(n+.5))*tf*(k1+1)/(tf+k1*(1-b+b*d.len/avg));}
  return {id:d.r.id,score};
 }).filter(x=>x.score>0).sort((a,b)=>b.score-a.score||(a.id<b.id?-1:a.id>b.id?1:0)).map(x=>x.id);
}
const rr=cases.map(c=>({id:c.id,group:c.group,lang:c.lang,required:c.required,raw:rank(c.query).slice(0,10),expert:rank(c.plan,c.filters).slice(0,10)}));
const agg={};for(const m of ['raw','expert']){let vals=rr.map(x=>x.required.filter(i=>x[m].includes(i)).length/x.required.length);agg[m]={known_positive_recall10:vals.reduce((s,x)=>s+x,0)/vals.length,misses:rr.filter((x,i)=>vals[i]<1).map(x=>x.id)}}
const out={node:process.version,algorithm:'field-weighted lexical BM25-like; no stemming; expert plan supplied',summary:agg,queries:rr};
fs.writeFileSync(path.join(outDir,'portable-results.json'),JSON.stringify(out,null,2)+'\n');console.log(agg);
