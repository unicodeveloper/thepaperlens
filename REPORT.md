# A public-data audit of Nigerian clinical trial papers

**Evidence review • 17 December 2026**  
Publication window 17 December 2025 through 17 December 2026, inclusive.

The [review notes](REVIEW-NOTES.md) explain each label and give questions for reviewers. The [companion review](CLAIMS.md) checks citations, methods, outcome definitions and the peer-review evidence for six papers from five trials. The independent audit itself has not undergone peer review.

**Second check, 17 December 2026.** A [second implementation](scripts/second_pass.py) independently recalculated the central numerical checks from the same public files and published summaries. [See its aggregate results](evidence/second-pass.json). Both implementations share the source material and the transcribed inputs. This is a repeat analysis, not independent peer review. The [revision record](RECHECK.md) explains the changes. No patient-level files are distributed.

In the Kano dental trial, all four test statistics in Table 5 reproduce from the printed counts. **All four p-values match the lower-tail probabilities to the reported precision.** With conventional upper-tail probabilities, one exploratory comparison crosses the 0.05 threshold. Table 4 and the workbook also give different totals for children's behaviour. Their counts imply that at least 17 of the 33 ratings differ if the two sources refer to the same children under the same coding. No individual differences can be identified from those totals.

These comparisons concern specific reported figures. Versions, coding decisions and transcription can all affect a result. The public evidence cannot establish which copy of a dataset was used or why a difference arose.

## 1. Kano dental trial • the four probabilities can be reconstructed

