"""Build a public audit record per DOI from locally cached public sources."""

from triage import *
from notes import pairs, notes, extra
from datetime import date


def compact(s):
    return norm(s).replace(" ", "")


def printed(i, pg, d, fragment):
    text = subprocess.check_output(
        [
            "pdftotext",
            "-raw",
            "-f",
            str(pg),
            "-l",
            str(pg),
            str(world / (i + ".pdf")),
            "-",
        ]
    ).decode(errors="replace")
    return d in re.sub(
        r"[\s\u200b-\u200f\ufeff\u00ad]", "", dash(text)
    ).lower() and compact(fragment) in compact(text)


def compare_links():
    result = defaultdict(list)
    rows = {r["key"]: r for r in read(world / "reviewed.json")}
    index = {f"{r[0]}-{r[1]}": r for r in read(world / "conflicts.json")}
    for key, (pg, fragment, left, right, alternative) in pairs.items():
        v = rows[key]
        i = v["id"]
        d = v["doi"]
        assert (
            v["provider"] == "publisher"
            and pg in v["pages"]
            and v["version"] == "published"
        )
        assert v["depositTitle"] and v["oaTitle"] and printed(i, pg, d, fragment), key
        assert index[key][2] == d and index[key][-1]
        if alternative:
            first = read(world / "candidates-doi.json")[key][0]
            assert doi(first["DOI"]) == alternative and compact(fragment) in compact(
                first["title"][0]
            )
        result[i].append(
            dict(
                page=pg,
                n=v["position"],
                doi=d,
                printed=left,
                target=right,
                alternative=alternative,
                record=index[key][-1],
            )
        )
    return result


def peer(i, m, t, url, history):
    if i in history:
        href, count, sha = history[i]
        return dict(
            label="Public reviewer reports" if count else "Publisher confirms review",
            url=href,
            sha256=sha,
        )
    if i == "CA06":
        target = m["DOI"].lower() + "/v1/review1"
        assert target in [j["id"] for j in m["relation"]["has-review"]]
        return dict(
            label="Review record linked by Crossref", url="https://doi.org/" + target
        )
    if i in ("PK01", "PK02"):
        return dict(
            label="Journal policy only",
            url="https://policyjournalofms.com/index.php/6/peer-reveiew-policy",
        )
    if (
        m["DOI"].startswith("10.3389/") and re.search(r"\breviewed by\b", t, re.I)
    ) or re.search(r"Peer review information.{0,80}thanks", " ".join(t.split()), re.I):
        return dict(label="Review acknowledged in article", url=url)
    return dict(label="Peer review unverified")


def build():
    valyu = read("international/valyu.json")
    history = {i: more for i, *more in read(world / "peer.json")}
    records = read(world / "main.json")
    med = read(world / "pubmed.json")
    notices = read(world / "notices.json")
    retractions = watch_data()
    totals = read(world / "totals.json")
    numbers = read(world / "numbers.json")
    code = read("international/code.json")
    pairs_by_id = compare_links()
    out = {}
    for i, m in deposits().items():
        p = papers[i]
        d = p["doi"]
        source = read(world / (i + ".json"))
        t = (world / (i + ".txt")).read_text()
        kind, fmt, url = source["kind"], source["fmt"], source["url"]
        raw = (
            t.encode() if kind == "abstract" else (world / (i + "." + fmt)).read_bytes()
        )
        assert hashlib.sha256(raw).hexdigest() == source["sha256"], i
        assert doi(records[d]["doi"]) == d == doi(notices[d]["DOI"])
        # A new update requires review before refreshing this dated release.
        assert not (
            notices[d].get("updated-by")
            or records[d]["is_retracted"]
            or retractions.get(d)
        ), i
        review = peer(i, m, t, url, history)
        n = med.get(d, {})
        assert all(k == "CommentIn" for k, _ in n.get("updates", []))
        version = {
            "abstract": "Abstract only",
            "published": "Published text",
            "PMC": "PMC full text",
            "acceptedVersion": "Accepted manuscript",
            "submittedVersion": "Linked manuscript",
        }[kind]
        if "arxiv.org/pdf/" in url:
            match = re.search(r"arXiv:\s*([0-9.]+v\d+)", t)
            if match and match[1].split("v")[0] in url:
                version = "arXiv " + match[1]
                url = "https://arxiv.org/pdf/" + match[1]
        stat = totals[i]
        stat.pop("flagged", None)
        item = dict(
            doi=d,
            version=version,
            kind=kind,
            format=fmt,
            source=url,
            sha256=source["sha256"],
            peer=review,
            valyu="Exact DOI"
            if valyu[i][-1]["matchedDOI"]
            else "Unavailable"
            if valyu[i][-1]["status"] == "Unavailable"
            else "No exact DOI",
            references=stat,
            numbers=numbers[i],
            notes=notes.get(i, []),
            pairs=pairs_by_id.get(i, []),
            links=extra.get(i, {}).copy(),
        )
        if n:
            item["pmid"] = n["pmid"]
            for j, (_, pmid) in enumerate(n["updates"], 1):
                item["links"][f"Published comment {j}"] = (
                    "https://pubmed.ncbi.nlm.nih.gov/" + pmid + "/"
                )
        if m.get("accepted") and m.get("published-online"):
            dates = [m[k]["date-parts"][0] for k in ("accepted", "published-online")]
            if all(len(v) == 3 for v in dates):
                item["timeline"] = [date(*v).isoformat() for v in dates]
                assert item["timeline"][0] <= item["timeline"][1]
        if i in code:
            obj = code[i]
            item["files"] = len(obj["files"])
            item["links"]["Code snapshot"] = (
                "https://github.com/" + obj["repo"] + "/tree/" + obj["revision"]
            )
        out[i] = item
    write("international/audit.json", out)
    print("Review evidence", Counter(o["peer"]["label"] for o in out.values()))
    print("Versions", Counter(o["kind"] for o in out.values()))
    print("Dates", sum("timeline" in o for o in out.values()))
    print(
        "Cases",
        sum(len(o["pairs"]) for o in out.values()),
        "in",
        len(pairs_by_id),
        "papers",
    )


if __name__ == "__main__":
    build()
