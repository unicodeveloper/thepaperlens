"""Retrieve public papers. Documents are data. No research code is run."""

from sources import *
import subprocess, ipaddress, socket
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from difflib import SequenceMatcher
from functools import lru_cache

locks = defaultdict(lambda: threading.Semaphore(2))


@lru_cache(None)
def public(host):
    return "." in host and all(
        ipaddress.ip_address(a[4][0]).is_global for a in socket.getaddrinfo(host, 443)
    )


def load(url, limit=31000000):
    try:
        for _ in range(6):
            u = urlparse(url)
            if (
                u.scheme != "https"
                or u.username
                or u.port not in [None, 443]
                or not public(u.hostname)
            ):
                return b""
            with locks[u.hostname]:
                with requests.get(
                    url,
                    headers=agent,
                    allow_redirects=False,
                    stream=True,
                    timeout=(6, 17),
                ) as r:
                    if r.is_redirect:
                        url = urljoin(url, r.headers["Location"])
                        continue
                    if r.status_code != 200:
                        return b""
                    out = bytearray()
                    for part in r.iter_content(65536):
                        out.extend(part)
                        if len(out) > limit:
                            return b""
                    return bytes(out)
    except (OSError, requests.RequestException, ValueError):
        pass
    return b""


def abstract(m, row):
    if m.get("abstract"):
        return strip(m["abstract"])
    return " ".join(
        w
        for pos, w in sorted(
            (pos, w)
            for w, idx in (row.get("abstract_inverted_index") or {}).items()
            for pos in idx
        )
    )


def plain(x):
    return " ".join(x.split())


def extract(data, mode):
    if data.startswith(b"%PDF"):
        try:
            result = subprocess.run(
                ["pdftotext", "-layout", "-", "-"],
                input=data,
                capture_output=True,
                timeout=27,
            )
            return result.stdout.decode("utf8", "replace"), "pdf"
        except (OSError, subprocess.TimeoutExpired):
            return "", ""
    if b"<article" in data[:4500] and b"<body" in data:
        soup = BeautifulSoup(data, "xml")
        if not soup.find("body"):
            return "", ""
        for a in soup.find_all(
            [
                "article-meta",
                "journal-meta",
                "permissions",
                "contrib-group",
                "ref-list",
                "fig",
                "table-wrap",
                "p",
                "title",
                "sec",
                "fn",
                "tr",
            ]
        ):
            a.insert_before("\n")
        for a in soup.find_all("ext-link"):
            href = a.get("xlink:href", "")
            if href.startswith("https:") and href not in a.get_text():
                a.append(" " + href)
        return "\n".join(
            plain(s) for s in soup.get_text(" ").splitlines() if plain(s)
        ), "xml"
    if mode == "page" and b"<html" in data[:8000].lower():
        soup = BeautifulSoup(data, "lxml")
        main = soup.select_one("article") or soup.select_one("main") or soup.body
        if not main:
            return "", ""
        for a in main.select("script,style,nav,header,footer,form,aside"):
            a.decompose()
        for a in main.select("p,h1,h2,h3,h4,li,tr,section"):
            a.insert_before("\n")
        title = soup.find("meta", attrs={"name": "citation_title"})
        return (
            (title.get("content", "") if title else "")
            + "\n"
            + "\n".join(plain(s) for s in main.get_text(" ").splitlines() if plain(s))
        ), "html"
    return "", ""


def titleok(p, text):
    a = norm(p["title"]).replace(" ", "")
    b = norm(text[:14000]).replace(" ", "")
    return a in b or (
        len(a) > 35
        and SequenceMatcher(None, a, b, autojunk=False).find_longest_match().size
        >= min(78, len(a) * 0.73)
    )


