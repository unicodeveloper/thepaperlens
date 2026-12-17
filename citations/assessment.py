"""Human decisions. An individual check doesn't validate every use of the reference."""
from checks import *
from extra import probes
from extract import sizes
import csv,math
guide={
'D':'Childhood dental care','T':'Tuberculosis and depression','M':'Mobile health and exercise','B':'Breastfeeding after caesarean','C':'Return to routine activities','H':'Hyoscine in labour','S':'Student antimalarial survey','L':'Lagos dumpsite study','P':'Parkinson’s in Lagos','G':'Schistosome genetics','N':'NaijaFacts'}
def pub(id):return f'https://pubmed.ncbi.nlm.nih.gov/{id}/'
def doi(id):return 'https://doi.org/'+id
def pmc(id):return f'https://pmc.ncbi.nlm.nih.gov/articles/PMC{id}/'
# These replace false positives from bibliographic retrieval, never the displayed reference.
urls=direct()
sources2={**{k:v for k,v in urls.items() if '-' not in k and len(k)>1},**urls2}
sources2.update({
'D9':'https://www.itto.int/files/itto_project_db_input/2960/technical/BOOK%203.pdf#page=106',
'D12':'https://www.aapd.org/research/oral-health-policies--recommendations/behavior-guidance-for-the-pediatric-dental-patient/',
'D13':'https://www.academia.edu/34065882/Microbiology_BIOL_275_ENUMERATION_OF_MICROORGANISMS',
'D14':'https://www.bmj.com/content/340/bmj.c332',
'D31':'https://www.walshmedicalmedia.com/archive/ohdm-volume-15-issue-3-year-2016.html',
'T16':'https://www.researchgate.net/publication/259589983_Psychometric_Properties_of_the_3-Item_Oslo_Social_Support_Scale_among_Clinical_Students_of_Bayero_University_Kano_Nigeria',
'T18':'https://iris.who.int/bitstream/handle/10665/43821/9789241596312_eng.pdf?sequence=1',
'B13':pub(12862072),'B8':doi('10.1002/9780470987230.ch32'),'C13':doi('10.1002/9780470987230.ch32'),'C14':urls2['B9'],'C18':'https://www.medicalnewstoday.com/articles/323229',
'H3':'https://www.ncbi.nlm.nih.gov/books/NBK544290/','H10':pub(25821288),'H13':urls2['H13']+'#page=75',
'S20':urls2['S20a'],'L1':'https://academicjournals.org/journal/AJEST/article-stat/F97FE1F14998',
'P1':doi(probes['P1']),'P2':doi(probes['P2']),'P5':'https://www.census.gov/newsroom/press-releases/2020/aging-in-africa.html','P6':'https://www.who.int/publications-detail-redirect/9789240050983/','P10':urls2['P10a']+'#page=40','P15':pub(9923759),'P16':pub(26495380),
'G59':pub(30086805),'G93':'https://escholarship.org/uc/item/1h3515gn','G105':'https://www.researchgate.net/publication/258565830_BioEdit_An_important_software_for_molecular_biology',
'P34':'https://www.afro.who.int/sites/default/files/2017-06/report-of-the-commission-on-womens-health-in-the-african-region---full-who_acreport-comp%20%281%29.pdf',
'C8':'https://www.routledge.com/search?kw=Obstetrics%20and%20Gynaecology%20Luesley%20Baker'})
registered={'M18','M48','L4','L11'}
broken={'M45','M47','M52','M53','B5','C1','L3','L5','L12'}
pointers={'H17':'https://bjsrg.uobasrah.edu.iq/article_55375.html','H26':pmc(3253756),'P24':pub(24976103),'T18':pub(34888421),'S23':pmc(8194216),'S22':pmc(7457820),'T11':'https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0224724','L15':urls['L15']+'#page=5','H9':pub(41946689),'D10':urls2['D10']+'#page=4','P17':'https://seer.cancer.gov/stdpopulations/stdpop.19ages.html','S24':urls2['S24']+'#page=8','M14':'https://pmc.ncbi.nlm.nih.gov/articles/PMC9133983/','M40':pmc(10625093),'L13':urls2['L13']+'#page=6','D9':urls['D']+'#pone.0339771.ref009','M52':urls2['M52'],'H13':urls2['H13']+'#page=75'}
for k in broken|registered:
    if k not in ('M18','L12'): pointers[k]=doi(replace['B5' if k=='C1' else k])
