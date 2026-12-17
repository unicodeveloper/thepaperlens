"""Verify the production bytes, excluding Cloudflare routing metadata and server code."""
from zipfile import ZipFile
from datetime import datetime,timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json,requests,re
base="https://trial-lens.pages.dev/"
with ZipFile("trial-lens-public-upload.zip") as z:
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
api=requests.get(base+"api/search",timeout=15)
assert api.status_code==405 and api.json().get("error")
Path("publication-check.json").write_text(json.dumps(dict(checked_utc=datetime.now(timezone.utc).isoformat(),url=base,verified_files=wanted,api_get=api.status_code),indent=2)+"\n")
print("Verified production assets and GET guard.")
