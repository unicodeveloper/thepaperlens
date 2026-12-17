from lookup import *
def oa_batch(vals,prop='doi'):
    vals=list(dict.fromkeys(v for v in vals if v))
    for i in range(0,len(vals),30):
        yield 'https://api.openalex.org/works?'+u.urlencode({'filter':prop+':'+'|'.join(vals[i:i+30]),'per_page':75,'select':'id,doi,title,publication_year,ids,abstract_inverted_index,is_retracted,primary_location,authorships,open_access'})
def ncbi(vals):
    vals=list(dict.fromkeys(v for v in vals if v))
    for i in range(0,len(vals),60):
        yield 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(vals[i:i+60])
if __name__=='__main__':
    if 'oa' in sys.argv:run(oa_batch(r['doi'] for r in refs))
    if 'ncbi' in sys.argv:
        for url in ncbi(r['pmid'] for r in refs):
            print(len(get(url,timeout=50,tries=2)),flush=True)
            time.sleep(.6)

