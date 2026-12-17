# Beyond the numbers • claim checks and peer review

Independent evidence review, 17 December 2026. Read with the [label definitions and questions for reviewers](REVIEW-NOTES.md) and [numerical report](REPORT.md). This independent audit has not undergone peer review. Selection is by public Nigerian author affiliation and trial location. Each note concerns a specific claim.

## How to read the review evidence

One paper has public reports. Two PLOS pages explicitly mark the individual research articles as peer-reviewed. For the other three, only a journal-level description of review could be verified. A missing public report does not imply a missing review. A review label does not establish that anyone checked the underlying data.

See the [revision record](RECHECK.md), [Valyu claim searches](evidence/valyu-followup.json) and [correction searches](evidence/valyu-recheck.json). The [check log](evidence/claim-checks.json) captures text anchors and hashes for publisher pages, citation records, reports and responses. The assessments below also use manual comparisons with paper and registry sections. A phrase match cannot establish the meaning of a passage. No correcting notice resolving these comparisons was located in the sources checked. Prior coverage may be incomplete.

## 1. Childhood dental care

Bayero University, Kano · Aminu Kano Teaching Hospital · Lagos University Teaching Hospital  
Randomised split-mouth trial · 33 children

[Comparison of chemo-mechanical and conventional caries removal methods in 6-to-12-year-old children: Randomized clinical trial](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0339771)  
PLOS One · 16 Jan 2026 · [Publisher confirmed](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0339771)

*Reproduced* · **Do the treatment times match?** The workbook gives mean times of 692.36 seconds for gel and 266.91 seconds for conventional treatment. Both agree with Table 3 to the reported precision.

*Clarification needed* · **How many children had a negative rating with gel?** The discussion on page 9 suggests the children showed no negative behaviour with gel. Table 4 and the public workbook both record three negative ratings out of 33. The sentence may describe the majority, but it cannot apply to every child.

*Correction suggested* · **Which confidence interval belongs to the gel?** The results on page 5 pair a mean gel time of 692.4 seconds with an interval of 351.6–499.3 seconds. Table 3 and the workbook agree that this interval belongs to the difference between treatments. The gel mean’s own 95% interval is 605.1–779.6 seconds. The comparison still favours faster drilling.

**What did the observer rate?** Scoring began at anaesthesia. Conventional treatment included a local injection, while gel treatment used topical anaesthesia. The authors say much of the negative behaviour occurred during injections. The score covers the whole procedure, so it cannot isolate the drill’s effect.

*Clarification needed* · **Did the analysis preserve the pairs?** Each child received both treatments. The protocol and methods name a paired Wilcoxon test. Table 4 instead labels the result as chi-square. Treating the printed counts as independent gives 23.45 after rounding, matching the paper. The workbook gives six children scoring higher with each method and 21 ties. An exact paired test on those ratings gives p = 1. This cannot establish equal effects or tell us which file was analysed.

*Clarification needed* · **Do the subgroups agree with the workbook?** Only the gel-by-age counts match across all cells of Table 5 and S3. For girls receiving gel, the printed counts are 1 negative, 7 positive and 5 definitely positive. S3 gives 2, 9 and 2. The gel totals agree after combining boys and girls. Both drilling breakdowns also differ. See the audit report for every cell.

*Correction suggested* · **Which probability does Table 5 report?** All four test statistics agree with the printed counts. The four p-values match the lower tail. For the stated likelihood-ratio test, the p-value uses the upper tail. Check which probability was copied into the table.

**Related numerical check.** Using the counts printed in Table 5, all four p-values match the lower tail after rounding. In the one comparison whose counts also match S3, gel by age, the usual upper tail gives 0.00586 versus 0.994 in print. An exact test gives 0.00879. This is an exploratory association within the gel group.

**For reviewers** — Do Table 4 and workbook S3 use the same assessment time and rating codes? Compare the paired ratings before interpreting the treatment difference.

