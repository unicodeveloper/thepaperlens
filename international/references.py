"""Reference-level evidence. Order is Crossref deposit order, not a printed reference label."""

from followup import *
from alternatives import shorter
import csv, gzip
from urllib.parse import unquote


def bibliography(i):
    p = papers[i]
    t = (world / (i + ".txt")).read_text()
    starts = list(
        re.finditer(
            r"(?im)^[ \t]*(?:[0-9.]*)\s*(?:references|bibliography|literature cited|referensi|daftar pustaka|referências)\b",
            t,
        )
    )
    if not starts:
        return []
    b = next((s for s in starts if s.start() > 0.22 * len(t)), starts[-1])
    result = []
    for m in re.finditer(r"10\.\d{4,9}/[-_a-z0-9.:;()/]{4,154}", t[b.end() :], re.I):
        d = doi(m[0]).rstrip(".,;:")
        if d.endswith(")") and "(" not in d:
            d = d[:-1]
        if d != p["doi"] and not d.endswith("/") and valid(d) and d not in result:
            result.append(d)
    return result


def cross_checks():
    cache = {}
    for i, m in deposits().items():
        if not m.get("reference"):
            cache[i] = bibliography(i)
    write(world / "pdfids.json", cache)
    idx = read(world / "index.json")
    ds = sorted({d for ids in cache.values() for d in ids if d not in idx})
    added = {}
    for b in batches(ds, 75):
        for row in oa_batch(
            b, "pdfref", "id,doi,title,publication_year,is_retracted,type"
        ):
            if doi(row.get("doi")) in b:
                added[doi(row["doi"])] = row
    write(world / "additional.json", added)
    print("bibliography leads", sum(map(len, cache.values())), len(added), flush=True)
    notice_ids = {
        doi(u["DOI"])
        for d, m in read(world / "extra.json").items()
        for u in m.get("updated-by", [])
        if u.get("DOI") and doi(u["DOI"]) != d
    }
    other(
        [
            *notice_ids,
            *[d for d in ds if d not in added],
            *[d for d in added if added[d]["is_retracted"]],
        ],
        "notice_links",
    )


