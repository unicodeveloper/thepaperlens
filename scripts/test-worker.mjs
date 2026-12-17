import {readFileSync} from 'node:fs';
import {DatabaseSync} from 'node:sqlite';
import assert from 'node:assert/strict';
import worker,{identifier,collect,numbers,assess,localDOI} from '../_worker.js';
const db = new DatabaseSync(':memory:');
db.exec(readFileSync('schema.sql','utf8'));
const env={VALYU_API_KEY:'fake-fixture',BUDGET:{prepare(statement){const s=db.prepare(statement);return {bind(...args){return {first:()=>s.get(...args),run:()=>s.run(...args)}}}}}};
const base='https://trial-lens.pages.dev';
function req(q,params={},country){
  const body=JSON.stringify({query:q,country});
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
const catalogue=JSON.parse(readFileSync("evidence/catalogue.json","utf8"));
const regions=JSON.parse(readFileSync("evidence/regions.json","utf8"));
const directory=JSON.parse(readFileSync("evidence/international-education.json","utf8"));
for(const [cc,records] of Object.entries(catalogue)){
  for(const p of records){
    assert.equal(localDOI(p.title,cc),p.doi);
    assert.equal(localDOI(p.title,"NG"),"");
    const hit={doi:p.doi,title:p.title,publication_date:p.date,authors:p.authors};
    assert.deepEqual(collect([hit],"",cc)[0].universities,Object.values(p.institutions));
    assert.equal(collect([hit],"","NG").length,0);
    const ror=Object.keys(p.institutions)[0];
    const outside={...other,metadata:{countries:[cc],institution_rors:[ror]}};
    assert.deepEqual(collect([outside],"",cc)[0].universities,[directory[cc][ror]]);
    assert.equal(collect([outside],"","NG").length,0);
    assert.equal(collect([{...other,metadata:{countries:[cc],institution_rors:entry.metadata.institution_rors}}],"",cc).length,0);
  }
}
const cr={DOI:doi,title:[entry.title],reference:[{DOI:'10.1234/x0','article-title':'Community care for maternal health in rural clinics'},{DOI:'10.1234/x0'}],'updated-by':[{type:'correction',DOI:'10.1234/example'}]};
const assessed=await assess(collect([entry])[0],async d=>d===doi?cr:{title:['Buses travelling between coastal cities under electric power']},async()=>new Map());
assert.equal(assessed.comparisons[0].check,true);
assert.equal(assessed.updates.length,1);
assert.equal(assessed.duplicates.length,1);
assert.equal(assessed.ratios.length,2);
const crossrefOnly=await assess({...collect([entry])[0],source:"Collection",text:"",abstract:false,segments:0},
  async()=>({abstract:"2 of 10 (20%)"}),async()=>new Map());
assert.equal(crossrefOnly.abstract,true);
assert.equal(crossrefOnly.ratios[0].matches,true);
assert.equal(crossrefOnly.segments,0);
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
for(const cc of ["XX","__proto__","constructor","gh",[],{},null,42]){
  assert.equal((await worker.fetch(req(doi,{},cc),env)).status,400);
}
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
// Simulate all countries with no excerpt returned. A known DOI still has
// a local source, and its Crossref check must disclose the missing text.
let upstream,filter;
globalThis.fetch=async (url,opts)=>{
  if(url==="https://api.valyu.ai/v1/search"){
    upstream=JSON.parse(opts.body).query;
    return Response.json({results:[]});
  }
  if(url.startsWith("https://api.openalex.org/works?")){
    filter=new URL(url).searchParams.get("filter");
    return Response.json({results:[]});
  }
  return Response.json({message:{DOI:decodeURIComponent(url.split("/works/")[1])}});
};
for(const [cc,[p]] of Object.entries(catalogue)){
  time+=86400000;
  const response=await worker.fetch(req(p.title,{},cc),env);
  assert.equal(response.status,200);
  const data=await response.json();
  assert.equal(data.country,cc);
  assert.equal(data.resolved,p.doi);
  assert.equal(upstream,regions[cc][0]+" "+p.doi);
  assert.ok(filter.includes("institutions.country_code:"+cc.toLowerCase()+","));
  assert.equal(data.papers[0].source,"Collection");
  assert.equal(data.papers[0].record,true);
  assert.equal(data.papers[0].segments,0);
  assert.equal(data.papers[0].abstract,false);
}
Date.now=realNow;
console.log("Worker tests passed. Country selection, affiliation, dates, DOI deduplication, arithmetic, metadata, origin, all three budgets and rollover.");

const client="https://the-paper-lens.pages.dev";
for(const origin of [client,"https://example.org"]){
  const preflight=await worker.fetch(new Request(base+"/api/search",{method:"OPTIONS",headers:{Origin:origin,"Access-Control-Request-Method":"POST"}}),env);
  assert.equal(preflight.status,origin===client?204:405);
  assert.equal(preflight.headers.get("access-control-allow-origin"),origin===client?client:null);
}
const guard=await get("a",{Origin:client});
assert.equal(guard.status,400);
assert.equal(guard.headers.get("access-control-allow-origin"),client);