[Paper, 16 January 2026](https://doi.org/10.1371/journal.pone.0339771) · [Protocol S2](https://doi.org/10.1371/journal.pone.0339771.s002) · [Workbook S3](https://doi.org/10.1371/journal.pone.0339771.s003) · [WHO record PACTR202310877678533](https://trialsearch.who.int/Trial2.aspx?TrialID=PACTR202310877678533)

The paper lists Bayero University, Aminu Kano Teaching Hospital and Lagos University Teaching Hospital. Each child had two teeth treated, one by each method. The registry lists bacterial counts and removal time among primary measures. The protocol specifies a paired signed-rank analysis of behaviour. The registration is retrospective, which the paper discusses.

### Checking which tail of the distribution Table 5 uses

[Table 5](https://doi.org/10.1371/journal.pone.0339771.t005) compares three behaviour categories across two groups. I rebuilt the likelihood-ratio chi-square statistic from each 2 × 3 table. All four statistics agree with the paper. For two degrees of freedom the probability of a value at least as large as the observed statistic G is exp(−G/2).

| Comparison | G printed | p printed | Probability below G | Correct upper-tail p |
|---|---:|---:|---:|---:|
| Gel by sex | 0.266 | .125 | .124560 | .875440 |
| Gel by age | 10.278 | .994 | .994137 | **.005863** |
| Drilling by sex | 5.148 | .924 | .923763 | .076237 |
| Drilling by age | 0.353 | .162 | .161850 | .838150 |

The unrounded statistics generated the two calculated columns. **All four printed p-values match 1 minus the conventional upper-tail probability after rounding**, consistent with a reversed tail or a spreadsheet function that returned cumulative probability. There is no public analysis script establishing the cause. This pattern would be easy to miss by checking the test statistics alone.

For the gel age comparison, the published counts and the workbook agree. Among children under ten the counts are 3, 12 and 2, compared with 0, 7 and 9 among older children. The article describes no age association. Because some cells are small I also enumerated all tables with the same margins. The two-sided Fisher–Freeman–Halton probability is **.008792**. Even multiplying that value by four gives .03517. The comparison is exploratory, and a broader family of tests could warrant a different adjustment. This association within one method does not establish an age-by-treatment interaction.

**Do the underlying counts agree?** Only the gel-by-age cells agree in full between Table 5 and the named workbook columns. All p-values above use the *printed* counts. In particular, the two drilling tests do not recover a verified treatment result. The comparisons below use the order negative / positive / definitely positive.

| Method and subgroup | Table 5 | Workbook S3 |
|---|---:|---:|
| Gel, female | 1 / 7 / 5 | 2 / 9 / 2 |
| Gel, male | 2 / 12 / 6 | 1 / 10 / 9 |
| Gel, under 10 | 3 / 12 / 2 | 3 / 12 / 2 |
| Gel, 10 or older | 0 / 7 / 9 | 0 / 7 / 9 |
| Drilling, female | 6 / 3 / 4 | 1 / 8 / 4 |
| Drilling, male | 16 / 3 / 1 | 4 / 7 / 9 |
| Drilling, under 10 | 12 / 3 / 2 | 4 / 9 / 4 |
| Drilling, 10 or older | 10 / 3 / 3 | 1 / 6 / 9 |

The age and sex frequencies themselves agree with Table 1. The gel totals agree after pooling across sex, so comparing totals alone misses the first two differences. This does not identify the cause.

### Behaviour during the conventional procedure

[View the side-by-side counts](evidence/comparison.html)

The article defines Frankl categories 2, 3 and 4 as negative, positive and definitely positive. Neither deposited rating column contains category 1. The workbook has one worksheet, 33 data rows, no cell formulas and no VBA project. I used the field names in P (cmcr_franklrating) and X (conven_franklrating). P follows the conventional timing field and X follows the gel timing field. The signed differences in AD equal X minus P. Names and differences do not independently prove which assessment a column represents. Swapping them would still leave no column with 22 negative ratings.

| Source and method | Negative | Positive | Definitely positive |
|---|---:|---:|---:|
| [Table 4](https://doi.org/10.1371/journal.pone.0339771.t004), gel | 3 | 19 | 11 |
| Workbook, gel | 3 | 19 | 11 |
| Table 4, drilling | **22** | 6 | 5 |
| Workbook, drilling | **5** | 15 | 13 |

The negative share for drilling changes from **66.7% to 15.2%**. A simple column swap, category permutation or rearrangement of rows cannot turn either workbook distribution into 22, 6, 5. With the stated coding, at least half the sum of the absolute count differences, or 17 labels, would have to change. A different assessment, earlier file, transcription error or undocumented transformation remains possible.

The paper’s χ² = 23.45 reproduces exactly from the *printed* counts treated as independent. The observations are paired. In the workbook 21 children have identical scores, six score one point higher with gel and six score one point higher with drilling. All nonzero absolute differences are one, so the exact signed-rank random-sign calculation reduces to a two-sided binomial test, **p = 1**. This is a failure to reproduce the reported behavioural advantage with S3. It does not prove equivalence. The raw source of the discrepancy cannot be resolved from printed marginals.

A useful control is [Table 3](https://doi.org/10.1371/journal.pone.0339771.t003). The same file gives mean times of 692.36 and 266.91 seconds, paired t = 11.7303. Those match the article to its printed precision.

**A misplaced interval.** The [results on page 5](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0339771&type=printable#page=5) put 351.6–499.3 seconds beside the gel mean of 692.4 seconds. In Table 3 the interval belongs to the *paired difference* of 425.5 seconds. From S3, t intervals with 32 degrees of freedom give 605.1–779.6 for the gel mean, 230.9–302.9 for drilling and 351.6–499.3 for the paired difference. These reproduce the table. The likely text error does not change which procedure took longer.

### Sensitivity of the bacterial comparison to one entry

[Table 2](https://doi.org/10.1371/journal.pone.0339771.t002) reports 30 pairs after exclusions. The paper cites samples with too many colonies to count. The workbook lacks an explicit exclusion log. A zero baseline is not proof of that reason. Requiring both baseline counts to be positive removes three pairs, permits division and reproduces the gel within-method t = 12.47 and mean percentage reduction of 68.6%. This is a reconstruction, with uncertainty about the exact exclusions.

The largest conventional post-treatment entry is **8,100,002**, above the table’s maximum of 1,500,000. The saved difference column includes that value in its arithmetic. Using 100 × (before − after) / before for each tooth and a paired t-test gives the following.

| Analysis | Pairs | Mean gel reduction | Mean drilling reduction | t | Two-sided p |
|---|---:|---:|---:|---:|---:|
| Article | 30 | 68.6% | 82.9% | −4.42 | <.001 |
| Deposited values, positive baselines | 30 | 68.63% | 74.62% | −0.740 | .4653 |
| Omit the pair containing the maximum | 29 | 69.90% | 83.37% | −4.193 | .000250 |
| Illustrative substitution of 810,000 for 8,100,002 | 30 | 68.63% | 83.00% | −4.447 | .000118 |

The last two rows are sensitivity checks selected after inspecting the discrepancy. Neither is a correction. One plausible digit error gets close to the printed result. This is a reason to **avoid inferring invented measurements**. The deposited values alone cannot resolve the intended count.

## 2. TB and depression • the table and text give different orderings

[Paper, 21 September 2026](https://doi.org/10.1371/journal.pmen.0000636) · [SPSS data S1](https://doi.org/10.1371/journal.pmen.0000636.s001) · [Protocol S3](https://doi.org/10.1371/journal.pmen.0000636.s003) · [WHO record PACTR202501828312848](https://trialsearch.who.int/Trial2.aspx?TrialID=PACTR202501828312848)

This nonrandomized controlled study includes Nnamdi Azikiwe University’s Department of Mental Health. The file has 455 rows. Thirteen lack a valid arm code. I selected the 442 records with valid arm codes, 216 control and 226 intervention. I verified the three outcome groups against the five original outcome codes. The separate TB-outcome comparison in [Table 4](https://doi.org/10.1371/journal.pmen.0000636.t004) is labelled intention-to-treat. The methods describe last observation carried forward (LOCF). I used PHQBASE, PHQ1, PHQ2 and PHQ3 in chronological order and filled only missing scores from the last available visit within that participant.

| Week 24 PHQ-9 | Completed or cured | Lost or died | Transferred | One-way F |
|---|---:|---:|---:|---:|
| Printed means | 1.82 | 1.64 | 7.33 | 25.78 |
| Available in S1 | 1.827 (318) | 1.647 (51) | 7.333 (15) | 25.785 |
| Carry-forward | 1.839 (322) | 5.598 (97) | 8.913 (23) | 50.210 |

Parentheses in the two calculated rows give counts. “Observed” below means non-missing in the deposited file. We cannot verify whether any such score had previously been filled in. The second script used the five original outcome labels and scanned backwards through visits, independently recovering both calculations. The observed values match the printed means and F if truncated to two decimals. The results text on page 8 says those completing treatment have the lowest score, even though the printed 1.64 is below 1.82. The carry-forward analysis gives the ordering described in the text. The available mean of 1.647 would conventionally round to 1.65. The match to 1.64 requires truncation.

**The table footnote also fits a mixture.** Using the paper’s one-way ANOVA and Bonferroni adjustment across three comparisons, the completed-versus-lost/dead comparison gives adjusted p = 1 using observed scores and p ≈ 1.26 × 10⁻¹² after LOCF. The double-asterisk note claims p < .001. All three inequalities in that note hold after LOCF. As a positive control, both complete-record and LOCF analyses reproduce every arm-by-visit median in [Table 2](https://doi.org/10.1371/journal.pmen.0000636.t002). The double-asterisk note is the one referenced in the table. A separate single-asterisk note lists only two comparisons, with no clear marker in the table body. A mixture of analysis outputs, a formatting error or a different data version could explain these observations. It cannot identify the analysis history.

Three other checks help locate the uncertainty.

- The methods report carrying values forward for 62 control and 58 intervention participants. Exactly **62 and 58** belong to the combined categories of lost, dead or transferred. Across all follow-up scores only **41 and 43** have any missing value, and only **27 and 31** lack week 24. Of those 120 in the three outcome categories, 66 have a final score in the public file. Some values could already have been filled before release. There is no original missingness flag establishing that history.
- The table labels its dispersions SD. The observed SDs are 2.78, 3.36 and 4.30. Standard errors of 0.156, 0.470 and 1.111 resemble two printed entries, but do not explain the middle 0.04.
- The article requires PHQ-9 ≥5. Twenty-four baseline scores are lower, 18 control and six intervention. A separate earlier screening visit could explain this. The deposited fields cannot establish which visit determined eligibility.

These checks concern a secondary association. This reconstruction does not retest the main adjusted comparison of treatment arms. The linked retrospective registry covers a broader programme and does not independently confirm the specific week-24 analysis. The paper describes simulated training interviews and LOCF explicitly. Neither establishes randomly generated clinical outcomes. Carrying scores forward after death also requires a substantive interpretation, so this reconstruction does not endorse LOCF as the best clinical analysis.

## 3. Nnamdi Azikiwe University staff trial • conflicting summaries and missing details

[Paper, 20 July 2026](https://doi.org/10.1186/s12982-026-02497-7) · [Tables 3 and 6 in publisher PDF](https://link.springer.com/content/pdf/10.1186/s12982-026-02497-7.pdf) · [WHO record PACTR202405808298188](https://trialsearch.who.int/Trial2.aspx?TrialID=PACTR202405808298188)

The registry includes LDL cholesterol and BMI among secondary outcomes. Step counts are a primary outcome. The paper reports a three-group trial with 150 staff. Data are available on request only.

**Reasons for attrition.** [Figure 1 and section 2.3 on page 4](https://link.springer.com/content/pdf/10.1186/s12982-026-02497-7.pdf#page=4) agree that 170 minus 20 leaves 150. The flowchart lists 4 + 4 + 0 = 8 departures for phone incompatibility and 1 + 2 + 9 = 12 withdrawals. Section 2.3 instead reports 9 and 11. A classification or transcription difference could explain this. The discrepancy concerns the reason, not the total.

**Step counts remain unresolved.** The abstract favours both intervention groups. [Table 7, page 11](https://link.springer.com/content/pdf/10.1186/s12982-026-02497-7.pdf#page=11) pairs U = 889 with p = .265 for intervention 2 versus control. Figure 1 and section 2.6 give final group sizes of 50 and 48. For a [standard two-sided Mann–Whitney normal approximation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html), the no-ties null mean is 50 × 48 / 2 = 1,200 and the SD is √(50 × 48 × 99 / 12) = 140.71. This gives p = .02709 without continuity correction, or .02734 with it. The usual correction for ties would decrease the variance. This comparison can cross .05 depending on which figure is used. The published group sizes may differ from the numbers with endpoint data. We lack the ranks, row-specific sample sizes and details of any p-value adjustment. The approximation is a diagnostic, not a replacement treatment result. The earlier version of this audit put too much weight on .265.

**Other discrepancies in the abstract.** The [abstract](https://link.springer.com/article/10.1186/s12982-026-02497-7) assigns F = 3.308 to blood sugar and 3.357 to HDL cholesterol. Section 3.3 and [Table 6](https://link.springer.com/content/pdf/10.1186/s12982-026-02497-7.pdf#page=11) agree with each other on 3.354 and 3.308 respectively. The p-values remain .038 for blood sugar and .039 for HDL in both places. A transcription issue is plausible.

**LDL significance.** Table 6 gives F = 0.362, while the surrounding results text gives F = 2.850. Both attach p = .025. For an omnibus comparison with two numerator degrees of freedom and 147 denominator degrees, these give **.6969 and .0610**. Using 146 gives .6969 and .0611. More generally, for denominator degrees ν the upper tail is (1 + 2F/ν)^(−ν/2), at least exp(−F). Even at the upper rounding boundary of 2.850, it exceeds .0578. No choice of denominator degrees reconciles either printed F with .025 under this test. The systolic row works as a control, F = 5.818 gives .00370. Table 7 also reports .025 for an LDL pairwise comparison. A copied cell or a different test may explain it. The correct omnibus result cannot be recovered. Separately, Table 7 pairs U = 1044.5 with .025 for intervention 2 versus control. Under the same no-ties assumptions as for steps the two-sided approximation gives .269. Unknown endpoint samples and tie corrections limit that comparison.

**Height, weight and BMI cannot all describe the same baseline sample under the usual definition.** Table 3 gives height 162.27 ± 13.03, weight 84.53 ± 17.58 and BMI 26.22 ± 6.53. Assuming centimetres, kilograms and kg/m², a necessary upper bound computed using all three reported summaries is **76.74 kg**, below even 84.525 kg. This calculation allows arbitrary correlations.

Let H be height in metres, W weight, B BMI, h mean height and E the empirical average. If W = BH² for each person, then W = h²B + (H−h)√(WB) + h(H−h)B. Apply Cauchy–Schwarz twice and use E(WB) ≤ E(W)E(B) + SD(W)SD(B). This gives

    E(W) ≤ h² E(B) + SD(H) [√(E(W) E(B) + SD(W) SD(B)) + h SD(B)].

The script rounds every input on the right upwards by half the last printed unit and uses the larger sample SDs directly. This avoids the invalid shortcut of dividing mean weight by squared mean height. Different subsets, reporting units, a mismatched column or a different BMI calculation could break the assumptions. The published summaries need reconciliation. The 76.74 kg value is the right-hand side evaluated with the printed mean weight and rounding allowances. It is not a corrected mean, a predicted weight or a sharp maximum. Table 3 gives no units for these rows.

## 4. Two Bayelsa articles • two March t-test discrepancies and conflicting June labels

[Breastfeeding, 6 March 2026](https://ijhmr.com/wp-content/uploads/2026/03/2.pdf) · [Zenodo version](https://zenodo.org/records/18954327) · [Return to routine activities, 3 June 2026](https://doi.org/10.1186/s12884-026-09376-8) · [WHO record PACTR202509662932971](https://trialsearch.who.int/Trial2.aspx?TrialID=PACTR202509662932971)

Both reports list Bayelsa Medical University and Niger Delta University and describe the same sites, dates, arm sizes and registration. The [registry](https://pactr.samrc.ac.za/TrialDisplay.aspx?TrialID=36026) includes breastfeeding among household functions. Page 4 of the [June report](https://link.springer.com/content/pdf/10.1186/s12884-026-09376-8.pdf) defines return by the first listed activity, omitting breastfeeding. The March report asks a different question about time to breastfeeding. The definition difference is material, but neither article asserts that these two tables use the same endpoint. The March paper puts 107 women below one day to breastfeeding, while the June paper counts only 36 returning to household functions by day seven. If breastfeeding counted as a qualifying first activity for the same women, at least 107 would qualify by then. The two observed counts are not directly comparable. Separate outcome definitions explain how the two papers can coexist. The public registration was retrospective and does not supply a numerical results table.

| Article and endpoint | n | Printed t | Printed p | Two-sided p implied by t |
|---|---:|---:|---:|---:|
| March Table III, initiation, ITT label | 87 + 88 | 2.92 | <.001 | .00397 |
| March Table III, per protocol | 87 + 84 | 3.01 | <.001 | .00301 |
| June Table 2, household | 89 + 90 | 2.32 | <.001 | .02148 |
| June Table 2, community | 89 + 90 | 7.76 | <.001 | 6.51 × 10⁻¹³ |

**March.** [Table III, page 5](https://ijhmr.com/wp-content/uploads/2026/03/2.pdf#page=5) gives two t statistics whose probabilities exceed .001. Both remain below .05. The [abstract](https://ijhmr.com/wp-content/uploads/2026/03/2.pdf#page=1) explicitly pairs t = 2.92 with p < .001. The table also gives risk ratios, so a printed p-value might come from a different analysis. It cannot be obtained from the t statistic in its row.

**June.** The [abstract](https://link.springer.com/article/10.1186/s12884-026-09376-8) explicitly pairs t = 2.32 with p < .001 for household functions. That combination is inconsistent. The usual two-sided t-test gives .02148, which is still below .05. The [table on page 5](https://link.springer.com/content/pdf/10.1186/s12884-026-09376-8.pdf#page=5) separately marks both p-values as Fisher’s exact tests, although the rows show means and t statistics and the methods specify t-tests for means. No contingency table is specified for those probabilities. A copied value, an alternative analysis or a stray footnote is possible. The earlier audit treated the June table as unambiguous. The abstract establishes a reporting discrepancy, while the actual test behind the table remains uncertain. For community functions, the abstract gives 7.75 and the table gives 7.76. Both imply p < .001.

For the last column we use pooled degrees of freedom n₁+n₂−2. Even an infinite-df one-sided t-test allowing rounding cannot get the first three below .001. Both papers’ footnotes conflate standard deviation and standard error. The displayed t statistics and sample sizes are sufficient for the last column. If the spreads are SDs, Welch tests retain the same threshold conclusions. The journal and Zenodo March PDFs differ in layout and affiliation wording but agree on the relevant statistics.

The March prose reports arm medians of two and one days. If exact, only 43 of 87 and 44 of 88 can be strictly below one day, at most 87 in total. Tables IV and V imply 107. The paper explicitly states that some times were fractions of days on page 190. A rounded median of one day could hide a median below one. An inclusive bin labelled with a strict inequality could also explain this. The medians are not a confirmed contradiction. I do not count 180 versus 179 as unexplained. The March paper describes one exclusion after allocation.

## 5. Port Harcourt • different units and limits on interpretation

[Hyoscine trial, 9 February 2026, Table 6, p. 281](https://www.scirp.org/pdf/jbm_2153652.pdf#page=9). The University of Port Harcourt and its teaching hospital are listed. Neonatal intensive-care admissions are 4/64 and 7/64. The hyoscine arm’s indication counts sum to six and use six as denominator. Multiple indications per newborn could explain this, though the narrative describes percentages of admissions. A conventional two-sided Fisher test gives .530 for the admissions, compared with .3 printed. A one-sided test gives approximately .265, which rounds to .3. The direction and conventional .05 decision are unaffected. I found no trial identifier in the paper. This is a denominator question, not an established error. The two-sided calculation uses probability ordering as in the [Fisher exact test reference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.fisher_exact.html).

The stronger issue is what the article demonstrates. [Table 4, p. 280](https://www.scirp.org/pdf/jbm_2153652.pdf#page=8) reports a difference test. Using 64 per group, the reported means and SDs give 295.1 − 293.6 = 1.5 minutes and a 90% interval of −7.07 to 10.07 minutes. Without a prespecified numerical equivalence margin we cannot assess equivalence. The separate fetal heart rate p-value in Table 3 compares the two arms at 30 minutes, not a paired change since baseline. See [claim checks](CLAIMS.md) for the full qualifications.

## What the public code and registered results establish

I looked for a chain from a random draw through a measured variable to a named result. A simulation flag alone is insufficient. I separated allocation, training examples, sensitivity analysis, missing-data handling, resampling, masking and synthetic comparison groups from purported measurements. I found no defensible seed-to-observation match. Static inspection cannot exclude undisclosed code or establish the provenance of hard-coded numbers.

**Nigerian trial with an analysis report.** The [HELP trial, 31 December 2025](https://doi.org/10.1371/journal.pntd.0013454) lists the University of Ibadan Teaching Hospital clinical trials unit. [ISRCTN10093277](https://www.isrctn.com/pdf/ISRCTN10093277) gives final enrolment 130 and healing rate and time to re-epithelialisation as primary measures. The [S3 final analysis report, Table 8](https://doi.org/10.1371/journal.pntd.0013454.s003) and article Table 2 agree on 16/65 and 19/65 healed, adjusted HR 1.26 (0.64–2.47). The random sequence concerns allocation. The registry links the results article. This comparison checks aggregate results. I could not refit the model. Crossref records a 6 January 2026 version update. Published review history already discusses endpoint clarity.

**Boundary checks involving University of Abuja coauthors.** The following two international papers have an explicit Abuja author affiliation. They are kept separate from the five Nigerian-site findings. Neither establishes the nationality of a contributor, who submitted the manuscript, or who wrote the code.

- The [C-QIP paper, 29 September 2026](https://doi.org/10.1371/journal.pmed.1004932) concerns an Indian trial. The [pinned Stata file](https://github.com/dimplekondal/C-QIP/blob/4f102293acae231f90ad16c55c423730c6858768/CQIP_Paper_dofile.do#L257-L347) is byte-identical to the file inside the [Zenodo release](https://doi.org/10.5281/zenodo.21899784). Lines 257–285 build a grid from IDs and visit values, then merge it with the analysis file. Lines 287–347 assign identifiers, treatment and site to missing visits. Some assignments depend on row positions, making verification dependent on the original sort order. This does not show random outcome creation. For the coronary medication bundle, [line 200](https://github.com/dimplekondal/C-QIP/blob/4f102293acae231f90ad16c55c423730c6858768/CQIP_Paper_dofile.do#L200) sums medication indicators. [Line 376](https://github.com/dimplekondal/C-QIP/blob/4f102293acae231f90ad16c55c423730c6858768/CQIP_Paper_dofile.do#L376) tabulates end-of-study values and [lines 465–476](https://github.com/dimplekondal/C-QIP/blob/4f102293acae231f90ad16c55c423730c6858768/CQIP_Paper_dofile.do#L465-L476) recode all four drugs and fit a model using visit as a covariate. Printed counts yield 88/151 = 58.3% and 47/145 = 32.4%. The underlying files are restricted. The adjusted RR cannot be verified from the percentages alone.
- A [21 September 2026 secondary analysis](https://doi.org/10.1161/CIRCULATIONAHA.126.080934) reports 834 randomized to dual therapy. [NCT04518293 results](https://clinicaltrials.gov/study/NCT04518293?tab=results), posted before the paper window, give 282 + 276 + 276 = 834. Week-12 home systolic BP contrasts against a common triple arm imply TI minus TA of −2.95 and TI minus AI of −1.93 mmHg, compared with −3.1 and −2.1 in the paper. The registry uses a repeated-measures mixed model and the paper describes a separate hierarchical analysis. These are model-dependent differences, insufficient to establish an error.

The four WHO records linked in sections 1–4 contain study descriptions without posted numerical results in the versions checked. **I did not establish an unexplained contradiction with independently posted registry results.** The strongest comparisons are against released datasets, the printed test definitions and the registered list of activities. The absence of public code is a limit on verification.

## Search, scope and prior discussion

I used the Valyu Search API through its connected tool, with both date bounds on all 14 initial searches. Five [claim searches](evidence/valyu-followup.json) and five [correction searches](evidence/valyu-recheck.json) followed. The [query log](evidence/valyu.json) contains 263 ranked hits before deduplication, including irrelevant results. Examples include the Kano paper in v8, Bayelsa papers in v0 and v9, the university staff trial in v2 and v4, the TB study in v12 and HELP in v5. Publication date determined inclusion, even when a paper was submitted or its dataset deposited earlier.

A complementary [Europe PMC search](scripts/discovery.py) returned 102 records with a Nigerian affiliation and randomization terms. I chose 35 likely relevant full texts for a [link scan](scripts/links.py), prioritizing human interventions and accessible supplements. The [screening log](evidence/screen.csv) records this selection. It is a discovery set, including false positives, protocols and other exclusions. It is not a count of eligible trials. A paper could be found in both systems. I prioritized retrievable measurements and checkable arithmetic. No population prevalence can be inferred.

I used author affiliations at Nigerian universities or teaching hospitals as the verifiable scope criterion. All six papers covering the five trials in sections 1–5 report work in Nigeria. I did not infer citizenship, degrees, academic rank, submitter identity or responsibility from names. I excluded an NGO-only Nigerian affiliation from the core audit. I also set aside pregnancy workbooks after encountering a potentially identifying column heading. No identifying fields or participant records are included in this package. No authors or institutions were contacted and no study code was executed.

**Prior discussion.** On 17 December 2026 I checked [Crossref update metadata](evidence/notices.json), publisher pages, [Kano reader comments](https://journals.plos.org/plosone/article/comments?id=10.1371/journal.pone.0339771), [TB reader comments](https://journals.plos.org/mentalhealth/article/comments?id=10.1371/journal.pmen.0000636), and [indexed searches](evidence/prior-search.json) for DOIs, identifiers, distinctive figures, corrections, PubPeer and Audit Science. Both comment counters read zero. I found no indexed prior account of the four reversed probabilities or the TB table reconstruction, and no linked correction resolving them. PubPeer returned HTTP 403 on direct checks. Indexed coverage and the Audit Science homepage are incomplete. **Priority is unverified.** The second pass repeated the [Crossref and PLOS checks](evidence/notice-recheck.json) and searched for notices on all six papers. No resolving update was found in those sources. The BMC reviews had already raised some Bayelsa concerns.

## Where this adds value relative to Audit Science

[Audit Science](https://audit.science/) features image comparisons, repeated measurements and numerical reconstruction. Its homepage sample included finding 4042 about a candidate seeded stream. The homepage alone cannot show whether a paper was previously audited. For this corpus the highest-yield approach is to join supplements to published tables, keeping the unit of analysis intact. Start with the four reversed probabilities because they can be verified from printed counts alone. Next check the pairing and rating definitions against each release, then compare outcome-specific missingness with both the narrative and table labels. Link companion papers by trial number before interpreting a changed endpoint. Reserve random-stream searches for evidence of a generator, an ordered output and a documented path into an empirical claim. No such chain emerged here.

The [reproduction guide](README.md) links the code, exact inputs and aggregate output. No clinical advice or judgment about an individual follows from this review.
