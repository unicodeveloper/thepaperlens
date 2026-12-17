# The Paper Lens • corrections and second check
17 December 2026 · Six papers from five trials at Nigerian sites

**Conclusion.** The sources establish specific reporting discrepancies. No public evidence traced a random-number generator to an observation presented as measured. No claim about an individual, the authenticity of a trial or the frequency of errors in Nigerian research follows from this selected sample.

## What changed

### Childhood dental care · Bayero University, Kano

**Confirmed.** [Table 4](https://doi.org/10.1371/journal.pone.0339771.t004) counts 22 negative conventional-treatment ratings among 33 children. The named column in [workbook S3](https://doi.org/10.1371/journal.pone.0339771.s003) gives five. Swapping treatment columns does not resolve this. The public files cannot establish which version was analysed. The four printed [Table 5](https://doi.org/10.1371/journal.pone.0339771.t005) probabilities match the lower tail of the likelihood-ratio test after rounding. For gel by age the usual upper tail is 0.00586, compared with 0.994 in print. An exact test gives 0.00879. The association is exploratory.

**Added.** The gel ratings agree in total and by age. They disagree by sex. In order from negative to definitely positive, the female counts are 1/7/5 in Table 5 and 2/9/2 in S3. Both drilling breakdowns also differ. Only the gel-by-age row of tests uses counts that fully agree. The [results on page 5](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0339771&type=printable#page=5) put the interval for a difference in means next to the gel mean. [Table 3](https://doi.org/10.1371/journal.pone.0339771.t003) agrees with the workbook on the correct assignment. The time comparison still favours conventional treatment.

### Depression and TB · Nnamdi Azikiwe University

**Confirmed with a qualification.** The [results text](https://journals.plos.org/mentalhealth/article?id=10.1371/journal.pmen.0000636) places those who completed treatment or were cured lowest. [Table 4](https://doi.org/10.1371/journal.pmen.0000636.t004) places their 1.82 above 1.64 for those lost to follow-up or reported dead. The means match the available [S1](https://doi.org/10.1371/journal.pmen.0000636.s001) values when truncated. Carrying prior scores forward into remaining gaps reverses the order to 1.839 versus 5.598. We cannot establish which values had been filled before release. This exercise covers a secondary comparison. It cannot determine the main treatment effect or recover unmeasured outcomes.

### Mobile health and exercise · Nnamdi Azikiwe University

**Corrected interpretation.** The earlier audit relied too heavily on the printed p = 0.265 in [Table 7](https://link.springer.com/content/pdf/10.1186/s12982-026-02497-7.pdf#page=11). For steps without reminders versus control, U = 889 with groups of 50 and 48 gives about 0.027 under an unadjusted two-sided normal approximation. Those values fall on opposite sides of 0.05. The endpoint sample sizes, individual ranks and any adjustments are unavailable. Neither value can settle the treatment claim.

**Added.** [Figure 1 and section 2.3](https://link.springer.com/content/pdf/10.1186/s12982-026-02497-7.pdf#page=4) agree on 20 departures but classify one differently. The [abstract](https://link.springer.com/article/10.1186/s12982-026-02497-7) and Table 6 also give different F statistics for blood sugar and HDL. The LDL discrepancy remains. The weight check assumes conventional units and the same sample throughout. Its 76.74 kg bound uses all three summaries including the reported weight. It cannot estimate the true mean.

### Caesarean recovery · Bayelsa Medical University and Niger Delta University

**Clarified.** The [March breastfeeding paper, Table III](https://ijhmr.com/wp-content/uploads/2026/03/2.pdf#page=5) prints p < 0.001 twice. Its t statistics imply 0.00397 and 0.00301. The [June abstract](https://link.springer.com/article/10.1186/s12884-026-09376-8) pairs t = 2.32 with p < 0.001 for household activities. The implied p is 0.02148. All three remain below 0.05.

Our earlier account treated the June table as unambiguous. [Table 2](https://link.springer.com/content/pdf/10.1186/s12884-026-09376-8.pdf#page=5) labels the statistics as t-tests but marks probabilities as Fisher’s exact tests. We can identify the inconsistency in the abstract without assuming which calculation produced the table entries. The 107 breastfeeding starts and 36 household returns use different outcomes. The [retrospective registration](https://pactr.samrc.ac.za/TrialDisplay.aspx?TrialID=36026) cannot establish when the definitions were chosen.

### Hyoscine in labour · University of Port Harcourt

**Open question.** [Table 6](https://www.scirp.org/pdf/jbm_2153652.pdf#page=9) lists four admissions and six indications in the hyoscine group. Multiple indications for the same newborn could explain this. A one-sided Fisher test rounds to the printed 0.3. We do not count either observation as a demonstrated error. The [duration comparison](https://www.scirp.org/pdf/jbm_2153652.pdf#page=8) did not detect a difference. The paper supplies no numerical equivalence margin we could locate, so equivalence remains unverified.

## How the check was done

- The [second script](scripts/second_pass.py) uses a separate implementation with the same public inputs. It checks the workbook fields, derives TB groups from the underlying outcome labels, integrates the t density and enumerates exact probabilities with integer weights. [Aggregate output](evidence/second-pass.json) and [reproduction instructions](README.md) are included. Shared inputs can share transcription errors. This audit has not undergone independent peer review.
- The six publisher PDFs matched their [saved hashes](evidence/sources.json). The [PDF log](evidence/pdf-checks.json) covers 41 short text matches on specific pages. The [other source log](evidence/claim-checks.json) checks 59 passages in 24 records. We also read the tables, captions, labels and notes in context. A text match alone cannot verify an interpretation. Dynamic registry pages, a registry PDF and the Audit Science homepage returned different bytes on refresh. Their old hashes were retained. The nine numerical inputs matched.
- [PLOS One](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0339771) and [PLOS Mental Health](https://journals.plos.org/mentalhealth/article?id=10.1371/journal.pmen.0000636) identify the two articles as peer reviewed. The [June BMC paper](https://link.springer.com/article/10.1186/s12884-026-09376-8/peer-review) has public reports. For the other three, only journal policies could be confirmed. Some Bayelsa methods questions already appear in the public reviews.
- Five [new Valyu searches](evidence/valyu-recheck.json), [Crossref records and PLOS comments](evidence/notice-recheck.json) yielded no correction resolving these issues. Direct access to PubPeer was blocked. Coverage is incomplete and priority is unverified.

See the [full calculations and alternatives](REPORT.md) and [article claim checks](CLAIMS.md). The archive excludes individual participant records. No study code was executed.
