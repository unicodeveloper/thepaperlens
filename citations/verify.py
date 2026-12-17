"""Offline checks on the public export. --sources also checks retrieved local text."""
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from hashlib import sha256
import sys, json, csv, re, math
base=Path('citations')
rows=json.loads((base/'register.json').read_text())
records={r['id']:r for r in rows}
assert len(records)==len(rows)==409
assert Counter(k[0] for k in records)==dict(D=31,T=29,M=58,B=18,C=18,H=26,S=26,L=17,P=38,G=116,N=32)
assert Counter(r['doi_check'] for r in rows)=={'Different work':4,'Did not resolve':9,'No DOI extracted':130,'Record located':266}
assert len({r['doi'] for r in rows if r['doi_check']=='Did not resolve'})==8
assert sum(bool(r['assessment']) for r in rows)==131
assert sum(bool(r['pmid']) for r in rows)==146
assert {r['id'] for r in rows if r['callouts']==0}=={'L7'}
assert records['T19']['doi']==records['T26']['doi'] and records['T19']['pmid']==records['T26']['pmid']
assert records['B5']['doi']==records['C1']['doi']
assert 'retract' in records['H9']['notice'].lower()
for k,r in records.items():
    assert r['record_or_lead'].startswith('https://')
    assert not r['printed_reference'].startswith(('=', '+', '-', '@'))
    if r['overlap_by_call']:assert len(r['overlap_by_call'].split(','))==r['callouts']
    if r['doi_check']=='Different work':assert r['record_title'] and r['additional_source']
with (base/'register.csv').open(encoding='utf-8-sig') as f:
    assert list(csv.DictReader(f))==[{k:str(v) for k,v in r.items()} for r in rows]
print('Register totals, links, duplicates and CSV equivalence passed.')
if '--sources' not in sys.argv:sys.exit(0)
from lxml import etree
import pyreadstat
w=Path('work/refs')
def check(path,*terms):
    text=' '.join((w/path).read_text().lower().split())
    for t in terms:assert t.lower() in text,(path,t)
check('D-raw.txt','formula for comparative studies [9]','King of charcoal','effect size of 0.086')
check('docs/D10','111000 119000 87000 98000')
assert round(8000/math.sqrt((87000**2+98000**2)/2),3)==.086
check('S-raw.txt','83% of ACT usage','artesunate/pyronaridine')
check('docs/S24','prevalence of malaria was higher during exams (83%)','(73%) preferred the use')
check('docs/L11','10.18535/ijsrm/v10i5.c1','5.035','2.20','2.24')
check('docs/L12',records['L12']['doi'])
check('docs/L5','10.4236/oalib.1105810')
check('docs/L15','Table 3. Analyses of 6 water samples','Table 4. The analyses of ten sewage sludge samples')
assert not re.search('acetaminophen|paracetamol',(w/'docs/L15').read_text(),re.I)
check('P-raw.txt','Pringsheim et al','41 in females versus 134 in males','(24) Possible hormonal')
check('T-raw.txt','Rouf and colleagues [18]','scores ranging from 3-15','Social support -0.02')
manifest=json.loads(Path('evidence/sources.json').read_text())
paths=[Path('work')/n for n in ('tb.docx','tb.sav')]
for p in paths:assert sha256(p.read_bytes()).hexdigest()==manifest[p.name]['sha256']
xml=etree.fromstring(ZipFile(paths[0]).read('word/document.xml'),etree.XMLParser(no_network=True,resolve_entities=False))
assert 'scores ranging from 3-15' in ' '.join(' '.join(xml.itertext()).split())
metadata=pyreadstat.read_sav(str(paths[1]),metadataonly=True)[1]
assert not re.search('osss|oslo|support',str(metadata.column_names_to_labels),re.I)
print('Selected citing and source passages, arithmetic, protocol and data dictionary checks passed.')
