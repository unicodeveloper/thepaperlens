# Reproduce the international checks

[Report](REPORT.md) · [Paper register](PAPERS.md) · [18 printed links](LINKS.md) · [Website](https://the-paper-lens.pages.dev/)

Work from the repository root or the extracted evidence ZIP. Python 3.11, the pinned [requirements](../requirements.txt) and enabled assertions are needed. Poppler’s `pdftotext` is needed for PDF retrieval and comparison. Never run code or macros from a research download. The scripts read documents, notebook text and public aggregate or software-event data only.

## Check the released evidence

```sh
.venv/bin/python international/verify.py
.venv/bin/python international/discovery.py
.venv/bin/python international/pages.py
```

The first command checks all 348 DOI mappings against the [frozen catalogue](../evidence/catalogue.json), reconciles the reference rows and page notes, checks the numerical comparisons and repeats selected arithmetic using an independent implementation. The second summarises the [Valyu discovery log](valyu.json). The last rebuilds both Markdown registers. These commands need no API key or network.

```sh
.venv/bin/python international/verify.py --sources
.venv/bin/python international/recheck.py --sources
```

The first command re-fetches the 28 texts with selected notes, checks each SHA-256, verifies the printed title fragments and identifiers against PDF pages and displays the current Crossref target titles. It also recomputes the three rank tests independently. Add one or more IDs after `--sources` to limit retrieval. A changed file, a different PDF served to another client or a blocked request can interrupt this check. Inspect such differences before updating any record.

The second command is the small, focused check for JP02. It uses the three public software-event CSVs pinned in [intervals.json](intervals.json), Python’s standard library for the statistics and Requests for transport. It checks the U statistic using binary searches, averages ties, applies a tie-adjusted variance and continuity correction, and calculates the two-sided tail. To regenerate the comparison with pandas and SciPy, run `.venv/bin/python international/intervals.py` in a separate copy. This also checks the notebook hash and the presence of dummy and reload cells. No third-party notebook is run.

## What the records mean

- [audit.json](audit.json) has one key per journal DOI. The first two letters are the country code, followed by the ordinal within that saved selection. The source URL, version label, format and hash describe the actual evidence used. For abstracts the digest covers UTF-8 extracted text. For other documents it covers downloaded bytes. A PMC or repository copy may differ from the version of record. Where an arXiv version was visible we linked it. The date window applies to the journal record.
- The peer field distinguishes published reports, explicit labels, review acknowledgments, links to reviews, policy only and unverified. We checked the article, selected publisher pages and Crossref relations. Only 13 Crossref records had complete acceptance and online publication dates. All 13 were ordered as expected. No inference about review speed or quality follows.
- Each numerical array contains the PDF page or text block, type, input, printed value or interval, result and rounding compatibility. We looked for adjacent counts and percentages, explicit test statistics with degrees of freedom and p-values, and named estimates beside 95% intervals. We allowed half a last printed unit at each end of a rounding range, used two tails for t and correlation, and upper tails for F and chi-square. An interval check asks only whether the point estimate lies inside. A match can be a quoted result. Tables split across columns, images, weights, unequal denominators and different analysis sets need separate checks. We examined the seven nonmatching automatic comparisons after excluding two running headers.
- [references.csv](references.csv) uses deposit order. DOI fields are normalised to lowercase and omit tracking parameters. A position marked “text lead” counts unique strings within an extracted bibliography and may contain partial strings. “Alternative identifier” covers a dash change, decoding or removal of an apparent URL suffix. A failed lookup, Handle response 100 or a missing identifier cannot prove nonexistence. OpenAlex or Crossref coverage is counted per row, including repeats.
- For source-topic comparisons we used the deposited article title or unstructured citation and the title from OpenAlex or Crossref. Both needed at least four distinct qualifying words of length four or more after accent and case normalisation, URL removal from the cited string and stopword filtering. The [script](references.py) records the overlap. The 66 zero-overlap candidates were checked against additional metadata and available PDFs. Only published pages with the title and printed DOI, publisher attribution and a different target supported by both indexes are in [LINKS.md](LINKS.md). Translations such as entries in MX06, ambiguous columns and automatically added identifiers were excluded. Ten possible alternatives are search leads.
- For primary papers we checked all 348 Crossref and OpenAlex records, available [PubMed](https://pubmed.ncbi.nlm.nih.gov/) update links and the [Retraction Watch CSV](https://gitlab.com/crossref/retraction-watch-data) by original DOI. The snapshot SHA-256 was `9e63ffa897f3020e9e8181f870ec90431be7f75410ae2354d44204d8a0842b25`. We do not redistribute that dataset. For cited papers we followed up selected OpenAlex flags and Crossref information. A 0 in the index flag means no positive flag was collected and can include a missing record. The 41 displayed notice links were checked in both directions in Crossref and deduplicated within entry. Some notices postdate the citing article. The Crossref type can be generic, so inspect the linked title and publisher notice. This is incomplete coverage.
- [code.json](code.json) gives repositories, revisions, eligible counts, hashes and line matches. [repos.py](repos.py) prioritises analysis files below 1.25 MB and takes at most 80 per tree. Notebook lines refer to concatenated code-cell sources. The selection omits some languages, large files, binaries, private files and code in external deposits. A line match alone has no evidential status. We checked examples for the purpose of each random draw and whether downstream code actually connects it to a reported quantity.

## Discovery and refresh

The [saved Valyu requests](valyu.json) include all title queries and 27 retries. They preserve the exact search arguments, number of recorded leads and matched DOI, excluding unrelated results. Fifteen titles still returned an unavailable status. The combined workflow also uses public journal and index records. To run a fresh, potentially billable query, set `VALYU_API_KEY` in the process environment and run `.venv/bin/python international/discovery.py --live JP02`. Replace the ID with `all` for one new request per paper. Ranking and coverage can change.

Use a **separate checkout** for a new snapshot. These commands make many public requests, cache locally in `work/` and replace generated files. Respect provider terms and limits. The saved Valyu log is retained by default. The original catalogue already fixes selection. Re-running the selection can change IDs and invalidate the curated page notes.

```sh
.venv/bin/python international/sources.py deposits records references europe
.venv/bin/python international/texts.py
.venv/bin/python international/pubmed.py
.venv/bin/python international/versions.py
.venv/bin/python international/peer.py
.venv/bin/python international/calculations.py
.venv/bin/python international/followup.py watch notices extra handles
.venv/bin/python international/references.py extra
.venv/bin/python international/triage.py
.venv/bin/python international/alternatives.py
.venv/bin/python international/references.py
.venv/bin/python international/triage.py
.venv/bin/python international/build.py
.venv/bin/python international/pages.py
.venv/bin/python international/verify.py
```

A new [repository scan](repos.py) uses the current public HEAD and may change commit IDs. Keep the supplied code manifest for the dated calculation. The [editorial notes](notes.py) are tied to the original documents and should be checked against any changed version. The build deliberately stops for new primary notices, missing documents or changed page evidence. Verify changes to bibliographic matches, dates and labels before republishing. Do not distribute raw downloads, author contact details or credentials.
