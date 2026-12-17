// Pages advanced-mode worker. Build injects public bibliographic data only.
const rors = /* ROR_INDEX */ {};
const archiveNames = /* NAME_INDEX */ {};
const countries = /* COUNTRIES */ {};
const start="2025-12-17", end="2026-12-17";
const siteOrigin="https://the-paper-lens.pages.dev";
const headers={"content-type":"application/json; charset=utf-8","cache-control":"private, no-store","x-content-type-options":"nosniff","cross-origin-resource-policy":"same-origin"};
const reply=(data,status=200)=>new Response(JSON.stringify(data),{headers,status});
const failure=(message,status)=>reply({error:message},status);
const normal=s=>String(s??"").normalize("NFKD").replace(/\p{M}/gu,"").toLowerCase().replace(/[^\p{L}\p{N}]+/gu," ").trim();
const tidy=s=>String(s??"").replace(/<[^>]*>/g," ").replace(/\s+/g," ").trim();
const list=x=>Array.isArray(x)?x:[];
export function identifier(s){
  const d=String(s||"").trim().replace(/^(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:\s*)/i,"").toLowerCase();
  return /^10\.\d{4,9}\/[-._;()/a-z0-9:+]{2,160}$/.test(d) && !d.includes("..")?d:"";
}
async function json(url,opts={}){
  const r=await fetch(url,{...opts,headers:{"Accept":"application/json","User-Agent":"ThePaperLens/1.0 (+https://the-paper-lens.pages.dev/)",...opts.headers},signal:AbortSignal.timeout(10000),redirect:"manual"});
  if(!r.ok)throw Error("provider");
  return r.json();
}
async function quota(env,ip) {
  const now=Math.floor(Date.now()/1000), day=Math.floor(now/86400), minute=Math.floor(now/60);
  // Daily pseudonym, never return or store the address or search terms.
  const enc=new TextEncoder(), key=await crypto.subtle.importKey("raw",enc.encode(env.VALYU_API_KEY),{name:"HMAC",hash:"SHA-256"},false,["sign"]);
  const bytes=await crypto.subtle.sign("HMAC",key,enc.encode("lens|"+day+"|"+ip));
  const id=Array.from(new Uint8Array(bytes,0,16),n=>n.toString(16).padStart(2,"0")).join("");
  const db=env.BUDGET;
  async function take(k,max,expires){
    return !!await db.prepare("INSERT INTO budget(bucket,expires,n) VALUES(?,?,1) ON CONFLICT(bucket) DO UPDATE SET n=n+1 WHERE n < ? RETURNING n").bind(k,expires,max).first();
  }
  await db.prepare("DELETE FROM budget WHERE expires <= ?").bind(now).run();
  if(!await take("m:"+minute+":"+id,3,(minute+1)*60))return "Please wait until the next minute before searching again.";
  if(!await take("d:"+day+":"+id,12,(day+1)*86400))return "This connection has reached 12 searches today. Try again after midnight UTC.";
  if(!await take("all:"+day,60,(day+1)*86400))return "The site’s 60 live searches for today have been used. They reset at midnight UTC.";
  return "";
}
export function numbers(text){
  // Only direct count/denominator pairs. Half of one unit of the printed precision.
  const found=[],seen=new Set();
  const pattern=/(?:^|[^\d.,/−-])(\d{1,8}|\d{1,3}(?:,\d{3}){1,2})\s*(?:\/| of )\s*(\d{1,8}|\d{1,3}(?:,\d{3}){1,2})\s*\(\s*(\d{1,3}(?:\.\d{1,3})?)\s*%\s*\)/gi;
  for(const m of tidy(text).matchAll(pattern)){
    const a=Number(m[1].replaceAll(",","")),b=Number(m[2].replaceAll(",","")),p=Number(m[3]), places=m[3].split(".")[1]?.length||0;
    if(!b||a>b||p>100||seen.has([a,b,p].join("|")))continue;
    seen.add([a,b,p].join("|"));
    const calc=a*100/b;
    found.push({a,b,printed:m[3],calculated:calc.toFixed(Math.max(2,places+1)),matches:Math.abs(calc-p)<=0.5*10**(-places)+1e-9});
    if(found.length===12)break;
  }
  return found;
}
function words(s){return new Set(normal(s).split(" ").filter(w=>w.length>3));}
export function different(a,b){
  const x=words(a),y=words(b);
  return Math.min(x.size,y.size)>=5 && ![...x].some(t=>y.has(t));
}
function eligible(r,cc){
  const d=identifier(r.doi), date=String(r.publication_date||"").slice(0,10),m=r.metadata||{};
  if(!d||!r.title||!/^\d{4}-\d\d-\d\d$/.test(date)||date<start||date>end)return null;
  const archived=archiveNames[cc]?.[d];
  const unis=[...new Set(list(m.institution_rors).map(s=>rors[cc]?.[s]).filter(v=>typeof v==="string"))];
  if(!unis.length && !archived)return null;
  if(!archived && list(m.countries).length && !m.countries.includes(cc))return null;
  if(/^(?:editorial|correction|retraction|erratum|letter|dataset|peer-review)$/i.test(m.work_type))return null;
  return {doi:d,title:tidy(r.title).slice(0,550),authors:list(r.authors).slice(0,100).map(s=>tidy(s).slice(0,100)),date,venue:tidy(m.source_name).slice(0,120),universities:archived?.universities||unis,source:r.sourceLabel||"Valyu",kind:m.work_type||"",text:[r.abstract,r.content].filter(Boolean).join("\n"),abstract:!!r.abstract,segments:r.content?1:0};
}
export function collect(results,doi="",cc="NG"){
  const map=new Map();
  for(const r of results){
    const p=eligible(r,cc);
    if(!p||(doi&&p.doi!==doi))continue;
    const other=map.get(p.doi);
    if(!other)map.set(p.doi,p);
    else if(r.content){other.text+="\n"+r.content;other.segments++;}
  }
  return [...map.values()];
}
async function oa(query,doi,cc){
  // Bibliographic fallback for names, titles or DOIs missed by the excerpt index.
  const base="https://api.openalex.org/";
  let filter="institutions.country_code:"+cc.toLowerCase()+",from_publication_date:"+start+",to_publication_date:"+end;
  let search="";
  if(doi)filter+=",doi:"+encodeURIComponent(doi);
  else {
    let ids=[];
    if(/^[\p{L}\s.'’-]{3,64}$/u.test(query)&&query.split(/\s+/).length<=4){
      const a=await json(base+"authors?search="+encodeURIComponent(query)+"&per_page=5&select=id,display_name").catch(()=>null);
      ids=list(a?.results).filter(x=>normal(query).split(" ").every(s=>normal(x.display_name).split(" ").includes(s))).map(x=>x.id.split("/").pop()).filter(id=>/^A\d+$/.test(id));
    }
    if(ids.length)filter+=",author.id:"+ids.join("|");
    else search="&search="+encodeURIComponent(query);
  }
  const data=await json(base+"works?filter="+filter+search+"&per_page=7&select=title,doi,publication_date,authorships,primary_location,type,abstract_inverted_index");
  return list(data.results).map(x=>{
    const affiliations=list(x.authorships).flatMap(a=>list(a.institutions)).filter(i=>i.country_code===cc&&i.type==="education");
    const tokens=[];
    for(const [word,indices] of Object.entries(x.abstract_inverted_index||{}))for(const n of list(indices))if(n>=0&&n<4000)tokens[n]=word;
    return {...x,sourceLabel:"OpenAlex",authors:list(x.authorships).map(a=>a.author?.display_name),abstract:tokens.join(" "),metadata:{countries:[cc],institution_rors:affiliations.map(i=>i.ror),work_type:x.type,source_name:x.primary_location?.source?.display_name}};
  });
}
async function crossref(d){
  const x=await json("https://api.crossref.org/works/"+encodeURIComponent(d)).catch(()=>null);
  return identifier(x?.message?.DOI)===d?x.message:null;
}
async function referenceIndex(candidates){
  const matches=new Map(),batches=[];
  for(let n=0;n<candidates.length;n+=30)batches.push(candidates.slice(n,n+30));
  await Promise.all(batches.map(async batch=>{
    const filter=encodeURIComponent(batch.map(c=>c.d).join("|"));
    const records=await json("https://api.openalex.org/works?select=doi,title,is_retracted&per_page=30&filter=doi:"+filter).catch(()=>null);
    for(const item of list(records?.results))if(item.title)matches.set(identifier(item.doi),item);
  }));
  return matches;
}
export async function assess(item,lookup=crossref,index=referenceIndex){
  const {text,kind,...paper}=item,record=await lookup(item.doi);
  const preprint=kind==="preprint"||record?.type==="posted-content"||/arxiv|rxiv|research square/i.test(item.venue);
  const ratios=numbers(text||record?.abstract||""),refs=list(record?.reference),counts=new Map();
  const candidates=[];
  for(const [i,ref] of refs.entries()){
    const d=identifier(ref.DOI);
    if(!d)continue;
    counts.set(d,(counts.get(d)||0)+1);
    if(candidates.length>=120||counts.get(d)>1)continue;
    const title=tidy(ref["article-title"]||ref.unstructured||"").replace(/(?:https?:..doi.org.|doi:)?10[.]\d{4,9}\/\S+/ig,"").trim();
    candidates.push({d,title,n:i+1});
  }
  const metadata=await index(candidates);
  const retry=candidates.filter(c=>!metadata.has(c.d)&&c.title).slice(0,3);
  await Promise.all(retry.map(async c=>{
    const target=await lookup(c.d);
    if(target?.title?.[0])metadata.set(c.d,{title:target.title[0]});
  }));
  const comparisons=[],notices=[];
  for(const c of candidates){
    const hit=metadata.get(c.d);
    if(!hit)continue;
    if(hit.is_retracted)notices.push(c.d);
    const t=tidy(hit.title);
    if(Math.min(words(c.title).size,words(t).size)<5)continue;
    comparisons.push({doi:c.d,n:c.n,check:different(t,c.title),listed:c.title.slice(0,280),registered:t.slice(0,240)});
  }
  const updates=list(record?.["updated-by"]).map(x=>({type:tidy(x.type).slice(0,50),doi:identifier(x.DOI)})).filter(x=>x.doi).slice(0,6);
  return {...paper,abstract:item.abstract||!!(!text&&record?.abstract),preprint,ratios,updates,
    record:!!record,titleCheck:different(record?.title?.[0],item.title)?tidy(record.title[0]).slice(0,450):null,
    refs:refs.length,identifiers:[...counts.values()].reduce((a,b)=>a+b,0),duplicates:[...counts].filter(([,n])=>n>1).slice(0,8),
    attempted:candidates.length,located:candidates.filter(c=>metadata.has(c.d)).length,notices,compared:comparisons.length,comparisons:comparisons.filter((c,i)=>c.check||i<3)};
}
export function localDOI(q,cc="NG"){
  const term=normal(q),tokens=term.split(" ");
  if(term.length<3)return "";
  const ids=Object.entries(archiveNames[cc]||{}).filter(([,v])=>normal(v.title)===term||
    (tokens.length<=5&&v.authors.some(n=>tokens.every(t=>normal(n).split(" ").includes(t)))));
  return ids.length===1?ids[0][0]:"";
}
async function search(request,env){
  if(request.method!=="POST")return failure("Use POST.",405);
  const url=new URL(request.url);
  if(url.origin!=="https://trial-lens.pages.dev"||![siteOrigin,url.origin].includes(request.headers.get("origin"))||url.search)return failure("Search is available on the The Paper Lens website.",403);
  if(!/^application\/json(?:\s*;|$)/i.test(request.headers.get("content-type")||""))return failure("Use JSON.",415);
  if(!/^\d+$/.test(request.headers.get("content-length")||"")||Number(request.headers.get("content-length"))>2048)return failure("Shorten the search.",413);
  const body=await request.json().catch(()=>null),q=typeof body?.query==="string"?body.query.trim().replace(/\s+/g," "):"";
  const cc=body?.country===undefined?"NG":body.country;
  if(typeof cc!=="string"||!Object.hasOwn(countries,cc))return failure("Choose a supported country.",400);
  const requested=identifier(q),resolved=requested?"":localDOI(q,cc),d=requested||resolved;
  if(q.length<3||q.length>300||!normal(q)||(!requested&&(/https?:|@|[<>{}\u0000-\u001f]|^10\.\d+\//i.test(q))))return failure("Enter a public paper title, author name or valid DOI.",400);
  if(!env.VALYU_API_KEY||!env.BUDGET)return failure("Live search is unavailable. Browse this collection below.",503);
  const limit=await quota(env,request.headers.get("CF-Connecting-IP")||"shared");
  if(limit)return failure(limit,429);
  const result=await json("https://api.valyu.ai/v1/search",{method:"POST",headers:{"Content-Type":"application/json","X-API-Key":env.VALYU_API_KEY},body:JSON.stringify({query:countries[cc]+" "+(d||q),included_sources:["academic"],start_date:start,end_date:end,max_num_results:8,response_length:2400})}).catch(()=>null);
  let papers=collect(list(result?.results),d,cc);
  const tokens=normal(q).split(" ").filter(t=>t.length>=2);
  const author=p=>p.authors.some(n=>tokens.every(w=>normal(n).split(" ").includes(w)));
  if(!d&&tokens.length<=4){
    papers=papers.filter(p=>author(p)||tokens.some(w=>normal(p.title+" "+p.universities.join(" ")).includes(w)));
    papers.sort((a,b)=>Number(author(b))-Number(author(a)));
  }
  if(!d&&tokens.length>4){
    const exact=papers.filter(p=>normal(p.title)===normal(q));
    if(exact.length)papers=exact;
    else papers=papers.filter(p=>tokens.filter(t=>normal(p.title).includes(t)).length>=Math.ceil(tokens.length/2));
  }
  let fallback;
  if(!papers.length){
    fallback=await oa(q,d,cc).catch(()=>null);
    papers=collect(fallback||[],d,cc);
  }
  // No search hit. Check Crossref for an abstract and references for a saved DOI.
  const saved=archiveNames[cc]?.[d];
  if(!papers.length && saved?.date){
    papers=collect([{doi:d,title:saved.title,authors:saved.authors,publication_date:saved.date,
      sourceLabel:"Collection",metadata:{source_name:saved.journal}}],d,cc);
  }
  if(!papers.length&&!result?.results&&!fallback)return failure("The research indexes are unavailable. Please try later.",502);
  return reply({country:cc,resolved,unavailable:!papers.length&&fallback===null,papers:await Promise.all(papers.slice(0,4).map(p=>assess(p))),valyu:!!result?.results});
}
export default {async fetch(request,env){
  const path=new URL(request.url).pathname;
  if(!path.startsWith("/api/"))return env.ASSETS.fetch(request);
  if(path!=="/api/search")return failure("Unknown route.",404);
  const client=request.headers.get("origin")===siteOrigin;
  let response;
  if(request.method==="OPTIONS"&&client&&request.headers.get("access-control-request-method")==="POST"){
    response=new Response(null,{status:204,headers:{"Access-Control-Allow-Methods":"POST","Access-Control-Allow-Headers":"Content-Type","Access-Control-Max-Age":"3600"}});
  }else{
    try{response=await search(request,env);}catch{response=failure("Live checks are unavailable. Try again later.",503);}
  }
  response.headers.set("Vary","Origin");
  if(client)response.headers.set("Access-Control-Allow-Origin",siteOrigin);
  return response;
}};

