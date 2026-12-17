import urllib.parse as up, urllib.request as ur, json, pathlib

query = 'AFF:"Nigeria" AND FIRST_PDATE:[2025-12-17 TO 2026-12-17] AND (TITLE_ABS:"randomized" OR TITLE_ABS:"randomised") AND OPEN_ACCESS:Y NOT TITLE:"protocol" NOT TITLE:"review" NOT TITLE:"meta-analysis"'
url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + up.urlencode(
    dict(query=query, format="json", pageSize=1000)
)
print(url)
r = json.load(ur.urlopen(url, timeout=120))
print(r["hitCount"])
p = pathlib.Path("work")
p.mkdir(exist_ok=True)
(p / "epmc.json").write_text(json.dumps(r))
for x in r["resultList"]["result"]:
    print(x.get("pmcid", "-"), x.get("doi"), x["title"][:115])
