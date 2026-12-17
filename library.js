"use strict";
(() => {
  const esc=escaped;
  const clean=s=>s.toLowerCase().normalize("NFKD").replace(/\p{M}/gu,"").replace(/[^\p{L}\p{N}]+/gu," ").trim();
  const reviewed=studies.flatMap((study,i)=>study.papers.map(p=>({...p,review:reviews[p.review],trial:i}))).concat(briefs);
  const original=Object.entries(AUDIT.directory).map(([key,[doi,name,field,category,universities,authors]],i)=>{
    const p=reviewed[i];
    return {...p,key,doi,name,field,category,universities,authors,
      match:clean([p.title,p.journal,name,doi,field,category,...universities,authors].join(" "))};
  }).sort((a,b)=>Date.parse(b.date)-Date.parse(a.date));
  let country="NG", entries=original;
  const byKey=k=>original.find(p=>p.key===k);
  const countryName=()=>AUDIT.regions[country][0];
  const place=()=>(["GB","US","NL","PH"].includes(country)?"the ":"")+countryName();
  const description=()=>country==="NG"?"Reviewed papers":"Screened papers · "+countryName();
  function importedPaper(p,i){
    const universities=Object.values(p.institutions);
    const date=new Date(p.date+"T12:00:00Z").toLocaleDateString("en-GB",{day:"numeric",month:"short",year:"numeric",timeZone:"UTC"});
    const key=country+String(i+1).padStart(2,"0"),audit=AUDIT.international[key];
    if(audit?.doi!==p.doi)throw Error("Paper and audit do not match");
    return {...p,universities,key,audit,date,index:i,name:p.title,url:"https://doi.org/"+p.doi,
      match:clean([p.title,p.journal,p.doi,p.field,p.category,...universities,...p.authors].join(" "))};
  }
  const query=$("#query"),suggest=$("#suggest"),live=$("#live"),results=$("#matches");
  const online=location.protocol==="https:"&&location.hostname==="thepaperlens.pages.dev";
  if(!online){
    $("#privacy").textContent="Search these 11 papers offline. Visit the live site for Valyu checks.";
    $("#find-paper").textContent="Find";
  }
  function find(q){
    const needle=q.trim().replace(/^(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:\s*)/i,"");
    if(/^10\.\d+\//i.test(needle))return entries.filter(p=>p.doi.toLowerCase()===needle.toLowerCase());
    const parts=clean(needle).split(" ").filter(Boolean);
    return parts.length?entries.filter(p=>parts.every(part=>p.match.includes(part))):[];
  }
  function reviewLink(p,label){
    if(p.record)return '<a class="review-link" href="'+esc(p.url)+'" target="_blank" rel="noopener noreferrer">'+esc(label)+icon("out")+'</a>';
    const text=esc(label)+icon("right");
    return p.id?'<a class="review-link" href="#'+p.id+'">'+text+'</a>':'<button class="review-link" aria-haspopup="dialog" data-library-trial="'+p.trial+'">'+text+'</button>';
  }
  const refsFor=k=>AUDIT.registry.filter(r=>r.id[0]===k);
  const auditPage=(p,page)=>external("PDF p. "+page,p.audit.source+"#page="+page);
  function auditPanel(p){
    const a=p.audit,r=a.references,peer=a.peer;
    const scope=r.entries?r.entries+" deposited references. "+(r.identifiers||0)+" include a DOI. We found "+(r.located||0)+" of those entries in OpenAlex or Crossref and compared "+(r.compared||0)+" titles or citations.":"No bibliography in the Crossref deposit. "+(r.identifiers?r.identifiers+" possible DOI strings in the available text.":"We could not check the reference list.");
    const detail=a.notes.length||a.pairs.length;
    const notes=a.notes.map(([label,page,text])=>'<div class="audit-note">'+(label==="context"?"<strong>Study context</strong>":noteLabel(label))+'<p>'+esc(text)+'</p>'+(page?auditPage(p,page):"")+'</div>').join("");
    const citations=a.pairs.map(x=>'<div class="audit-note">'+noteLabel("correct")+'<p>The entry about '+esc(x.printed)+' gives a DOI for '+esc(x.target)+'. Please check the link.</p><div class="card-actions">'+auditPage(p,x.page)+doiLink(x.doi,"Printed DOI")+external("Record",x.record)+(x.alternative?doiLink(x.alternative,"Possible title match"):"")+'</div></div>').join("");
    const notices=r.notices.map(x=>'<p>'+esc(x.date)+' · '+doiLink(x.notice,"Notice")+' on a '+doiLink(x.cited,"cited source")+'. Check the timing and what the citation supports.</p>').join("");
    const figures=a.numbers.map(([page,kind,input,printed,result,fits])=>{
      const where=a.format==="pdf"?"p. "+page+" · ":"";
      const output=kind==="interval"?"95% interval "+printed:kind==="percent"?printed+"% → "+Number(result.toFixed(3))+"%":"p "+printed+" → "+Number(result.toPrecision(4));
      return "<li>"+esc(where+input+" · "+output)+"</li>";
    }).join("");
    const qualifier=["submittedVersion","acceptedVersion"].includes(a.kind)?"This is a linked version. Check the final article for changes. ":a.kind==="abstract"?"Only the abstract was available for text checks. ":"";
    return '<details class="paper-audit" data-audit="'+p.key+'"><summary>'+icon("reports")+(detail?"Read audit notes":"See checks and sources")+icon("chevron")+'</summary><div class="audit-body">'+
      '<div class="kicker">'+p.key+' · 17 Dec 2026</div><div class="card-actions">'+external(a.version,a.source)+(peer.url?external(peer.label,peer.url):esc(peer.label))+'</div>'+
      (qualifier?'<p>'+qualifier+'</p>':'')+notes+citations+
      '<div class="audit-scope"><strong>What we checked</strong><p>'+esc(scope)+'</p>'+
      (figures?'<details><summary>'+a.numbers.length+' automatic numerical comparison'+(a.numbers.length===1?"":"s")+'</summary><p>Extracted figures can include quotations. Arrows show a calculation from the printed inputs. For intervals we checked only whether the estimate fell inside the bounds.</p><ul>'+figures+'</ul></details>':'<p>No count, test or interval matched our automatic rules.</p>')+
      (a.files!=null?'<p>'+a.files+' source files screened for random draws. No study code was run.</p>':'')+
      (a.timeline?'<p>Accepted '+esc(a.timeline[0])+'. Published online '+esc(a.timeline[1])+'.</p>':'')+
      '<p>Valyu title search · '+esc(a.valyu)+'. We also checked Crossref and OpenAlex for updates to this paper.</p>'+notices+
      '<div class="card-actions">'+Object.entries(a.links).map(([k,v])=>external(k,v)).join("")+external("Audit method","https://github.com/unicodeveloper/thepaperlens/blob/main/international/README.md")+'</div>'+
      '<p class="micro">These checks cover selected details. Missing records are inconclusive. We give no overall grade.</p></div></div></details>';
  }
  function card(p){
    const affiliations=p.universities.length>2?p.universities.slice(0,2).join(" · ")+" +"+(p.universities.length-2):p.universities.join(" · ");
    if(p.record){
      const names=p.authors.slice(0,3).join(", ")+(p.authors.length>3?" et al.":"");
      return '<article class="feed-item indexed"><div class="kicker"><time>'+esc(p.date)+'</time> · '+esc(p.field)+' · '+esc(p.category)+'</div>'+
        '<h3>'+reviewLink(p,p.title)+'</h3><p class="by-author">'+esc(names)+' · <em>'+esc(p.journal)+'</em></p><p>'+esc(p.universities.join(" · "))+'</p>'+
        '<div class="card-actions">'+(online?'<button class="run-check" data-paper="'+p.index+'">'+icon("search")+'Run live check</button>':'')+
        external("OpenAlex",p.record)+external("Crossref","https://api.crossref.org/works/"+p.doi)+'</div>'+auditPanel(p)+'</article>';
    }
    return '<article class="feed-item"><div class="kicker"><time>'+esc(p.date)+'</time> <span>·</span> '+esc(p.field)+' <span>·</span> '+esc(p.review)+'</div>'+
      '<h3>'+reviewLink(p,p.name)+'</h3><p>'+esc(affiliations)+'</p><div class="card-actions">'+
      external("Paper",p.url)+'<button class="cite-action" data-refs="'+p.key+'" aria-haspopup="dialog">'+refsFor(p.key).length+' references</button></div></article>';
  }
  let axis="field",selection="",expanded=false,allBars=false;
  function render(){
    const groups=new Map();
    for(const p of entries)for(const g of [].concat(p[axis]))groups.set(g,(groups.get(g)||0)+1);
    const ordered=[...groups].sort(([a,n],[b,m])=>m-n||a.localeCompare(b));
    const subset=entries.filter(p=>!selection||[].concat(p[axis]).includes(selection));
    $("#feed").innerHTML=subset.slice(0,expanded?subset.length:3).map(card).join("");
    $("#paper-count").textContent=subset.length+(subset.length===1?" paper":" papers");
    $("#filtered").hidden=!selection;
    $("#filtered span").textContent=selection;
    $("#expand-feed").hidden=subset.length<=3;
    $("#expand-feed").setAttribute("aria-expanded",expanded);
    $("#expand-feed").textContent=expanded?"Show latest three":"Show all "+subset.length+" papers";
    const bars=$("#bars"),focused=bars.contains(document.activeElement)?document.activeElement.dataset.group:null;
    bars.innerHTML=ordered.slice(0,allBars?ordered.length:6).map(([name,n])=>
      '<button data-group="'+esc(name)+'" aria-pressed="'+(selection===name)+'"><span>'+esc(name)+'</span> <b>'+n+'</b><span class="sr">'+(n>1?' papers':' paper')+'</span><i><i style="width:'+n/ordered[0][1]*100+'%"></i></i></button>').join("");
    if(focused)Array.from(bars.children).find(el=>el.dataset.group===focused)?.focus({preventScroll:true});
    $("#expand-bars").hidden=ordered.length<=6;
    $("#expand-bars").setAttribute("aria-expanded",allBars);
    $("#expand-bars").textContent=allBars?"Show fewer":"View all "+ordered.length+" groups";
    $("#bar-guide").textContent="Select a bar to filter the list. "+(axis==="universities"?"We count each paper once per listed Nigerian university. A paper can appear under several universities.":"We assigned one "+(axis==="field"?"field":"study category")+" per paper. Two papers cover one trial.")+" These counts describe only this collection.";
    if(country!=="NG")$("#bar-guide").textContent="Select a bar to filter these "+entries.length+" screened papers. "+(axis==="universities"?"Each paper counts once for every listed academic institution in "+place()+".":"OpenAlex supplies the primary field and publication type.")+" These counts describe only this selection.";
    $$(".modes button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.axis===axis));
  }
  $(".modes").onclick=e=>{
    const a=e.target.closest("[data-axis]");
    if(!a)return;
    axis=a.dataset.axis;selection="";expanded=allBars=false;render();
  };
  const activeMode=()=>$(".modes [aria-pressed=true]");
  const stacked=()=>$("#jump-filters").offsetWidth>0;
  $("#jump-filters").onclick=()=>{
    activeMode().focus({preventScroll:true});
    $("#coverage").scrollIntoView();
  };
  $("#bars").onclick=e=>{
    const b=e.target.closest("button");
    if(!b)return;
    selection=b.dataset.group===selection?"":b.dataset.group;expanded=false;render();
    if(stacked()){
      $("#library-heading").focus({preventScroll:true});
      $("#library").scrollIntoView();
    }
  };
  $("#filtered button").onclick=()=>{
    selection="";render();
    (stacked()?$("#library-heading"):activeMode()).focus({preventScroll:true});
  };
  $("#expand-feed").onclick=()=>{expanded=!expanded;render();if(!expanded)$("#library").scrollIntoView()};
  $("#expand-bars").onclick=()=>{allBars=!allBars;render();if(!allBars)$(".coverage").scrollIntoView()};
  render();

  const dialog=$("#citations"), filter=$("#cite-filter"), selector=$("#cite-paper"), group=$("#cite-group");
  selector.innerHTML='<option value="">All 11 papers</option>'+entries.map(p=>'<option value="'+p.key+'">'+esc(p.name)+'</option>').join("");
  let limit=10;
  const noticeLinks=s=>[...s.matchAll(/10\.\d+\/[^\s|]+/g)].map(m=>external(m[0],"https://doi.org/"+m[0])).join(" ");
  function renderRefs(){
    const g=group.value,q=clean(filter.value);
    const rows=AUDIT.registry.filter(r=>(!selector.value||r.id[0]===selector.value)&&
      (g==="all"||g==="notes"&&r.assessment||g==="notices"&&r.notice||g===r.scope||g===r.doi_check)&&
      (!q||(/^\d+$/.test(q)?r.id.slice(1)===q:/^[a-z]\d+$/.test(q)?r.id.toLowerCase()===q:clean([r.id,r.printed_reference,r.assessment,r.record_title].join(" ")).includes(q))));
    $("#cite-count").textContent=rows.length+" "+(rows.length===1?"entry":"entries")+" · "+rows.filter(r=>r.assessment).length+" with individual notes";
    $("#cite-list").innerHTML=rows.slice(0,limit).map(r=>{
      const paper=byKey(r.id[0]),id=r.id.slice(1);
      const link=r.paper_pdf.split("#")[0]+"#page="+r.citation_pages.split(",")[0];
      return '<article><div class="kicker">'+esc(paper.name)+' · Ref. '+id+'</div><h3>'+esc(r.scope)+'</h3>'+
        (r.assessment?'<p>'+esc(r.assessment)+'</p>':'')+
        '<p class="printed">'+esc(r.printed_reference)+'</p>'+
        (r.doi?'<p class="micro">DOI · '+esc(r.doi_check)+'</p>':'')+
        (r.notice?'<p class="micro">Notice on cited work · '+noticeLinks(r.notice)+'</p>':'')+
        '<div class="card-actions">'+(r.citation_pages?external("Cited on p. "+r.citation_pages,link):"")+
        external("Bibliography",r.paper_pdf)+external(r.doi?"Printed DOI":"Record or lead",r.record_or_lead)+
        (r.additional_source?external("Additional source",r.additional_source):"")+'</div></article>';
    }).join("")||'<p>No matches in this view. Try “All entries” or clear the text filter.</p>';
    $("#more-refs").hidden=rows.length<=limit;
  }
  function openRefs(key,onlyNotes=false){
    filter.value="";selector.value=key;group.value=key&&!onlyNotes?"all":"notes";limit=10;renderRefs();
    dialog.showModal();dialog.scrollTop=0;
  }
  $("#citations .round").onclick=()=>dialog.close();
  $("#see-refs").onclick=()=>openRefs("");
  $("#more-refs").onclick=()=>{limit+=20;renderRefs()};
  filter.onkeydown=e=>{if(e.key==="Enter"&&!e.isComposing)filter.blur()};
  for(const el of [filter,selector,group])el.oninput=()=>{limit=10;renderRefs()};
  document.addEventListener("click",event=>{
    const t=event.target.closest("[data-library-trial]"),r=event.target.closest("[data-refs]");
    if(t){showTrial(Number(t.dataset.libraryTrial));showDetail(Number(t.dataset.libraryTrial));}
    if(r)openRefs(r.dataset.refs,!!r.dataset.notes);
    if(!event.target.closest("#paper-search")||event.target.closest(".review-link"))suggest.hidden=true;
  });
  const doiLink=(d,title=d)=>external(title,"https://doi.org/"+d);
  function analysis(p,i){
    const reviewed=country==="NG"&&entries.find(x=>x.doi.toLowerCase()===p.doi);
    const reviewedRefs=reviewed?refsFor(reviewed.key).filter(r=>r.assessment):[];
    const label=key=>'<strong class="auto-label">'+esc(meanings[key].name)+'</strong> ';
    const checks=p.ratios.map(r=>'<li>'+label(r.matches?"reproduced":"clarify")+r.a+' / '+r.b+' gives '+esc(r.calculated)+'%. Printed '+esc(r.printed)+'%.'+(r.matches?"":" Check weighting and the denominator.")+'</li>');
    for(const [d,n] of p.duplicates)checks.push('<li>'+label("clarify")+doiLink(d)+' occurs '+n+' times in deposited references. Check for legitimate repeated citations.</li>');
    for(const n of p.updates)checks.push('<li>'+label("clarify")+'Crossref links a notice ('+esc(n.type)+'). '+doiLink(n.doi,"Read the notice")+' before interpreting this version.</li>');
    if(p.titleCheck)checks.push('<li>'+label("clarify")+'The DOI record title differs substantially. Check for a translated title or another version. '+esc(p.titleCheck)+'</li>');
    for(const n of p.notices||[])checks.push('<li>'+label("clarify")+doiLink(n)+' is marked as retracted in OpenAlex. Check the publisher’s notice, its date and whether this citation discusses that notice.</li>');
    for(const r of p.comparisons.filter(c=>c.check))checks.push('<li>'+label("clarify")+'Compare deposited entry '+r.n+' “'+esc(r.listed)+'” with '+doiLink(r.doi,r.registered)+'. A translation or a metadata error is possible.</li>');
    const scope=[p.abstract?(p.source==="Collection"?"the Crossref abstract":"the abstract"):"",p.segments?p.segments+" indexed excerpt"+(p.segments===1?"":"s"):""].filter(Boolean).join(" and ");
    return '<details class="scan-paper" '+(!i?"open":"")+'><summary><span>'+esc(p.title)+'</span></summary><div>'+
      '<p class="micro">'+esc([p.date,p.venue,p.source].filter(Boolean).join(" · "))+' · '+(p.preprint?"Preprint record":"Peer review unverified by this check")+'</p>'+
      '<p>'+esc(p.authors.slice(0,4).join(", "))+(p.authors.length>4?" et al.":"")+'</p><p>'+esc(p.universities.join(" · "))+'</p>'+
      '<div class="card-actions">'+doiLink(p.doi,"Open paper")+(reviewed?reviewLink(reviewed,"Read reviewed notes"):'')+'</div>'+
      (reviewedRefs.length?'<div class="linked-note"><div class="kicker">From the reviewed collection</div><p>'+esc(reviewedRefs.find(r=>["S24","D9","T15","M18","H9","P24","L11","B1"].includes(r.id))?.assessment||reviewedRefs[0].assessment)+'</p><button class="quiet" data-refs="'+reviewed.key+'" data-notes="yes">Read '+reviewedRefs.length+' citation notes</button></div>':'')+
      '<h3>Automated first check</h3>'+
      '<p>'+(scope?"Checked "+esc(scope)+". ":"No abstract or excerpts available. ")+p.ratios.length+' explicit count and percentage pairs found.</p>'+
      '<p>'+(p.record?"Crossref returned "+p.refs+" references, including "+p.identifiers+" with DOIs. Found "+p.located+" of "+p.attempted+" distinct DOIs checked in OpenAlex or Crossref. Compared "+p.compared+" entries with enough title words to check. Missing records are inconclusive.":label("unverified")+"Crossref metadata was unavailable.")+'</p>'+
      (checks.length?'<ul>'+checks.join("")+'</ul>':'')+
      (!p.ratios.length&&!p.comparisons.length?'<p>'+label("unverified")+'No suitable figures or paired reference titles were available for comparison.</p>':'')+
      '<p class="micro">Checks cover simple counts and up to 120 deposited reference DOIs. Titles are flagged only if no longer words overlap. Missing metadata and alternative versions can affect results. Full text, source support, raw observations and peer review need separate checks. No overall verdict is assigned.</p>'+
      (p.comparisons.length?'<details class="sample"><summary>Examples of title comparisons</summary>'+p.comparisons.map(c=>'<p>'+esc(c.listed)+' → '+doiLink(c.doi,c.registered)+'</p>').join("")+'</details>':'')+
      '</div></details>';
  }
  let controller;
  function stop(){
    controller?.abort();controller=null;live.hidden=true;results.replaceChildren();
    $("#find-paper").disabled=false;$("#paper-search").removeAttribute("aria-busy");
  }
  query.addEventListener("input",()=>{
    stop();
    const local=query.value.trim().length>1?find(query.value):[];
    suggest.hidden=!local.length;
    suggest.innerHTML='<div class="kicker">'+esc(description())+'</div>'+local.slice(0,3).map(p=>reviewLink(p,p.name)).join("");
  });
  document.addEventListener("click",e=>{if(!e.target.closest("#paper-search"))suggest.hidden=true});
  query.onkeydown=e=>{if(e.key==="Escape")suggest.hidden=true};
  $("#reset-search").onclick=()=>{stop();query.value="";suggest.hidden=true;query.focus()};
  function changeCountry(cc) {
    stop();
    country=cc;
    const home=cc==="NG";
    entries=home?original:AUDIT.catalogue[cc].map(importedPaper);
    selection="";expanded=allBars=false;axis="field";
    suggest.hidden=true;suggest.replaceChildren();query.value="";
    if(!online)$("#privacy").textContent="Search these "+entries.length+" papers offline. Visit the live site for Valyu checks.";
    $("#collection-label").textContent=home?"Reviewed collection":countryName()+" · Audit collection";
    $("#library-heading").textContent=home?"Latest papers":"Paper audits";
    $("#country-intro").textContent=home?"Find a paper with a Nigerian university affiliation. Run a first check or read one of our 11 detailed reviews.":"Find papers from academic institutions in "+place()+". Explore "+entries.length+" audit records or run a live check with Valyu.";
    $(".hero-cta .primary").innerHTML=(home?"Browse reviews":"Browse audits")+icon("down");
    $("#country-about-text").textContent="These "+entries.length+" papers have first authors affiliated with higher education institutions in "+place()+". Each record shows the version we could read, reference coverage and any evidence of peer review. Some have a closer check of a passage, calculation or code file. We have not verified every claim.";
    $("#country-status").textContent=countryName()+" selected. "+entries.length+(home?" reviewed":" screened")+" papers.";
    document.title=home?"The Paper Lens | Research Paper Audits and Citation Checks":"The Paper Lens | Research Paper Audits in "+place();
    $$("[data-ng]").forEach(el=>el.hidden=!home);
    $$("[data-global]").forEach(el=>el.hidden=home);
    const selected=new URL(location.href).searchParams.get("paper");
    const target=!home&&entries.find(p=>p.key===selected);
    if(target)expanded=true;
    render();
    if(target){
      const panel=document.querySelector('#feed [data-audit="'+target.key+'"]');
      panel.open=true;
      requestAnimationFrame(()=>panel.closest("article").scrollIntoView({behavior:"instant"}));
    }
    syncNav();
  }
  document.addEventListener("lens:country",event=>changeCountry(event.detail));
  document.addEventListener("click",event=>{
    const b=event.target.closest("[data-paper]");
    if(!b)return;
    const p=entries[Number(b.dataset.paper)];
    if(!p?.record)return;
    query.value=p.doi;
    $("#paper-search").requestSubmit();
  });
  $("#paper-search").onsubmit=async event=>{
    event.preventDefault();
    stop();suggest.hidden=true;
    const q=query.value.trim(),matches=find(q);
    live.hidden=false;
    const status=$("#response");
    results.innerHTML=matches.length?'<div class="reviewed-matches"><h3>'+esc(description())+'</h3>'+matches.map(card).join("")+'</div>':"";
    $("#live h2").focus({preventScroll:true});live.scrollIntoView();
    if(!online||q.length<3){
      status.textContent=q.length<3?"Enter at least three characters for live search.":matches.length+" matches in this offline collection.";
      return;
    }
    status.textContent="Searching Valyu and checking public records…";
    $("#find-paper").disabled=true;$("#paper-search").setAttribute("aria-busy","true");
    const current=controller=new AbortController();
    const timeout=setTimeout(()=>current.abort(),38000);
    try{
      const response=await fetch("https://trial-lens.pages.dev/api/search",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({query:q,country}),signal:current.signal});
      const data=await response.json();
      if(current!==controller)return;
      if(!response.ok){status.textContent=data.error||"Live checks unavailable.";return;}
      const count=data.papers.length;
      if(!count)status.textContent="No eligible live matches found. Search coverage is limited to indexed papers with a DOI and an identifiable academic affiliation in "+place()+" in the displayed dates. Try the DOI or a shorter title.";
      else if(data.papers[0].source==="Collection")status.textContent="Matched the DOI in the "+countryName()+" collection. The preliminary check uses any abstract and references available from Crossref.";
      else status.textContent=(data.papers[0].source==="OpenAlex"?"OpenAlex fallback · ":"Valyu · ")+count+" live "+(count===1?"match":"matches")+" with academic affiliations in "+place()+". Preliminary checks only.";
      if(data.unavailable)status.textContent="One of the indexes was unavailable. Live results may be incomplete. Try again with the DOI.";
      if(data.resolved)status.textContent="Matched a title or author in this collection. Checked DOI "+data.resolved+". "+status.textContent;
      results.insertAdjacentHTML("beforeend",data.papers.map(analysis).join(""));
    }catch{
      if(current===controller)status.textContent="Live checks are temporarily unavailable. You can still browse this collection.";
    }finally{
      clearTimeout(timeout);
      if(current===controller){$("#find-paper").disabled=false;$("#paper-search").removeAttribute("aria-busy")}
    }
  };
})();
