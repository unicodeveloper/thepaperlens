"""Rebuild the international bibliography with public index metadata only.

Run from the project root. Cached source records remain under work/atlas.
Run without options for a local, network-free check of the shipped snapshot.
"""
import datetime as dt
import hashlib
import html
import json
import re
import sys
import time
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import quote

import requests

cache = Path("work/atlas")
if __name__ == "__main__" and len(sys.argv)>1:
    cache.mkdir(exist_ok=True, parents=True)
root = Path("evidence")
regions = json.loads((root / "regions.json").read_text())
start, end = "2025-12-17", "2026-12-17"
sample = 12

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")

def read(path, url, params=None):
    if path.exists():
        return json.loads(path.read_text())
    for attempt in range(3):
        try:
            r = requests.get(url, params=params, timeout=22,
                headers={"User-Agent": "ThePaperLens/1.0 (+https://the-paper-lens.pages.dev/)"})
            if r.status_code == 404:
                return {}
            r.raise_for_status()
            obj = r.json()
            path.write_bytes(r.content)
            time.sleep(.17)
            return obj
        except (ValueError, requests.RequestException):
            if attempt==2:
                raise
            time.sleep(2**attempt)

def works(cc, page=1):
    params = dict(filter=f"institutions.country_code:{cc.lower()},institutions.type:education,type:article|review,has_doi:true,is_retracted:false,from_publication_date:{start},to_publication_date:{end},language:en,is_oa:true,authors_count:<12",
                  per_page=70, select="id,doi,display_name,publication_date,authorships,primary_topic,primary_location,referenced_works_count,type", sort="cited_by_count:desc")
    params["page"]=page
    return read(cache / (cc+(".json" if page==1 else f"-{page}.json")), "https://api.openalex.org/works",params)["results"]

def institutions(cc):
    found={}
    for page in range(1,100):
        records = read(cache / f"inst-{cc}-{page}.json", "https://api.openalex.org/institutions",
                       dict(filter=f"type:education,country_code:{cc.lower()}", per_page=200,
                            select="display_name,ror,country_code",page=page,sort="id:asc"))
        for item in records["results"]:
            if item["country_code"]==cc and item["ror"] and item["display_name"]:
                found[item["ror"]] = item["display_name"]
        if page*200>=records['meta']['count']:
            break
    assert found, cc
    return dict(sorted(found.items()))

if __name__=="__main__" and "--fetch" in sys.argv:
    with ThreadPoolExecutor(3) as pool:
        for cc, result in zip(list(regions)[1:], pool.map(works, list(regions)[1:])):
            print("works",cc,len(result),flush=True)

if __name__=="__main__" and "--institutions" in sys.argv:
    codes=list(regions)[1:]
    directory={}
    with ThreadPoolExecutor(3) as pool:
        for cc, result in zip(codes,pool.map(institutions,codes)):
            directory[cc]=result
            print("education",cc,len(result),flush=True)
    write(root/"international-education.json",directory)

def clean(text):
    return " ".join(re.sub(r"<[^>]+>", " ", html.unescape(text or "")).split())

def norm(text):
    return "".join(c for c in unicodedata.normalize("NFKD",clean(text).lower()) if c.isalnum())

def schools(row, cc):
    # Do not rely on a country tag alone. Require the institution name to
    # appear in the raw affiliation text for this author.
    evidence = [norm(s) for s in row.get("raw_affiliation_strings",[])]
    return [i for i in row["institutions"] if i.get("country_code")==cc
            and i["type"]=="education" and i.get("ror") and i.get("display_name")
            and len(norm(i["display_name"]))>=7
            and any(norm(i["display_name"]) in s for s in evidence)]

def candidates(cc,page=1):
    for work in works(cc,page):
        # Restrict this sample to a newer block of OpenAlex IDs. Some older
        # records received a retrospective 2026 DOI. IDs do not establish dates.
        if int(work["id"].rsplit("W",1)[1]) < 4_400_000_000:continue
        authors=work["authorships"]
        topic=work.get("primary_topic")
        source=(work.get("primary_location") or {}).get("source") or {}
        title=clean(work.get("display_name"))
        doi=work["doi"].lower().removeprefix("https://doi.org/")
        if not authors or not schools(authors[0],cc) or not topic or source.get("type")!="journal":continue
        if not source.get("display_name") or not 18<=len(title)<=205:continue
        if not re.fullmatch(r"10\.\d{4,9}/[-._;()/a-z0-9:+]{2,160}",doi):continue
        if re.search(r'\b(?:correction|corrigendum|editorial|retraction|retracted|erratum|withdrawn|obituary|commentary|preprint|protocol|response to)\b',title,re.I):continue
        # Exclude possible retrospective deposits and old issue identifiers.
        if re.search(r"(?<!\d)(?:19\d\d|20[01]\d|202[0-2])(?!\d)",doi.split("/",1)[1]):continue
        if not start<=work["publication_date"]<=end or work["referenced_works_count"]<3:continue
        if not all((a["author"] or {}).get("display_name") for a in authors):continue
        affiliations={a["ror"]:a["display_name"] for author in authors for a in schools(author,cc)}
        yield dict(doi=doi,title=title,field=topic["field"]["display_name"],category=work["type"].capitalize(),
                   indexed=work["publication_date"],authors=[a["author"]["display_name"] for a in authors],
                   institutions=affiliations,record=work['id'],journal=clean(source['display_name']))

