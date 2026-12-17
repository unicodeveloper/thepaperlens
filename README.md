# Trial Lens

[Explore Trial Lens](https://trial-lens.pages.dev/) · [Review notes](REVIEW-NOTES.md) · [Numerical checks](REPORT.md) · [Citation register](citations/register.csv)

Trial Lens helps readers check specific claims in 11 papers with Nigerian university affiliations. The collection covers six papers from five clinical trials and five other studies. Each review links the relevant paper, shows the calculation or source comparison, and explains what evidence could settle an open question.

The [citation report](citations/REPORT.md) describes the screening of 409 entries. Of those, 131 have individual notes. The automated search results stay separate from the reviewed collection. Affiliation does not establish nationality or who submitted a manuscript. This independent review has not undergone peer review.

## Quick start

Use Python 3.11 at the repository root. These checks need no API credentials or participant records. The first two commands obtain the code. Skip them if you already have a checkout.

```sh
git clone https://github.com/unicodeveloper/trial-lens.git
cd trial-lens
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python citations/verify.py
.venv/bin/python scripts/reproduce.py --paper-only
.venv/bin/python scripts/build_site.py
```

Open the generated `Trial-Lens.html` in a browser. It includes the reviewed papers, charts and reference register. [The live site](https://trial-lens.pages.dev/) supports additional Valyu searches. The code for that service is in [worker.mjs](worker.mjs). See [deployment instructions](DEPLOY.md) for bindings, rate limits and test commands.

If you only want the reports and analysis scripts, the [offline audit ZIP](https://trial-lens.pages.dev/trial-audit.zip) omits the website source. Use the complete repository to rebuild the site.

## How to read the findings

Start with the [review notes](REVIEW-NOTES.md). This guide explains the four labels, distinguishes them from the five publication labels and lists questions for authors and reviewers. Each label describes a specific claim. No colour, symbol or label assigns a grade to a paper, person or university.

For the five studies beyond clinical trials, start with the [new audit](expansion/REPORT.md) and [reproduction guide](expansion/README.md). Together with the original trials, the project covers eleven selected papers with Nigerian academic affiliations. The main reports are separate to preserve the selection rules for each group.

## Clinical trials

The [peer-review and claim checks](CLAIMS.md) cover six papers from five trials. Public citations need internet access.

Start with [REPORT.md](REPORT.md). The entire package can be read offline. No participant-level files are bundled. [Results](evidence/results.json) are aggregate outputs, and [sources](evidence/sources.json) gives download URLs, byte counts and SHA-256 hashes. The audit used Python 3.11 on 17 December 2026. Commands below run from this directory and require curl. The public downloads are read as data only.

## Reproduce the numbers

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/reproduce.py --paper-only
.venv/bin/python scripts/fetch.py
.venv/bin/python scripts/reproduce.py > work/recomputed.json
.venv/bin/python scripts/verify.py
.venv/bin/python scripts/second_pass.py > work/second-pass.json
diff -u evidence/second-pass.json work/second-pass.json
```

The paper-only calculation uses [Table 5](evidence/table5.json) and printed summaries embedded in [reproduce.py](scripts/reproduce.py). It requires no study downloads. The four rows list the comparison, 2 × 3 counts, printed likelihood-ratio statistic and printed p. Sex rows use female then male. Age rows use under ten then ten and over. Behaviour categories follow the printed order. Exact tests sum the multivariate hypergeometric probabilities of all tables no more likely than the observed table. These tests address the printed counts independently of whether the spreadsheet matches.

The default [fetcher](scripts/fetch.py) retrieves nine pinned public sources into a local work directory, including the public XLSX and SAV supplements. It checks integrity before writing. [Verification](scripts/verify.py) checks the Table 5 transcription directly against Europe PMC XML and compares the complete calculated output with the saved results. Use standard Python without optimization so assertions run. A changed upstream file must be reviewed before replacing a hash. The optional `--all` flag also attempts supporting papers and mutable HTML records, which can change between requests. An HTML hash change by itself does not imply a substantive change. PDF text was inspected with pdftotext -layout. [DOCX extraction](scripts/inspect_docs.py) reads only document XML from downloaded Word files.

In the dental results, the joint matrix has gel ratings as rows and drilling ratings as columns in 2, 3, 4 order. For TB, arm order is control then intervention. Outcome order is completed/cured, lost/died, transferred. Post-hoc p-values are for groups 1–2, 1–3, 2–3 using the common ANOVA residual mean square. The inferred 30 dental pairs, one-digit sensitivity and the TB carry-forward analysis are explicit reconstructions. No source file is changed.

See [the revision record](RECHECK.md) for the second calculation and its limits. The [second script](scripts/second_pass.py) recalculates the key comparisons before checking them against the first pass. Tiny platform-dependent differences in the last decimal places may occur. Check any difference before accepting a new result.

## Repeat discovery if needed

[Valyu search log](evidence/valyu.json) stores the actual tool arguments, ranked titles and source lines. [Prior discussion searches](evidence/prior-search.json) store grouped web queries and result links. [Notices](evidence/notices.json) records public Crossref metadata and selected journal comment counts. [Screen](evidence/screen.csv) is the dated Europe PMC discovery snapshot with a manual selection flag. These sources overlap.

```sh
.venv/bin/python scripts/valyu.py
.venv/bin/python scripts/discovery.py
.venv/bin/python scripts/links.py
```

The first command lists saved counts offline. To submit new, potentially billable searches, the optional `scripts/valyu.py --live` uses VALYU_API_KEY from the environment and [Valyu Search](https://docs.valyu.ai/api-reference/endpoint/search). The original run used the connected Valyu service. A separate live REST replay was not performed. The last two commands retrieve search metadata and the fixed selection of 35 public articles. The scan flags selected link patterns in article XML and saves availability text under work. It cannot discover every archive or determine eligibility without reading the paper. Rankings and indexing change over time.

The package retains only aggregate findings and public bibliographic metadata. A fresh replay creates a local work directory containing study files. Keep it private and separate from any report copy.

## Recheck the article claims

```sh
.venv/bin/python scripts/valyu.py --followup
.venv/bin/python scripts/valyu.py --recheck
.venv/bin/python scripts/check_sources.py > rechecked.json
.venv/bin/python scripts/check_pdfs.py > pdf-checks-latest.json
.venv/bin/python scripts/refresh_notices.py > notices-latest.json
```

The first two commands read the five [follow-up searches](evidence/valyu-followup.json) and five [correction searches](evidence/valyu-recheck.json) offline. The third requires curl and Poppler's pdftotext. It checks 59 textual anchors in 24 public resources including the original article behind the mismatched DOI, individual publisher labels, policy pages and 11 open review documents. Compare with [the saved check log](evidence/claim-checks.json). It fails if an anchor is absent or a request fails. A dynamic page may have a different hash on each retrieval. Anchor matches aid verification and do not evaluate a claim automatically. Read the linked passages and compare the units, definitions, study populations and intervention details. The last command refreshes [Crossref updates and PLOS counters](evidence/notice-recheck.json). Check for retrieval errors in its output.

The fourth command uses curl and pdftotext to verify the six original PDF hashes and 41 page-specific text matches. See [the report of PDF checks](evidence/pdf-checks.json). It fetches the six public papers automatically if absent. A failure requires reviewing the source or the extraction. The checks do not interpret footnotes or read labels embedded in images. Those require visual inspection.

## Rebuild the findings and site

The [trial catalogue](evidence/studies.json) and [other studies](expansion/studies.json) supply the editorial text, publication titles, universities, questions and citations. The [label definitions](evidence/labels.json) are shared by the website and the downloaded notes. The [builder](scripts/build_site.py) combines them with the aggregate results, calculates the illustrative 90% interval for the labour trial and writes the review notes, companion report, JS data and audit ZIP. Run it from the project root. Run this in the full repository to produce the site archive, the standalone HTML, the generated data and the Pages worker.

```sh
.venv/bin/python scripts/build_site.py
```

The optional website tests use Node 24, Playwright Core and an installed Chrome. Set CHROME_BIN if Chrome is installed outside the default macOS path. After building, run the following commands.

```sh
npm install --prefix work/testing --ignore-scripts --no-save playwright-core@1.66.0
export PLAYWRIGHT_MODULE="$PWD/work/testing/node_modules/playwright-core"
node scripts/test-worker.mjs
node scripts/test-library.cjs
node scripts/test-site.cjs
```

The tests exercise the service with fixtures, simulate search results, check the GitHub links and controls at multiple viewport widths and compare the offline ZIP byte for byte. No trial analysis code from external sources is executed.

## Citation review and paper search

See the [citation report](citations/REPORT.md), [409-entry register](citations/register.csv) and [reproduction instructions](citations/README.md). The reviewed feed and charts count publications, including separate reports of one trial. The [deployment guide](https://github.com/unicodeveloper/trial-lens/blob/main/DEPLOY.md) covers the live search worker. The offline copy searches only reviewed publications.


## Assets

The [microscope artwork](assets/artwork.md) illustrates the project. Font licences are in [assets/fonts](assets/fonts/). The GitHub mark comes from [Primer Octicons](https://github.com/primer/octicons/blob/main/icons/mark-github-24.svg) and carries its own [licence](assets/github-license.txt).
