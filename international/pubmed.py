from texts import *


def pubmed():
    byid = {
        r["ids"]["pmid"].split("/")[-1]: d
        for d, r in main_index().items()
        if r["ids"].get("pmid")
    }
    records = {}
    for group in batches(sorted(byid), 50):
        f = world / ("med-" + digest("|".join(group)) + ".xml")
        url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id="
            + ",".join(group)
        )
        if not f.exists():
            x = load(url)
            if b"<PubmedArticle>" not in x:
                continue
            f.write_bytes(x)
            time.sleep(0.55)
        for el in BeautifulSoup(f.read_bytes(), "xml").find_all("PubmedArticle"):
            pmid = el.PMID.get_text()
            if pmid not in byid:
                continue
            d = byid[pmid]
            if d not in [
                doi(x.get_text())
                for x in el.select("ArticleIdList ArticleId[IdType=doi]")
            ]:
                continue
            data = dict(
                pmid=pmid,
                abstract=" ".join(
                    a.get_text(" ", strip=True)
                    for a in el.select("Article Abstract AbstractText")
                ),
                updates=[
                    (a["RefType"], a.PMID.get_text() if a.PMID else "")
                    for a in el.select("CommentsCorrections")
                ],
                types=[a.get_text() for a in el.select("PublicationType")],
            )
            records[d] = data
    write(world / "pubmed.json", records)
    return records


def improve(i, idx, med):
    p = papers[i]
    d = p["doi"]
    r = read(world / (i + ".json"))
    if r["kind"] not in ("abstract", "metadata"):
        return
    row = idx[d]
    from_med = med.get(d, {}).get("abstract")
    if r["kind"] == "metadata" and from_med:
        t = from_med
        r.update(
            kind="abstract", url=row["ids"]["pmid"], sha256=digest(t), chars=len(t)
        )
        (world / (i + ".txt")).write_text(t)
        write(world / (i + ".json"), r)
    links = []
    if d.startswith("10.3389"):
        links += [
            "https://www.frontiersin.org/articles/" + d + "/pdf",
            "https://www.frontiersin.org/articles/" + d + "/xml/nlm",
        ]
    arxiv = row["ids"].get("arxiv")
    if arxiv:
        links += [arxiv.replace("/abs/", "/pdf/")]
    if d.startswith("10.1038"):
        links += ["https://www.nature.com/articles/" + d.split("/")[1]]
    if d.startswith("10.1007/"):
        links += ["https://link.springer.com/article/" + d]
    for u in links:
        b = load(u)
        if not b:
            continue
        text, fmt = extract(b, "page")
        # A two-column title can be split down the middle by layout extraction.
        is_frontiers = (
            d.startswith("10.3389/")
            and d in text[:5600].lower()
            and len(set(norm(p["title"]).split()) - set(norm(text[:5600]).split())) <= 2
        )
        if (
            len(text) > 9500
            and (titleok(p, text) or is_frontiers)
            and fmt in ("pdf", "xml")
        ):
            r.update(
                kind="submittedVersion" if "arxiv.org/" in u else "published",
                url=u,
                fmt=fmt,
                sha256=hashlib.sha256(b).hexdigest(),
                chars=len(text),
            )
            (world / (i + "." + fmt)).write_bytes(b)
            (world / (i + ".txt")).write_text(text)
            write(world / (i + ".json"), r)
            return
        if fmt == "pdf":
            print("version needs checking", i, plain(text[:190]), flush=True)
        if fmt == "html" and r["kind"] == "metadata":
            node = BeautifulSoup(b, "lxml").select_one('meta[name="description"]')
            if node and len(node.get("content", "")) > 240:
                t = plain(node["content"])
                r.update(kind="abstract", url=u, sha256=digest(t), chars=len(t))
                (world / (i + ".txt")).write_text(t)
                write(world / (i + ".json"), r)


if __name__ == "__main__":
    med = read(world / "pubmed.json") if (world / "pubmed.json").exists() else pubmed()
    print("PubMed", len(med), flush=True)
    idx = main_index()
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda i: improve(i, idx, med), papers))
    print(Counter(read(world / (i + ".json"))["kind"] for i in papers))