pointers.update({'M18':urls2['M18'],'L12':urls['L12'],'M45':pub(25313586),'M48':pub(39954854),'M53':pub(40118869),'L4':pub(20696466),'L3':pub(15388270),'B5':pub(30860197),'C1':pub(30860197)})
notes={}
def add(keys,kind,text):
    for key in keys.split():
        assert key in ref and key not in notes,key
        notes[key]=(kind,text)
def same(keys,text):add(keys,'Supported detail',text)
def ask(keys,text):add(keys,'Clarification needed',text)
def fix(keys,text):add(keys,'Correction suggested',text)
def unknown(keys,text):add(keys,'Could not verify',text)
def info(keys,text):add(keys,'Context only',text)
def repeat(keys,text):add(keys,'Reproduced',text)
fix('D9','Page 3 cites [9] for the sample-size formula. The PDF and PLOS HTML list a charcoal trade article. A forestry bibliography corroborates that title. The intended methods reference remains unknown.')
repeat('D10','Table 4 gives 111,000 and 119,000. Their absolute difference is 8,000. Dividing by the root mean square of the two SDs gives 0.08633, consistent to three decimals. This does not verify the sample size for a paired design.')
ask('D23','The trial attributes greater bacterial reduction to this paper. The abstract describes fluorescence and similar clinical efficacy. It does report longer treatment time, consistent with a separate claim. Identify the bacterial counts if used.')
same('D22','The comparator achieved greater microbiological reduction. The study used a polymer bur, so it is not an exact replication of the drilling comparison.')
same('D17','The microbiological study reports reductions after excavation by multiple methods. It compares with manual excavation.')
same('D19','The clinical swab paper studies collection and elution. It cannot establish how much the swabs affected this trial.')
same('D30','The review describes less anxiety and discomfort. This supports background context, not the trial’s individual ratings.')
unknown('D13','A matching laboratory manual is indexed. The specific edition and attribution are unclear. Confirm which protocol and dilution factors were used.')
info('D12','The current AAPD behaviour guidance is identifiable. Exact pagination of the cited 2024 manual was not confirmed.')
info('D31','The journal issue and indexed title can be traced. The exact behavioural comparison remains unchecked.')
same('T5','The review gives 39.42% for depression among participants with TB in sub-Saharan Africa. This supports the approximate four-in-ten wording.')
same('T7','The linked news report attributes the workforce estimate to the association. This is a reported estimate, not a staffing census.')
ask('T10','The cited stepped-care trial concerns depression in primary care. A separate HIV study would clarify the specific HIV comparison. Ref 21 concerns HIV.')
fix('T11','Page 9 describes the Indonesian trial as a comparison in persons with HIV. Its eligibility concerns adult primary care attendees screened for mental disorders. It does support a broader non-inferiority comparison. No HIV restriction was located.')
same('T12','The cited article is the study protocol. Registration timing is a separate question.')
same('T14','The named screening instrument matches the cited publication. This does not check a local cut-off or implementation.')
fix('T18','The WHO guidance is relevant to task sharing. On page 9 the citation after Rouf points here instead of the clinical paper listed at both 19 and 26. Its three percentages match Rouf.')
same('T19','The cited study gives 50.5%, 9.4% and 2.5% as described across pages 9–10. The first pointer is [18]. The later association with treatment failure also appears in this source.')
info('T26','The title, DOI and PMID duplicate [19]. Consolidate the reference numbers without changing the evidence count.')
same('T21','The review explicitly considers depression interventions in people living with HIV. Its limitations include small studies and short follow-up.')
ask('T23','The cited study examines symptom trajectories in older Americans. A treatment-response comparison by age needs a specific supporting result.')
info('T27 T28 T29','The grouped sources address TB outcomes or treatment adherence. The recommendation about mental health screening is an inference.')
ask('M6','Page 2 says fewer than a quarter of working adults in sub-Saharan Africa meet an activity benchmark. The paper estimates insufficient activity in adults by region and sex. Neither the population nor the endpoint is equivalent. A worker-specific source is needed.')
same('M3','The cited study reports metabolic syndrome in a university staff sample. Its figures should not be extrapolated to every university.')
same('M14','The 1,850-step figure is present in the introduction, attributed there to Laranjo et al. It is not the pooled estimate of the cited child and adolescent review.')
fix('M18','The DOI resolves to Jennings and colleagues on CARE for Teachers, a programme evaluation. The entry describes an Eddy et al. review. The topic overlaps but the stated authors and title do not match. Intended work unresolved.')
same('M22 M23 M24','Google Fit appears in the cited validation research. Accuracy depends on devices and conditions. These citations do not independently validate this trial’s measurements.')
ask('M36 M37','Page 14 cites these papers for app-delivered interventions. One analyses isometric training, the other secondary stroke prevention. Specify which comparisons used mobile applications and which blood pressure outcome they support.')
ask('M40','The citation follows a sentence about triglyceride and blood glucose improvements. The linked workplace intervention evaluates mood and stress. A misplaced pointer is possible, since the same sentence goes on to discuss stress.')
fix('M45','The title appears to describe the Odeny SMS trial, which PubMed indexes in AIDS with infant HIV testing in the title. The printed journal, DOI and endpoint wording differ. The broad SMS example is traceable.')
fix('M47','The publisher identifies the healthy workplaces paper with DOI ending JCRE-03-2021-0012. The printed DOI ends JCRE-01-2022-0003.')
fix('M48','The printed DOI identifies a health technology valuation framework in Taiwan. The named mobile cardiovascular programme appears under another DOI. The cost study cannot by itself establish the implementation costs in this setting.')
info('M49','The title is abbreviated. Karmali, journal, pages and DOI identify the pooled risk tool paper. A risk calculator does not itself establish observed changes in admissions in this trial.')
fix('M52','The matching publisher record uses 10.46439/biomedres.5.041. The printed DOI did not resolve. The author list and page span point to the cardiovascular article.')
fix('M53','The published nursing student trial is indexed as 10.1038/s41598-024-80982-2. Its publisher and PubMed record support the intended work. Check the DOI and article number.')
same('B2','The PAHO document contains the IQ comparison and the early feeding advice. The IQ statement refers to duration of breastfeeding.')
same('B3','The global two-in-five estimate is consistent with the UNICEF summary. The precise national and regional estimates were not all verified.')
ask('B4 B6','The group [4–6] follows a statement about hospital stay and lactation. This entry addresses caesarean trends or surgical technique. Identify the specific breastfeeding analysis or refine the citation range.')
fix('B5 C1','Both papers print a shortened DOI. Their PMID leads to 10.4103/npmj.npmj_166_18. The short-stay trial is real. These are two entries for one problem.')
same('B7','The Bangladesh article reports lower odds for institutional and caesarean births and higher odds for skin contact, matching the cited statement.')
fix('B8 C13','The chapter and page span match Research Methods in Community Medicine, but the listed family name is Abrahamson. The publisher gives Abramson.')
info('B9 C14','The UN handbook is identifiable in the ESCAP repository. The old web address is not needed to establish the record. Page 13 was not independently verified.')
fix('B10 C15','The programme and article are traceable. The author is Abramson, not the spelling used in the reference list.')
same('B11 C16','The referenced article describes CONSORT reporting. A citation does not establish that all reporting requirements were met.')
same('B14','The study measures initiation within one hour and is relevant to the timing comparison. It does not validate a first-hour count in the March paper.')
ask('B16','The secondary analysis supports feasibility without compromising breastfeeding. A specific result is needed for enhanced satisfaction with feeding. General satisfaction with discharge would be a different endpoint.')
same('B17 C4 C6','The source examines earlier discharge following caesarean section. The outcomes and discharge timings differ across studies.')
fix('C7','The title and authors identify a 2009 Journal of the National Medical Association article. The journal and locators printed here differ. Its focus is fetal outcome. Verify which evidence supports maternal recovery time.')
unknown('C8','A textbook of this description exists. The chapter text and page-specific basis for the recovery estimate remain unverified.')
info('C18','The consumer-health article concerns recovery. The cited version and a direct comparison of infection rates could not be established.')
add('H9','Notice on cited source','The grouped background citation [8–10] includes a trial with an expression of concern from 11 Dec 2022. A retraction followed on 7 Apr 2026, after this paper appeared on 9 Feb. These notices concern reference 9 alone. No dependence of the trial’s own measurements on that source was established.')
fix('H13','The matching volume, title and authors appear in Yenagoa Medical Journal, January 2020. The paper lists Yemen Journal of Medicine. Check the journal name.')
fix('H17','Pages 10–11 name Aldahhan but [17] lists Ibrahim. Ibrahim reports a shorter first stage with treatment. A 2011 Aldahhan study reports a longer stage and higher caesarean frequency, matching the discussion. A numbering error is plausible.')
ask('H18 H19 H20','The range [18–20] follows a claim of shortened labour after hyoscine. These are background works about labour or signalling. Ask which direct drug comparison is intended. Other trials are elsewhere in this bibliography.')
ask('H22','The cited review concerns uterine function. Reference 23 more directly addresses the dilatation comparison. A pinpoint citation would clarify the part supported here.')
same('H23','The study reports an increased dilatation rate and shorter active phase. This is a relevant comparator, not a check of safety in every group.')
ask('H24 H25','The grouped safety statement cites papers on labour patterns and maternal positions. A direct comparison of adverse events after the drug is not apparent. Check the citation range.')
fix('H26','Page 11 names Qahtani but [26] is Hanley on definitions of labour onset. A separate Al Qahtani trial reports the instrumental and caesarean delivery comparison described.')