def options(d, row, m):
    locs = row["locations"]
    pmc = (row["ids"].get("pmcid") or "").split("/")[-1]
    if pmc.isdigit():
        pmc = "PMC" + pmc
    for loc in locs:
        if (
            loc.get("version") == "publishedVersion"
            and loc.get("pdf_url")
            and "ncbi.nlm.nih.gov" not in loc["pdf_url"]
        ):
            yield "published", "pdf", loc["pdf_url"]
    if re.fullmatch(r"PMC[0-9]+", pmc):
        yield (
            "PMC",
            "xml",
            "https://pmc-oa-opendata.s3.amazonaws.com/" + pmc + ".1/" + pmc + ".1.xml",
        )
    if re.fullmatch(r"PMC[0-9]+", pmc):
        yield (
            "PMC",
            "xml",
            "https://www.ebi.ac.uk/europepmc/webservices/rest/" + pmc + "/fullTextXML",
        )
        yield "PMC", "page", "https://pmc.ncbi.nlm.nih.gov/articles/" + pmc + "/"
    for l in m.get("link", []):
        if (
            l.get("content-type") == "application/pdf"
            and l.get("content-version") == "vor"
        ):
            yield "published", "pdf", l["URL"]
    if d.startswith("10.1007/") or d.startswith("10.1186/"):
        yield "published", "pdf", "https://link.springer.com/content/pdf/" + d + ".pdf"
    if d.startswith("10.1038/"):
        yield (
            "published",
            "pdf",
            "https://www.nature.com/articles/" + d.split("/")[1] + ".pdf",
        )
    if d.startswith("10.1103/"):
        yield (
            "published",
            "pdf",
            "https://journals.aps.org/" + d.split("/")[1].split(".")[0] + "/pdf/" + d,
        )
    if "resource" in m:
        yield "published", "page", m["resource"]["primary"]["URL"]
    for loc in locs:
        if loc.get("pdf_url") and loc.get("version") in (
            "acceptedVersion",
            "submittedVersion",
        ):
            yield loc["version"], "pdf", loc["pdf_url"]
    arxiv = (row.get("ids", {}).get("arxiv") or "").split("/")[-1]
    if re.fullmatch(r"[0-9]{4}\.[0-9]+", arxiv):
        yield "submittedVersion", "pdf", "https://arxiv.org/pdf/" + arxiv


def retrieve(i, m, row):
    p = papers[i]
    d = p["doi"]
    meta = world / (i + ".json")
    if meta.exists() and "retry" not in sys.argv:
        return read(meta)
    if meta.exists() and read(meta)["kind"] in ("PMC", "published"):
        return read(meta)
    attempts = read(meta)["attempts"] if meta.exists() else []
    for kind, mode, url in options(d, row, m):
        url = re.sub("^http:", "https:", url)
        if url in attempts or not url.startswith("https://") or len(url) > 650:
            continue
        attempts.append(url)
        data = load(url)
        if not data:
            continue
        text, fmt = extract(data, mode)
        if len(text) < 7200 or not titleok(p, text):
            continue
        if fmt == "html" and (
            not re.search(
                r"\b(discussion|conclusions?|results|methods|introduction|background)\b",
                text,
                re.I,
            )
            or len(text) < 14000
        ):
            continue
        if fmt == "html" and len(text.split("References\n")[0]) < 6400:
            continue
        (world / (i + "." + fmt)).write_bytes(data)
        break
    else:
        if meta.exists() and read(meta)["fmt"] != "metadata":
            return read(meta)
        text = abstract(m, row)
        kind = "abstract" if text else "metadata"
        fmt = "metadata"
        data = text.encode()
        url = (
            "https://api.crossref.org/works/" + d if m.get("abstract") else p["record"]
        )
    metaobj = dict(
        kind=kind,
        url=url,
        sha256=hashlib.sha256(data).hexdigest(),
        chars=len(text),
        fmt=fmt,
        attempts=attempts,
    )
    (world / (i + ".txt")).write_text(text)
    write(meta, metaobj)
    return metaobj


if __name__ == "__main__":
    main = main_index()
    deps = deposits()
    counts = Counter()

    def one(i):
        return retrieve(i, deps[i], main[papers[i]["doi"]])

    with ThreadPoolExecutor(10) as pool:
        for n, r in enumerate(pool.map(one, papers), 1):
            counts[r["kind"]] += 1
            if n % 15 == 0:
                print(n, counts, flush=True)
    print(counts)
