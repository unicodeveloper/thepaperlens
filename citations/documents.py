"""Selected open works, DOI registration records and institutional pages. Text only."""
from records import *
from bs4 import BeautifulSoup
def direct():
    urls={}
    for k,r in ref.items():
        a=r['ref'].split('.Accessed')[0]
        for bad,fix in [('publi cations','publications'),('re-port-','report-'),('treat-ment','treatment'),('tack-ling','tackling'),('con-sortium','consortium'),('20 PH','20PH'),('statistic s_and','statistics_and')]:a=a.replace(bad,fix)
        loc=re.search('https?://[^ ,]+',a)
        if loc and not r['doi']: urls[k]=loc[0].rstrip('.')
        for iid in re.findall(r'(?:arXiv:|abs/)(\d{4}\.\d{4,5})',a):urls[k]='https://arxiv.org/abs/'+iid
    for key in 'M18 M45 M47 M48 M49 M52 M53 B5 L3 L4 L5 L11 L12 H9'.split():
        urls[key+'-doi']='https://doi.org/api/handles/'+ref[key]['doi']
    urls.update({
    'D':'https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0339771',
    'T':'https://journals.plos.org/mentalhealth/article?id=10.1371/journal.pmen.0000636',
    'S':'https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0347554',
    'H':'https://www.scirp.org/journal/paperinformation?paperid=149490',
    'P':'https://www.medrxiv.org/content/10.64898/2026.06.27.26356731v1.full',
    'L5':'https://www.scirp.org/pdf/OALibJ_2019103016445047.pdf',
    'L11':'https://ijsrm.net/index.php/ijsrm/article/download/3936/2638',
    'L12':'https://www.iosrjournals.org/iosr-jestft/papers/Vol16-Issue9/Ser-1/D1609011727.pdf',
    'L15':'https://academicjournals.org/journal/JECE/article-full-text-pdf/083D7EF57805',
    'L17':'https://www.who.int/publications/i/item/9789241502085',
    'H26':'https://www.dovepress.com/article/download/8828',
    'H17a':'https://pdfs.semanticscholar.org/66e8/8e915f61dbf5e33280c1da8d4d30770c43d4.pdf',
    'D19':'https://academicjournals.org/journal/AJMR/article-full-text-pdf/C1D129313351.pdf',
    'N29':'https://arxiv.org/abs/2411.04368',
    'N3-card':'https://huggingface.co/NCAIR1/N-ATLaS/raw/main/README.md',
    'N10-card':'https://huggingface.co/Jacaranda/AfroLlama_V1/raw/main/README.md'})
    for k in ['D','T','M','B','C','H','S','L','P','G','N']:
        pass
    data=json.loads((work/'records.json').read_text())
    for k,ls in data.items():
        pmc=next((v['pmc'] for v in ls if v.get('pmc') and v['score']>83),'')
        if pmc and not (k.startswith('G') and int(k[1:])<83):urls[k+'-oa']='https://www.ebi.ac.uk/europepmc/webservices/rest/'+pmc+'/fullTextXML'
        if k.startswith('N') and ls and ls[0]['doi'].startswith('10.18653/'): urls[k]='https://aclanthology.org/'+ls[0]['doi'].split('/')[-1]+'/'
    for k in 'M18 M45 M47 M48 M49 M52 M53 B5 L3 L4 L5 L11 L12 H9'.split(): urls[k+'-cr']=cr(ref[k]['doi'])
    return urls
docdir=work/'docs'
docdir.mkdir(exist_ok=True)
def read(item):
    k,url=item
    data=get(url,timeout=21)
    if not data:return k,{'url':url,'status':'unavailable'}
    if data.startswith(b'%PDF'):
        s=subprocess.run(['pdftotext','-','-'],input=data,capture_output=True).stdout.decode('utf-8','ignore')
    elif data.startswith(b'PK'):s='Binary file. No content interpretation.'
    elif data.startswith(b'{'):s=data.decode('utf-8','replace')
    elif url.endswith('.md'):s=data.decode('utf-8','replace')
    else:
        root=BeautifulSoup(data,'xml' if url.endswith('XML') else 'lxml')
        s=' '.join(root.stripped_strings)
    (docdir/k).write_text(s)
    return k,dict(url=url,sha256=hashlib.sha256(data).hexdigest(),size=len(data),status='fetched')
if __name__=='__main__':
    urls=direct()
    with ThreadPoolExecutor(5) as pool:summary=dict(pool.map(read,urls.items()))
    (work/'docs.json').write_text(json.dumps(summary,indent=1))
    print(Counter(v['status'] for v in summary.values()))

