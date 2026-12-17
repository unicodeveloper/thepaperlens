"""Reconstruct the bibliography as printed. Rejoin typeset line breaks only."""
from fetch import *
import re, unicodedata
out=Path('citations')
sizes=dict(D=31,T=29,M=58,B=18,C=18,H=26,S=26,L=17,P=38,G=116,N=32)
def raw(k,option=None):
    opt=option if option!=None else ('-raw' if k=='C' else '-layout')
    return unicodedata.normalize('NFKC', (work/(k+opt+'.txt')).read_text()).replace('\u200b','').replace('\xad','').replace('\ufeff','')
def parse(k):
    text=raw(k)
    m=re.search(r'(?mi)^[ \t]*references[ \t]*$',text)
    start=text[:m.end()].count('\f')+1
    part=text[m.end():].split('Publisher’s Note')[0].split('\nFigures\n')[0]
    if k=='N': part=part.split('Prompt templates')[0].rsplit('\nA ',1)[0]
    if k=='P': part=part.split('ACKNOWLEDGMENTS')[0]
    rows=[]
    for p,b in enumerate(part.split('\f'),start):
        for line in b.splitlines():
            if not line.strip() or re.match(r'^(PLOS |IJHMR,|Is Breastfeeding|Management Protocol|Page \d+ of|DOI: 10\.4236|Chukwuemeka et al\. Discover|medRxiv preprint|preprint \(|\s*(perpetuity\.|It is made available|I. C. Oppah et al\.|Page \d+/\d+|[0-9]+$))',line):continue
            m=re.match({'H':r'^\s*\[(\d+)\] +','N':r'^\s*\[(\d+)\] +','B':r'^\s*(\d+)\) +','P':r'^ {1,8}(\d+)\. +'} .get(k,r'^\s*(\d{1,3})\. +'),line)
            if k=='S' and line.startswith('      8. https'):m=None # page 1120–8
            if m and int(m[1])==len(rows)+1:
                rows.append(dict(key=k+m[1],page=p,lines=[]))
                line=line[m.end():]
            if rows:rows[-1]['lines'].append(line.strip())
    assert len(rows)==sizes[k],(k,len(rows))
    for row in rows:
        s='\n'.join(row.pop('lines'))
        if row['key']=='P24': s+='\n202040'
        if k in ['M','C']:
            s=re.sub(r'(https://doi.org/|doi:10\.)([^\n ]*)\n(?!PMID|Epub|[A-Z][a-z]+ )(?=[a-z0-9])',r'\1\2',s)
        s=re.sub(r'10\. 4082/kjfm\. 19\.',r'10.4082/kjfm.19.',s)
        s=re.sub(r'(10\.\d{4,9}/[\w.\-:;()/]+|https?://\S+)(?<=[/_.-])\n',r'\1',s)
        s=re.sub(r'(?<=[a-z])-\n(?=[a-z])','',s)
        s=re.sub(r'(?<=[/-])\n','',s)
        s=' '.join(s.split()).replace('https: //','https://')
        s=s.replace('.PMID:', '. PMID:')
        dois=re.findall(r'10\.\d{4,9}/[^\s]+',s,re.I)
        pmid=re.search(r'PMID:?\s*(\d+)',s)
        row.update(ref=s,doi=dois[0].rstrip('.,;').lower() if dois else '',pmid=pmid[1] if pmid else '')
    return rows
if __name__=='__main__':
    rows=[r for k in papers for r in parse(k)]
    (work/'refs.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))
    print(len(rows),'entries',sum(bool(r['pmid']) for r in rows),'PMIDs',sum(bool(r['doi']) for r in rows),'DOIs')

