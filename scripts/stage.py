"""Extract the allowlisted Pages archive. No credentials enter any build."""
from pathlib import Path
from zipfile import ZipFile
import json,sys,re
site=Path("work/paper-site/public")
previous=Path("work/paper-redirect/public")
previous.mkdir(exist_ok=True,parents=True)
site.mkdir(exist_ok=True,parents=True)
public=Path("work/paper-api/public")
public.mkdir(exist_ok=True,parents=True)
with ZipFile("thepaperlensupload.zip") as z:
    for name in z.namelist():
        assert re.fullmatch(r'(?:index.html|_worker.js|_routes.json|styles.css|library.js|countries.js|app.js|audit-data.js|audit.zip|assets/(?:fonts/)?[\w.-]+|citations/register.csv)',name)
    api={"_worker.js","_routes.json"}
    static=set(z.namelist())-api
    for folder,files in [(public,api),(site,static)]:
        assert not {p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()}-files-{"_redirects"}
        z.extractall(folder,members=files)
    # Preserve the country, paper, and path on both former public hosts.
    primary="https://thepaperlens.pages.dev"
    old_downloads=["trial-audit.zip","the-paper-lens-audit.zip"]
    assert {p.name for p in previous.iterdir()} <= {"_redirects"}
    for folder in [site,public,previous]:
        prefix="" if folder==site else primary
        rules=[f"/{name} {prefix}/audit.zip 301" for name in old_downloads]
        if prefix:
            rules.append(f"/* {primary}/:splat 301")
        (folder/"_redirects").write_text("\n".join(rules)+"\n")
    for folder,project in [(site,"thepaperlens"),(previous,"the-paper-lens")]:
        (folder.parent/"wrangler.json").write_text(json.dumps({"name":project,"compatibility_date":"2026-04-01","pages_build_output_dir":"./public"}))
db=sys.argv[1] if len(sys.argv)>1 else re.search(r'"database_id": "([0-9a-f-]+)"',Path("work/d1.log").read_text())[1]
assert re.fullmatch(r'[0-9a-f-]{36}',db)
config={"name":"trial-lens","compatibility_date":"2026-04-01","pages_build_output_dir":"./public","d1_databases":[{"binding":"BUDGET","database_name":"trial-lens-budget","database_id":db}]}
(public.parent/"wrangler.json").write_text(json.dumps(config,indent=2))
print("Staged",len(z.namelist()),"allowlisted files including the two routing files.")
