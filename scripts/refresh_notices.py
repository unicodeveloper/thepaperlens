"""Read-only metadata checks. Refresh one record at a time and retain exceptions."""

import json, subprocess, time
from pathlib import Path
from bs4 import BeautifulSoup
from datetime import datetime, timezone
import re


def read(url):
    return subprocess.check_output(
        [
            "curl",
            "--proto",
            "=https",
            "--retry",
            "2",
            "--retry-max-time",
            "40",
            "--max-time",
            "25",
            "-fsSL",
            url,
        ]
    )


rows = []
for n in json.loads(Path("evidence/notices.json").read_text()):
    if "pntd." in n["doi"]:
        continue
    row = {k: n[k] for k in ("doi", "url")}
    try:
        d = json.loads(read(n["url"]))["message"]
        row.update(
            published=d["published"]["date-parts"][0],
            updates=d.get("updated-by", []),
            updates_to=d.get("update-to", []),
            relations=list(d.get("relation", {})),
        )
    except Exception as e:
        row["error"] = str(e)
    if n["plos_comments"] is not None:
        j = "plosone" if "pone." in n["doi"] else "mentalhealth"
        row["comments_url"] = (
            "https://journals.plos.org/" + j + "/article/comments?id=" + n["doi"]
        )
        try:
            doc = BeautifulSoup(read(row["comments_url"]), "html.parser")
            row["plos_comments"] = re.search(
                r"Reader Comments\s*\(\d+\)",
                " ".join(" ".join(doc.stripped_strings).split()),
            ).group()
        except Exception as e:
            row["comment_error"] = str(e)
    rows.append(row)
    time.sleep(2)
print(
    json.dumps(
        dict(checked=datetime.now(timezone.utc).isoformat(), records=rows), indent=2
    )
)
