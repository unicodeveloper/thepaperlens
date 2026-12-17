# Repeating the citation checks

The [review](REPORT.md) and [register](register.csv) are dated 17 December 2026. Each ID uses the paper letter in the review and its bibliography number. PDF pages count the cover as page 1. The letter N refers to NaijaFacts v3. Two caesarean reports are counted separately. University affiliations come from the publications. They do not establish personal nationality, seniority, submission history or responsibility for any particular detail.

## Reading a row

The 409 items are entries, including repeats. The 695 detected reference-to-passage links include individual items expanded from ranges. One sentence can account for many links. In particular, the genetics paper has a large background group on page 3. We did not treat membership in a group as proof of individual support. L7 is in the bibliography but a matching in-text mention was not located. Some captions, references with PDF line breaks, grouped citations or numbers in parentheses can elude automated parsing or create extra matches. Check the linked PDF when in doubt.

* Printed references are normalised transcriptions. Line breaks, broken URLs, spacing, hyphens and case can differ. DOI checks concern the extracted identifier. The printed PDF takes precedence.
* Record located means an index returned the identifier and we screened the title. A title or identifier match cannot confirm a quotation or an estimate. Printed DOI has priority over PMID in the lead field. A failed DOI may still have a matching record under a PMID. The extra link can be a candidate, a source PDF or a notice. When only a secondary index or search lead was available it is not evidence of full-text review.
* Different work means a positive conflict in the registered title and bibliographic details. Did not resolve means Handle returned code 100 during this check. It does not date the problem, identify its cause or prove that the work never existed. The same B5 and C1 identifier is counted once in the distinct count. Absence of an extracted DOI is neutral.
* “Screened” is the limit of review for 278 entries. Of 131 notes, some cover the same group or repeat. The four review labels describe a specific calculation, conflict, uncertainty or unresolved question. “Supported detail”, “Context only” and “Notice on cited source” describe evidence or scope in this register. They are not additional grades. A notice in a bibliography is not automatically a notice about the paper citing it. Read the timeline and the notice itself.
* We used Crossref, PubMed, Europe PMC, OpenAlex, the DOI Handle service, title and publisher lookups, public organisational records and selected available full texts. We prioritised low title matches, notices, specific numbers, named comparisons, methods and material claims. For titles absent from the printed DOI metadata we searched authors, titles, volumes, pagination and alternatives. A similar title alone was insufficient. A title score uses normalised six-character strings to prioritise candidates. This cannot establish meaning.
* For 301 rows we could compare vocabulary from the citation context with that of a closely matched indexed abstract. The optional overlap column counts distinct non-excluded English words of six or more letters at each detected mention. Context windows are truncated, grouping and synonym use affect this, and zero overlap is not a finding. The register contains no abstract corpus. An individual note may rely on a full text, a source table, a bibliographic record, an abstract or an organisational page. No semantic assurance follows for other passages.
* The [document log](checks.json) records selected IDs, URLs, retrieval status, hashes when obtained and dated Handle results. A fetched file can be an index or access screen. [Valyu discovery](valyu.json) preserves queries and lead URLs with query strings removed. Use the register for stable source links. Searches also covered alternative spellings, updates, PubPeer and selected journal pages. Earlier checks are linked in the report. No systematic search can exclude every earlier discussion or later correction.
* For T15 see the [reference](https://pmc.ncbi.nlm.nih.gov/articles/PMC6050647/), [paper](https://journals.plos.org/mentalhealth/article?id=10.1371/journal.pmen.0000636), [S3 protocol](https://journals.plos.org/mentalhealth/article/file?type=supplementary&id=info:doi/10.1371/journal.pmen.0000636.s003) and [S1 data dictionary source](https://journals.plos.org/mentalhealth/article/file?type=supplementary&id=info:doi/10.1371/journal.pmen.0000636.s001). An unlabelled field or different analysis file remains possible. No individual observations were exported.

## Commands from the project root

Use Python with the top-level requirements, curl and Poppler. The first check runs offline on the distributed files. Save the original package before refreshing. Run in a fresh directory to avoid reusing cached responses.

```sh
python citations/verify.py
python citations/fetch.py
python citations/extract.py
python citations/contexts.py
python citations/lookup.py crossref bibliography epmc
python citations/more.py oa ncbi
python citations/extra.py
python citations/records.py
python citations/documents.py
python citations/checks.py handles docs alts
python citations/pmc.py
python citations/register.py
PYTHONPATH=scripts python -c 'from fetch import get; print(get("tb.docx")); print(get("tb.sav"))'
python citations/verify.py --sources
```

The fetcher verifies the eleven PDF hashes in the two source manifests. The metadata steps use public indexes and cache locally under work. A refreshed index may differ, return rate limits or fail. Do not interpret failed retrieval as a new discrepancy. Review record conflicts before changing assertions. The individual decisions live in assessment.py. They require reading and are not generated from a threshold. The final optional test verifies selected text anchors and reads only metadata from the public TB data file. Files are data only. No downloaded research code or macros are run.

The Valyu calls were separate discovery searches. To repeat, submit each saved args object to [Valyu Search](https://docs.valyu.ai/api-reference/endpoint/search) with your own credentials. This is optional and can incur usage charges. Rankings and URLs can change. The website's live checks use different, more limited rules than this dated review.
