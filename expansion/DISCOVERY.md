# Nigerian research beyond clinical trials

Checked 17 December 2026. Discovery only. None of these examples has been selected on suspicion of error. This discovery snapshot predates the [completed checks](REPORT.md). The [catalogue](valyu-catalogue.json) and [follow-up searches](searches.json) record both stages. A later retry returned no matches for either finance collection. The HLS retry also failed.

## What the connected Valyu service returned

Both connections showed the same 54 dataset IDs. Eight were under Research & Academic, including a book collection. A separate catalogue search for scholarly publications returned the same eight. These are the dedicated datasets visible through these connections at the time of testing. [Valyu’s coverage page](https://www.valyu.ai/coverage) describes broader product coverage. Web search can also retrieve material outside these datasets.

I searched each of the eight sources individually for Nigeria-related records using the existing 17 December 2025 to 17 December 2026 inclusive window. I retried ChemRxiv and both finance searches using the single word Nigeria. Results are limited examples. They cannot estimate how much research any source contains. The log retains discovery metadata, query arguments and URLs, with repeated passages combined per DOI or URL within each query. Some search links can point to a different version or use a noncanonical identifier. Use the verified links below for the shortlist.

| Collection | Valyu ID | What the test established |
|---|---|---|
| PubMed | `valyu/valyu-pubmed` | Returned survey papers. Valyu describes this source as an open-access collection. Check publisher status for each item. |
| arXiv | `valyu/valyu-arxiv` | Returned Nigerian-language AI benchmarks. Check workshop, conference or journal history separately. |
| medRxiv | `valyu/valyu-medrxiv` | Returned population studies, including a Lagos prevalence survey. |
| bioRxiv | `valyu/valyu-biorxiv` | Returned life-science preprints, including one subsequently published in PLOS Pathogens. |
| ChemRxiv | `valyu/valyu-chemrxiv` | The narrower search was noisy. A Nigeria-only retry surfaced environmental chemistry preprints. |
| Wiley Finance Papers | `wiley/wiley-finance-papers` | Listed as covered. Neither query returned a match in the window. Coverage remains unmeasured. |
| Wiley Finance Books | `wiley/wiley-finance-books` | Listed as covered. Neither query returned a match. Books are background material for this project. |
| Wiley Health & Life Sciences | `wiley/wiley-hls` | Search failed. Access was unconfirmed in the catalogue. [Valyu describes separate access](https://www.valyu.ai/blogs/introducing-the-wiley-x-valyu-hls-startup-program). |

## Five starting points

| Source and affiliation evidence | What could be checked |
|---|---|
| **PubMed** · [Student antimalarial survey](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0347554), Afe Babalola University. The [Figshare record](https://doi.org/10.6084/m9.figshare.31346506) lists one SPSS file. | Check the codebook, missing responses, question scoring, university totals and percentages. The [file metadata](https://api.figshare.com/v2/articles/31346506) was checked. This initial search used file metadata only. The subsequent audit recalculated the public survey data. |
| **arXiv** · [NaijaFacts](https://arxiv.org/pdf/2611.06504), Obafemi Awolowo University. The [record](https://arxiv.org/abs/2611.06504) names a NeurIPS workshop. | Compare reference answers with the cited statistical releases for the correct year and unit. Look for differences across language versions. A separate download of item-level outputs was not verified. |
| **medRxiv** · [Lagos Parkinson’s prevalence study](https://www.medrxiv.org/content/10.64898/2026.06.27.26356731v1), College of Medicine, University of Lagos. [Version metadata](https://api.biorxiv.org/details/medrxiv/10.64898/2026.06.27.26356731) showed one version with no linked journal DOI when checked. | Compare screened, assessed and confirmed counts, then distinguish crude, weighted and age-standardised prevalence. Absence of a linked DOI cannot rule out publication elsewhere. |
| **bioRxiv** · [Preprint record](https://pubmed.ncbi.nlm.nih.gov/42146434/) lists University of Benin, University of Ilorin and other Nigerian institutions. [Two versions](https://api.biorxiv.org/details/biorxiv/10.64898/2026.04.30.721997) link to the [PLOS Pathogens article](https://doi.org/10.1371/journal.ppat.1014625). | Count the study once. Compare reported sample totals, exclusions and availability statements across versions. The article links [public code](https://github.com/nealplatt/sch_hae_its). No code was executed. |
| **ChemRxiv** · [Lagos dumpsite study](https://doi.org/10.26434/chemrxiv.15003946/v1). A [matching Research Square record](https://doi.org/10.21203/rs.3.rs-9815889/v1) lists Lagos State University. | Title and authors match. The ChemRxiv PDF was inaccessible during this check. Treat the records as a likely pair until the versions can be compared. Check units, replicates, detection limits and summary arithmetic. |

## Practical selection rules

Use a public affiliation on the specific work. A study of Nigeria alone does not establish a Nigerian academic affiliation. Record the first posting, revisions, later publication and any notices separately. Link records using the [bioRxiv and medRxiv publication API](https://api.biorxiv.org/pubs/help), the publisher, DOI metadata and title comparisons. A preprint server listing or a [PubMed record](https://pubmed.ncbi.nlm.nih.gov/help/) cannot establish article-level peer review by itself.

Prioritise papers with public data, scoring rules, analysis files or independently published inputs. Inspect public research code as text. Trace any simulated number to a specific reported observation before drawing conclusions. Exclude demonstrations, random assignment, resampling, legitimate synthetic data, anonymisation and missing-data methods. Record successful replications alongside discrepancies.

For searches beyond the academic category, Valyu lists US and European patent publications, NIH RePORTER grants and Associated Press news. WHO GHO, World Bank indicators, IMF, FRED, ChEMBL and PubChem can help cross-check claims. The inventory includes these sources. The paper probes did not search them. I found no separate African Journals Online, Nigerian thesis, Scopus or Web of Science dataset ID in this catalogue. Those gaps warrant a separate search of university repositories, journal sites and African Journals Online.
