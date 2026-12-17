"""Inspect alternate PDFs, retaining the labelled version and checking the article identity."""

from texts import *


def retest(i):
    h = read(world / (i + ".json"))
    p = papers[i]
    d = p["doi"]
    if h["kind"] in ("published", "PMC"):
        return
    original = [
        x["URL"].replace("http://", "https://")
        for x in links[i].get("link", [])
        if x.get("content-version") == "vor"
        and "pdf" in x["URL"]
        and x.get("content-type") != "application/pdf"
    ]
    for url in dict.fromkeys(
        original + (h["attempts"] if h["kind"] in ("abstract", "metadata") else [])
    ):
        if not re.search("pdf|download|article/view", url, re.I):
            continue
        data = load(url)
        if not data.startswith(b"%PDF"):
            continue
        text, fmt = extract(data, "pdf")
        if not text:
            continue
        intro = text[:10500]
        tokens = set(norm(p["title"]).split())
        others = set(norm(intro).split())
        missing = tokens - others
        identified = d in re.sub(r"\s", "", intro).lower() or d in intro.lower()
        print(
            i,
            len(text),
            identified,
            "unmatched",
            len(missing),
            "of",
            len(tokens),
            url[:60],
            flush=True,
        )
        if any(
            domain in url
            for domain in ["arxiv.org", "researchsquare.com", "medrxiv.org"]
        ):
            continue
        if (
            len(text) < 5900
            or len(missing) > max(1, len(tokens) * 0.18)
            or not identified
        ):
            continue
        h.update(
            kind="published",
            url=url,
            fmt="pdf",
            sha256=hashlib.sha256(data).hexdigest(),
            chars=len(text),
        )
        (world / (i + ".pdf")).write_bytes(data)
        (world / (i + ".txt")).write_text(text)
        write(world / (i + ".json"), h)
        return


# Explicit alternate versions linked from the indexed work. They may predate
# the publication window or use a different title. Never attribute their tests
# to the final record without checking the published passage.
versions = {
    "AR01": "2410.12144",
    "BR05": "2601.22340",
    "JP05": "2504.08009",
    "SG07": "2406.16863",
    "SG09": "2508.06985",
    "US03": "2607.27553",
    "PK03": "medrxiv",
    "BR01": "researchsquare",
}


def alt(i):
    h = read(world / (i + ".json"))
    if h["kind"] in ("submittedVersion", "acceptedVersion", "PMC") or (
        h["kind"] == "published" and "researchsquare" not in h["url"]
    ):
        return
    url = next((a for a in h["attempts"] if versions[i] in a), None)
    if not url:
        return
    b = load(url)
    t, fmt = extract(b, "pdf")
    family = norm(papers[i]["authors"][0]).split()[-1]
    if fmt != "pdf" or len(t) < 9000 or family not in norm(t[:9500]):
        return
    h.update(
        kind="submittedVersion",
        url=url,
        fmt="pdf",
        sha256=hashlib.sha256(b).hexdigest(),
        chars=len(t),
    )
    (world / (i + ".pdf")).write_bytes(b)
    (world / (i + ".txt")).write_text(t)
    write(world / (i + ".json"), h)


if __name__ == "__main__":
    links = deposits()
    with ThreadPoolExecutor(7) as pool:
        list(pool.map(retest, papers))
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(alt, versions))
    print(Counter(read(world / (i + ".json"))["kind"] for i in papers))
