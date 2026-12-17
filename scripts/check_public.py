"""Verify the production bytes, excluding Cloudflare routing metadata and server code."""
from zipfile import ZipFile
from datetime import datetime,timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json,requests,re,sys
base="https://thepaperlens.pages.dev/"
with ZipFile("thepaperlensupload.zip") as z:
    wanted={n:sha256(z.read(n)).hexdigest() for n in z.namelist() if n not in ("_worker.js","_routes.json")}
    urls=dict(re.findall(r'(?:href|src)="([a-z-]+\.(?:js|css))\?v=([0-9a-f]+)"',z.read("index.html").decode()))
    assert set(urls)=={"styles.css","audit-data.js","app.js","library.js","countries.js"}
    assert all(wanted[n].startswith(v) for n,v in urls.items())
def verify(n):
    url=base+("" if n=="index.html" else n)+("?v="+urls[n] if n in urls else "")
    r=requests.get(url,timeout=32)
    r.raise_for_status()
    if sha256(r.content).hexdigest()!=wanted[n]:raise ValueError("Byte mismatch "+n+" "+sha256(r.content).hexdigest()[:10]+" length "+str(len(r.content)))
    print("OK",n)
with ThreadPoolExecutor(4) as pool:list(pool.map(verify,wanted))
if "--static" in sys.argv:sys.exit(0)
old="https://trial-lens.pages.dev/"
for previous in [old,"https://the-paper-lens.pages.dev/"]:
    for path,dest in [("",""),("?country=JP&paper=JP02","?country=JP&paper=JP02"),("trial-audit.zip","audit.zip"),("the-paper-lens-audit.zip","audit.zip")]:
        redirect=requests.get(previous+path,timeout=16,allow_redirects=False)
        assert redirect.is_redirect and redirect.headers["Location"]==base+dest,(previous,path,redirect.status_code,redirect.headers.get("Location"))
    print("Verified redirects from",previous)
endpoint=old+"api/search"
origin={"Origin":base.rstrip("/")}
pre=requests.options(endpoint,headers={**origin,"Access-Control-Request-Method":"POST","Access-Control-Request-Headers":"content-type"},timeout=15)
assert pre.status_code==204 and pre.headers["access-control-allow-origin"]==origin["Origin"]
api=requests.get(endpoint,headers=origin,timeout=15)
assert api.headers["access-control-allow-origin"]==origin["Origin"]
assert api.status_code==405 and api.json().get("error")
Path("publication-check.json").write_text(json.dumps(dict(checked_utc=datetime.now(timezone.utc).isoformat(),url=base,verified_files=wanted,api_get=api.status_code),indent=2)+"\n")
print("Verified production assets and GET guard.")