[Table 4](https://doi.org/10.1371/journal.pone.0339771.t004) · [Table 5](https://doi.org/10.1371/journal.pone.0339771.t005) · [Workbook S3](https://doi.org/10.1371/journal.pone.0339771.s003) · [Protocol S2](https://doi.org/10.1371/journal.pone.0339771.s002) · [PACTR202310877678533](https://trialsearch.who.int/Trial2.aspx?TrialID=PACTR202310877678533) · [Table 3](https://doi.org/10.1371/journal.pone.0339771.t003) · [Results, page 5](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0339771&type=printable#page=5)

## 2. Tuberculosis & depression

Nnamdi Azikiwe University, Awka · Department of Mental Health  
Non-randomised controlled trial · 442 participants

[Effectiveness of integrated tuberculosis and depression treatment led by non-specialist health workers versus standard care among persons with tuberculosis in a low-resource setting: A quasi-experimental non-randomized controlled trial](https://journals.plos.org/mentalhealth/article?id=10.1371/journal.pmen.0000636)  
PLOS Mental Health · 21 Sep 2026 · [Publisher confirmed](https://journals.plos.org/mentalhealth/article?id=10.1371/journal.pmen.0000636)

*Reproduced* · **Can we recover the three published means?** Using the 384 available scores in S1 gives 1.82, 1.64 and 7.33 when we truncate to two decimal places. These match Table 4. The file alone cannot show how each score was obtained.

*Correction suggested* · **Was the cited trial restricted to people with HIV?** The discussion on page 9 describes reference 11 as a trial in people with HIV. Anjara and colleagues enrolled general adult primary-care patients in Indonesia using a mental health screen. HIV status did not define that cohort. This may be a citation mix-up and says nothing about individual patients’ HIV status.

*Correction suggested* · **Which source is the Rouf study?** The discussion cites Rouf and colleagues as reference 18, which lists WHO guidance. Reference 19 is the Rouf study, cited correctly later in the paper. This looks consistent with a numbering error.

**Can the analysis separate treatment from geography?** Eight southern local government areas received integrated care. The two northern areas served as controls. The authors acknowledge differences between sites. This allocation makes a regional effect difficult to separate from the effect of care.

*Could not verify* · **Which scores count as observed?** The file shows 58 missing week 24 scores across both arms. The paper reports carrying scores forward for 120 participants. Some values may already have been filled. We use “available” to mean present in the file. The reconstruction does not establish a clinical score after death.

*Correction suggested* · **How does the paper define PHQ-9?** The methods and Table 3 use Patient Health Questionnaire. The Table 2 note says Physical Health Questionnaire. Aligning the names would help readers identify the instrument.

*Clarification needed* · **Which social support scale was used?** Page 6 and the protocol give a range of 3–15. Reference 15 gives 3–14 for the standard Oslo scale. Social support appears in Table 3, but S1 has no clearly labelled social support score. An adapted questionnaire or a description error could explain the difference. The item coding would help check the adjusted analysis.

**Related numerical check.** The printed 1.64 matches 51 available scores if truncated to two decimals. Carrying each person’s last score forward gives 5.598 across 97 records in that group. The printed means and the marked footnote fit different calculations. We cannot tell how the file was processed before release. This check concerns TB outcome groups, not the main comparison of treatment arms.

**For reviewers** — Which week 24 values were filled in before the file was released? Showing the group sizes before and after filling gaps would help readers reconcile Table 4 with the text.

[Table 4](https://doi.org/10.1371/journal.pmen.0000636.t004) · [Data S1](https://doi.org/10.1371/journal.pmen.0000636.s001) · [Protocol S3](https://doi.org/10.1371/journal.pmen.0000636.s003) · [PACTR202501828312848](https://trialsearch.who.int/Trial2.aspx?TrialID=PACTR202501828312848) · [Reference 11](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0224724) · [Rouf study](https://doi.org/10.1016/j.jctube.2021.100281) · [Table 2](https://doi.org/10.1371/journal.pmen.0000636.t002) · [Table 3](https://doi.org/10.1371/journal.pmen.0000636.t003) · [Oslo scale · ref. 15](https://pmc.ncbi.nlm.nih.gov/articles/PMC6050647/)

## 3. Mobile health & exercise

Nnamdi Azikiwe University, Awka · University staff trial  
Three-group randomised trial · 150 staff

[A three group randomised controlled trial on effectiveness of mobile application based performance feedback interventions on cardiovascular risk factors among Nigerian university staff](https://link.springer.com/article/10.1186/s12982-026-02497-7)  
Discover Public Health · 20 Jul 2026 · [Journal policy only](https://link.springer.com/journal/12982/submission-guidelines)

*Reproduced* · **How many staff remained in the analysis?** Both the flowchart and section 2.3 show 20 departures. Subtracting these from the 170 enrolled gives the reported 150 participants.

*Clarification needed* · **How were the reasons for leaving classified?** Section 2.3 attributes nine departures to incompatible phones and eleven to withdrawal. Figure 1 shows eight and twelve respectively across the three groups. Both total 20, leaving 150 for analysis. The reason for one departure may have been classified differently.

*Clarification needed* · **Do the blood sugar and cholesterol statistics match?** The abstract gives F = 3.308 for blood sugar and 3.357 for HDL cholesterol. Section 3.3 and Table 6 give 3.354 and 3.308, respectively. The p-values stay the same across these passages. A transcription error could explain the differences.

*Clarification needed* · **Is the activity goal daily or weekly?** Section 2.6 sets a daily target of 150 Heart Points and equates it to the WHO minimum of 150 moderate minutes per week. Google Fit counts one point per moderate minute and two per vigorous minute. At moderate intensity the stated daily target adds up to 1,050 minutes per week. The intended instructions remain unclear.

*Correction suggested* · **Where does reference 18 lead?** The bibliography attributes a workplace stress review on pages 920–933 to Eddy, Herman and Reinke. Its DOI, 10.1037/edu0000187, identifies a CARE for Teachers intervention paper by Jennings and colleagues on pages 1010–1028. Crossref and the original title page both identify the CARE paper. An incorrect DOI is enough to explain this mismatch.

*Could not verify* · **Did the group without reminders take more steps?** The abstract claims both groups improved more than controls. For the group without reminders versus control, Table 7 gives U = 889 and p = 0.265. With the 50 and 48 people shown in Figure 1, a standard two-sided approximation gives about 0.027. These would lead to different decisions at 0.05. Row-specific sample sizes, ranks and any adjustments are unavailable. We cannot settle this comparison.

*Clarification needed* · **Which LDL cholesterol result is supported?** Table 6 prints F = 0.362 and section 3.3 prints F = 2.850. Both give p = 0.025. For a three-group F test with 2 and 147 degrees of freedom, the results are 0.6969 and 0.0610 respectively. Changing the denominator degrees of freedom cannot reconcile either value with 0.025. A different test or misplaced value could explain the mismatch.

**Related numerical check.** The 76.74 kg figure is a mathematical bound evaluated with the published summaries. It is not an estimate of actual weight. The table omits units for these rows. Different samples, units, a transcription error or a different BMI calculation could explain the conflict. Individual data are available only on request.

**For reviewers** — Could Table 3 give the units and sample size for each measurement? Those details would show whether the weight, height and BMI summaries are comparable.

[Tables 3, 6 & 7](https://link.springer.com/content/pdf/10.1186/s12982-026-02497-7.pdf) · [PACTR202405808298188](https://trialsearch.who.int/Trial2.aspx?TrialID=PACTR202405808298188) · [WHO guidance](https://www.who.int/initiatives/behealthy/physical-activity/) · [Google Fit](https://support.google.com/fit/answer/7619539?hl=en-GB) · [DOI metadata](https://api.crossref.org/works/10.1037/edu0000187) · [CARE title page](https://files.eric.ed.gov/fulltext/ED641497.pdf) · [Figure 1 and section 2.3](https://link.springer.com/content/pdf/10.1186/s12982-026-02497-7.pdf#page=4) · [Mann–Whitney method](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html) · [Abstract and results](https://link.springer.com/article/10.1186/s12982-026-02497-7)

## 4. Caesarean recovery

Bayelsa Medical University · Niger Delta University  
Randomised trial · Two reports from one registration

[Is Breastfeeding Initiation Earlier After Uncomplicated Caesarean Delivery Following the Ultra-Short Stay Post-Operative Management Protocol than The Traditional Protocol? A Randomized Controlled Trial](https://ijhmr.com/wp-content/uploads/2026/03/2.pdf)  
International Journal of Health & Medical Research · 6 Mar 2026 · [Journal policy only](https://ijhmr.com/about/)

[Return to routine household and community functions following uncomplicated caesarean delivery: ultra-short versus traditional hospital-stay; a randomized controlled trial](https://link.springer.com/article/10.1186/s12884-026-09376-8)  
BMC Pregnancy and Childbirth · 3 Jun 2026 · [Public reports](https://link.springer.com/article/10.1186/s12884-026-09376-8/peer-review)

*Reproduced* · **Does the June community result agree?** Both the abstract’s t = 7.75 and Table 2’s t = 7.76 imply p < 0.001 for the community comparison. This checks the reported threshold under a t-test. The table’s footnote leaves the test used in the analysis unclear.

*Could not verify* · **Can we tell how many newborns started breastfeeding in the first hour?** The March article describes early initiation of breastfeeding using the WHO first-hour definition. The shortest category in the reported timing tables is under one day. It cannot tell readers how many newborns met the first-hour goal. An earlier average is a different question.

*Clarification needed* · **What counts as a household activity?** The retrospective registration includes breastfeeding among household activities. The June paper defines return by the first activity in a list that omits breastfeeding. March reports 107 women starting breastfeeding before day one. June reports 36 resuming listed household tasks by day seven. These are different outcomes and the two counts can coexist. The registration alone cannot establish when the definitions were chosen.

**Can the result be attributed to discharge time alone?** The protocols also differed in chewing gum, oral intake, mobilisation and catheter removal. An open review had already raised this point. The authors confirmed that gum was part of the package and that the first qualifying activity defined return. The trial compares care packages.

*Correction suggested* · **Are the measures of spread labelled clearly?** March Table III and June Table 2 treat standard deviation and standard error as interchangeable in their notes. They measure different things. The p-values shown here use the printed t statistics and sample sizes directly, so they do not depend on interpreting those notes.

*Correction suggested* · **How do the June household figures compare?** For household activities the abstract pairs t = 2.32 with p < 0.001. With 89 and 90 participants, a two-sided pooled t-test gives p = 0.02148. The abstract’s pair is inconsistent. Table 2 also marks the p-value as Fisher’s exact test, which would need category counts. The intended test remains uncertain.

**Related numerical check.** The March abstract explicitly pairs t = 2.92 with p < 0.001. Table III also shows risk ratios, so a p-value could have been drawn from another comparison. The printed probabilities cannot be reproduced from the t statistics. The June paper measures return to activities and has a separate reporting issue.

**For reviewers** — For March, which test produced each p-value in Table III? For June, could the abstract and Table 2 identify which comparisons used a t-test and which used Fisher’s exact test?

[PACTR202509662932971](https://pactr.samrc.ac.za/TrialDisplay.aspx?TrialID=36026) · [WHO record](https://trialsearch.who.int/Trial2.aspx?TrialID=PACTR202509662932971) · [WHO definition](https://www.who.int/tools/elena/interventions/early-breastfeeding) · [March deposit](https://zenodo.org/records/18954327) · [June methods](https://link.springer.com/content/pdf/10.1186/s12884-026-09376-8.pdf#page=4) · [March Table III](https://ijhmr.com/wp-content/uploads/2026/03/2.pdf#page=5) · [June Table 2](https://link.springer.com/content/pdf/10.1186/s12884-026-09376-8.pdf#page=5) · [June abstract](https://link.springer.com/article/10.1186/s12884-026-09376-8) · [April review](https://static-content.springer.com/openpeerreview/art%3A10.1186%2Fs12884-026-09376-8/12884_2026_9376_ReviewerReport_V3_R6.pdf) · [Author response](https://static-content.springer.com/openpeerreview/art%3A10.1186%2Fs12884-026-09376-8/12884_2026_9376_AuthorComment_V5.pdf)

## 5. Hyoscine in labour

University of Port Harcourt · University of Port Harcourt Teaching Hospital  
Double-blind randomised trial · 128 participants

[Effect of Hyoscine Butyl Bromide on the Duration of First Stage of Labour at a Tertiary Health Facility in Southern Nigeria](https://www.scirp.org/journal/paperinformation?paperid=149490)  
Journal of Biosciences and Medicines · 9 Feb 2026 · [Journal policy only](https://www.scirp.org/journal/FAQ?JournalID=2435)

*Reproduced* · **Do the listed reasons add up?** Adding the indication counts in Table 6 gives six reasons in the hyoscine group and seven in the placebo group. These agree with the denominators used for the reasons. They count indications, which can differ from the number of babies.

*Could not verify* · **Did the study demonstrate equivalence?** The study describes an equivalence design. Sections 2.2–2.3 give a symbol for the margin but no numerical value we could locate. Table 4 reports p = 0.8 for a difference in first-stage duration. That test detected no difference, but it cannot establish that any effect was small enough to be clinically negligible.

**How much uncertainty remains?** From Table 4, the mean difference in first-stage duration is 1.5 minutes (295.1 minus 293.6). A two-sided 90% interval is approximately -7.07 to 10.07 minutes, using the rounded SDs 29.0 and 29.5, 64 per group and a pooled t distribution with 126 degrees of freedom. This illustrates the uncertainty. Equivalence would require a justified margin specified in advance.

*Clarification needed* · **What did the heart-rate comparison test?** The conclusion describes a significant increase after treatment. At 30 minutes, Table 3 reports 143.4 versus 140.6 beats per minute. Its p = 0.04 tests a difference between groups. It does not test the change from baseline within either group.

*Could not verify* · **Can the original plan resolve this?** No trial registration identifier was located in the article. A separate prespecified margin or analysis plan could change the assessment. The public paper alone leaves the equivalence claim unverified.

**Related numerical check.** For four admissions out of 64 versus seven out of 64, the two-sided Fisher exact p-value is 0.530. A one-sided value of 0.265 rounds to the printed 0.3. The article does not specify the tail. Neither calculation reaches 0.05.

**For reviewers** — Could the Table 6 note specify whether one newborn could have several reasons for admission and which total the percentages use?

[Trial PDF](https://www.scirp.org/pdf/jbm_2153652.pdf) · [Table 6](https://www.scirp.org/pdf/jbm_2153652.pdf#page=9) · [Equivalence methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9106130/) · [Tables 3 and 4](https://www.scirp.org/pdf/jbm_2153652.pdf#page=8)

## What reviewers had already raised

The [BMC history](https://link.springer.com/article/10.1186/s12884-026-09376-8/peer-review) contains nine reports across two manuscript versions and two author responses. Reports are documents, not nine distinct reviewers. The [6 April review](https://static-content.springer.com/openpeerreview/art%3A10.1186%2Fs12884-026-09376-8/12884_2026_9376_ReviewerReport_V3_R6.pdf) raised the definition of return and chewing gum. The [response](https://static-content.springer.com/openpeerreview/art%3A10.1186%2Fs12884-026-09376-8/12884_2026_9376_AuthorComment_V5.pdf) addresses both on page 3. These points were already public.

The [20 May report](https://static-content.springer.com/openpeerreview/art%3A10.1186%2Fs12884-026-09376-8/12884_2026_9376_ReviewerReport_V5_R6.pdf) recommended rejection over the grouping of times and secondary analyses, while supporting the basic trial design. Other reports on [17 May](https://static-content.springer.com/openpeerreview/art%3A10.1186%2Fs12884-026-09376-8/12884_2026_9376_ReviewerReport_V5_R1.pdf) and [23 May](https://static-content.springer.com/openpeerreview/art%3A10.1186%2Fs12884-026-09376-8/12884_2026_9376_ReviewerReport_V5_R5.pdf) described clearer reporting or resolved concerns. The paper was published. These are reviewer opinions, not findings of wrongdoing. All [eleven document links](evidence/review-links.json) are available.

For the staff trial, see the peer-review step of the submission guidelines. For the March breastfeeding paper, see also the [reviewer policy](https://ijhmr.com/reviewer-policy/). The journal FAQ for the labour paper describes the review process. None of these sources gives an article-specific review record for those three papers.