info('S1 S2','Both entries point to the same WHO malaria report. The access dates differ. This is one source for evidence-counting purposes.')
ask('S6 S7','Page 2 mentions West Africa. The two cited studies describe northern Uganda and Rwanda. They support an African comparison. A West African source would establish the geographic claim more directly.')
ask('S22','Page 9 attributes 30% ACT use to an Ethiopian student study. Its summary describes self-medication and broad drug classes. I could not identify that ACT estimate. The adjacent Nigerian paper reports 30.0% for a broader category.')
info('S23','The source reports 352 responses for antimalarials (30.0%) and 353 for analgesics (30.1%). The former category covers more than ACT. Response shares and prevalence among students can differ.')
fix('S24','Page 9 describes 83% use of artemisinin-based combination therapy (ACT). In the cited paper, 83% refers to malaria positivity during exams. Page 8 describes 73% preferring ACT. Preference and actual use are different measures. Check the comparison and the source.')
unknown('S16 S25','The exact percentage quoted on page 9 was not established from the material accessible for this check. A table or question number would help.')
unknown('S26','The precise timing instruction attributed to this review was not independently established. Check against the appropriate guidance for the specified medicine.')
unknown('L1','The combination of authors, title, date and journal was not located. The similar title linked here has different authors and year. It is a search lead only. A repository copy or corrected details could resolve this.')
fix('L3','The printed DOI starts its suffix with S1047. The indexed record uses S0147. The title and author match.')
fix('L4','The DOI ending .018 identifies work on Minnesota lakes. The bibliographic details suggest an Eggen et al. paper ending .049, though its title differs too. Verify which paper was intended before using its findings.')
fix('L5','The matching article uses 10.4236/oalib.1105810. Its PDF differs from the printed identifier ending 1105211.')
info('L7','The work is traceable. A corresponding in-text Joss citation was not located in v1. Check for a missing callout or an unused entry.')
fix('L11','The DOI leads to stress detection. The cited water study has a DOI ending in c1. Page 9 gives 0.9 µg/L of ibuprofen, equivalent to 900 ng/L. Table 2 of the water study gives a mean of 2.20 and a maximum of 5.035 ng/L. The prose gives a mean of 2.24 ng/L. Neither explains 900. The comparison needs a source or unit check.')
info('L12','The DOI did not resolve during checking, but the journal PDF exists and carries the same identifier. The problem may be at the registration or publisher end.')
fix('L13','Page 9 compares 10.0 ± 2.5 µg/L to a sediment study. Its Table 3 gives 0.14 ± 0.02 ng/g for acetaminophen. A mass fraction needs additional information for conversion to concentration per litre. The publisher PDF was checked manually and later returned a server error.')
ask('L15','Page 9 attributes 12.0 ± 3.0 µg/L of acetaminophen to a 2016 study. Neither acetaminophen nor paracetamol appears in its water and sludge tables (3–4). The paper lists other compounds. A different study or table may be intended.')
ask('L17','The reference gives 2017 for Pharmaceuticals in drinking-water. WHO dates this title to 2012. A different WHO drinking-water guideline appeared in 2017. Give specific editions and pages for each threshold and explain application to leachate.')
ask('P1','The opening claim covers 1990–2016. The listed neurological burden article covers 1990–2015. The adjacent Parkinson’s disease study extends to 2016. Clarify which citation supports the comparison.')
same('P10','The public annual abstract includes 13,491,804 for Lagos. This corroborates a population figure only.')
unknown('P11','The exact version of the linked population table was not readable during this check.')
repeat('P12','Multiplying 1.51, 1.18 and 3.81 per thousand by 100 gives 151, 118 and 381 per 100,000.')
ask('P17','The methods cite the WHO standard. Table 3 weights from age 25 track the older Segi distribution in the NCI table. The paper mentions more than one standard. Identify the series behind each result. See the separate numerical review.')
info('P23','The review gives a wider overall range in the abstract. The tool-specific variation in Table 1 can explain narrower ranges in the text. No contradiction established.')
fix('P24','Page 13 attributes age-specific prevalence to Pringsheim et al. (2014) but points to Shalash et al. on screening. The named review contains the 41 and 134 per 100,000 comparison. The earlier screening citation fits. Check the second pointer.')
info('G8','An indexed correction exists on the cited article. Check the corrected version. This alone does not show any effect on the citing study.')
info('G93','The software record is traceable through a public repository. No external code was run.')
info('G105','A matching BioEdit title is indexed. Check the author field, which appears to include affiliation fragments.')
same('G114','The cited abstract includes the 64% figure for primates. Its relevance to another group remains a matter of interpretation.')
same('N2','The cited abstract describes 10,000 facts and 13 languages.')
same('N3','The model card lists the Igbo and Yoruba averages of 3.87 and 2.69 and mentions 200,000 examples per language.')
same('N9','The abstract describes 56.8% and performance below 15.5% for the harder setting.')
same('N10','The model card describes support for six languages.')
same('N17','The benchmark describes 13 languages including Hausa.')
same('N22','The cited source describes ten languages.')
same('N23','The benchmark describes coverage of 64 languages.')
same('N27','The benchmark describes 7,500 questions and 15 African languages.')
info('N8','The survey report is traceable. Verifying every derived benchmark answer would require item-to-table links.')
info('N7 N18 N19 N20 N21 N28 N30 N31','This source describes a reference service, collection or data release. An edition, extract and item-level mapping would help reproduce the specific benchmark answers.')
pointers.update({'H9':pub(41946689),'S6':pub(34551228),'S7':pub(33864801),'N3':urls['N3-card'],'N10':urls['N10-card'],'L11':urls['L11']+'#page=6','M52':urls2['M52'],'L5':urls['L5']})

