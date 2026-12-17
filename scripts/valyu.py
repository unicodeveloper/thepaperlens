"""Optional live discovery replay. Default prints the stored result counts."""

import sys, os, json, urllib.request
from pathlib import Path

source = "valyu-followup" if "--followup" in sys.argv else "valyu"
if "--recheck" in sys.argv:
    source = "valyu-recheck"
for i, item in enumerate(json.loads(Path(f"evidence/{source}.json").read_text())):
    item.setdefault("id", f"{source}-{i + 1}")
    if "--live" not in sys.argv:
        print(item["id"], len(item["results"]), item["args"]["query"])
        continue
    request = urllib.request.Request(
        "https://api.valyu.ai/v1/search",
        data=json.dumps(item["args"]).encode(),
        headers={
            "X-API-Key": os.environ["VALYU_API_KEY"],
            "Content-Type": "application/json",
        },
    )
    res = json.load(urllib.request.urlopen(request, timeout=120))
    if not res.get("success", True) or "results" not in res:
        raise ValueError("Search failed for " + item["id"])
    print(
        json.dumps(
            [item["id"], [(r.get("title"), r.get("url")) for r in res["results"]]]
        )
    )
