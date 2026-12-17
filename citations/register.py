"""Build a page-level register from public records, without redistributing full texts."""
from assessment import *
from fetch import sources,papers,Path
from urllib.parse import urlsplit,urlunsplit
out=Path('citations')
data=json.loads((work/'records.json').read_text())
contexts=json.loads((work/'contexts.json').read_text())
handles=json.loads((work/'handles.json').read_text())
rows=[]
for k,r in ref.items():
    key=k[0]
    assert int(k[1:])<=sizes[key]
    d=r['doi']
    p=r['pmid']
    hits=[x for x in data[k] if (d and d==x['doi']) or (p and p==x.get('pmid'))]
    if p:assert any(p==x.get('pmid') for x in hits),k
    if d and k not in broken:assert any(d==x['doi'] for x in hits),k
    if k in registered|broken:
        h=handles['B5' if k=='C1' else k]
        assert h['responseCode']==(100 if k in broken else 1)
    if not hits and not (d or p or k in sources2):
        hits=[x for x in data[k] if x['score']>=84 and x.get('doi')][:1]
    first=next((x for x in hits if d and d==x['doi']),hits[0] if hits else {})
    evidence=doi(d) if d else pub(p) if p else sources2.get(k) or doi(first['doi'])
    other=pointers.get(k,'') or (pub(p) if p and d else '')
    if other==evidence:other=''
    status=('Different work' if k in registered else 'Did not resolve' if k in broken else 'Record located' if d else 'No DOI extracted')
    detail,note=notes.get(k,('Screened',''))
    calls=contexts.get(k,[])
    pages=', '.join(map(str, sorted({m['page'] for m in calls})))
    notices=sorted(set(i for x in hits for i in x.get('update',[]) if re.search('erratum|correction|retract|concern',i,re.I)))
    # Never infer support from shared terms. Overlap is only for locating passages for follow-up.
    def terms(s):
        return set(re.findall('[a-z]{6,}',s.lower()))-set('authors results figure studies before during between across reported patients groups compared another participants methods showed different sample however research number source higher findings included analysis observed similar several individuals published considered treatment'.split())
    abstracts=[x['ab'] for x in hits if x.get('ab') and x.get('score',0)>=84 and k not in registered|broken]
    vocabulary=terms(' '.join(abstracts))
    overlap=[len(terms(c['before'].split('. ')[-1]+' '+c['after'].split('. ')[0])&vocabulary) for c in calls]
    base=sources[papers[key]]['url']
    assert evidence.startswith('https://') and (not other or other.startswith('https://')),k
    rows.append(dict(id=k,paper=guide[key],bibliography_page=r['page'],citation_pages=pages,callouts=len(calls),
      paper_pdf=base+'#page='+str(r['page']),printed_reference=r['ref'],doi=d,pmid=p,doi_check=status,
      record_title=first.get('title',''),record_sources=', '.join(sorted(set(x['source'] for x in hits))),
      record_or_lead=evidence,additional_source=other,notice=' | '.join(notices),scope=detail,assessment=note,
      overlap_by_call=','.join(map(str,overlap)) if vocabulary else ''))
assert len(rows)==409 and len({r['id'] for r in rows})==409
assert {r['id'] for r in rows if not r['callouts']}=={'L7'}
assert sum(bool(r['doi']) for r in rows)==279 and sum(bool(r['pmid']) for r in rows)==146
assert len({r['doi'] for r in rows if r['doi']})==275
def save(name,x):
    (out/name).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