def check_crossref(p):
    d=p["doi"]
    cachepath=cache/("crossref-"+hashlib.sha256(d.encode()).hexdigest()+".json")
    result=read(cachepath,"https://api.crossref.org/works/"+quote(d,safe="/"))
    m=result.get("message",{})
    if m.get('DOI','').lower()!=d or m.get('type')!='journal-article' or not m.get("title"):return False
    if not start<=m.get('created',{}).get("date-time","")[:10]<=end:return False
    if m.get('updated-by') or m.get("update-to"):return False
    if SequenceMatcher(None,norm(p["title"]),norm(m['title'][0]),autojunk=False).ratio()<.94:return False
    dates=[]
    for key in ["published-online","published","published-print"]:
        date=m.get(key,{}).get("date-parts",[[]])[0]
        if date and len(date)>=2:
            dates.append("-".join(f"{x:02}" for x in date))
    issued=m.get('issued',{}).get('date-parts',[[]])[0]
    if issued and issued[0] and issued[0]<2025:return False
    if not dates or min(dates)[:7]<start[:7] or min(dates)[:7]>end[:7]:return False
    stamp=min(dates)
    if len(stamp)==7:
        if stamp!=p['indexed'][:7] or stamp in [start[:7],end[:7]]:return False
        stamp=p['indexed']
    if not start<=stamp<=end or stamp!=p['indexed']:return False
    p['date']=stamp
    p['crossrefDate']=min(dates)
    p['references']=m.get('reference-count',0)
    return True

def choose(cc, seen):
    pool=[p for p in candidates(cc) if p['doi'] not in seen]
    selected=[]
    fields,schools_count,types=Counter(),Counter(),Counter()
    page=1
    while len(selected)<sample:
        if not pool:
            if page>=3:break
            page+=1
            pool=[p for p in candidates(cc,page) if p['doi'] not in seen]
            if not pool:continue
        def priority(p):
            institution=next(iter(p['institutions']))
            return (fields[p['field']]*2+schools_count[institution]+types[p['category']]*.4,
                   -int(p['indexed'].replace('-','')),len(p['title']))
        row=min(pool,key=priority)
        pool.remove(row)
        if row['doi'] in seen or not check_crossref(row):continue
        seen.add(row['doi'])
        fields[row['field']]+=1
        schools_count[next(iter(row['institutions']))]+=1
        types[row['category']]+=1
        selected.append(row)
    print(cc,len(selected),dict(types),len(fields),flush=True)
    return sorted(selected,key=lambda p:p['date'], reverse=True)

def verify(records):
    rors=json.loads((root/"international-education.json").read_text())
    assert set(records)==set(rors)==set(regions)-{"NG"}
    seen=set()
    for cc,items in records.items():
        assert len(items)==sample,(cc,len(items))
        for p in items:
            assert p['doi'] not in seen and p['record'].startswith("https://openalex.org/W")
            assert p['authors'] and p['institutions'] and p['journal'] and p['field']
            assert all(rors[cc].get(code)==name for code,name in p['institutions'].items()), (cc,p['doi'],p['institutions'])
            assert p['date']==p['indexed'] and p['date'].startswith(p['crossrefDate'])
            assert len(p['crossrefDate']) in (7,10) and p['crossrefDate'] not in (start[:7],end[:7])
            assert re.fullmatch(r"10\.\d{4,9}/[-._;()/a-z0-9:+]{2,160}",p['doi']) and ".." not in p["doi"]
            assert re.fullmatch(r"https://openalex\.org/W[0-9]+",p['record'])
            assert p['category'] in ('Review','Article')
            for date in [p["date"],p["indexed"]]:
                assert start<=dt.date.fromisoformat(date).isoformat()<=end
            seen.add(p['doi'])
    print("Verified",len(seen),"papers from",len(records),"additional countries.")

if __name__=="__main__" and "--build" in sys.argv:
    seen=set()
    records={cc:choose(cc,seen) for cc in regions if cc!="NG"}
    write(cache/"draft.json",records)
    verify(records)
    write(root/"catalogue.json",records)
elif __name__=="__main__" and len(sys.argv)==1:
    verify(json.loads((root/"catalogue.json").read_text()))
