"""Public metadata checks with local request cache. No credentials required."""
from fetch import work
from concurrent.futures import ThreadPoolExecutor
import subprocess,json,re,sys,time,hashlib,urllib.parse as u,threading
refs=json.loads((work/'refs.json').read_text())
ref={r['key']:r for r in refs}
cache=work/'cache'
cache.mkdir(exist_ok=True)
def get(url,timeout=28,tries=1):
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if f.exists():return f.read_bytes()
    for i in range(tries):
        v=subprocess.run(['curl','-qfsSL','--compressed','--proto','=https','--max-time',str(timeout),'-A','ThePaperLens/1.0 (public bibliography check; https://the-paper-lens.pages.dev/)',url],capture_output=True)
        if not v.returncode and v.stdout:
            f.write_bytes(v.stdout)
            return v.stdout
        if i+1<tries:time.sleep(3)
    return b''
def js(url,**kw):
    try:return json.loads(get(url,**kw))
    except ValueError:return {}
def cr(doi):
    return 'https://api.crossref.org/works/'+u.quote(doi,safe='/().:;_-')
def bib(text):
    return 'https://api.crossref.org/works?'+u.urlencode({'query.bibliographic':text,'rows':3})
def epmc(q):
    return 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+u.urlencode(dict(query=q,format='json',resultType='core',pageSize=60))
def batches(rows,kind):
    fields=list(dict.fromkeys('EXT_ID:'+r['pmid'] if kind=='pmid' else 'DOI:"'+r['doi']+'"' for r in rows if r[kind]))
    for i in range(0,len(fields),18):yield epmc('('+' OR '.join(fields[i:i+18])+') AND SRC:MED')
def run(seq,n=2):
    def fetchone(url):
        v=js(url,timeout=32,tries=2)
        if not v:print('failed',url[:100],flush=True)
        time.sleep(.17)
        return bool(v)
    seq=list(dict.fromkeys(seq))
    with ThreadPoolExecutor(n) as pool:
        count=0
        for i,x in enumerate(pool.map(fetchone,seq),1):
            count+=x
            if i%20==0:print(i,count,flush=True)
    print('done',count,len(seq),flush=True)
if __name__=='__main__':
    if 'crossref' in sys.argv:run((cr(r['doi']) for r in refs if r['doi']))
    if 'epmc' in sys.argv:run([*batches(refs,'pmid'),*batches(refs,'doi')],3)
    if 'bibliography' in sys.argv:run(bib(r['ref'][:245]) for r in refs if not r['doi'])

