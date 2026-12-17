from documents import *
import time
keys='D18 D27 T10 T11 T19 T21 T22 T25 M22 M36 M40 M44 M54 B14 B16 H18 H24 H25 S13 S16 S22 S23 S25 S26 P12 P23'.split()
data=json.loads((work/'records.json').read_text())
urls={k+'-pmc':'https://pmc.ncbi.nlm.nih.gov/articles/'+a.get('pmc')+'/' for k in keys for a in data[k] if a['score']>80 and a.get('pmc')}
if __name__=='__main__':
    logs={}
    for item in urls.items():
        k,n=read(item)
        logs[k]=n
        time.sleep(.55)
    (work/'pmc.json').write_text(json.dumps(logs,indent=1))

