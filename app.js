"use strict";
const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const { studies, results: r, reviews, links } = AUDIT;
const icons = {
  filters: "M3 6h4m4 0h10M3 18h10m4 0h4M7 4h4v4H7zM13 16h4v4h-4z",
  repeat: "M3 11a9 9 0 1 1 2 7M3 5v6h6m-1 1 3 3 5-6",
  question: "M3 12a9 9 0 1 1 18 0 9 9 0 1 1-18 0M9 9a3 3 0 1 1 4.5 2.6Q12 12.5 12 14m0 3v.1",
  edit: "m15 5 4 4M4 16 17 3q1-1 2 0l2 2q1 1 0 2L8 20l-5 1zM13 21h8",
  search: "M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0M16 16l5 5M8 10.5h5",
  discussion: "M5 4h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-9l-6 4v-4q-1 0-1-2V6a2 2 0 0 1 2-2M8 9h8m-8 4h5",
  download: "M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",
  menu: "M3 6h18M3 12h18M3 18h18",
  close: "M5 5l14 14M19 5 5 19",
  date: "M5 5h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zm2-2v4m10-4v4M3 10h18",
  down: "M12 3v17m-7-7 7 7 7-7",
  up: "M12 21V4m-7 7 7-7 7 7",
  left: "M20 12H4m7-7-7 7 7 7",
  right: "M4 12h16m-7-7 7 7-7 7",
  chevron: "M5 9l7 7 7-7",
  pause: "M8 5v14M16 5v14",
  play: "M6 4v16l13-8z",
  out: "M5 19 19 5M6 5h13v13",
  chart: "M4 4v16h16m-12-4v-3m5 3V6m5 10V9",
  table: "M3 4h18v16H3zM3 10h18M3 15h18M10 10v10",
  tooth:
    "M12 4C5 .7.3 5.5 3.8 12.6 5 15 4.5 21 7.5 21 10 21 9 14 12 14s2 7 4.5 7c3 0 2.5-6 3.7-8.4C23.7 5.5 19 .7 12 4zm-3-.9c1.6.4 3 1.5 4.8 2.4",
  lungs:
    "M10.8 2v8.3L7 14m6.2-12v8.3L17 14M8.8 6.5C6.2 6.4.7 16.1 2 19.4c.9 2.3 7.4.2 8-2.4v-6m5.2-4.5c2.6-.1 8.1 9.6 6.8 12.9-.9 2.3-7.4.2-8-2.4v-6",
  pulse:
    "M3.5 11A5 5 0 0 1 12 5.5 5 5 0 0 1 20.5 11M5 15l7 6 7-6M1.5 12.5h6l2-4 3.5 8 2.2-6 1.5 2h5.8",
  baby: "M4.4 10A7.8 7.8 0 0 1 12 4c1 0 2 .7 2 1.8 0 1-.9 2-2 2S10.2 7 10 6m5-1.4a8 8 0 0 1 4.6 5.4A2.6 2.6 0 0 1 20 15a8.4 8.4 0 0 1-16 0 2.6 2.6 0 0 1 .4-5m4 2h.3m6.6 0h.3M10 16q2 2 4 0",
  vial: "M9 3h9v4H9zm1 4v2l-2 2v8a2 2 0 0 0 2 2h7a2 2 0 0 0 2-2v-8l-2-2V7M8 12h11M8 18h11m-7-3h3",
  reports: "M5 3h14v18H5zM9 8h6m-6 4h6m-6 4h3",
  confirm: "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M8 12l3 3 5-6",
  policy: "M3 4q4-1 9 1 5-2 9-1v15q-4-1-9 1-5-2-9-1zM12 5v15",
};
function icon(name) {
  return `<svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="${name === "pause" ? 3 : ["lungs", "tooth", "baby", "pulse", "vial"].includes(name) ? 1.5 : 1.8}" fill="none" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${icons[name]}"/></svg>`;
}
$$("[data-icon]").forEach((el) => (el.outerHTML = icon(el.dataset.icon)));
const escaped = (text) =>
  String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const external = (name, url) =>
  `<a class="ext" href="${escaped(url)}" target="_blank" rel="noopener noreferrer">${escaped(name)}${icon("out")}</a>`;
const sourceList = (s) =>
  Object.entries(s.sources)
    .map(([name, url]) => external(name, url))
    .join(" ");
