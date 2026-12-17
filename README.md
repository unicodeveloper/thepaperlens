<h1 align="center">
  <img src="assets/lens.svg" width="34" alt="" />&nbsp;The Paper Lens
</h1>

<p align="center">
  <strong>A closer look at research across 30 countries</strong><br />
  Trace a claim to its source, repeat a calculation and see which questions remain open.
</p>

<p align="center">
  <strong><a href="https://the-paper-lens.pages.dev/">Open The Paper Lens ↗</a></strong>
  &nbsp; · &nbsp; <a href="REVIEW-NOTES.md">Read the reviews</a>
  &nbsp; · &nbsp; <a href="REPRODUCING.md">Reproduce the audit</a>
  &nbsp; · &nbsp; <a href="https://the-paper-lens.pages.dev/the-paper-lens-audit.zip">Download the audit ZIP</a>
</p>

<p align="center">
  <a href="https://the-paper-lens.pages.dev/"><img src="docs/media/the-paper-lens.png" width="77%" alt="The Paper Lens on desktop, showing paper search and the reviewed library" /></a>
  <a href="https://the-paper-lens.pages.dev/"><img src="docs/media/mobile.png" width="21%" alt="The Paper Lens on a phone with the searchable country menu open" /></a>
</p>

<p align="center">
  <strong>30 countries</strong> &nbsp; · &nbsp; <strong>348 papers screened internationally</strong> &nbsp; · &nbsp; <strong>11 detailed reviews</strong> &nbsp; · &nbsp; <strong>41,178 international reference entries</strong>
</p>

## Start with a country

Click **Nigerian** in the headline to choose another country. The library, university filters, charts and live search follow your selection. Share a collection by copying its URL.

<p align="center">
  <a href="https://the-paper-lens.pages.dev/#library">Nigeria</a> &nbsp; · &nbsp;
  <a href="https://the-paper-lens.pages.dev/?country=GH#library">Ghana</a> &nbsp; · &nbsp;
  <a href="https://the-paper-lens.pages.dev/?country=KE#library">Kenya</a> &nbsp; · &nbsp;
  <a href="https://the-paper-lens.pages.dev/?country=IN#library">India</a> &nbsp; · &nbsp;
  <a href="https://the-paper-lens.pages.dev/?country=BR#library">Brazil</a> &nbsp; · &nbsp;
  <a href="https://the-paper-lens.pages.dev/?country=GB#library">United Kingdom</a>
</p>

