"""From project root. Fetch only the archived paper versions, never run paper code."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess, json,hashlib
work=Path('work/refs')
work.mkdir(parents=True,exist_ok=True)
papers=dict(D='dentpdf.out',T='tbpdf.out',M='mobile.pdf',B='bfpub.pdf',C='bf2.pdf',H='hyo.pdf',S='students.pdf',L='chem.pdf',P='lagos.pdf',G='genetics.pdf',N='naija3.pdf')
sources={k:v for dirname in ['evidence','expansion'] for k,v in json.loads(Path(dirname,'sources.json').read_text()).items()}
def fetch(x):
    s=sources[papers[x]]
    pdf=work/(x+'.pdf')
    if not pdf.exists(): subprocess.run(['curl','-qfsSL','--retry','2','--max-time','55',s['url'],'-o',pdf],check=True)
    assert hashlib.sha256(pdf.read_bytes()).hexdigest()==s['sha256'],x
    for opt in ['','-layout','-raw']:
        subprocess.run(['pdftotext',*([opt] if opt else []),pdf,work/(x+opt+'.txt')],check=True,stderr=subprocess.DEVNULL)
    print(x, 'verified',flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(6) as pool: list(pool.map(fetch,papers))
