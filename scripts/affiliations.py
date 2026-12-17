"""Snapshot of Nigerian educational RORs from OpenAlex for the live filter."""
from pathlib import Path
import requests,json
directory={}
for n in range(1,10):
    res=requests.get('https://api.openalex.org/institutions',params={'filter':'country_code:ng,type:education','per_page':200,'select':'display_name,ror,id','page':n},timeout=20)
    res.raise_for_status()
    entries=res.json()['results']
    for e in entries:
        if e.get('ror'):directory[e['ror']]=e['display_name']
    if len(entries)<200:break
assert len(directory)>150 and directory['https://ror.org/03rsm0k65']=='Afe Babalola University'
Path('evidence/ng-education.json').write_text(json.dumps(directory,sort_keys=True,ensure_ascii=False,indent=2)+'\n')
print(len(directory),'RORs')