def watch_data():
    data = defaultdict(list)
    with open(world / "watch.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d = doi(r["OriginalPaperDOI"])
            if d:
                data[d].append(
                    (
                        r["RetractionNature"],
                        doi(r["RetractionDOI"]),
                        r["RetractionDate"],
                    )
                )
    return data


def words(t):
    return {
        s
        for s in norm(t).split()
        if len(s) >= 4
        and s
        not in {
            "study",
            "research",
            "international",
            "using",
            "journal",
            "review",
            "from",
            "with",
            "that",
            "which",
            "this",
            "their",
            "based",
            "systematic",
            "effects",
            "analysis",
            "between",
        }
    }


def compare(r, title):
    t = r.get("article-title") or r.get("unstructured") or ""
    if not t or not title:
        return "", None
    a = words(re.sub("https?://\\S+|10[.]\\d+/\\S+", "", t))
    b = words(title)
    if min(len(a), len(b)) < 4:
        return "", None
    return ("title" if r.get("article-title") else "citation"), len(a & b)


def build():
    idx = {**read(world / "index.json"), **read(world / "additional.json")}
    ex = {
        **(read(world / "short.json") if (world / "short.json").exists() else {}),
        **read(world / "extra.json"),
        **read(world / "notice_links.json"),
    }
    handles = read(world / "handles.json")
    rw = watch_data()
    pdf = read(world / "pdfids.json")
    conflicts = []
    updates = []
    totals = {}
    ledger = []
    for i, m in deposits().items():
        p = papers[i]
        ds = []
        rows = m.get("reference", [])
        stat = Counter(entries=len(rows))
        noted = []
        for n, r in enumerate(rows or [{"DOI": d} for d in pdf.get(i, [])], 1):
            raw = doi(r.get("DOI"))
            d = raw
            via = "deposit" if rows else "text lead"
            if raw:
                stat["identifiers"] += 1
                if raw in ds:
                    stat["repeats"] += 1
                ds.append(raw)
            orig = raw
            if raw and raw not in idx and raw not in ex:
                for option in [
                    dash(raw),
                    unquote(raw),
                    dash(unquote(raw)),
                    shorter(raw),
                ]:
                    if option in idx or option in ex:
                        d = option
                        break
            a = idx.get(d, {})
            c = ex.get(d, {})
            title = a.get("title") or (c.get("title") or [""])[0]
            check, match = compare(r, title)
            if match != None:
                stat["compared"] += 1
                if not match:
                    conflicts.append(
                        [
                            i,
                            n,
                            raw,
                            r.get("doi-asserted-by"),
                            r.get("article-title") or r.get("unstructured"),
                            title,
                            a.get("id"),
                        ]
                    )
            if not raw:
                status = "No deposited DOI"
            elif raw != d:
                status = "Alternative identifier"
                stat["variants"] += 1
            elif a or c:
                status = "OpenAlex" if a else "Crossref"
                stat["located"] += 1
            elif handles.get(raw) == 1:
                status = "Handle only"
                stat["handle"] += 1
            elif handles.get(raw) == 100:
                status = "Handle 100"
                stat["unresolved"] += 1
            else:
                status = "No match in consulted records"
                stat["pending"] += 1
            u = []
            for x in c.get("updated-by", []):
                nd = doi(x.get("DOI"))
                if nd == d:
                    continue
                notice = ex.get(nd, {})
                if any(
                    doi(t.get("DOI")) == d and t.get("type") == x.get("type")
                    for t in notice.get("update-to", [])
                ):
                    date = (
                        notice.get("published")
                        or notice.get("issued")
                        or x.get("updated", {})
                    ).get("date-parts", [[]])[0]
                    u.append((x["type"], nd, "-".join(str(v).zfill(2) for v in date)))
            u = list(
                {
                    x[1]: x for x in sorted(u, key=lambda x: x[0] == "retraction")
                }.values()
            )
            if u or a.get("is_retracted") or rw.get(d):
                updates.append(
                    [i, n, d, p["date"], u, rw.get(d), a.get("is_retracted"), title]
                )
                if u:
                    for typ, nd, date in u:
                        noted.append(dict(n=n, cited=d, type=typ, notice=nd, date=date))
                stat["flagged"] += 1
            ledger.append(
                [
                    i,
                    n,
                    via,
                    r.get("doi-asserted-by", ""),
                    re.split("[?#]", orig)[0],
                    status,
                    re.split("[?#]", d)[0] if d != orig else "",
                    a.get("id", ""),
                    check,
                    match if match != None else "",
                    int(bool(a.get("is_retracted"))),
                    " ".join(x[0] for x in rw.get(d, [])),
                    " ".join(x[1] for x in u),
                ]
            )
        stat["distinct"] = len(set(ds))
        totals[i] = dict(stat, notices=noted)
    write(world / "conflicts.json", conflicts)
    write(world / "refupdates.json", updates)
    write(world / "totals.json", totals)
    with open("international/references.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "paper",
                "position",
                "origin",
                "asserted_by",
                "doi",
                "record",
                "alternative",
                "openalex",
                "compared_with",
                "shared_words",
                "index_retraction_flag",
                "watch_type",
                "linked_notice",
            ]
        )
        w.writerows(ledger)
    print(
        len(ledger),
        "zero overlap",
        len(conflicts),
        "source flags",
        len(updates),
        sum(len(x["notices"]) for x in totals.values()),
    )
    print(
        sum(
            (
                Counter({k: v for k, v in x.items() if isinstance(v, int)})
                for x in totals.values()
            ),
            Counter(),
        )
    )


if __name__ == "__main__":
    if "extra" in sys.argv:
        cross_checks()
    build()
