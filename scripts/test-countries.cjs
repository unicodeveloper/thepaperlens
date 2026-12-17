// Browser tests with local files. Never send a query to a provider.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright-core");
const assert=require("node:assert/strict");
const path=require("node:path");
const fs=require("node:fs");
const regions=JSON.parse(fs.readFileSync("evidence/regions.json"));
const papers=JSON.parse(fs.readFileSync("evidence/catalogue.json"));
const base="https://thepaperlens.pages.dev/";
fs.mkdirSync("work",{recursive:true});
(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROME_BIN||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"});
  try{
    for(const [width,height] of [[1440,850],[390,844],[320,568],[280,653],[768,900],[820,410],[1024,768]]){
      const p=await b.newPage({viewport:{width,height},reducedMotion:width===1440?"no-preference":"reduce"});
      const errors=[],requests=[];
      p.on("pageerror",e=>errors.push(e.message));
      p.setDefaultTimeout(4200);
      const $=s=>p.locator(s);
      await p.route("**/*",async route=>{
        const req=route.request(),u=new URL(req.url());
        if(u.origin+"/"!==base&&u.href!=="https://trial-lens.pages.dev/api/search")return route.abort();
        if(u.pathname==="/api/search"){
          if(req.method()==="OPTIONS")return route.fulfill({status:204,headers:{"access-control-allow-origin":"https://thepaperlens.pages.dev","access-control-allow-headers":"Content-Type","access-control-allow-methods":"POST"}});
          requests.push(req.postDataJSON());
          const selected=papers.GH[0];
          return route.fulfill({headers:{"access-control-allow-origin":"https://thepaperlens.pages.dev"},json:{country:"GH",papers:[{
            ...selected,source:"Collection",abstract:true,segments:0,venue:selected.journal,
            universities:Object.values(selected.institutions),ratios:[],duplicates:[],updates:[],
            comparisons:[],record:true,refs:50,identifiers:44,attempted:44,located:3,compared:3,
          }]}});
        }
        const f=u.pathname==="/"?"index.html":u.pathname.slice(1);
        return fs.existsSync(f)?route.fulfill({path:path.resolve(f)}):route.abort();
      });
      await p.goto(base);
      await p.evaluate(()=>document.fonts.ready);
      assert.equal(await $("#country-word").innerText(),"Nigerian");
      await $("#country-trigger").click();
      await p.evaluate(()=>Promise.all(document.querySelector("#country-picker").getAnimations({subtree:true}).map(a=>a.finished)));
      await p.screenshot({path:"work/chooser-"+width+".png"});
      assert.equal(await $("#country-list button").count(),Object.keys(regions).length);
      const rect=await $("#country-picker").boundingBox();
      assert(rect.x>=0&&rect.y>=0&&rect.x+rect.width<=width&&rect.y+rect.height<=height+1,JSON.stringify(rect));
      await $("#country-filter").fill("impossible");
      assert.equal(await $("#country-list button").count(),0);
      await $("#country-filter").fill("Ghana");
      await $("#country-filter").press("ArrowDown");
      assert.equal(await p.evaluate(()=>document.activeElement.dataset.cc),"GH");
      await p.keyboard.press("Enter");
      await $("#country-picker").waitFor({state:"hidden"});
      assert.equal(await $("#country-word").innerText(),"Ghanaian");
      assert.equal(new URL(p.url()).searchParams.get("country"),"GH");
      assert(await $("#findings").isHidden()&&await $("#see-refs").isHidden());
      await p.evaluate(()=>Promise.all(document.querySelector("#h1").getAnimations({subtree:true}).map(a=>a.finished)));
      await p.screenshot({path:"work/ghanapage-"+width+".png"});
      await $(".hero-cta .primary").click();
      await p.waitForFunction(()=>Math.abs(document.querySelector("#library").getBoundingClientRect().top-document.querySelector("#mast").offsetHeight)<2);
      await p.waitForFunction(()=>document.querySelector("#nav a[aria-current]:not([hidden])")?.hash==="#library");
      await p.goBack();
      await $("#query").fill(papers.GH[0].doi);
      assert((await $("#suggest").textContent()).includes(papers.GH[0].title));
      await $("#query").press("Escape");
      await $("#feed .run-check").first().click();
      await p.waitForFunction(()=>document.querySelector("#response").textContent.includes("Ghana"));
      assert.match(await $("#matches .scan-paper").innerText(),/Checked the Crossref abstract/);
      assert.match(await $("#response").innerText(),/Ghana collection/);
      assert.deepEqual(requests,[{country:"GH",query:papers.GH[0].doi}]);
      await p.goBack();
      await p.waitForFunction(()=>document.querySelector("#country-word").textContent==="Nigerian");
      assert(await $("#live").isHidden()&&await $("#see-refs").isVisible());
      assert.equal(await $("#query").inputValue(),"");
      await p.goForward();
      assert.equal(await $("#country-word").innerText(),"Ghanaian");
      await $("#country-trigger").click();
      await p.keyboard.press("Escape");
      await $("#country-picker").waitFor({state:"hidden"});
      assert.equal(await p.evaluate(()=>document.activeElement.id),"country-trigger");
      const failures=await p.evaluate(()=>{
        const failed=[],el=s=>document.querySelector(s);
        for(const [cc,[name,word]] of Object.entries(AUDIT.regions)){
          history.replaceState(null,"","?country="+cc);
          dispatchEvent(new PopStateEvent("popstate"));
          if(el("#country-word").textContent!==word)failed.push([cc,"name"]);
          if(el(".country-line").getBoundingClientRect().width>el(".copy").clientWidth+1)failed.push([cc,"headline"]);
          if(cc==="NG")continue;
          const collection=AUDIT.catalogue[cc];
          el("#expand-feed").click();
          const audits=Array.from(document.querySelectorAll("#feed .paper-audit"));
          if(audits.length!==12||audits.some((a,i)=>AUDIT.international[a.dataset.audit].doi!==collection[i].doi))failed.push([cc,"audit"]);
          for(const a of audits){a.open=true;for(const d of a.querySelectorAll("details"))d.open=true}
          // Switching the grouping rebuilds and collapses the cards. Measure them first.
          for(const a of audits) {
            if(a.scrollWidth>a.clientWidth+2)failed.push([cc,a.dataset.audit,"expanded width"]);
          }
          const links=Array.from(document.querySelectorAll("#feed h3 a"),a=>a.getAttribute("href"));
          if(JSON.stringify(links)!==JSON.stringify(collection.map(p=>"https://doi.org/"+p.doi)))failed.push([cc,"links"]);
          el("[data-axis=universities]").click();
          if(!el("#expand-bars").hidden)el("#expand-bars").click();
          const counts=new Map();
          for(const p of collection)for(const school of Object.values(p.institutions))counts.set(school,(counts.get(school)||0)+1);
          const bars=Array.from(document.querySelectorAll("#bars button"));
          if(bars.length!==counts.size||bars.some(bar=>counts.get(bar.dataset.group)!==Number(bar.querySelector("b").textContent)))failed.push([cc,"counts"]);
          const wide=[document.documentElement,...document.querySelectorAll("#nav,#library,#coverage,#bars,.indexed,.country-line,#country-methods")].filter(e=>e.scrollWidth>e.clientWidth+3).map(e=>[e.id||e.className,e.scrollWidth,e.clientWidth]);
          if(wide.length)failed.push([cc,wide]);
          bars[0].click();
          if(el("#filtered span").textContent!==bars[0].dataset.group)failed.push([cc,"filter"]);
        }
        return failed;
      });
      assert.deepEqual(failures,[],width+" "+JSON.stringify(failures.slice(0,3)));
      await p.goto(base+"?country=JP&paper=JP02");
      assert.match(await $('[data-audit="JP02"][open]').innerText(),/0.0105/);
      assert.match(await p.title(),/The Paper Lens/);
      await p.goto(base+"?country=za#library");
      assert.equal(await $("#country-word").innerText(),"South African");
      await p.goto(base+"?country=unknown");
      assert.equal(await $("#country-word").innerText(),"Nigerian");
      assert.deepEqual(errors,[]);
      console.log(width,"passed",Object.keys(regions).length,"countries");
      await p.close();
    }
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
