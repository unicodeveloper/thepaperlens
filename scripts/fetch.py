"""Read only public sources. Never invoke the contents of a download."""

import sys, subprocess, hashlib, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from tempfile import NamedTemporaryFile

folder = Path("work")
folder.mkdir(exist_ok=True)
manifest = json.loads(Path("evidence/sources.json").read_text())


def get(key):
    spec = manifest[key]
    path = folder / key
    digest = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    if path.exists() and digest(path) == spec["sha256"]:
        return key + " verified from cache"
    with NamedTemporaryFile(dir=folder) as temp:
        tmp = Path(temp.name)
        subprocess.run(
            [
                "curl",
                "--proto",
                "=https",
                "--retry",
                "2",
                "--max-time",
                "100",
                "-fsSL",
                spec["url"],
                "-o",
                str(tmp),
            ],
            check=True,
        )
        if digest(tmp) != spec["sha256"]:
            return f"{key} CHANGED, not saved. Review upstream version. New SHA-256 {digest(tmp)}"
        path.write_bytes(tmp.read_bytes())
    return key + " verified"


def attempt(key):
    try:
        return get(key)
    except subprocess.CalledProcessError as exc:
        return f"{key} UNAVAILABLE (curl exit {exc.returncode}). No file saved."


if __name__ == "__main__":
    keys = (
        list(manifest)
        if "--all" in sys.argv
        else [
            "dental.xlsx",
            "dental.docx",
            "tb.sav",
            "tb.docx",
            "stata.txt",
            "cq.zip",
            "NCT04518293.json",
            "help3.docx",
            "12810845.xml",
        ]
    )
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(attempt, keys))
        for result in results:
            print(result)
        if any("CHANGED" in x or "UNAVAILABLE" in x for x in results):
            sys.exit(1)