const { checks: meanings, publication, impact } = AUDIT.labels;
const noteLabel = (key) => {
  const label = meanings[key];
  return `<button type="button" class="note-label" data-note="${key}" aria-haspopup="dialog" aria-controls="meaning"
      aria-label="${escaped(label.name)} — definition and example">${icon(label.icon)}<span>${escaped(label.name)}</span></button>`;
};
const reviewerPrompt = (x) => `<aside class="prompt">
    <strong>${icon("discussion")}For reviewers</strong>
    <p>${escaped(x.reviewPrompt)}</p>
  </aside>`;
const checkList = (x, firstQuestionInSummary = false) =>
  `<div class="checks">${x.checks.map(({question,answer,label},i) =>
    `<div class="check">
      ${label ? noteLabel(label) : ""}
      ${i || !firstQuestionInSummary ? `<h4>${escaped(question)}</h4>` : ""}
      <p>${escaped(answer)}</p>
    </div>`).join("")}</div>`;
$("#label-key").innerHTML = Object.entries(meanings).map(([key,item]) =>
  `<div><dt>${noteLabel(key)}</dt><dd>${escaped(item.description)}</dd></div>`).join("");
$("#publication-key").innerHTML = publication.map(item =>
  `<div><dt>${escaped(item.name)}</dt><dd>${escaped(item.description)}</dd></div>`).join("");
$("#impact summary").textContent = impact.title;
$("#impact p").textContent = impact.intro;
$("#impact-key").innerHTML = impact.cases.map(item => {
  const study = AUDIT.research.find(s => s.id === item.study);
  const link = study ? ` <a href="#${escaped(study.id)}">${escaped(study.name)}${icon("down")}</a>` : "";
  return `<div><dt>${escaped(item.name)}</dt><dd>${escaped(item.description)}${link}</dd></div>`;
}).join("");
$("#impact p:last-child").textContent = impact.next;
const meaning = $("#meaning");
document.addEventListener("click", event => {
  const button = event.target.closest("button[data-note]");
  if (!button) return;
  const info = meanings[button.dataset.note];
  $("#meaning-title").innerHTML = icon(info.icon) + escaped(info.name);
  $("#meaning-definition").textContent = info.description;
  $("#meaning-example").textContent = info.example;
  meaning.dataset.note = button.dataset.note;
  meaning.showModal();
  meaning.scrollTop = 0;
});
$("#close-meaning").onclick = () => meaning.close();
meaning.onclick = event => {
  if (event.target === meaning && !meaning.matches(":hover")) meaning.close();
};
$("#tail-label").innerHTML = noteLabel("correct");
const n = r.dental.n,
  d = r.dental,
  tb = r.TB,
  p = r.papers,
  b = p.bayelsa,
  h = p.NICU;