ask('T15','Page 6 and the approved protocol describe scores of 3–15. The cited OSSS-3 standard gives 3–14. Table 3 includes social support, but no clearly labelled score for it was located in the S1 data dictionary. An adaptation or a description error could explain this. Specify the response options and coding. The effect on the adjusted results is unknown.')
info('T16','A title matching the Nigerian validation study is indexed. The citation alone cannot establish which response options this trial used.')
ask('B1','The introduction includes grasp and sucking in the first-hour definition. The WHO and UNICEF survey indicator requires being put to the breast, even without suckling. A stricter clinical measure is possible. Identify the event actually timed before comparing with population indicators.')
ask('S5','Page 2 cites a 2015 edition for a list that includes artesunate–pyronaridine. WHO marks the addition of this option in 2022. A later edition could support that item. This concerns the reference date only.')
info('M50','This is the WHO global physical activity plan. Give a page or a regional policy for the more specific discussion of national digital health strategies in sub-Saharan Africa.')
ask('M55','The cited ECDC report concerns One Health preparedness. The statement about external validity across university workplaces may be reasonable on its own. Clarify the connection to this report or narrow the range.')
info('S20','This is an organisational strategy for 2021–2025. A historical treatment policy or timeline would be more direct evidence for the switch attributed to chloroquine resistance.')
same('N1','The IrokoBench abstract describes human translation across 17 languages. This supports the distinction between translation and locally authored questions for that example.')
same('N29','The title without the parenthetical benchmark name matches an arXiv record introducing SimpleQA. This is relevant background to evaluating factuality.')
pointers.update({'T15':pmc(6050647),'B1':'https://data.unicef.org/wp-content/uploads/2021/04/Indicators-for-assessing-infant-and-young-child-feeding-practices-2.pdf#page=15','S5':'https://iris.who.int/bitstream/handle/10665/364714/WHO-UCNGMP-2022.01-Rev.3-eng.pdf?sequence=1#page=17','C7':pub(19585926)})
