// Run with "node scripts/test-mobile.cjs chromium webkit firefox". Local files only.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const pw = require(process.env.PLAYWRIGHT_MODULE || "playwright-core");
const axe = process.env.AXE_MODULE && require(process.env.AXE_MODULE);
const origin = "https://thepaperlens.pages.dev";
const sizes = [
  [280,653], [320,568], [344,882], [360,740], [375,667], [390,844],
  [412,915], [430,932], [540,720], [568,280], [640,320], [667,375],
  [720,360], [721,365], [768,1024], [810,1080], [811,400], [820,1180],
  [844,390], [850,390], [851,390], [896,414], [900,412], [901,412],
  [912,1368], [968,440], [1024,768], [1180,820], [1366,1024]
];

// Run in the document so each test measures actual fonts and rendered line breaks.
async function layout() {
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  const el = s=>document.querySelector(s), all = s=>Array.from(document.querySelectorAll(s));
  const issues = new Set();
  const blocks = [
    "article,.reviews,.stat,.data-table,.claim-title,.brief-name,.brief summary,.brief-data",
    ".section-heading,.analysis-head,.analysis-bottom,.mobile-choice,.checks,.score-graph",
    ".card-actions,.plot-col,.dialog-bar,.meaning-head,.prompt,.note-label,.section,.modes",
    ".shelf,.country-line,.paper,.review-guide,.audit-body,.country-top,dialog[open]",
    ".repo-methods,.lib-head,#nav,#bars,#spotlight,#detail-body,#label-key,.tail-switch",
    ".tail-header,.tail-row,.score-row,.citation-strip,.hero-cta,.coverage,#suggest"
  ].join(",");
  function measure() {
    if (document.documentElement.scrollWidth > innerWidth+1) issues.add("page overflow");
    for (const x of all(blocks)) {
      if (x.clientWidth && x.scrollWidth > x.clientWidth+2)
        issues.add((x.id || x.className || x.tagName)+" overflows by "+(x.scrollWidth-x.clientWidth));
    }
    for (const cell of all(".data-table td")) {
      if (!cell.offsetWidth) continue;
      for (const token of cell.textContent.matchAll(/\S*\d\S*/g)) {
        const range=document.createRange();
        range.setStart(cell.firstChild,token.index);
        range.setEnd(cell.firstChild,token.index+token[0].length);
        if (range.getBoundingClientRect().height > parseFloat(getComputedStyle(cell).lineHeight)*1.4)
          issues.add("split number "+token[0]);
      }
    }
  }
  if (el("#menu").offsetHeight) {
    el("#menu").click();
    const nav=el("#nav").getBoundingClientRect();
    if (nav.bottom > innerHeight+1 || nav.top < el("#mast").offsetHeight-2) issues.add("menu clipped");
    el("#menu").click();
  } else if (el("#nav").getBoundingClientRect().left - el(".brand").getBoundingClientRect().right < 12)
    issues.add("crowded header");
  const select=el("#select");
  if (select.clientWidth) {
    const style=getComputedStyle(select);
    const space=select.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight);
    const label=document.createElement("span");
    label.style.cssText="position:absolute;visibility:hidden;white-space:nowrap";
    for (const property of ["fontFamily","fontSize","fontWeight","letterSpacing"])
      label.style[property]=style[property];
    document.body.append(label);
    for (const option of select.options) {
      label.textContent=option.text;
      if (label.offsetWidth>space) issues.add("truncated trial "+option.text);
    }
    label.remove();
  }
  for (const x of all(".brief,#questions details,#methods details,.review-guide")) x.open=true;
  for (const x of all(".brief .claim-title")) {
    if (x.offsetWidth && x.offsetWidth<110) issues.add("narrow study question");
  }
  for (const x of all("#menu,#motion,.round,.modes button,.view button,#jump-filters,.quiet,#bars button,.card-actions>*")) {
    if (x.offsetHeight && x.offsetHeight<44) issues.add("small tap area "+(x.id || x.className || x.tagName));
  }
  for (let i=0; i<5; i++) {
    showTrial(i);
    showPlot("chart");
    measure();
    showPlot("table");
    showDetail(i);
    measure();
    el("#drawer").close();
  }
  el("#see-refs").click();
  measure();
  el("#citations").close();
  return [...issues];
}