const display = [
  {
    series: ["Published · Table 4", "Recounted · S3"],
    values: [d.paper_counts[1][0], d.conventional_counts[0]],
    unit: `of ${n}`,
    dots: n,
    caption:
      "Each dot represents one rating. Filled dots show negative ratings.",
    head: ["Behaviour rating", "Table 4", "Workbook S3"],
    rows: ["Negative", "Positive", "Definitely positive"].map((label, i) => [
      label,
      d.paper_counts[1][i],
      d.conventional_counts[i],
    ]),
    note: "Conventional method only. The gel totals agree (3, 19 and 11), but their breakdown by sex differs.",
  },
  {
    series: ["Published · Table 4", "With carry-forward"],
    values: ["1.64", tb.locf.groups[1].mean.toFixed(2)],
    max: 6,
    unit: "points",
    caption:
      "Lost to follow-up or reported dead. The published mean matches 51 available scores after truncation. Carry-forward includes 97. The axis shows 0–6 on the 0–27 PHQ-9 scale.",
    head: ["Outcome", "Paper", "File", "Filled"],
    rows: ["Completed or cured", "Lost or died", "Transferred"].map(
      (label, i) => [
        label,
        ["1.82", "1.64", "7.33"][i],
        tb.observed.groups[i].mean.toFixed(3),
        tb.locf.groups[i].mean.toFixed(3),
      ],
    ),
    note: "Among the 442 records with an assigned group, 384 have a final score. We filled the 58 gaps with each person’s last available score. The file does not show which values were previously filled.",
  },
  {
    series: ["Published · Table 3", "Calculated bound"],
    values: ["84.53", p.bmi_implied_weight_upper_kg.toFixed(2)],
    max: 90,
    unit: "kg",
    caption:
      "This bound tests consistency. It is not a corrected weight. It allows for rounding and any correlation between the measurements.",
    head: ["Baseline measure", "Mean", "Standard deviation"],
    rows: [
      ["Weight (kg)", "84.53", "17.58"],
      ["Height (cm)", "162.27", "13.03"],
      ["BMI (kg/m²)", "26.22", "6.53"],
    ],
    note: `Units are assumed. The consistency bound of ${p.bmi_implied_weight_upper_kg.toFixed(2)} kg uses all three summaries, including the reported weight. See the numerical report for the derivation.`,
  },
  {
    series: ["Published limit", "From t = 2.92"],
    values: ["<0.001", b.breastfeeding_ITT.p.toFixed(5)],
    max: 0.005,
    unit: "",
    caption:
      "March Table III, first comparison. The first bar marks the stated upper limit. The second shows a two-sided t-test with 173 degrees of freedom.",
    head: ["Outcome", "Printed p", "p from t"],
    rows: [
      ["Breastfeeding, March", "<0.001", b.breastfeeding_ITT.p.toFixed(5)],
      ["Per protocol, March", "<0.001", b.breastfeeding_PP.p.toFixed(5)],
      ["Household, June", "<0.001", b.household.p.toFixed(5)],
      ["Community, June", "<0.001", b.community.p.toExponential(2)],
    ],
    note: "The last column uses two-sided pooled t-tests. June Table 2 marks its p-values as Fisher exact tests, so the June calculations do not verify the test behind those figures.",
  },
  {
    series: ["Admissions", "Reasons listed"],
    values: [h.admitted[0], h.indication_totals[0]],
    dots: 6,
    unit: "",
    caption:
      "Filled dots count admissions on the left and reasons on the right. The units differ.",
    head: ["Group", "Admissions", "Reasons listed"],
    rows: [
      ["Hyoscine", h.admitted[0], h.indication_totals[0]],
      ["Placebo", h.admitted[1], h.indication_totals[1]],
    ],
    note: "Each group includes 64 participants. The same newborn may have several indications.",
  },
];
function table(head, rows, txt) {
  return `<table class="data-table"><thead><tr>${head.map((v) => `<th scope="col">${escaped(v)}</th>`).join("")}</tr></thead><tbody>${rows.map(([label, ...values]) => `<tr><th scope="row">${escaped(label)}</th>${values.map((v) => `<td>${escaped(v)}</td>`).join("")}</tr>`).join("")}</tbody></table><p class="caption">${escaped(txt)}</p>`;
}
function dataTable(i) {
  const item = display[i];
  return table(item.head, item.rows, item.note);
}
function draw(item) {
  return `<div class="plot-grid">${item.series
    .map((label, j) => {
      const value = item.values[j];
      const art = item.dots
        ? `<div class="dots">${Array.from({ length: item.dots }, (_, i) => `<i class="${i < value ? "on" : ""}" style="--delay:${i * 13 + j * 80}ms"></i>`).join("")}</div>`
        : `<div class="measure"><div class="track"><div class="fill" style="--amount:${(parseFloat(String(value).replace("<", "")) / item.max) * 100}%"></div></div></div><div class="axis"><span>0</span><span>${item.max}</span></div>`;
      return `<div class="plot-col"><div class="series">${escaped(label)}</div><div class="stat">${escaped(value)} <small>${item.unit}</small></div><div aria-hidden="true">${art}</div></div>`;
    })
    .join("")}</div><p class="caption">${item.caption}</p>`;
}
const priorities = [
  ["Table 4", "Workbook S3"],
  ["Table 4", "Data S1"],
  ["Tables 3, 6 & 7"],
  ["March Table III", "June Table 2"],
  ["Table 6"],
];
let active = 0,
  mode = "chart";
$("#choices").innerHTML = studies
  .map(
    (item, i) =>
      `<button class="choice" aria-pressed="false" aria-controls="analysis" data-trial="${i}">${icon(item.icon)}<span><strong>${escaped(item.name)}</strong><small>${escaped(item.university)}</small></span>${icon("chevron")}</button>`,
  )
  .join("");
$("#select").innerHTML = studies
  .map((s, i) => `<option value="${i}">${escaped(s.name)}</option>`)
  .join("");
