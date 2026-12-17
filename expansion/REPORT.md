# The Paper Lens • Five studies beyond clinical trials

17 December 2026 · Public sources · Independent audit, not peer reviewed

The [review notes](../REVIEW-NOTES.md) explain the labels and give a question for reviewers for each study. A student survey illustrates how several checks can give different results. Its public score recreates the published knowledge categories for all 392 students. It cannot also produce the mean scores in the paper’s comparison by year of study. A different scoring rule fits nearly every summary in that table. The distinction matters because the two scores give different answers to both comparisons highlighted in the abstract.

In a Lagos chemistry preprint, the DOI in reference 11 leads to a different paper. The concentration attributed to the named source exceeds its reported maximum. We could reproduce all the aggregate figures we checked in an AI benchmark. These checks concern specific passages and calculations. None determines intent, individual responsibility or the validity of an entire paper.

## Scope and evidence

The [Valyu discovery log](valyu-catalogue.json) covers all eight dedicated academic sources listed by the connected service. We followed all five shortlisted studies, one from each source that produced a suitable example. Each audited version lists at least one author at a Nigerian university. Multinational studies qualify on that basis. An affiliation does not establish nationality, academic rank or who submitted a manuscript. The window is 17 December 2025 through 17 December 2026 inclusive. Older sources enter only to verify citations or standards.

The [other three collections](DISCOVERY.md) yielded no auditable selection. Two finance searches returned no matches on repeat and the Health & Life Sciences search failed. Neither result proves absence of Nigerian publications. We did not audit every search hit. This selection cannot estimate prevalence or support rankings of institutions.

See the [reproduction guide](README.md), [source hashes](sources.json), [calculations](results.json), [version evidence](versions.json) and [follow-up search log](searches.json). PDF page numbers count from the first PDF page. We checked figures against page images. Our second script repeats key calculations using different implementations. Both checks form part of the same audit.

## 1. Two ways to score a student survey

[Gaps in knowledge and use of artemether-lumefantrine among university students in Southwestern Nigeria](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0347554) · Afe Babalola University, Ado-Ekiti · PLOS One, 20 April 2026. The publisher marks the article peer-reviewed. We found no public reviewer reports on the article page.

### What the data establish

