// Render the local build at its expected origin with all networking intercepted.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright-core");
const assert=require("node:assert/strict");
const path=require("node:path");
const fs=require("node:fs");
fs.mkdirSync("work",{recursive:true});
(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROME_BIN||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
  try{
    for(const width of [1440,390,320,820,1024]){
      const p=await b.newPage({viewport:{width,height:1000},reducedMotion:"reduce"});
      const errors=[];
      p.on("pageerror",e=>errors.push(e.message));
      const $=s=>p.locator(s);
      const fits=async label=>{
        const overflow=await p.evaluate(()=>[document.documentElement,...document.querySelectorAll('#library,#nav,#live,.search-box,.scan-paper,.coverage,dialog[open],#cite-list article')].filter(x=>x.scrollWidth>x.clientWidth+2).map(x=>[x.id||x.className,x.clientWidth,x.scrollWidth]));
        assert.deepEqual(overflow,[],width+" "+label+" "+JSON.stringify(overflow));
      };
      p.setDefaultTimeout(5000);
      let calls=0;
      await p.route("**/*",async route=>{
        const req=route.request(),u=new URL(req.url());
        if(u.host!=="the-paper-lens.pages.dev"&&u.href!=="https://trial-lens.pages.dev/api/search")return route.abort();
        if(u.pathname==="/api/search"){
          if(req.method()==="OPTIONS")return route.fulfill({status:204,headers:{"access-control-allow-origin":"https://the-paper-lens.pages.dev","access-control-allow-headers":"Content-Type","access-control-allow-methods":"POST"}});
          calls++;
          if(calls===2)return route.fulfill({headers:{"access-control-allow-origin":"https://the-paper-lens.pages.dev"},status:429,json:{error:"Try after midnight."}});
          return route.fulfill({headers:{"access-control-allow-origin":"https://the-paper-lens.pages.dev"},json:{papers:[{title:"Test <b>only</b>",date:"2026-04-20",doi:"10.1371/journal.pone.0347554",authors:["Test"],venue:"Test",source:"Valyu",universities:["Afe Babalola University"],ratios:[{a:2,b:3,printed:"66.7",calculated:"66.67",matches:true}],duplicates:[],updates:[],segments:1,abstract:true,record:true,attempted:1,located:1,compared:1,comparisons:[{n:1,doi:"10.1314/notreal",listed:"Demo title",registered:"Metadata title",check:true}],refs:2,identifiers:1}]}});
        }
        const f=u.pathname==="/"?"index.html":u.pathname.slice(1);
        if(!fs.existsSync(f))return route.abort();
        return route.fulfill({path:path.resolve(f)});
      });
      await p.goto("https://the-paper-lens.pages.dev/");
      await p.evaluate(()=>document.fonts.ready);
      await fits("initial");
      if([1440,390,820].includes(width))await p.screenshot({path:"work/search-"+width+".png"});
      assert.equal(await $("#feed article").count(),3);
      await $("#expand-feed").click();assert.equal(await $("#feed article").count(),11);
      await $("[data-axis=universities]").click();
      await $("#expand-bars").click();
      await fits("universities");
      await $('[data-group="Niger Delta University"]').click();
      assert.equal(await $("#feed article").count(),2);
      await $("#feed .review-link").first().click();
      assert(await $("#drawer").isVisible());
      await p.keyboard.press("Escape");if(await $("#citations").isVisible())await $("#citations .round").click();
      await $("[data-axis=category]").click();assert.equal(await $('[data-group="Clinical trial"] b').textContent(),"6");
      await $("#see-refs").click();
      assert.match(await $("#cite-count").textContent(),/^131 entries/);
      await $("#cite-group").selectOption("Different work");
      assert.equal(await $("#cite-list article").count(),4);
      await $("#cite-group").selectOption("Did not resolve");assert.equal(await $("#cite-list article").count(),9);
      await $("#cite-group").selectOption("all");
      assert.match(await $("#cite-count").textContent(),/^409 entries/);
      await $("#cite-filter").fill("S24");assert.equal(await $("#cite-list article").count(),1);
      assert.match(await $("#cite-list").textContent(),/exam/);
      await fits("citation dialog");
      await p.keyboard.press("Escape");if(await $("#citations").isVisible())await $("#citations .round").click();
      for(const q of ["Orok","Gaps in knowledge","https://doi.org/10.1371/journal.pone.0347554"]){
        await $("#query").fill(q);
        assert.match(await $("#suggest").textContent(),/antimalarial/,q+errors.join(" · "));
      }
      assert.equal(calls,0);
      await $("#query").press("Enter");await $(".scan-paper").waitFor();
      assert.equal(await $(".scan-paper summary b").count(),0);
      assert.match(await $(".scan-paper").textContent(),/Reproduced/);
      await fits("live");
      await $("#find-paper").click();await p.waitForFunction(()=>document.querySelector("#response").innerText.includes("midnight"));
      await $("#reset-search").click();assert(await $("#live").isHidden());
      assert.deepEqual(errors,[]);
      console.log(width,"passed");await p.close();
    }
  }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
