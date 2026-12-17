"""Public metadata for the frozen international bibliography. Run from the repository root."""

import hashlib, html, json, re, sys, time, unicodedata, threading, requests
from collections import Counter, defaultdict
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlparse

world = Path("work/world")
world.mkdir(parents=True, exist_ok=True)


def read(p):
    return json.loads(Path(p).read_text())


def write(p, obj):
    Path(p).write_text(
        json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"
    )


papers = {
    f"{cc}{i:02}": p
    for cc, rows in read("evidence/catalogue.json").items()
    for i, p in enumerate(rows, 1)
}


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def strip(s):
    return " ".join(html.unescape(re.sub("<[^>]+>", " ", s or "")).split())


def norm(s):
    return " ".join(
        re.findall(
            r"[^\W_]+",
            "".join(
                c
                for c in unicodedata.normalize("NFKD", strip(s).casefold())
                if not unicodedata.combining(c)
            ),
        )
    )


def doi(s):
    return re.sub(
        r"^https?://(?:dx\.)?doi.org/|^doi:\s*", "", (s or "").lower().strip()
    )


def valid(d):
    return re.fullmatch(r'10\.\d{4,9}/[^\s<>"|]{1,220}', d) and ".." not in d


def batches(seq, k):
    for n in range(0, len(seq), k):
        yield seq[n : n + k]


agent = {"User-Agent": "ThePaperLens/1.0 (+https://the-paper-lens.pages.dev/)"}


def getjson(url, params, attempts=3, timeout=30):
    for n in range(attempts):
        try:
            r = requests.get(url, params=params, headers=agent, timeout=timeout)
            if r.status_code in (400, 404, 414):
                return {}
            if r.status_code == 429:
                if r.headers.get("X-RateLimit-Remaining") == "0":
                    raise RuntimeError("Provider daily limit")
                time.sleep(min(60, int(r.headers.get("retry-after", "4"))))
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError):
            if n + 1 < attempts:
                time.sleep(2**n)
    return {}


def deposits():
    result = {}
    for i, p in papers.items():
        d = p["doi"]
        f = Path("work/atlas") / ("crossref-" + digest(d) + ".json")
        if not f.exists():
            f.parent.mkdir(exist_ok=True)
            m = getjson("https://api.crossref.org/works/" + quote(d, safe="/"), {})
            time.sleep(1.1)
            assert doi(m["message"]["DOI"]) == d
            write(f, m)
        result[i] = read(f)["message"]
        assert doi(result[i]["DOI"]) == d
    return result


def oa_batch(rows, group, fields):
    url = "https://api.openalex.org/works"
    f = world / (group + "-" + digest("|".join(rows)) + ".json")
    if f.exists():
        return read(f)
    result = getjson(
        url, dict(filter="doi:" + "|".join(rows), per_page=100, select=fields)
    )
    time.sleep(0.2)
    if "results" not in result:
        if len(rows) > 15:
            half = len(rows) // 2
            return oa_batch(rows[:half], group, fields) + oa_batch(
                rows[half:], group, fields
            )
        print("batch missing", group, len(rows), flush=True)
        return []
    write(f, result["results"])
    return result["results"]


def main_index():
    dest = world / "main.json"
    if dest.exists():
        return read(dest)
    ds = [p["doi"] for p in papers.values()]
    fields = "id,doi,title,publication_date,ids,type,authorships,locations,is_retracted,abstract_inverted_index,open_access"
    docs = {}
    for b in batches(ds, 40):
        for item in oa_batch(b, "primary", fields):
            if doi(item["doi"]) in ds:
                docs[doi(item["doi"])] = item
        print("primary", len(docs), flush=True)
    write(dest, docs)
    return docs


def targets():
    return sorted(
        {
            doi(r.get("DOI"))
            for m in deposits().values()
            for r in m.get("reference", [])
            if valid(doi(r.get("DOI")))
        }
    )


def ref_index():
    seq = targets()
    fields = "id,doi,title,publication_year,is_retracted,type"

    def run(batch):
        return oa_batch(batch, "cited", fields)

    print("targets", len(seq), flush=True)
    idx = {}
    with ThreadPoolExecutor(3) as pool:
        for i, rows in enumerate(pool.map(run, batches(seq, 89)), 1):
            for row in rows:
                if row.get("doi"):
                    idx[doi(row["doi"])] = row
            if i % 20 == 0:
                print(i, len(idx), flush=True)
    write(world / "index.json", idx)
    print("indexed", len(idx), "not found", len(set(seq) - set(idx)), flush=True)


def epmc():
    ds = [p["doi"] for p in papers.values()]

    def run(batch):
        f = world / ("epmc-" + digest("|".join(batch)) + ".json")
        if not f.exists():
            x = getjson(
                "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                dict(
                    query=" OR ".join('DOI:"' + d + '"' for d in batch),
                    format="json",
                    resultType="core",
                    pageSize=70,
                ),
                timeout=35,
            )
            if not x:
                return []
            write(f, x["resultList"]["result"])
        return read(f)

    result = {}
    with ThreadPoolExecutor(3) as pool:
        for j, rows in enumerate(pool.map(run, batches(ds, 14))):
            for r in rows:
                d = doi(r.get("doi"))
                if d in ds and (d not in result or r.get("pmcid")):
                    result[d] = r
            print(j, len(result), flush=True)
    write(world / "epmc.json", result)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        {
            "records": main_index,
            "references": ref_index,
            "europe": epmc,
            "deposits": deposits,
        }[arg]()