function showPlot(view) {
  mode = view;
  $("#plot").innerHTML =
    view === "chart" ? draw(display[active]) : dataTable(active);
  for (const id of ["chart", "table"])
    $("#" + id).setAttribute("aria-pressed", id === view);
}
function showTrial(index) {
  active = (index + studies.length) % studies.length;
  const x = studies[active];
  $("#count").innerHTML =
    `0${active + 1} <b>/ 05</b><span class="sr"> ${escaped(x.name)}</span>`;
  $$(".choice").forEach((choice, i) =>
    choice.setAttribute("aria-pressed", active === i),
  );
  $("#select").value = active;
  $("#affiliation").textContent = x.university;
  $("#topic").textContent = x.headline;
  $("#issue").innerHTML = noteLabel(x.focus);
  $("#trial-prompt").innerHTML = reviewerPrompt(x);
  $("#summary").textContent = x.summary;
  $("#sources").innerHTML = priorities[active]
    .map((name) => external(name, x.sources[name]))
    .join("");
  showPlot(mode);
  const panel = $("#analysis");
  panel.classList.remove("changing");
  void panel.offsetWidth;
  panel.classList.add("changing");
}
const open = $("#drawer");
function showDetail(i) {
  const x = studies[i];
  const extra =
    i === 0
      ? table(
          ["Table 5", "Printed p", "Upper-tail p"],
          r.table5.map((row) => [
            row.label,
            row.printed.toFixed(3),
            row.upper.toFixed(6),
          ]),
          "Calculated from the published counts. Only the gel-by-age counts also match every cell in the public workbook.",
        )
      : "";
  $("#detail-body").innerHTML =
    `<h2 id="detail-title">${escaped(x.name)}</h2><p>${escaped(x.institutions)}<br>${escaped(x.design)}</p>
<h3>${escaped(x.headline)}</h3>${noteLabel(x.focus)}${dataTable(i)}<p>${escaped(x.summary)}</p><p>${escaped(x.extra)}</p>${extra}
<h3>Review notes</h3>${checkList(x)}${reviewerPrompt(x)}
<h3>Publication${x.papers.length > 1 ? "s" : ""} &amp; peer review</h3>
${x.papers.map((p) => `<div class="paper">${external(p.title, p.url)}<div class="byline">${escaped(p.journal)} · ${p.date} ${external(reviews[p.review], p.evidence || p.url)}</div></div>`).join("")}
<div class="source-links">${sourceList(x)}</div>`;
  open.showModal();
  open.scrollTop = 0;
}
$("#details").onclick = () => showDetail(active);
$("#close").onclick = () => open.close();
open.onclick = (e) => {
  if (e.target === open) {
    const box = open.getBoundingClientRect();
    if (
      e.clientX < box.left ||
      e.clientX > box.right ||
      e.clientY < box.top ||
      e.clientY > box.bottom
    )
      open.close();
  }
};
$("#prev").onclick = () => showTrial(active - 1);
$("#next").onclick = () => showTrial(active + 1);
$("#select").onchange = (e) => showTrial(Number(e.target.value));
$$(".choice").forEach((btn, i) => {
  btn.onclick = () => showTrial(i);
  btn.onkeydown = (e) => {
    if (["ArrowUp", "ArrowDown"].includes(e.key)) {
      e.preventDefault();
      showTrial(i + (e.key === "ArrowUp" ? -1 : 1));
      $$(".choice")[active].focus();
    }
  };
});
$("#table").onclick = () => showPlot("table");
$("#chart").onclick = () => showPlot("chart");
showTrial(0);
$("#questions").innerHTML = studies
  .map(
    (
      x,
      i,
    ) => `<details id="${x.key}"><summary><span class="summary-name">${icon(x.icon)}${escaped(x.name)}</span><span class="claim-title">${escaped(x.checks[0].question)}</span></summary>
<div class="claim-body"><p class="byline">${escaped(x.institutions)}</p>${checkList(x,true)}${reviewerPrompt(x)}
<div class="source-links">${x.papers.map((p) => external(p.short, p.url)).join(" ")}${sourceList(x)}</div>
<button class="more detail-link">Read full analysis${icon("right")}</button></div></details>`,
  )
  .join("");
$$(".detail-link").forEach(
  (button, i) => (button.onclick = () => showDetail(i)),
);
$("#reviews").innerHTML = studies
  .flatMap((s) => s.papers)
  .map(
    (p) =>
      `<tr><th scope="row">${external(p.short, p.url)}</th><td>${escaped(p.journal)}</td><td>${p.date}</td><td><span class="status status${p.review}">${icon(["reports", "confirm", "policy"][p.review])}${external(reviews[p.review], p.evidence || p.url)}</span></td></tr>`,
  )
  .join("");
