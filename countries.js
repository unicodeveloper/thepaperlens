"use strict";
(() => {
  const regions = AUDIT.regions;
  const trigger = $("#country-trigger"), picker = $("#country-picker");
  const input = $("#country-filter"), list = $("#country-list");
  const word = $("#country-word"), line = $(".country-line");
  const codes = Object.keys(regions).sort((a,b)=>regions[a][0].localeCompare(regions[b][0],"en"));
  const countryFromURL = () => {
    const value = new URL(location.href).searchParams.get("country")?.toUpperCase();
    return Object.hasOwn(regions,value) ? value : "NG";
  };
  const allowedMotion = () => !paused && !reduced.matches;
  const ease = "cubic-bezier(.18,.82,.21,1)";
  let active, closing = false;
  function animate(el, frames, duration=330, delay=0) {
    if (!allowedMotion()) return;
    return el.animate(frames, { duration, delay, easing:ease, fill:"backwards" });
  }
  function fit() {
    line.style.removeProperty("--line-scale");
    // Reserve the full line for the selected adjective, including long names.
    const available = $(".copy").clientWidth*(innerWidth>720 ? .948 : 1);
    const natural = line.getBoundingClientRect().width;
    if (natural>available) line.style.setProperty("--line-scale", (available/natural*.99).toFixed(4));
  }
  function selectCountry(cc, user=false, hash="") {
    if (active===cc) return;
    const before=active;
    active=cc;
    const [name,adjective]=regions[cc];
    word.textContent=adjective;
    trigger.setAttribute("aria-label",adjective+", change country ("+name+")");
    trigger.title="Explore another country";
    if(user) {
      const next=new URL(location.href);
      if(cc==="NG")next.searchParams.delete("country");
      else next.searchParams.set("country",cc);
      next.searchParams.delete("paper");
      next.hash=hash;
      try { history.pushState(null,"",next); } catch { /* file viewers can block history */ }
    }
    document.dispatchEvent(new CustomEvent("lens:country",{detail:cc}));
    fit();
    if(!before)return;
    animate(word,[{opacity:0,transform:"translateY(.18em)",filter:"blur(3px)"},{opacity:1,transform:"translateY(0)",filter:"blur(0)"}],390);
    animate($(".swash"),[{transform:"scaleX(.03)"},{transform:"scaleX(1)"}],440,90);
    animate($("#country-intro"),[{opacity:0,transform:"translateY(6px)"},{opacity:1,transform:"translateY(0)"}],340,55);
    $$("#bars i i").forEach((bar,i)=>animate(bar,[{transform:"scaleX(.02)"},{transform:"scaleX(1)"}],450,120+i*32));
    $$("#feed article,.coverage").forEach((el,i)=>animate(el,[{opacity:0,transform:"translateY(10px)"},{opacity:1,transform:"translateY(0)"}],360,i*50));
  }
  function position() {
    if(!picker.open)return;
    const b=trigger.getBoundingClientRect(), v=window.visualViewport;
    const w=v?.width||innerWidth, h=v?.height||innerHeight, top=v?.offsetTop||0;
    // A software keyboard can pan and shrink the visible area independently of CSS media queries.
    const left=v?.offsetLeft||0, pad=h<250?6:12;
    picker.classList.toggle("compact",h<=345);
    picker.classList.toggle("short",h<=225);
    const height=Math.min(406,h-2*pad);
    const fits=b.bottom>=top && top+h-b.bottom-24>=Math.min(height,290);
    const y=fits?b.bottom+12:top+(h-height)/2;
    picker.style.maxHeight=Math.max(0,Math.min(height,top+h-y-pad))+"px";
    picker.style.left=Math.max(left+12,Math.min(b.left,left+w-picker.offsetWidth-12))+"px";
    picker.style.top=y+"px";
  }
  function draw() {
    const q=input.value.toLowerCase().trim();
    const filtered=codes.filter(cc=>{
      const words=[...regions[cc],cc,...(cc==="GB"?["UK","England","Britain"]:cc==="US"?["USA"]:[])];
      return !q||words.some(x=>x.toLowerCase().includes(q));
    });
    const alias=q==="uk"?"GB":q==="usa"?"US":q.toUpperCase();
    const pinned=filtered.indexOf(q?alias:active);
    if(pinned>=0)filtered.unshift(...filtered.splice(pinned,1));
    list.replaceChildren();
    for(const cc of filtered){
      const b=document.createElement("button");
      b.type="button";
      b.dataset.cc=cc;
      b.setAttribute("aria-pressed",String(cc===active));
      const flag=String.fromCodePoint(...[...cc].map(c=>127397+c.charCodeAt(0)));
      b.innerHTML='<span class="flag" aria-hidden="true">'+flag+'</span><span>'+escaped(regions[cc][0])+'</span>' +
        (cc===active?'<svg viewBox="0 0 20 20" aria-hidden="true"><path d="m4 10 4 4 8-9" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>':"");
      list.append(b);
    }
    if(!filtered.length)list.innerHTML="<p>No country found. Try a different name.</p>";
    $("#country-count").textContent=filtered.length+(filtered.length===1?" country":" countries");
    list.scrollTop=0;
  }
  function show() {
    if(picker.open)return;
    $("#suggest").hidden=true;
    input.value="";
    draw();
    picker.showModal();
    trigger.setAttribute("aria-expanded","true");
    position();
    if(matchMedia("(pointer: fine)").matches)input.focus({preventScroll:true});
    animate(picker,[{opacity:0,transform:"translateY(-10px) scale(.965)"},{opacity:1,transform:"none"}],260);
    Array.from(list.children).slice(0,12).forEach((item,i)=>animate(item,[{opacity:0,transform:"translateY(7px)"},{opacity:1,transform:"none"}],240,35+Math.floor(i/2)*20));
  }
  async function hide(cc) {
    if(!picker.open||closing)return;
    closing=true;
    trigger.setAttribute("aria-expanded","false");
    const transition=animate(picker,[{opacity:1,transform:"none"},{opacity:0,transform:"translateY(-5px) scale(.985)"}],140);
    if(transition)await transition.finished.catch(()=>{});
    picker.close();
    closing=false;
    if(cc)selectCountry(cc,true);
    trigger.focus({preventScroll:true});
  }
  trigger.onclick=show;
  picker.oncancel=e=>{e.preventDefault();hide()};
  picker.onclick=e=>{
    const b=e.target.closest("[data-cc]");
    if(b){hide(b.dataset.cc);return}
    const r=picker.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)hide();
  };
  $("#dismiss-countries").onclick=()=>hide();
  input.oninput=draw;
  picker.onkeydown=e=>{
    const buttons=[...list.querySelectorAll("button")];
    const i=buttons.indexOf(document.activeElement);
    if(e.key==="Enter" && document.activeElement===input) {
      e.preventDefault();
      if(buttons.length)hide(buttons[0].dataset.cc);
      return;
    }
    if(!buttons.length||!["ArrowDown","ArrowUp","ArrowLeft","ArrowRight","Home","End"].includes(e.key))return;
    if(document.activeElement===input&&!["ArrowDown","ArrowUp"].includes(e.key))return;
    const cols=getComputedStyle(list).gridTemplateColumns.split(" ").length;
    const move={ArrowDown:cols,ArrowUp:-cols,ArrowLeft:-1,ArrowRight:1,Home:-i,End:buttons.length-1-i};
    const next=i<0?(e.key==="ArrowUp"?buttons.length-1:0):i+move[e.key];
    e.preventDefault();
    if(next<0)input.focus();
    else buttons[Math.min(next,buttons.length-1)].focus();
  };
  $("#back-ng").onclick=e=>{
    e.preventDefault();selectCountry("NG",true,"library");$("#library").scrollIntoView();
  };
  addEventListener("resize",()=>{fit();position()});
  window.visualViewport?.addEventListener("resize",position);
  window.visualViewport?.addEventListener("scroll",position);
  addEventListener("popstate",()=>{if(picker.open)hide();selectCountry(countryFromURL())});
  selectCountry(countryFromURL());
  document.fonts.ready.then(fit);
})();
