# Reproduce the five additional studies

Read the [evidence report](REPORT.md) first. [Discovery](DISCOVERY.md) records the earlier selection. Its examples were chosen for access and testability before these calculations. The [Valyu catalogue and search arguments](valyu-catalogue.json), [follow-up searches](searches.json) and [metadata checks](versions.json) are dated snapshots. Ranking and coverage can change. Recalculation needs no Valyu account.

Use Python 3.11, curl and Poppler’s pdftotext. Start in the extracted archive root with the requirements file and expansion directory visible.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python expansion/audit.py --verify
.venv/bin/python expansion/verify.py
.venv/bin/python expansion/audit.py > work/recomputed-expansion.json
```

- [audit.py](audit.py) retrieves the 16 core items in [sources.json](sources.json) to a local work/papers directory and checks each SHA-256 before parsing. Use a private working folder. Public downloads include a deidentified survey file. The distribution includes aggregate checks only. No notebook code, workbook formulas or third-party research scripts run. To include both historical bioRxiv PDFs, run the first verification command again with --history. We verified both archived versions from their original downloads. A fresh request was rate limited (HTTP 429). The current journal article is in the standard calculation. Dynamic HTML and metadata outside this set are documentary links.
- Verification compares every field in [results.json](results.json) with the recalculation. Keep assertions enabled. If bytes change, review the new source before using it. Some preprint fonts cause PDF font warnings. The script separately verifies page anchors and counts. Text extraction may vary with Poppler. The file order in the country output follows PDF reading order.
- [verify.py](verify.py) repeats the main student comparisons using labelled fields, sums of squares, the incomplete beta function and direct integration. It recomputes age-standardised rates from a separate transcription and checks the sample spreadsheet through raw XML. The chemistry and benchmark checks use summary transcriptions and rounded aggregates. This is a second implementation by the same audit, not external peer review.
- Manually compare the plots on pages 14–16 of the Research Square PDF against their captions, check the linked sediment article at Table 3, and follow the version and publisher links in the report. The scripts check text anchors, not the interpretation of figures, identities of contributors, historical priority or existence of unlinked data. The site's five summaries use [studies.json](studies.json).

The [original trial instructions](../README.md) cover the other six papers.