$("#history").innerHTML =
  `<h4>What the Bayelsa reviewers said</h4><p>The June paper’s history includes nine reports across two rounds and two author responses. On 20 May, one reviewer questioned the time groupings and secondary analyses while supporting the trial design. Others described clearer reporting or resolved concerns. The authors explained how they defined return to activity and confirmed that chewing gum was part of the protocol. The journal published the paper on 3 June.</p>
<div class="history-links">${external("Review history", studies[3].papers[1].evidence)}${external("17 May report", links.ReviewerReport_V5_R1)}${external("20 May report", links.ReviewerReport_V5_R6)}${external("23 May report", links.ReviewerReport_V5_R5)}${external("Author response", links.AuthorComment_V5)}</div>`;

// Research summaries are built from the same archive that readers download.
const briefs = AUDIT.research;
const scoreGraph = `
  <div class="score-graph">
    <div class="score-buttons" role="group" aria-label="Choose the survey score">
      <button aria-pressed="true">Public file</button>
      <button aria-pressed="false">Alternative</button>
    </div>
    <div class="score-results" aria-live="polite" aria-atomic="true">
      ${briefs[0].head.slice(1).map(label =>
        `<div class="score-row"><span>${escaped(label)}</span><strong></strong>
        <div aria-hidden="true"><i></i></div></div>`
      ).join("")}
    </div>
    <div class="score-scale" aria-hidden="true"><span>0</span><span>0.05</span><span>0.40</span></div>
    <p class="caption">The vertical mark shows the study’s 0.05 threshold. Shorter bars indicate smaller p-values.</p>
  </div>`;
$("#briefs").innerHTML = briefs.map((x,i) => `
<details class="brief" id="${x.id}" ${i === 0 ? "open" : ""}>
  <summary>
    <span class="brief-no" aria-hidden="true">0${i+1}</span>
    <span class="brief-name">${escaped(x.name)}<small>${escaped(x.university)}</small></span>
    <span class="claim-title">${escaped(x.headline)}</span>
  </summary>
  <div class="brief-body">
    <div class="brief-data">
      <div class="brief-focus"><span>${escaped(x.type)}</span>${noteLabel(x.focus)}</div>
      <h3>${escaped(x.summary)}</h3>
      ${i === 0 ? scoreGraph : ""}
      ${table(x.head, x.rows, x.note)}
    </div>
    <div class="brief-proof">
      <p class="brief-status">${escaped(x.journal)} · ${escaped(x.date)} · ${escaped(x.review==="Publisher confirmed"?"Peer review confirmed by publisher":x.review)}</p>
      ${x.versionNote ? `<p class="version-note">${escaped(x.versionNote)}</p>` : ""}
      ${checkList(x)}
    </div>
    ${reviewerPrompt(x)}
    <div class="brief-ref">
      <div class="brief-source">${external(x.title, x.url)}</div>
      <div class="source-links">${sourceList(x)}<a class="permalink" href="#${x.id}">Link to this check${icon("right")}</a></div>
    </div>
  </div>
</details>`).join("");

function setScore(which) {
  $$(".score-buttons button").forEach((b, i) =>
    b.setAttribute("aria-pressed", String(i === which)));
  $$(".score-row").forEach((row, i) => {
    const value = briefs[0].rows[which + 1][i + 1];
    row.querySelector("strong").textContent = "p = " + value;
    row.querySelector("i").style.width = (Number(value) / 0.4 * 100) + "%";
  });
}
$$(".score-buttons button").forEach((b,i) => b.onclick = () => setScore(i));
setScore(0);
function openStudy() {
  const selected = document.getElementById(location.hash.slice(1));
  if (selected?.matches("details")) {
    selected.open = true;
    requestAnimationFrame(() => selected.scrollIntoView({behavior:"instant"}));
  }
}
addEventListener("hashchange", openStudy);
document.addEventListener("click", event => {
  const link = event.target.closest('a[href^="#"]');
  if (link && link.hash === location.hash) openStudy();
});
openStudy();
$("#reviews").insertAdjacentHTML("beforeend", briefs.map(p => {
  const confirmed = p.review === reviews[1];
  return `<tr><th scope="row">${external(p.name, p.url)}</th><td>${escaped(p.journal)}</td>
    <td>${escaped(p.date)}</td><td><span class="status status${confirmed ? 1 : 2}">
    ${icon(confirmed ? "confirm" : "policy")}${external(p.review, p.url)}</span></td></tr>`;
}).join(""));


