"""Secondary indexes and identifier status. No bibliographic status implies scientific validity."""

from sources import *


def dash(d):
    return re.sub("[‐‑‒–−]", "-", d)


def other(seq, group):
    rows = {}
    for i, b in enumerate(batches(sorted(set(seq)), 38)):
        f = world / (group + "-" + digest("|".join(b)) + ".json")
        if not f.exists():
            result = getjson(
                "https://api.crossref.org/works",
                dict(
                    filter=",".join("doi:" + d for d in b),
                    select="DOI,title,container-title,issued,updated-by,update-to,relation,type",
                    rows=100,
                ),
                timeout=38,
            )
            time.sleep(1.08)
            if not result.get("message"):
                print("batch unavailable", i, flush=True)
                continue
            write(f, result["message"]["items"])
        for r in read(f):
            if doi(r.get("DOI")) in b:
                rows[doi(r["DOI"])] = r
        if i % 6 == 0:
            print(group, i, len(rows), flush=True)
    write(world / (group + ".json"), rows)
    return rows


def watch():
    url = "https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv"
    f = world / "watch.csv"
    if not f.exists():
        r = requests.get(url, headers=agent, timeout=120)
        r.raise_for_status()
        assert b"OriginalPaperDOI" in r.content[:1000]
        f.write_bytes(r.content)
    print("Retraction Watch", hashlib.sha256(f.read_bytes()).hexdigest())


def handles(ds):
    def one(d):
        f = world / ("handle-" + digest(d) + ".json")
        if not f.exists():
            try:
                r = requests.get(
                    "https://doi.org/api/handles/" + quote(d, safe="/"),
                    params={"type": "URL"},
                    headers=agent,
                    timeout=12,
                )
                j = r.json()
                if r.status_code == 429:
                    time.sleep(5)
            except (ValueError, requests.RequestException):
                j = {}
            if j.get("responseCode") in (1, 100):
                write(f, {"code": j["responseCode"]})
            time.sleep(0.4)
        return (d, read(f)["code"] if f.exists() else None)

    with ThreadPoolExecutor(3) as pool:
        data = dict(pool.map(one, sorted(set(ds))))
    write(world / "handles.json", data)
    print("Handles", Counter(data.values()))


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg == "watch":
            watch()
        if arg == "extra":
            idx = read(world / "index.json")
            missing = set(targets()) - set(idx)
            extra = other(
                [
                    *missing,
                    *map(dash, missing),
                    *[
                        d
                        for d in idx
                        if idx[d]["is_retracted"]
                        or re.search(
                            r"^(?:retracted|withdrawn)", idx[d].get("title") or "", re.I
                        )
                    ],
                ],
                "extra",
            )
            print("crossref", len(extra), flush=True)
        if arg == "handles":
            missing = (
                set(targets())
                - set(read(world / "index.json"))
                - set(read(world / "extra.json"))
            )
            handles(missing)
        if arg == "notices":
            other([p["doi"] for p in papers.values()], "notices")