async function run(engine) {
  const chrome = process.env.CHROME_BIN || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
  const browser = await pw[engine].launch(engine==="chromium" && fs.existsSync(chrome) ? {executablePath:chrome} : {});
  try {
    const p = await browser.newPage({hasTouch:true, isMobile:engine!=="firefox",
      reducedMotion:"reduce", viewport:{width:375,height:667}, serviceWorkers:"block"});
    const errors=[];
    p.on("pageerror",error=>errors.push(error.message));
    p.setDefaultTimeout(5000);
    await p.route("**/*",route=>{
      const u=new URL(route.request().url());
      const file=u.pathname==="/"?"index.html":u.pathname.slice(1);
      if (u.origin!==origin || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
        errors.push("unexpected request "+u.pathname);
        return route.abort();
      }
      return route.fulfill({path:path.resolve(file)});
    });
    const open=async (query="")=>{
      await p.goto(origin+"/"+query);
      await p.evaluate(()=>document.fonts.ready);
      if (axe) await p.addScriptTag({content:axe.source});
    };
    const scan=async state=>{
      if (!axe) return;
      const problems=await p.evaluate(async ()=>{
        const results=await axe.run(document,{runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]}});
        return results.violations.map(v=>[v.id,v.nodes.map(n=>n.target).slice(0,3)]);
      });
      assert.deepEqual(problems,[],engine+" "+state+" "+JSON.stringify(problems));
    };
    const $=s=>p.locator(s);
    const size=(width,height)=>p.setViewportSize({width,height});
    const tap=async s=>{
      await $(s).evaluate(el=>el.scrollIntoView({block:"center",behavior:"instant"}));
      await $(s).tap();
    };
    const focused=()=>p.evaluate(()=>document.activeElement.id);
    await open();
    await scan("library");
    for (const [width,height] of sizes) {
      await size(width,height);
      const issues=await p.evaluate(layout);
      if (issues.length) errors.push([width,height,issues]);
    }
    assert.deepEqual(errors,[]);
    console.log(engine, sizes.length, "layouts checked");
    await size(667,320);
    await open();
    await tap("#menu");
    await scan("landscape navigation");
    await tap('#nav a[href="#methods"]');
    assert.equal(new URL(p.url()).hash,"#methods");
    assert(await $("#nav").isHidden());
    await $("#menu").press("Enter");
    assert(await p.evaluate(()=>document.activeElement.matches("#nav a")));
    await p.keyboard.press("Escape");
    assert.equal(await focused(),"menu");
    await tap("#menu");
    await size(1024,768);
    await p.waitForFunction(()=>document.querySelector("#menu").getAttribute("aria-expanded")==="false");
    await size(320,568);
    await tap("#country-trigger");
    await scan("picker");
    await tap("#country-filter");
    // Approximate the space the keyboard can leave in landscape.
    await size(568,170);
    await $("#country-picker.short").waitFor();
    const bounds=await $("#country-picker").boundingBox();
    assert(bounds.y>=0 && bounds.y+bounds.height<=171);
    assert((await $("#country-list").boundingBox()).height>=44);
    await $("#country-filter").fill("Ghana");
    await tap('[data-cc="GH"]');
    assert.equal(await $("#country-word").innerText(),"Ghanaian");
    await size(390,844);
    await tap("#country-trigger");
    await $("#country-filter").fill("Nigeria");
    await $("#country-filter").press("Enter");
    assert.equal(await focused(),"country-trigger");
    await tap("#query");
    await $("#query").fill("Orok");
    await tap("#suggest .review-link");
    assert.equal(new URL(p.url()).hash,"#survey");
    await tap("#expand-feed");
    await tap("#jump-filters");
    assert(await p.evaluate(()=>document.activeElement.matches(".modes [aria-pressed=true]")));
    await tap('[data-axis="category"]');
    await tap('[data-group="Clinical trial"]');
    assert.equal(await focused(),"library-heading");
    assert.equal(await $("#paper-count").innerText(),"6 papers");
    await tap("#filtered button");
    assert.equal(await $("#paper-count").innerText(),"11 papers");
    await tap("#next");
    assert.equal(await $("#select").inputValue(),"1");
    await tap("#table");
    assert(await $("#plot table").isVisible());
    await tap("#chart");
    await tap("#details");
    await scan("analysis");
    await tap("#detail-body > .note-label");
    await scan("label");
    await tap("#close-meaning");
    assert(await $("#drawer").isVisible());
    await tap("#close");
    await tap("#see-refs");
    await scan("citations");
    await $("#cite-filter").fill("S24");
    await $("#cite-filter").press("Enter");
    assert.equal(await $("#cite-list article").count(),1);
    await tap("#citations .round");
    await size(320,568);
    await open("?country=JP&paper=JP02");
    assert.match(await $('[data-audit="JP02"][open]').innerText(),/0.0105/);
    await scan("paper link");
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    assert.deepEqual(errors,[]);
    console.log(engine,browser.version(),"touch, keyboard, rotation, paper and citation checks passed",axe?"with axe "+axe.version:"");
  } finally {
    await browser.close();
  }
}
(async()=>{
  for (const engine of (process.argv.length>2?process.argv.slice(2):["chromium"])) await run(engine);
})().catch(e=>{console.error(e);process.exitCode=1});
