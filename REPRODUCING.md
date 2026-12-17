# The Paper Lens · Reproduce the audit

[Review notes](REVIEW-NOTES.md) · [Clinical trials](REPORT.md) · [Other studies](expansion/REPORT.md) · [Citation report](citations/REPORT.md) · [Full repository](https://github.com/unicodeveloper/thepaperlens)

This guide covers the calculations and public records behind the 17 December 2026 review. It works from a repository checkout or an extracted audit ZIP. The website build and tests require the [full repository](https://github.com/unicodeveloper/thepaperlens).

| Question | Start here |
| --- | --- |
| Can I repeat a calculation without downloading study data? | [Use the printed counts](#verify-the-archived-results) |
| Does the result agree with the public supplement? | [Check the clinical trial files](#recalculate-from-the-trial-files) |
| How were the other five studies checked? | [Repeat the additional analyses](expansion/README.md) |
| Can I trace a reference back to the page that cites it? | [Read the citation register](citations/register.csv) and [repeat the checks](citations/README.md) |
| How were candidate papers found? | [Inspect the discovery searches](#repeat-valyu-searches) |
| Where do the 29 additional country collections come from? | [Check the international catalogue](#international-catalogue) |
| Can I run the site locally? | [Build and test the website](#build-and-test-the-website) |

## Set up Python

Run the commands from the directory containing `requirements.txt`. The examples use a Unix shell and Python 3.11. Keep Python assertions enabled. The verification scripts use them to detect differences.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

The aggregate results and bibliographic records are included. Participant-level files are excluded. Steps that retrieve public study supplements write to `work/`. Keep this directory private. Treat downloads as data and leave macros, scripts and notebook code from external sources unexecuted.

## Verify the archived results

After setup, these checks run offline without an API key.

```sh
.venv/bin/python citations/verify.py
.venv/bin/python scripts/reproduce.py --paper-only
```

The first command checks the citation totals, duplicate identifiers and CSV–JSON agreement. It verifies the structure of the links without opening them. The second command prints results calculated from [Table 5](evidence/table5.json) and summaries transcribed in [reproduce.py](scripts/reproduce.py).

For a worked example, compare the `Gel, age` row against the [dental trial analysis](REPORT.md#checking-which-tail-of-the-distribution-table-5-uses). The printed *p*-value of 0.994 matches the rounded lower-tail probability. The conventional upper-tail probability is approximately 0.005863. The exact two-sided calculation gives approximately 0.008792.

The four Table 5 comparisons use 2 × 3 tables. Each input contains the comparison name, category counts, printed likelihood-ratio statistic and printed *p*-value. The sex rows run female then male, and the age rows run under ten then ten or older. The behaviour categories retain their printed order. The exact tests sum the multivariate hypergeometric probabilities of all tables with the same margins that are no more likely than the observed table. Reconstructing these figures leaves the separate question of whether the counts agree with the workbook.

## Recalculate from the trial files

This step requires `curl` and internet access. The [source manifest](evidence/sources.json) records the original URLs, byte counts and SHA-256 hashes.

```sh
.venv/bin/python scripts/fetch.py
.venv/bin/python scripts/reproduce.py > work/recomputed.json
.venv/bin/python scripts/verify.py
.venv/bin/python scripts/second_pass.py > work/second-pass.json
diff -u evidence/second-pass.json work/second-pass.json
```

1. The [fetcher](scripts/fetch.py) retrieves nine pinned public sources, including the XLSX and SAV supplements. It checks each file before saving it. Stop if a file is unavailable or its hash has changed. Check whether the publisher has issued a new version before updating any expected hash.
2. The [verification script](scripts/verify.py) checks all four Table 5 transcriptions against Europe PMC XML and recomputes the aggregate results. Compare the output with [results.json](evidence/results.json).
3. The [second implementation](scripts/second_pass.py) repeats the central comparisons using the same public inputs. Compare it with the [saved second pass](evidence/second-pass.json). Small platform differences can affect the last decimal places. Check any difference against the [revision record](RECHECK.md).

The optional `scripts/fetch.py --all` also requests supporting papers and mutable HTML records. A different HTML hash can reflect a change to page layout. [inspect_docs.py](scripts/inspect_docs.py) reads document XML from downloaded Word files.

### Reading the output

- **Dental trial** · Rows in the joint matrix correspond to gel ratings. Columns correspond to drilling ratings. Both use the order 2, 3, 4.
- **Tuberculosis trial** · The arm order is control then intervention. The outcome order is completed or cured, lost or died, then transferred.
- **Post-hoc comparisons** · The *p*-values follow the order 1–2, 1–3, 2–3 and use the common ANOVA residual mean square.

The inferred 30 dental pairs, the one-digit sensitivity check and the tuberculosis carry-forward analysis are reconstructions. The scripts leave the original source files unchanged. Both implementations belong to the same project. This review has not undergone external peer review.

## Repeat Valyu searches

The archived [discovery log](evidence/valyu.json) records the 14 initial Valyu searches. Separate logs hold five [follow-up searches](evidence/valyu-followup.json) and five [correction searches](evidence/valyu-recheck.json). View the stored queries and result counts without sending a request.

```sh
.venv/bin/python scripts/valyu.py
.venv/bin/python scripts/valyu.py --followup
.venv/bin/python scripts/valyu.py --recheck
```

**Fresh searches require a [Valyu API key](https://platform.valyu.ai/) and may incur charges.** The [replay script](scripts/valyu.py) reads `VALYU_API_KEY` from its environment and submits each query in the selected log to [Valyu Search](https://docs.valyu.ai/api-reference/endpoint/search). The original run used the connected Valyu service. Search rankings and index coverage can change.

The optional Bash example below prompts for a key without displaying it or putting the key in shell history. It runs the 14 initial queries. Add `--followup` or `--recheck` alongside `--live` to select one of the other logs. Skip this block to avoid live requests.

```bash
(
  set +x
  read -r -s -p "Valyu API key " VALYU_API_KEY
  printf '\n'
  test -n "$VALYU_API_KEY" || exit 1
  export VALYU_API_KEY
  .venv/bin/python scripts/valyu.py --live
)
```

Do not put the key in a file in the repository or any client-side code. Running these discovery searches is separate from enabling the live website. See the [deployment guide](https://github.com/unicodeveloper/thepaperlens/blob/main/DEPLOY.md) for the encrypted Cloudflare Pages secret, D1 binding and hostname checks.

### Check the broader search

The [Europe PMC screen](evidence/screen.csv) includes the dated selection flag. The [prior discussion searches](evidence/prior-search.json) and [notice snapshot](evidence/notices.json) record other searches, Crossref metadata and selected journal comment counts. These sources overlap.

```sh
.venv/bin/python scripts/discovery.py
.venv/bin/python scripts/links.py
```

These commands require internet access. They retrieve Europe PMC metadata and scan a fixed set of 35 open articles for links to code, data and supplements. The scan saves availability text under `work/`. Determining eligibility still requires reading the paper. The [additional discovery notes](expansion/DISCOVERY.md) describe the selection of studies beyond clinical trials.

## Recheck the article claims

Use `curl` and Poppler’s `pdftotext`. Keep the saved evidence and fresh responses separate.

```sh
mkdir -p work
.venv/bin/python scripts/check_sources.py > work/rechecked.json
.venv/bin/python scripts/check_pdfs.py > work/pdf-checks-latest.json
.venv/bin/python scripts/refresh_notices.py > work/notices-latest.json
```

| Saved output | What to compare |
| --- | --- |
| [Claim checks](evidence/claim-checks.json) | 59 text anchors in 24 public resources, including journal policies, citation records and 11 review documents. |
| [PDF checks](evidence/pdf-checks.json) | Hashes for six trial papers and 41 page-specific text matches. The script fetches missing PDFs. |
| [Updated notices](evidence/notice-recheck.json) | Crossref updates and PLOS counters. Check for retrieval errors and confirm the date of each notice. |

Read the linked passages and inspect table units, footnotes, figures, outcome definitions and populations. Text matches help locate material. They cannot establish how to interpret it. A retrieval error can also reflect a network problem or a changed webpage.

## International catalogue

The [country list](evidence/regions.json) contains 30 collections. Nigeria opens the 11 detailed reviews. The remaining 29 countries each start with 12 records from [OpenAlex](https://openalex.org/) and [Crossref](https://www.crossref.org/). Those 348 entries are bibliographic selections. No finding, grade or peer-review status follows from inclusion.

For the subsequent audit, see the [international report](international/REPORT.md), [all paper records](international/PAPERS.md) and [reproduction instructions](international/README.md). These include the source version, limits on peer-review verification and a separate citation ledger.

### Verify the snapshot offline

```sh
.venv/bin/python scripts/catalogue.py
.venv/bin/python international/verify.py
```

This checks [the saved papers](evidence/catalogue.json) against the [institution directory](evidence/international-education.json), date range, country codes and unique DOIs. It does not contact publishers. Each record gives the OpenAlex work URL, DOI, dates, authors and [ROR](https://ror.org/) identifiers. Follow the work URL or look up the DOI in Crossref to inspect its source. For example, compare the [Ghana collection](https://thepaperlens.pages.dev/?country=GH#library) with [one paper’s Crossref deposit](https://api.crossref.org/works/10.3389/feduc.2026.1869961).

### Repeat the selection online

Run this in a **fresh checkout** to regenerate the catalogue. It makes hundreds of public API requests and replaces the saved international files. It reuses any responses under `work/atlas/`. Index updates, rate limits, changes to institution records and citation ranks can affect the results.

```sh
.venv/bin/python scripts/catalogue.py --fetch --institutions --build
```

1. The [selection script](scripts/catalogue.py) requests up to three pages of 70 highly cited records per country. OpenAlex must index each as open access, English, an article or review with a DOI and fewer than 12 authors, with no retraction flag. It must list a journal, a primary topic and at least three linked references. Title and DOI filters skip likely notices, protocols and older deposits.
2. The first author must have a listed education institution in that country with a ROR identifier. The script must also find the normalised institution name in the same author’s raw affiliation strings. It applies the same rule to other affiliations shown on the card. Abbreviations, translations and name changes can leave institutions out. A paper can count for several institutions in the same country.
3. The script checks Crossref for a matching journal article DOI, at least 94% normalised title similarity and no recorded update relationship. Both the DOI creation date and the earliest available publication date must fall between 17 December 2025 and 17 December 2026 inclusive. The OpenAlex date must agree at the available precision. For 25 month-only records, OpenAlex supplies the day. The script rejects month-only matches in the boundary months. A newer block of OpenAlex identifiers (at least 4,400,000,000) further reduces older records with recent DOI deposits. An identifier alone cannot establish a publication date.
4. Selection favours a mix of fields, first institutions and publication types, breaking ties by recency and title length. Each DOI appears once across the 29 samples. Charts count the selected records only. The process favours well-indexed and cited publications, so these samples cannot support comparisons of countries or institutions.

Live search uses the selected country and accepts any matching education affiliation in the index or the saved catalogue. It can surface papers outside the sample. A missing DOI, country or affiliation can prevent a match. When live indexes miss a saved international DOI, the site checks any abstract and references in its Crossref deposit. See the [deployment guide](https://github.com/unicodeveloper/thepaperlens/blob/main/DEPLOY.md) for the limits.

## Build and test the website

This section requires a full source checkout. If you downloaded the audit ZIP, first obtain the [repository](https://github.com/unicodeveloper/thepaperlens) and set up the Python environment there.

```sh
.venv/bin/python scripts/build_site.py
```

The [builder](scripts/build_site.py) combines the [trial catalogue](evidence/studies.json), [additional studies](expansion/studies.json), [labels](evidence/labels.json) and aggregate results. It calculates the illustrative 90% interval for the labour trial, regenerates the review notes and builds the downloadable archives. Open `ThePaperLens.html` for the self-contained offline site. Local search covers the selected country’s collection.

The optional website tests require Node 24, Playwright Core and Chrome. If Chrome is outside its default macOS location, set `CHROME_BIN` to the browser executable.

```sh
npm install --prefix work/testing --ignore-scripts --no-save playwright-core@1.66.0
export PLAYWRIGHT_MODULE="$PWD/work/testing/node_modules/playwright-core"
node scripts/test-worker.mjs
node scripts/test-library.cjs
node scripts/test-countries.cjs
node scripts/test-site.cjs
node scripts/test-mobile.cjs
```

The tests use fixtures and simulated search responses. They check request limits, filters, review controls, GitHub links, motion settings and the downloaded ZIP across multiple viewport widths. No live Valyu key is needed. The [mobile test report](https://github.com/unicodeveloper/thepaperlens/blob/main/MOBILE.md) includes instructions for WebKit, Firefox and axe accessibility checks.
