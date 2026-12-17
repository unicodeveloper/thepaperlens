import {readFileSync} from 'node:fs';
import {DatabaseSync} from 'node:sqlite';
import assert from 'node:assert/strict';
import worker,{identifier,collect,numbers,assess,localDOI} from '../_worker.js';
const db = new DatabaseSync(':memory:');
db.exec(readFileSync('schema.sql','utf8'));
const env={VALYU_API_KEY:'fake-fixture',BUDGET:{prepare(statement){const s=db.prepare(statement);return {bind(...args){return {first:()=>s.get(...args),run:()=>s.run(...args)}}}}}};
const base='https://trial-lens.pages.dev';
function req(q,params={}){
  const body=JSON.stringify({query:q});
  return new Request(base+'/api/search',{method:'POST',body,headers:{'Content-Type':'application/json','Content-length':String(Buffer.byteLength(body)),Origin:base,'CF-Connecting-IP':'192.0.2.1',...params}});
}
const doi="10.1371/journal.pone.0347554";
assert.equal(identifier("https://doi.org/"+doi),doi);
assert.equal(localDOI("Edidiong Orok"),doi);
assert.equal(localDOI("Oyeyemi"),"");
assert.equal(localDOI("Ndueso Orok"),doi);
assert.equal(localDOI("exercise in the community"),"");
assert(!identifier("10.1234/../other"));
assert(!identifier("https://example.org/q"));
assert.deepEqual(numbers("2 of 3 (66.7%)  20/50 (90%) and 2 of 3 (66.7%)").map(x=>x.matches),[true,false]);
assert.equal(numbers("1,234 of 2,468 (50%)")[0].a,1234);
assert.equal(numbers("1/0 (70%) and 7/3 (100%)").length,0);
const entry={doi,publication_date:"2026-04-20",title:"Should a denominator be counted twice",authors:["Demo"],abstract:"2/8 (25%)",metadata:{countries:["NG"],institution_rors:["https://ror.org/03rsm0k65"]},content:"1 of 2 (51%)"};
const other={...entry,doi:"10.1199/not-indexed"};
assert.equal(collect([entry,entry]).length,1);
assert.equal(collect([other],doi).length,0);
assert.equal(collect([{...other,metadata:{countries:['NG']}}]).length,0);
assert.equal(collect([{...other,metadata:{...other.metadata,countries:["KE"]}}]).length,0);
assert.equal(collect([{...entry,publication_date:'2025-12-16'}]).length,0);
assert.equal(collect([{...entry,publication_date:'2026-12-18'}]).length,0);
const cr={DOI:doi,title:[entry.title],reference:[{DOI:'10.1234/x0','article-title':'Community care for maternal health in rural clinics'},{DOI:'10.1234/x0'}],'updated-by':[{type:'correction',DOI:'10.1234/example'}]};
const assessed=await assess(collect([entry])[0],async d=>d===doi?cr:{title:['Buses travelling between coastal cities under electric power']},async()=>new Map());
assert.equal(assessed.comparisons[0].check,true);
assert.equal(assessed.updates.length,1);
assert.equal(assessed.duplicates.length,1);
assert.equal(assessed.ratios.length,2);
assert(!('text' in assessed));
let searches=0;
globalThis.fetch=async (url,opts)=>{
  if(url==="https://api.valyu.ai/v1/search"){
    searches++;
    assert.equal(JSON.parse(opts.body).max_num_results,8);
    return Response.json({results:[entry]});
  }
  if(url.startsWith("https://api.openalex.org/works?"))return Response.json({results:[]});
  assert(url.startsWith("https://api.crossref.org/works/"));
  return Response.json({message:cr});
};
const get=(q,headers)=>worker.fetch(req(q,headers),env);
assert.equal((await get("abc",{Origin:"https://example.org"})).status,403);
assert.equal((await get("someone@example.org")).status,400);
assert.equal((await get("https://invalid.org")).status,400);
assert.equal((await get("x".repeat(301))).status,400);
assert.equal((await worker.fetch(req(doi),{})).status,503);
assert.equal(searches,0);
const realNow=Date.now;
let time=Date.UTC(2026,11,17,1,0,1);
Date.now=()=>time;
for(let minute=0;minute<4;minute++){
  for(let i=0;i<3;i++){
    const r=await get(doi);assert.equal(r.status,200);
    const body=await r.text();assert(!body.includes(env.VALYU_API_KEY));assert.equal(JSON.parse(body).papers[0].doi,doi);
  }
  assert.equal((await get(doi)).status,429);time+=60000;
}
assert.equal((await get(doi)).status,429);
for(let i=0;i<48;i++)assert.equal((await get(doi,{"CF-Connecting-IP":"192.0.2."+(i+2)})).status,200);
assert.equal((await get(doi,{"CF-Connecting-IP":"192.0.2.127"})).status,429);
assert.equal(searches,60);
assert(!JSON.stringify(db.prepare("SELECT * FROM budget").all()).includes("192.0.2."));
time+=86400000;
assert.equal((await get(doi)).status,200);
Date.now=realNow;
console.log("Worker tests passed. Affiliation, dates, DOI deduplication, arithmetic, metadata, origin, all three budgets and rollover.");