[**Nigeria**](https://the-paper-lens.pages.dev/) opens 11 detailed reviews across 20 universities and 7 fields. **Each of the other 29 countries** opens 12 papers selected by first-author affiliation. Open **Read audit notes** or **See checks and sources** to inspect the version, calculations, citations and evidence of peer review. [How we selected the papers](REPRODUCING.md#international-catalogue).

<details>
<summary><strong>Watch how to find papers from the University of Ghana</strong></summary>

![Switching from Nigeria to Ghana, opening the library, then choosing the University of Ghana to show two papers](docs/media/countries.gif)

</details>

## What the international checks found

We obtained text beyond the abstract for **310 of 348 papers**. The other 38 had abstracts only. We traced **18 printed DOIs in 14 papers** to different works. The [page-by-page comparisons](international/LINKS.md) link the printed bibliography to the records and, where available, a possible title match.

| Open an audit | What to check |
| --- | --- |
| [Japan · Agent READMEs](https://the-paper-lens.pages.dev/?country=JP&paper=JP02) | Three medians and three effect sizes reproduce from the public CSVs. One p-value needs clarification in the linked manuscript. |
| [Uganda · Health worker interviews](https://the-paper-lens.pages.dev/?country=UG&paper=UG06) | Do the reported percentages match the two counts out of 36? |
| [Germany · Medical imaging](https://the-paper-lens.pages.dev/?country=DE&paper=DE11) | Which DOI takes a reader to the study named in the reference? |

[**Read the international report**](international/REPORT.md) · [All 348 records](international/PAPERS.md) · [Run the checks](international/README.md)

## Find a paper

Try `10.1371/journal.pone.0347554` in the [live search](https://the-paper-lens.pages.dev/), or type a title or author name. Typing searches the selected collection locally. Press **Search** to look beyond it with [Valyu](https://www.valyu.ai/).

The first check compares available counts and percentages, looks for repeated DOIs and checks reference titles and publication notices against Crossref and OpenAlex. Choose **Run live check** on an international record to run the same check by DOI. Results show how much material was available. Searches never add papers or findings to the public collection.

## Follow a citation

In the [library](https://the-paper-lens.pages.dev/#library), choose **University**, **Field** or **Category** and select a bar. Open a paper’s references to compare the passage, the bibliography entry and the source it points to.

![Filtering the library by university and opening a paper’s citation notes](docs/media/explore.gif)

**What did 83% measure?** On page 9, the [student survey](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0347554) uses the figure for medication use. In [reference 24](https://oarjbp.com/sites/default/files/OARJBP-2022-0045.pdf#page=6), it describes students who tested positive for malaria during exams. The comparison needs a second look. The survey’s own measurements are a separate question.

The [Nigerian citation register](citations/register.csv) covers all 409 entries, including repeats. We wrote [individual notes](citations/REPORT.md) for 131. The remaining 278 have screening records only. A matching DOI alone cannot establish that a source supports a claim.

## Repeat a calculation

Open [Clinical trials](https://the-paper-lens.pages.dev/#findings), switch between **Chart** and **Table**, then choose **Read full analysis** to see the evidence and the question for reviewers.

![Switching a clinical trial from chart to table and opening the detailed review](docs/media/review.gif)

In the [Kano dental trial](https://doi.org/10.1371/journal.pone.0339771.t005), all four test statistics in Table 5 reproduce from the published counts. The reported *p*-values match the probability **below** each statistic. The usual test uses the probability **above** it.

| Gel treatment, grouped by age | Probability |
| --- | ---: |
| Printed *p*-value | 0.994 |
| Recalculated lower tail | 0.994137 |
| Recalculated upper tail | 0.005863 |

That choice changes how this exploratory comparison reads. The paper alone cannot tell us how the values were produced. [Inspect the counts and sensitivity checks](REPORT.md#checking-which-tail-of-the-distribution-table-5-uses) or [run the calculation](#quick-start).

## Read the labels

Each label applies to one calculation, passage or citation. The Paper Lens gives no grades to papers, people or institutions.

| Label | What it tells you |
| --- | --- |
| **Reproduced** | Repeating the calculation or count gave the reported result. |
| **Clarification needed** | Several explanations fit. A definition, scoring rule or version could resolve the question. |
| **Correction suggested** | A specific detail conflicts with the evidence. The suggestion carries no official editorial status. |
| **Could not verify** | The available public material could not settle the question. |

[Peer-review evidence](https://the-paper-lens.pages.dev/#peer-review) is recorded separately for the Nigerian reviews and on [each international record](international/PAPERS.md). The Paper Lens itself has not undergone external peer review.

## Requirements

| What you want to do | What you need |
| --- | --- |
| Browse the hosted site | A browser. Visitors use the site’s search allowance. |
| Rebuild the offline site and repeat the printed calculations | Python 3.11 and [the pinned packages](requirements.txt). No API key required. |
| Recheck the original public files | `curl`, internet access and Poppler’s `pdftotext` for PDF checks. |
| Run your own live paper search or repeat Valyu queries | **A [Valyu API key](https://platform.valyu.ai/)** stored as `VALYU_API_KEY`. The live website also uses Cloudflare Pages and D1. |

### Quick start

```sh
git clone https://github.com/unicodeveloper/the-paper-lens.git
cd the-paper-lens
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python citations/verify.py
.venv/bin/python scripts/catalogue.py
.venv/bin/python international/verify.py
.venv/bin/python scripts/reproduce.py --paper-only
.venv/bin/python scripts/build_site.py
```

Open **`The-Paper-Lens.html`** in your browser. It contains all 30 collections, the charts and the Nigerian citation register. To find the example above, look for `Gel, age` under `table5` in the calculation output.

### Live search with Valyu

The [search worker](worker.mjs) calls the [Valyu Search API](https://docs.valyu.ai/api-reference/endpoint/search). For your own deployment, store `VALYU_API_KEY` as an encrypted Pages secret. Keep it out of the browser, source files and Git history. Follow the [deployment guide](DEPLOY.md) for the hostname checks and usage limits.

To inspect the saved searches, run `.venv/bin/python scripts/valyu.py`. To send fresh queries, follow the [Valyu replay instructions](REPRODUCING.md#repeat-valyu-searches). Live requests may incur charges.

## Inside the collection

The collection covers **17 December 2025 to 17 December 2026**. Each paper in the Nigerian review has at least one Nigerian university affiliation. Multiple universities can share a paper. These counts describe a selected collection. An affiliation alone cannot establish nationality or who submitted the manuscript.

- **[Clinical trials](REPORT.md)** · Six papers from five trials, with [claim checks](CLAIMS.md) and a [record of revisions](RECHECK.md).
- **[Beyond clinical trials](expansion/REPORT.md)** · A student survey, environmental screening, a Parkinson’s prevalence study, parasite genetics and the NaijaFacts benchmark.
- **[International catalogue](evidence/catalogue.json)** · The additional papers, with DOI, institution and OpenAlex links. [Repeat the selection](scripts/catalogue.py).
- **[Reproduction guide](REPRODUCING.md)** · Data sources, file hashes, repeat calculations and tests.
- **[Citation methods](citations/README.md)** · How we traced in-text citations, checked identifiers and recorded uncertainty.

<details>
<summary>Artwork and licences</summary>

The walkthroughs use screenshots of The Paper Lens with a pointer added to show each click. The [microscope illustration](assets/artwork.md) was created for The Paper Lens. Font licences accompany the [font files](assets/fonts/). The GitHub mark comes from [Primer Octicons](https://github.com/primer/octicons/blob/main/icons/mark-github-24.svg) under its [own licence](assets/github-license.txt).

</details>