const mast = $("#mast"),
  nav = $("#nav"),
  menu = $("#menu");
function setMenu(on) {
  nav.classList.toggle("open", on);
  menu.setAttribute("aria-expanded", on);
  menu.innerHTML = icon(on ? "close" : "menu");
}
menu.onclick = (e) => {
  setMenu(!nav.classList.contains("open"));
  if (nav.classList.contains("open")) {
    nav.scrollTop = 0;
    if (!e.detail) nav.querySelector("a:not([hidden])").focus({preventScroll:true});
  }
};
document.addEventListener("focusin", e => {
  if (nav.classList.contains("open") && !nav.contains(e.target) && e.target !== menu)
    setMenu(false);
});
matchMedia("(max-width: 900px)").addEventListener("change", () => setMenu(false));
document.addEventListener("click", (e) => {
  if (!e.composedPath().includes(menu) && nav.classList.contains("open"))
    setMenu(false);
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && nav.classList.contains("open")) {
    setMenu(false);
    menu.focus();
  }
});
function syncNav() {
  const anchors = $$("#nav a").filter(link=>!link.hidden);
  const atBottom =
    window.innerHeight + window.scrollY >=
    document.documentElement.scrollHeight - 4;
  const current = atBottom
    ? anchors.at(-1)
    : anchors
        .filter(
          (link) =>
            // On desktop, Coverage starts just below the Library heading.
            $(link.hash).getBoundingClientRect().top <= mast.offsetHeight + (link.hash === "#coverage" ? 24 : 100),
        )
        .at(-1) || anchors[0];
  anchors.forEach((el) => {
    if (el === current) el.setAttribute("aria-current", "location");
    else el.removeAttribute("aria-current");
  });
}
addEventListener("scroll", syncNav, { passive: true });
addEventListener("resize", syncNav);
syncNav();
const root = document.documentElement;
const btn = $("#motion"),
  printArt = $(".print"),
  glass = $("#loupe");
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
let paused = false;
function motion(off) {
  paused = off;
  root.classList.toggle("still", off);
  root.classList.toggle("motion", !off);
  btn.title = off ? "Play motion" : "Pause motion";
  btn.setAttribute("aria-label", btn.title);
  btn.innerHTML = icon(off ? "play" : "pause");
  printArt.classList.remove("inspecting");
}
motion(reduced.matches);
btn.onclick = () => motion(!paused);
reduced.onchange = (e) => motion(e.matches);
function inspect(e) {
  if (paused || e.pointerType !== "mouse") return;
  const box = printArt.getBoundingClientRect();
  const x = e.clientX - box.left,
    y = e.clientY - box.top,
    rad = glass.offsetWidth / 2;
  const zoom = 1.8;
  glass.style.backgroundSize = `${box.width * zoom}px ${box.height * zoom}px`;
  glass.style.backgroundPosition = `${rad - x * zoom}px ${rad - y * zoom}px`;
  glass.style.transform = `translate3d(${x - rad}px,${y - rad}px,0)`;
  printArt.classList.add("inspecting");
}
printArt.onpointermove = inspect;
printArt.onpointerleave = () => printArt.classList.remove("inspecting");

const rows = r.table5;
$("#lines").innerHTML = rows
  .map(
    (row, i) =>
      `<div class="tail-row"><span>${row.label.replace(",", " by")}</span><div class="rail" aria-hidden="true"><div class="wash"></div><div class="point"></div></div><strong></strong></div>`,
  )
  .join("");
function changeTail(upper) {
  $("#printed").setAttribute("aria-pressed", !upper);
  $("#upper").setAttribute("aria-pressed", upper);
  $$(".tail-row").forEach((element, i) => {
    const value = upper ? rows[i].upper : rows[i].printed;
    element.style.setProperty("--x", value * 100 + "%");
    element.classList.toggle("sig", value < 0.05);
    element.querySelector("strong").textContent = value.toFixed(upper ? 5 : 3);
  });
}
$("#printed").onclick = () => changeTail(false);
$("#upper").onclick = () => changeTail(true);
changeTail(false);
const revealChart = new IntersectionObserver(
  ([entry], observer) => {
    if (entry.isIntersecting) {
      $("#plot").classList.remove("waiting");
      observer.disconnect();
    }
  },
  { threshold: 0.15 },
);
if (!paused) {
  $("#plot").classList.add("waiting");
  revealChart.observe($("#plot"));
}
