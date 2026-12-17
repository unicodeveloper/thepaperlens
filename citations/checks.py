from documents import *
from concurrent.futures import ThreadPoolExecutor
import sys
# Alternatives checked by title, author, pages and identifiers via public sources
replace={
'M45':'10.1097/QAD.0000000000000409','M47':'10.1108/JCRE-03-2021-0012','M48':'10.1016/j.jval.2025.01.025','M52':'10.46439/biomedres.5.041','M53':'10.1038/s41598-024-80982-2',
'B5':'10.4103/npmj.npmj_166_18','L3':'10.1016/S0147-6513(03)00141-6','L4':'10.1016/j.scitotenv.2010.07.049','L5':'10.4236/oalib.1105810','L11':'10.18535/ijsrm/v10i5.c1','D19':'10.5897/ajmr12.1785','H26':'10.2147/tcrm.s16415','P24':'10.1002/mds.25945','H9c':'10.1080/14767058.2022.2156878','H9r':'10.1080/14767058.2026.2654279'}
urls2={
'S24':'https://oarjbp.com/sites/default/files/OARJBP-2022-0045.pdf',
'P23':'https://pmc.ncbi.nlm.nih.gov/articles/PMC3253331/',
'P17':'https://cdn.who.int/media/docs/default-source/gho-documents/global-health-estimates/gpe_discussion_paper_series_paper31_2001_age_standardization_rates.pdf',
'D10':'https://global-ie.com/wp-content/uploads/2022/02/comparativo-brix-vs-fresas-inteligentes.pdf',
'D7':'https://academicjournals.org/article/article1379416670_Ganesh%20and%20Parikh.pdf',
'B2':'https://www.paho.org/sites/default/files/Early%20initiation%20of%20breastfeeding.pdf',
'B1':'https://data.unicef.org/topic/nutrition/breastfeeding/',
'B3':'https://www.unicef.org/reports/capture-moment',
'B9':'https://repository.unescap.org/items/45943162-acff-445a-b14f-8ddf178c9ae8',
'H13':'https://yenagoamedicaljournal.net/wp-content/uploads/2021/02/Yen-Med-J.-Vol.-2-No.-1-Jan-2020...pdf',
'H15':'https://www.wjahr.com/admin/assets/article_issue/40092022/1664533401.pdf',
'H12':'https://www.ajol.info/index.php/tjog/article/view/135955',
'C2':'https://ndjmmr.org/issue/Jul-Sep-2025/135/',
'P20':'https://fingertips.phe.org.uk/documents/APHO%20Tech%20Briefing%203%20Common%20PH%20Stats%20and%20CIs.pdf',
'T17':'https://www.policyvault.africa/wp-content/uploads/policy/NGA104.pdf',
'S20a':'https://www.malariaconsortium.org/media-library/media-files/20211028015220212025orgstrategyfinal.pdf',
'L13':'https://integrityresjournals.org/journal/AJCR/article-full-text-pdf/1A261FE52',
'M18':'https://www.garrisoninstitute.org/wp-content/uploads/2017/02/Jennings-et-al-2017-CARE-NYC-Impact.pdf',
'M52':'https://probiologists.com/Uploads/Articles/4_638496245813355475.pdf',
'M12':'https://www.ajol.info/index.php/jjm/article/view/293883',
'D21':'https://periodicos.sbu.unicamp.br/ojs/index.php/bjos/article/view/8641630',
'M':'https://link.springer.com/article/10.1186/s12982-026-02497-7',
'C':'https://link.springer.com/article/10.1186/s12884-026-09376-8',
'G':'https://journals.plos.org/plospathogens/article?id=10.1371/journal.ppat.1014625',
'P10a':'https://microdata.nigerianstat.gov.ng/index.php/catalog/180/download/1354/Annual_Abstract_2023.pdf'}
pids='41946689 36503405 25313586 39954854 40118869 30860197 15388270 20696466 24976103 30086805 12862072 19585926 25821288 26495380 9923759 27039302 25190228 27197550'.split()
def handle(k):
    d=ref[k]['doi']
    url='https://doi.org/api/handles/'+d
    p=subprocess.run(['curl','-qsSL','--max-time','25','--write-out','\n%{http_code}',url],capture_output=True)
    body,_,status=p.stdout.rpartition(b'\n')
    try:v=json.loads(body)
    except ValueError:v={}
    return k,dict(url=url,http=status.decode(),responseCode=v.get('responseCode'),target=[m['data'].get('value') for m in v.get('values',[]) if m.get('type')=='URL'])
if __name__=='__main__':
    if 'handles' in sys.argv:
        with ThreadPoolExecutor(2) as pool: hs=dict(pool.map(handle,'M18 M45 M47 M48 M49 M52 M53 B5 L3 L4 L5 L11 L12 H9'.split()))
        (work/'handles.json').write_text(json.dumps(hs,indent=2))
    if 'docs' in sys.argv:
        with ThreadPoolExecutor(5) as pool: summary=dict(pool.map(read,urls2.items()))
        (work/'docs2.json').write_text(json.dumps(summary,indent=1))
    if 'alts' in sys.argv:
        for url in ncbi(pids):
            get(url,tries=2)
            (work/'pmids.json').write_text(json.dumps(list(xmlitems(url)),ensure_ascii=False))
        run([*oa_batch(list(replace.values())),*map(cr,replace.values())],2)

