// Optional smoke test for the local site. No HTTP access.
(async function () {
  const { chromium } = require(
    process.env.PLAYWRIGHT_MODULE || "playwright-core",
  );
  const { pathToFileURL } = require("node:url");
  const fs = require("node:fs");
  fs.mkdirSync("work", { recursive: true });
  const assert = require("node:assert/strict");
  const browser = await chromium.launch({
    executablePath:
      process.env.CHROME_BIN ||
      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    headless: true,
  });
  const errors = [];
  try {
    await Promise.all(
      [320, 390, 768, 1024, 1440].map(async (width) => {
        const filename =
          width < 500 || width > 1200 ? "The-Paper-Lens.html" : "index.html";
        const page = await browser.newPage({
          viewport: { width, height: 900 },
          reducedMotion: "reduce",
          offline: true,
        });
        page.setDefaultTimeout(5500);
        page.on("pageerror", (e) => errors.push([width, e.message]));
        page.on("console", (e) => {
          if (e.type() === "error") errors.push([width, e.text().slice(0, 90)]);
        });
        page.on("request", (req) => {
          if (/^https?:/.test(req.url()))
            errors.push([width, "Unexpected request"]);
        });
        const $ = (s) => page.locator(s);
        await page.goto(pathToFileURL(process.cwd() + "/" + filename).href);
        await page.evaluate(() => document.fonts.ready);
        assert(
          await page.evaluate(
            () =>
              document.fonts.check("40px Source") &&
              document.fonts.check("500 14px DM") &&
              document.querySelectorAll("#reviews tr").length === 11,
          ),
        );
        const checkWidth = async (loc) => {
          const overflow = await page.evaluate(() => [
            document.body.scrollWidth - innerWidth,
            ...[
              ...document.querySelectorAll(
                "#plot,dialog[open],.stat,.data-table,.tail-row,.reviews,.mobile-choice,.brief summary,.brief[open] .brief-data,.note-label,.brief[open] .prompt,#label-key,#labels,.meaning-head",
              ),
            ]
              .filter((x) => x.scrollWidth > x.clientWidth + 2)
              .map((el) => [el.className, el.scrollWidth, el.clientWidth]),
          ]);
          if (overflow.length > 1 || overflow[0] > 0)
            errors.push({ width, loc, overflow });
        };
        await checkWidth("initial");
        assert.equal(
          await $("#motion").getAttribute("aria-label"),
          "Play motion",
        );
        if (width === 1440 || width === 390)
          await page.screenshot({
            path: "work/cover" + width + ".png",
            fullPage: true,
          });
        await $(".primary").click();
        assert.equal(await $("#label-key .note-label").count(),4);
        assert.equal(await $("summary .note-label,.choice .note-label,.reviews .note-label").count(),0);
        const taxonomy = await page.evaluate(() => AUDIT.labels);
        for (const [key, entry] of Object.entries(taxonomy.checks)) {
          const button = $('#label-key [data-note="' + key + '"]');
          await button.click();
          assert(await $("#meaning").isVisible());
          assert.equal(await $("#meaning-title").textContent(),entry.name);
          assert.equal(await $("#meaning-definition").textContent(),entry.description);
          assert.equal(await $("#meaning-example").textContent(),entry.example);
          await checkWidth("meaning " + key);
          if (width===390 && key==="clarify") await page.screenshot({path:"work/meaning-mobile.png"});
          await $("#close-meaning").click();
          assert.equal(await button.evaluate(el=>document.activeElement===el),true);
        }
        await page.evaluate(() => location.hash = "impact");
        await $("#impact[open] dl").waitFor();
        assert.deepEqual(await $("#impact-key dt").allTextContents(), taxonomy.impact.cases.map(c=>c.name));
        assert.equal(await $("#impact p:last-child").textContent(),taxonomy.impact.next);
        await checkWidth("impact guide");
        for (const id of ["leachate", "survey"]) {
          await $('#impact a[href="#' + id + '"]').click();
          await $("#" + id + "[open] table").waitFor();
          if (id === "leachate") await $("#leachate summary").click();
        }
        await $("#impact summary").click();
        if (width <= 810) {
          await $("#menu").click();
          assert(await $("#nav").isVisible());
          await $('#nav a[href="#research"]').click();
          assert.equal(await $("#nav").isVisible(), false);
        } else await $('#nav a[href="#research"]').click();
        assert.equal(await $(".brief").count(), 5);
        assert.match(await $(".score-results").innerText(), /0.362800/);
        await $(".score-buttons button").nth(1).click();
        assert.match(await $(".score-results").innerText(), /0.001318/);
        await $(".score-buttons button").first().click();
        for (const b of await $(".brief").all()) {
          if ((await b.getAttribute("open")) === null) await b.locator("summary").click();
          assert(await b.locator("table").isVisible());
          assert(await b.locator(".prompt").isVisible());
          assert(await b.locator('.checks [data-note="reproduced"]').count() > 0);
          assert(await b.locator(".source-links a").count() > 2);
          await checkWidth(await b.getAttribute("id"));
          await b.locator("summary").click();
        }
        await page.evaluate(() => location.hash = "leachate");
        await $("#leachate[open] table").waitFor();
        await $(".jump").click();
        await $("#next").click();
        assert.match(await $("#topic").innerText(), /Depression/);
        await $("#prev").click();
        assert.equal(await $(".dots .on").count(), 27);
        for (let i = 0; i < 5; i++) {
          if (width <= 810) await $("#select").selectOption(String(i));
          else await $(".choice").nth(i).click();
          assert.equal(await $("#select").inputValue(), String(i));
          assert(await $("#issue .note-label").isVisible());
          assert(await $("#trial-prompt .prompt").isVisible());
          await checkWidth("trial" + i);
          await $("#table").click();
          assert(await $("#plot table").isVisible());
          await checkWidth("table" + i);
          await $("#chart").click();
          await $("#details").click();
          assert(await $("#drawer").isVisible());
          assert(await $("#drawer .prompt").isVisible());
          await $('#drawer .checks [data-note="reproduced"]').first().click();
          assert(await $("#meaning").isVisible());
          await page.keyboard.press("Escape");
          assert(!(await $("#meaning").isVisible()));
          assert(await $("#drawer").isVisible());
          assert.equal(await $(".paper").count(), i === 3 ? 2 : 1);
          await checkWidth("dialog" + i);
          if (width === 390 && i === 1)
            await page.screenshot({ path: "work/detail.png" });
          await page.keyboard.press("Escape");
          assert(!(await $("#drawer").isVisible()));
        }
        await $("#upper").click();
        assert.equal(await $(".tail-row.sig strong").innerText(), "0.00586");
        if (width === 1440 || width === 390)
          await $("#spotlight").screenshot({
            path: "work/tails" + width + ".png",
          });
        await $("#printed").click();
        assert.equal(await $(".tail-row.sig").count(), 0);
        for (const el of await $("#questions summary").all()) {
          await el.click();
          await checkWidth("claims");
          await el.click();
        }
        await $("#questions summary").nth(3).click();
        await $(".detail-link").nth(3).click();
        assert((await $("#detail-title").innerText()).includes("Caesarean"));
        await $("#close").click();
        await $("#review-labels summary").click();
        assert.equal(await $("#publication-key dt").count(),5);
        await checkWidth("review terminology");
        for (const repo of [$(".repo-header"), $(".repo-methods")]) {
          assert.equal(await repo.getAttribute("href"),"https://github.com/unicodeveloper/the-paper-lens");
          assert.equal(await repo.getAttribute("target"),"_blank");
          assert.equal(await repo.getAttribute("download"),null);
          assert(await repo.locator("img").evaluate(el=>el.complete && el.naturalWidth>0));
        }
        assert(await page.evaluate(()=>{
          const corner=document.querySelector(".repo-corner").getBoundingClientRect();
          const hit=document.elementFromPoint(corner.right-17,corner.top+17);
          return corner.right===innerWidth && !!hit.closest(".repo-header");
        }));
        const [dl] = await Promise.all([
          page.waitForEvent("download"),
          $(".offline-audit a[download]").click(),
        ]);
        assert.equal(dl.suggestedFilename(), "the-paper-lens-audit.zip");
        assert(
          fs
            .readFileSync(await dl.path())
            .equals(fs.readFileSync("the-paper-lens-audit.zip")),
        );
        await $("#motion").click();
        assert.equal(
          await $("#motion").getAttribute("aria-label"),
          "Pause motion",
        );
        if (width >= 1024) {
          await page.evaluate(() =>
            window.scrollTo({ top: 0, behavior: "instant" }),
          );
          await page.mouse.move(width * 0.75, 200);
          assert(await $(".inspecting").count());
          assert(
            await page.evaluate(() => document.getAnimations().length > 0),
          );
        }
        await $("#motion").click();
        assert.equal(
          await page.evaluate(() => document.getAnimations().length),
          0,
        );
        console.log("Checked", width, filename);
        await page.close();
      }),
    );
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
