from more import *
from collections import defaultdict,Counter
from lxml import etree
import unicodedata,html
def normalize(s):
    s=''.join(x for x in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(x))
    return re.sub('[^a-z0-9]','',s)
def clean(s):return ' '.join(re.sub('<[^>]*>',' ',html.unescape(s or '')).split())
def match(title,s):
    t=normalize(title)
    if len(t)<9:return 0
    n=normalize(s)
    if t in n:return 100
    return round(sum(t[i:i+6] in n for i in range(len(t)-5))*100/(len(t)-5))
def cached(url):
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():return {}
    try:return json.loads(f.read_bytes())
    except ValueError:return {}
def compact(d):
    return dict(title=clean(d.get('title',[''])[0]),author=(d.get('author') or [{}])[0].get('family',''),doi=d.get('DOI','').lower(),year=str(d.get('published',{}).get('date-parts',[['']])[0][0]),ab=clean(d.get('abstract')),source='Crossref',update=[a.get('type','')+' '+a.get('DOI','') for a in d.get('updated-by',[])],journal=(d.get('container-title') or [''])[0],pages=d.get('page',''),volume=d.get('volume',''))
def pstrip(q):return re.sub('^https?://[^/]+/','',q or '').strip('/').lower()
def oa(d):
    a=d.get('abstract_inverted_index') or {}
    ab=clean(' '.join(w for _,w in sorted((i,w) for w,pos in a.items() for i in pos)))
    return dict(title=clean(d['title']),doi=pstrip(d.get('doi')),year=str(d.get('publication_year')),author=((d.get('authorships') or [{}])[0].get('author',{}).get('display_name') or ''),pmid=pstrip(d.get('ids',{}).get('pmid')),oa=d['id'],ab=ab,source='OpenAlex',update=['retracted'] if d.get('is_retracted') else [],pdf=d.get('open_access',{}).get('oa_url'))
def med(d):
    return dict(title=clean(d.get('title')),doi=d.get('doi','').lower(),year=str(d.get('pubYear')),author=d.get('authorString','').split(',')[0],pmid=d.get('pmid',''),pmc=d.get('pmcid',''),ab=clean(d.get('abstractText')),source='Europe PMC',update=[s for s in d.get('pubTypeList',{}).get('pubType',[]) if 'retract' in s.lower() or 'correct' in s.lower()])
def xmlitems(url):
    path=cache/hashlib.sha256(url.encode()).hexdigest()
    if not path.exists():return
    tree=etree.parse(str(path),etree.XMLParser(resolve_entities=False,no_network=True))
    for a in tree.xpath('//PubmedArticle'):
        ids={i.get('IdType'):i.text for i in a.xpath('PubmedData/ArticleIdList/ArticleId')}
        def get_one(path):return clean(' '.join(''.join(x.itertext()) for x in a.xpath(path)))
        yield dict(title=get_one('.//ArticleTitle'),doi=ids.get('doi','').lower(),year=get_one('.//PubDate/Year'),author=get_one('.//Author[1]/LastName'),pmid=ids.get('pubmed',''),pmc=ids.get('pmc',''),ab=get_one('.//Abstract/AbstractText'),source='PubMed',update=[x.attrib['RefType']+':'+str(x.findtext('PMID','')) for x in a.xpath('.//CommentsCorrections') if x.attrib['RefType'] not in ['CommentIn','CommentOn','AssociatedDataset','AssociatedPublication']])
def recordset(extras=[]):
    records=defaultdict(list)
    for url in [*batches(refs,'pmid'),*batches(refs,'doi'),*oa_batch(r['doi'] for r in refs),*ncbi(r['pmid'] for r in refs),*extras]:
        if 'efetch' in url:items=xmlitems(url)
        elif 'europepmc' in url:items=map(med,cached(url).get('resultList',{}).get('result',[]))
        else:items=map(oa,cached(url).get('results',[]))
        for d in items:
            for field in ['doi','pmid']:
                if d.get(field):records[d[field]].append(d)
    for doi in set(r['doi'] for r in refs if r['doi']):
        rec=cached(cr(doi)).get('message')
        if rec:records[doi].append(compact(rec))
    return records
def build(extra=[]):
    records=recordset(extra)
    data={}
    for k,r in ref.items():
        ls=records[r['doi']]+records[r['pmid']]
        if not r['doi'] or not ls or max(match(d['title'],r['ref']) for d in ls)<85:
            ls=ls+[compact(d) for d in cached(bib(r['ref'][:245])).get('message',{}).get('items',[])]
        for d in ls.copy():
            if d['doi'] and d['doi'] in records:ls=ls+records[d['doi']]
        found=[]
        for d in ls:
            if d not in found: found.append(d)
        data[k]=sorted([dict(d,score=match(d['title'],r['ref'])) for d in found],key=lambda d:(d['score'],len(d.get('ab') or '')),reverse=True)
    return data
if __name__=='__main__':
    extra=json.loads((work/'extra.json').read_text()) if (work/'extra.json').exists() else []
    data=build(extra)
    (work/'records.json').write_text(json.dumps(data,ensure_ascii=False))
    print(Counter((x[0]['score']//10 if x else -1) for x in data.values()))
    for k,l in data.items():
        r=ref[k]
        valid=[d for d in l if d['doi']==r['doi'] and d['doi'] or r['pmid'] and d.get('pmid')==r['pmid']]
        if any(d.get('update') for d in valid):print('NOTICE',k,set(x for d in valid for x in d.get('update',[])))
        if not l or l[0]['score']<84 or (r['doi'] and not valid) or (valid and min(d['score'] for d in valid)<60):
            print(k,r['ref'][:21],':',[(d['score'], d['title'][:44]) for d in (valid or l)[:1]])