The [methods on page 4](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0347554&type=printable#page=4) describe eight one-point questions. [Table 3](https://doi.org/10.1371/journal.pone.0347554.t003) shows nine questions with correct and incorrect totals. In the [public SPSS file, version 1](https://doi.org/10.6084/m9.figshare.31346506.v1), every saved score equals the sum of the first eight binary flags, excluding the tablet-count item. The [questionnaire](https://doi.org/10.1371/journal.pone.0347554.s001) includes that item. The saved scores reproduce the three categories exactly, with 175 scoring 0–3, 200 scoring 4–5 and 17 scoring 6–8. University counts of 105, 158 and 129 agree with [Table 2](https://doi.org/10.1371/journal.pone.0347554.t002).

The 211 lower-level students and 181 upper-level students comprise 53.83% and 46.17% of 392. Table 2 agrees to one decimal place. [Table 4](https://doi.org/10.1371/journal.pone.0347554.t004) prints 70.80% and 29.20%. Its two means are 3.69 and 4.08. Allowing for rounding to the nearest 0.01, the group totals must be 778–779 and 738–739 for integer scores. The overall total must therefore be **1,516–1,518**. The saved score totals **1,396**. Changing the variance assumption cannot explain that difference. The level codes also agree with the original years in all rows.

| Comparison | Table 4 p | Saved score p | Alternative score p |
|---|---:|---:|---:|
| Sex | 0.070 | 0.171119 | 0.071699 |
| Age | 0.270 | 0.587582 | 0.265310 |
| Level of study | <0.001 | 0.362800 | 0.001318 |
| Course | 0.280 | 0.221434 | 0.278041 |
| Previous use | 0.040 | 0.119828 | 0.039157 |
| Time since use | 0.090 | 0.453057 | 0.094944 |

We used two-sided independent pooled t tests for two groups and ordinary one-way ANOVA otherwise, following the test families on page 5 and the Table 4 footnote. The printed entries are transcriptions. The alternative column is exploratory. No correction for multiple testing was applied. The two associations emphasised in the abstract both cross 0.05 when the scoring rule changes. This does not establish the absence or presence of an underlying effect.

### Where the alternative came from

Table 3 and the file credit 254 cupboard responses. The [results on page 8](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0347554&type=printable#page=8) say 302 did not know how to store the medicine, leaving 90. Exactly 90 selected open space. The abstract gives 22.2% correct, which agrees with neither 254/392 nor 90/392. This comparison describes scoring only and provides no medication advice.

Starting with the saved score, add the tablet-count point, remove cupboard credit and award a point for open space instead. The new sum is 1,396 + 286 − 254 + 90 = **1,518**. This changes 190 scores and uses nine possible points. Within a search of 1,280 rules, only this one reproduced at least 33 of the 34 printed summaries. We tried every subset of the eight non-storage flags, with either no storage point or one of the four responses credited, all equally weighted. Tolerances were 0.005 for means and 0.0005 for sample standard deviations.

All 17 standard deviations and 16 means round as printed. The exception is the group of 79 last using the medicine over six months ago. Its reconstructed total is 300, giving 3.7975 or 3.80. No integer total divided by 79 rounds conventionally to the printed 3.79. Truncation could explain that cell. Several groups overlap, so the 34 summaries are dependent. We selected the rule after looking at the paper. It is a possible explanation, not evidence of the actual scoring instructions used for analysis.

- The level means change from 3.512 and 3.619 to 3.692 and 4.083. The alternative p rounds to **0.001**, consistent with the abstract. It exceeds the strict **<0.001** in Table 4. Even maximising the mean separation and minimising both SDs within their printed rounding intervals gives a lower bound of about 0.001014 for the two-sided pooled test. Welch’s p is 0.363256 with saved scores and 0.001247 with the alternative.
- Previous users numbered 373 and nonusers 19. Their saved means are 3.582 and 3.158. The alternative yields 3.901 and 3.316. Welch’s p changes from 0.092783 to 0.052145. The latter differs in its relation to 0.05 from the pooled result.
- A different export, an earlier score definition, recoding or transcription could explain the mismatch. The single [archived data version](https://api.figshare.com/v2/articles/31346506/versions) cannot resolve which score underlies the publication. The original scoring syntax and analysis output would distinguish these possibilities.

## 2. Two age standards in the Lagos Parkinson’s study

[Prevalence of Parkinson’s disease in Lagos, Southwestern Nigeria](https://www.medrxiv.org/content/10.64898/2026.06.27.26356731v1) · College of Medicine, University of Lagos · medRxiv v1, 30 June 2026. This version explicitly states that it was not certified by peer review. The [version record](https://api.biorxiv.org/details/medrxiv/10.64898/2026.06.27.26356731) showed no journal DOI.

All 14 sex-specific age bands sum to [Table 2](https://www.medrxiv.org/content/10.64898/2026.06.27.26356731v1.full.pdf#page=16). There are 70 cases among 31,009 participants, or 225.74 per 100,000. Women account for 17 of 16,351 and men 53 of 14,658. Weighting each age-specific fraction by the printed reference population, dividing by the sum of weights and multiplying by 100,000 reproduces the combined world and European rates of 193.37 and 328.84.

| Per 100,000 | Women | Men |
|---|---:|---:|
| Crude | 103.97 | 361.58 |
| Table 3 weights, total 63,600 | 85.62 | 276.52 |
| Table 2 world weights, total 68,755 | 96.10 | 288.44 |

[Table 3](https://www.medrxiv.org/content/10.64898/2026.06.27.26356731v1.full.pdf#page=17) labels its weights as the WHO world standard. They reproduce the reported 86 and 277. In the second [US National Cancer Institute standard-population table](https://seer.cancer.gov/stdpopulations/stdpop.19ages.html), all 13 bands from 25 years upwards match **Segi 1960** exactly after dividing by ten. At ages 30–34, for example, Segi gives 6,000 and WHO 2000–2025 gives 7,607.3. For 80–84 they give 500 and 909.7. The first 18–24 weight of 11,600 is consistent with 8,000 plus two fifths of 9,000 if ages are uniform within the 15–19 band.

The last row is a sensitivity calculation using the other table’s weights. It preserves the direction of the difference. The PDF does not establish which reference the authors intended. Separately, 67/70 and 596/1,098 reproduce the screening sensitivity and specificity within the reassessed group. All 569 positive screens and 599 of 30,440 negative screens were checked. Extending those fractions to everyone would require addressing unequal verification. We did not re-estimate population prevalence or the confidence intervals.

## 3. A count and a percentage use different groupings

[Misleading inference of schistosome epidemiology from ribosomal internal transcribed spacer (ITS) and mitochondrial DNA](https://journals.plos.org/plospathogens/article?id=10.1371/journal.ppat.1014625) · University of Benin, University of Ilorin and partners · PLOS Pathogens, 1 October 2026. The publisher marks the article peer-reviewed. The [two bioRxiv versions](https://api.biorxiv.org/details/biorxiv/10.64898/2026.04.30.721997) belong to this same study.

- **Numerator and percentage.** [Page 9](https://journals.plos.org/plospathogens/article/file?id=10.1371/journal.ppat.1014625&type=printable#page=9) pairs 37/132 with 25% and separately describes four unclassified cases. Taking all four printed counts as disjoint gives 66 + 29 + 37 + 4 = 136. In the [S2 workbook](https://doi.org/10.1371/journal.ppat.1014625.s003), columns S and U show that the 37 already include four marked “Other”. [Table 1](https://doi.org/10.1371/journal.ppat.1014625.t001) separates those four. Its two remaining rows in the group give 14 + 19 = 33. The broader count gives **28.03%** and the narrower count gives **25.00%**. Both quantities are explicable, but the printed pairing mixes the definitions.
- **Range.** [Page 8](https://journals.plos.org/plospathogens/article/file?id=10.1371/journal.ppat.1014625&type=printable#page=8) gives a median of 43.7× and a range of 5.2–43×. A median cannot exceed the maximum for the same set. S2 column X gives 5.16–234.74 with median 43.79 across all 202 rows, and 18.19–234.74 with median 45.08 across the 169 marked “Herein”. A dropped digit or a different coverage measure is possible. We cannot establish the intended endpoint.
- **Rows.** The article describes 169 plus 34 previously published sequences and a total of 203 after filtering on [page 10](https://journals.plos.org/plospathogens/article/file?id=10.1371/journal.ppat.1014625&type=printable#page=10). S2 has 169 plus 33 data rows after three headers. A comparator may be listed elsewhere or represented differently. We cannot infer the analysis used the wrong sample size.
- **What agrees.** The [linked statistics notebook at a fixed revision](https://github.com/nealplatt/sch_hae_its/blob/1aecf7728042e196c4d104e2b7e79c8595523a33/code/its-14-anova.ipynb) contains a saved 132-observation model with R² 0.931 and p = 5.30 × 10⁻⁶⁴. The last two values match the full model in [Table 2](https://doi.org/10.1371/journal.ppat.1014625.t002). We read notebook text and saved output as JSON. We did not execute it, refit the model or validate its upstream inputs. No link from a random generator to reported observations was evident in that notebook.

Both the fraction and range appear in [v1, page 9](https://www.biorxiv.org/content/10.64898/2026.04.30.721997v1.full.pdf#page=9) and [v2, page 8](https://www.biorxiv.org/content/10.64898/2026.04.30.721997v2.full.pdf#page=8). [Crossref](https://api.crossref.org/works/10.1371/journal.ppat.1014625) records a new version dated 26 October at the same DOI. We checked the current journal PDF and HTML. The discrepancies remain visible. That metadata alone does not identify what changed.

## 4. Following the sources in a Lagos chemistry preprint

[Occurrence and Physicochemical Characterisation of Analgesic Pharmaceutical Residues in Leachate from a Municipal Solid Waste Dumpsite in Lagos, Nigeria](https://doi.org/10.21203/rs.3.rs-9815889/v1) · Lagos State University · Research Square v1, 27 May 2026. Valyu surfaced a [ChemRxiv entry](https://doi.org/10.26434/chemrxiv.15003946/v1) with matching title, authors, date and overlapping text. Its PDF returned HTTP 403. **All findings here refer to Research Square v1 only.** Peer review was unverified. We found no linked journal version in the records checked.

### Three comparisons on page 9

[Page 9](https://assets-eu.researchsquare.com/files/rs-9815889/v1/ad0f380c-61d2-4458-aca3-cb5e5d1c4073.pdf?c=1780391017#page=9) interprets the results using earlier Lagos studies. We followed [references 11, 13 and 15](https://assets-eu.researchsquare.com/files/rs-9815889/v1/ad0f380c-61d2-4458-aca3-cb5e5d1c4073.pdf?c=1780391017#page=12).

1. Reference 11 prints [a DOI for machine learning and stress detection](https://doi.org/10.18535/ijsrm/v10i5.ec02). The cited [water study exists under a different DOI](https://doi.org/10.18535/ijsrm/v10i5.c1). Its title, authors, year, volume and issue match. The preprint attributes **0.9 ± 0.1 µg/L** of ibuprofen to that work. The central value converts to **900 ng/L**. The [cited study’s Table 2, PDF page 6](https://ijsrm.net/index.php/ijsrm/article/download/3936/2638#page=6) gives a mean of 2.20 ng/L and a maximum site value of 5.035 ng/L. The surrounding text gives 2.24 ng/L as the mean. Neither figure supports the comparison as printed. A different citation, unit or transcription may have been intended. This affects the stated similarity between studies and leaves the preprint’s own measurements unresolved.
2. Reference 13 is cited for 10.0 ± 2.5 µg/L of acetaminophen in sediment. [Table 3 of the sediment study](https://integrityresjournals.org/journal/AJCR/article-full-text-pdf/1A261FE52#page=6) reports 0.14 ± 0.02 **ng/g**. A mass fraction cannot be converted directly to a concentration per litre without further information. We checked the indexed publisher PDF. Direct retrieval later returned HTTP 500, so this manual check is outside the automated hashes.
3. The preprint attributes 12.0 ± 3.0 µg/L of acetaminophen in wastewater to reference 15. The [cited study](https://academicjournals.org/journal/JECE/article-full-text/083D7EF57805) concerns surface water affected by wastewater and sewage sludge. We could not find the value or either “acetaminophen” or “paracetamol” in the [PDF, including Tables 3 and 4](https://pdfs.semanticscholar.org/53da/8bbda21da71a59960619beb5ef658f0d0d19.pdf#page=5). A different source may have been intended.

### Means, missing measurements and labels

[Table 1, page 6](https://assets-eu.researchsquare.com/files/rs-9815889/v1/ad0f380c-61d2-4458-aca3-cb5e5d1c4073.pdf?c=1780391017#page=6) gives turbidity as 99.9, 97.1 and ND. Its footnote defines ND as “not determined”. Section 2.3 describes measurement for each sample.

| Turbidity in NTU | Mean | Sample SD | Population SD |
|---|---:|---:|---:|
| Two reported measurements | 98.50 | 1.98 | 1.40 |
| Include a zero for ND | 65.67 | 56.89 | 46.45 |

The paper gives 65.67 ± 49.51. A zero reproduces the mean. Neither convention yields the printed SD. More precision, additional replicates or an earlier table would require supporting data. The dissolved-solids SD of 33.03 also differs from the sample SD of 33.62 and population SD of 27.45. [Table 2](https://assets-eu.researchsquare.com/files/rs-9815889/v1/ad0f380c-61d2-4458-aca3-cb5e5d1c4073.pdf?c=1780391017#page=7) uses ND for “not detected” and specifies zero. That rule reproduces all three compound means and population SDs.

[Pages 5–7](https://assets-eu.researchsquare.com/files/rs-9815889/v1/ad0f380c-61d2-4458-aca3-cb5e5d1c4073.pdf?c=1780391017#page=5) describe interpolation against standards starting at 2.5 µg/mL. If the column refers to original liquid, the entire stated 100 mL contributed to 1 mL and recovery was complete, even the largest value would imply 13.138 µg/L × 0.100 L ÷ 1 mL = 1.3138 µg/mL. All seven nonzero values then fall below the lowest printed standard. Different units or an omitted conversion could change this conclusion. Section 4.4 explicitly acknowledges validation limits.

On [pages 14–16](https://assets-eu.researchsquare.com/files/rs-9815889/v1/ad0f380c-61d2-4458-aca3-cb5e5d1c4073.pdf?c=1780391017#page=14), Figure 2 labels the acetaminophen peak 1.109 minutes while its caption gives 1.096. Figure 3 labels a peak “1.747 - Diclofenac”, yet its caption says the compound was below detection. All three plot headers end in “Mixed Stds.D”, including the plots captioned as samples. Automatic labels, naming conventions or figure selection could explain these differences. The plots cannot establish actual detection, duplication or sample provenance. On page 4, coordinates such as 06°569′N exceed 59 minutes as printed. A decimal separator may be missing. We did not infer a different site.

## 5. NaijaFacts passes the aggregate checks

[NaijaFacts • A Framework for Disentangling Language from Knowledge in Facts about Nigeria](https://arxiv.org/abs/2611.06504v3) · Obafemi Awolowo University · arXiv v3, 13 November 2026. The [first version](https://arxiv.org/pdf/2611.06504v1) lists industry affiliations only. [Version 2](https://arxiv.org/pdf/2611.06504v2) and v3 include university affiliations. The arXiv journal reference names the Africa in AI workshop at NeurIPS 2026. We could not independently establish the review process for this submission.

- Every [Table 9](https://arxiv.org/pdf/2611.06504v3#page=16) country denominator and percentage permits exactly one integer count within 0.05 percentage points. All 54 rows agree across the three versions. Together they give **2,681/6,689 = 40.0807%**, rounding to 40.1%. Nigeria gives 45/125 = 36.0%. We checked counts implied by rounded percentages. We did not observe the model responses.
- Averaging the eight model rows in [Table 1](https://arxiv.org/pdf/2611.06504v3#page=5) yields 20.125% in English and 11.25% in Yorùbá for Nigeria, a difference of 8.875 percentage points. This supports the abstract’s nine points and the [Table 6](https://arxiv.org/pdf/2611.06504v3#page=14) rounded values.
- Two examples on [pages 12–13](https://arxiv.org/pdf/2611.06504v3#page=12) agree with the [Nigeria Demographic and Health Survey summary, PDF pages 2–3](https://dhsprogram.com/pubs/pdf/SR294/SR294.pdf#page=3) on the National Population Commission and ages 15–49 for women. These two checks cannot validate the full answer key.
- [Appendix H](https://arxiv.org/pdf/2611.06504v3#page=15) describes release of per-item outputs and judgments. We did not locate a working release link in the inspected paper or record. Searches for the project name on [GitHub](https://github.com/search?q=NaijaFacts&type=repositories) and [Hugging Face](https://huggingface.co/datasets?search=NaijaFacts) did not resolve it. The release could be hosted elsewhere or under another name. We could not reproduce the grading.

## Prior discussion and limitations

As of 17 December 2026, the [survey comments](https://journals.plos.org/plosone/article/comments?id=10.1371/journal.pone.0347554) and [genetics comments](https://journals.plos.org/plospathogens/article/comments?id=10.1371/journal.ppat.1014625) showed zero comments. We checked linked versions, DOI update fields where available, Valyu results and indexed searches including PubPeer and [Audit Science](https://audit.science/). We found no notice resolving these comparisons and no indexed discussion establishing who first noticed them. Indexing and access are incomplete. We make no priority claim.

The checks that add the most information beyond a simple table scan are tracing the survey’s score through the public file, matching the actual standardisation weights and reading the sources behind the chemistry comparisons. Raw-value provenance remains unknown. A generator keyword alone, random sampling, simulated benchmarks, imputation, resampling, anonymisation and legitimate randomisation do not establish data fabrication. We did not contact anyone, use nonpublic data or run any research repository code. The audit makes no clinical recommendation.
