"""Verify the released snapshot offline, or recheck selected public documents with --sources."""

from build import *
from recheck import calculations, ranktest
from texts import extract, load
from tempfile import TemporaryDirectory
from math import isclose
from scipy import stats
from collections import Counter


def check_number(row):
    page, kind, inp, printed, result, fits = row
    if kind == "interval":
        lo, hi = map(float, printed.split(" to "))
        assert (lo <= float(inp.split()[-1]) <= hi) == fits
        return
    if kind == "percent":
        a, b = map(int, inp.split("/"))
        assert isclose(a * 100 / b, result, abs_tol=6e-8)
        return
    k, df, value = re.fullmatch(r"(.+?)\(([\d.,]+)\)=([-+.\d]+)", inp).groups()
    ns = list(map(float, df.split(",")))
    v = float(value)
    if k == "t":
        prob = 2 * stats.t.cdf(-abs(v), ns[0])
    elif k == "r":
        prob = stats.f.sf(ns[0] * v * v / (1 - v * v), 1, ns[0])
    elif k == "f":
        prob = stats.f.sf(v, *ns)
    else:
        prob = stats.chi2.sf(v, *ns)
    assert isclose(prob, result, rel_tol=1e-7, abs_tol=1e-14), row


def offline():
    data = read("international/audit.json")
    val = read("international/valyu.json")
    code = read("international/code.json")
    assert set(papers) == set(data) == set(val) and len(data) == 348
    assert len({p["doi"] for p in papers.values()}) == 348
    assert sum(bool(v[-1]["matchedDOI"]) for v in val.values()) == 96
    assert len(code) == 15 and sum(len(v["files"]) for v in code.values()) == 439
    rows = defaultdict(list)
    with open("international/references.csv", encoding="utf8") as f:
        for r in csv.DictReader(f):
            assert r["paper"] in papers
            rows[r["paper"]].append(r)
    assert Counter(r["origin"] for v in rows.values() for r in v) == {
        "deposit": 41178,
        "text lead": 509,
    }
    assert sum(len(v["numbers"]) for v in data.values()) == 140
    assert sum(v["kind"] == "abstract" for v in data.values()) == 38
    assert sum(bool(v["pairs"]) for v in data.values()) == 14
    assert sum(len(v["pairs"]) for v in data.values()) == len(pairs) == 18
    for i, p in papers.items():
        a = data[i]
        r = a["references"]
        group = rows[i]
        assert p["doi"] == a["doi"] and val[i][0]["args"]["query"] == p["title"]
        assert re.fullmatch("[a-f0-9]{64}", a["sha256"])
        assert all(
            url.startswith("https://")
            for url in [
                a["source"],
                *a["links"].values(),
                a["peer"].get("url", a["source"]),
            ]
        )
        assert a["notes"] == [list(v) for v in notes.get(i, [])]
        assert all(int(v["position"]) == j for j, v in enumerate(group, 1))
        assert sum(v["origin"] == "deposit" for v in group) == r["entries"]
        assert sum(bool(v["doi"]) for v in group) == r.get("identifiers", 0)
        assert sum(bool(v["compared_with"]) for v in group) == r.get("compared", 0)
        assert sum(v["record"] in ("OpenAlex", "Crossref") for v in group) == r.get(
            "located", 0
        )
        for x in a["pairs"]:
            v = group[x["n"] - 1]
            assert (
                x["doi"] == v["doi"]
                and x["record"] == v["openalex"]
                and v["shared_words"] == "0"
            )
            page, _, left, right, alt = pairs[i + "-" + v["position"]]
            assert (x["page"], x["printed"], x["target"], x["alternative"]) == (
                page,
                left,
                right,
                alt,
            )
        for x in r["notices"]:
            v = group[x["n"] - 1]
            assert x["notice"] in v["linked_notice"].split() and x["cited"] in (
                v["doi"],
                v["alternative"],
            )
        for row in a["numbers"]:
            check_number(row)
            if not row[-1]:
                assert i in notes
    calculations()
    print(
        "Verified",
        len(data),
        "records,",
        sum(map(len, rows.values())),
        "reference rows,",
        len(pairs),
        "printed DOI comparisons.",
    )


def documents(keys):
    import build

    with TemporaryDirectory() as folder:
        # Never overwrite the saved audit or the discovery cache.
        previous = build.world
        build.world = Path(folder)
        try:
            for i in keys:
                item = read("international/audit.json")[i]
                if item["kind"] == "abstract":
                    print(i, "abstract, use the metadata refresh workflow")
                    continue
                b = load(item["source"])
                assert b and hashlib.sha256(b).hexdigest() == item["sha256"], (
                    i,
                    "source unavailable or bytes changed",
                )
                (Path(folder) / (i + ".pdf")).write_bytes(b)
                text, fmt = extract(b, "page")
                assert fmt == item["format"] and text
                for x in item["pairs"]:
                    key = i + "-" + str(x["n"])
                    assert printed(i, x["page"], x["doi"], pairs[key][1]), key
                    meta = getjson(
                        "https://api.crossref.org/works/" + quote(x["doi"], safe="/"),
                        {},
                    )["message"]
                    assert doi(meta["DOI"]) == x["doi"]
                    print(key, x["printed"], "→", strip(meta["title"][0]))
                    time.sleep(1.1)
                print(i, fmt, "hash verified")
        finally:
            build.world = previous


if __name__ == "__main__":
    offline()
    if "--sources" in sys.argv:
        ids = sys.argv[sys.argv.index("--sources") + 1 :]
        documents(
            ids
            or [
                i
                for i, v in read("international/audit.json").items()
                if v["notes"] or v["pairs"]
            ]
        )
        if not ids or "JP02" in ids:
            ranktest()
