"""Extract the allowlisted Pages archive. No credentials enter any build."""
from pathlib import Path
from zipfile import ZipFile
import json,sys,re
public=Path("work/deploy/public")
public.mkdir(exist_ok=True,parents=True)
with ZipFile("trial-lens-public-upload.zip") as z:
    for name in z.namelist():
        assert re.fullmatch(r'(?:index.html|_worker.js|_routes.json|styles.css|library.js|countries.js|app.js|audit-data.js|trial-audit.zip|assets/(?:fonts/)?[\w.-]+|citations/register.csv)',name)
    assert not {p.relative_to(public).as_posix() for p in public.rglob('*') if p.is_file()}-set(z.namelist())
    z.extractall(public)
db=sys.argv[1] if len(sys.argv)>1 else re.search(r'"database_id": "([0-9a-f-]+)"',Path("work/d1.log").read_text())[1]
assert re.fullmatch(r'[0-9a-f-]{36}',db)
config={"name":"trial-lens","compatibility_date":"2026-04-01","pages_build_output_dir":"./public","d1_databases":[{"binding":"BUDGET","database_name":"trial-lens-budget","database_id":db}]}
(public.parent/"wrangler.json").write_text(json.dumps(config,indent=2))
print("Staged",len(z.namelist()),"allowlisted files including the two routing files.")