save('register.json',rows)
with (out/'register.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
save('checks.json',{'handles':{k:{a:b for a,b in v.items() if a!='target'} for k,v in handles.items()},
  'public_documents':{k:v for name in ['docs','docs2','pmc'] for k,v in json.loads((work/(name+'.json')).read_text()).items() if not k.endswith(('-doi','-cr')) and v.get('url','').startswith('https://')}})
def clean_url(s):
    link=urlsplit(s)
    return urlunsplit(('https',link.hostname,link.path,'',''))
if list(work.glob('v*.json')):
    log={}
    for path in sorted(work.glob('v*.json')):
        q=json.loads(path.read_text())
        log[path.stem[1:]]={'args':q['args'],'leads':list(dict.fromkeys(clean_url(s[1]) for s in q['hits'] if s[1].startswith('https://')))}
    save('valyu.json',log)
summary=Counter(r['scope'] for r in rows)
print(summary,Counter(r['doi_check'] for r in rows),sum(r['callouts'] for r in rows),sum(bool(r['overlap_by_call']) for r in rows))
body=['# Citation review · 17 December 2026',
'11 papers with Nigerian university affiliations, including two reports of the same trial. Each note concerns the specified passage or reference. The work has not undergone external peer review. No conclusion about intent follows from these observations.',
'## How far the checks go',
f'All 409 bibliography entries were screened for identity, identifiers and in-text use. {len(notes)} have an individual assessment below, including corroborations, duplicates and questions. {409-len(notes)} have a screening record only. The [CSV](register.csv) and [JSON](register.json) list every entry. Full source support for every assertion has **not** been established. Screening a reference cannot rule out a problem.',
'Of 279 entries with DOIs (275 distinct), four point to a different work and nine did not resolve at the time of checking (eight distinct identifiers). All nine have independent leads or matching publications. The remaining 266 returned records and were screened for title correspondence. This does not verify every author, page or claim. All 146 extracted PMIDs returned corresponding records. No listed source was established to be nonexistent.',
'### What could change',
'The dental formula citation affects reconstruction of the method. The student survey and leachate examples affect comparisons with earlier work. The labour citation calls for a dated reading of a background source. The Parkinson’s citation involving age weights may affect the label and interpretation of a calculated rate. See [the numerical review](../expansion/REPORT.md). No change to a study’s own measured observations follows from a broken link or a mistaken comparison alone.',
'### Coverage by paper',
'|Paper and PDF|Entries|DOI elsewhere|DOI unresolved|Individual notes|',
'|---|---:|---:|---:|---:|']
for k,title in guide.items():
    sel=[r for r in rows if r['id'].startswith(k)]
    body.append(f"|[{k} · {title}]({sources[papers[k]]['url']})|{len(sel)}|{sum(r['id'] in registered for r in sel)}|{sum(r['id'] in broken for r in sel)}|{sum(bool(r['assessment']) for r in sel)}|")
body+=['','PDF pages are counted from 1. An entry may be cited more than once. References in a range may provide collective support. “Record or lead” can point to a different work, a secondary index, or a candidate when the intended reference is uncertain. Read the note first.','',
'## Notices and alternatives',
'The [2022 expression of concern](https://pubmed.ncbi.nlm.nih.gov/36503405/) and [April 2026 retraction](https://pubmed.ncbi.nlm.nih.gov/41946689/) apply to H9. Separate correction links were found for '+', '.join('['+r['id']+']('+doi(v)+')' for r in rows for v in re.findall(r'(?:erratum|correction) (10\.\S+)',r['notice'],re.I))+'. These notices concern cited works. A correction need not affect the cited point. Registry coverage is incomplete. Known versions, prior reviewer observations and checks of the citing papers appear in [the recheck](../RECHECK.md) and [expanded review](../expansion/REPORT.md). No claim of first discovery is made.','']
for k,title in guide.items():
    body+=['## '+k+' · '+title,'']
    for r in rows:
        if r['id'][0]!=k or not r['assessment']:continue
        links=['[bibliography]('+r['paper_pdf']+')','[record or lead]('+r['record_or_lead']+')']
        if r['additional_source']:links.append('[additional source]('+r['additional_source']+')')
        if r['id'] in registered|broken and r['id'] in replace:links.append('[possible DOI]('+doi(replace[r['id']])+')')
        if r['citation_pages']:links.insert(0,'[PDF p. '+r['citation_pages']+']('+sources[papers[k]]['url']+'#page='+r['citation_pages'].split(',')[0]+')')
        body+=['**'+r['id']+' · '+r['scope']+'.** '+r['assessment']+'  ',' · '.join(links),'']
body+=['[Methods and reproduction](README.md) · [Source checks](checks.json) · [Valyu discovery queries](valyu.json)']
(out/'REPORT.md').write_text('\n'.join(body)+'\n')

