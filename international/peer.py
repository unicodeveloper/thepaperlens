"""Article-level review evidence. Journal membership and indexing alone are insufficient."""

from texts import *


def reports(i):
    p = papers[i]
    d = p["doi"]
    url = ""
    if d.startswith("10.1186/"):
        url = "https://link.springer.com/article/" + d + "/peer-review"
    if d.startswith("10.1371/"):
        journal = "plosone" if ".pone." in d else "plos" + d.split(".")[2][1:]
        url = "https://journals.plos.org/" + journal + "/article?id=" + d
    if not url:
        return
    f = world / (i + "-peer.html")
    b = f.read_bytes() if f.exists() else load(url)
    if not b:
        return
    f.write_bytes(b)
    doc = BeautifulSoup(b, "lxml")
    text = " ".join(doc.stripped_strings)
    links = [
        urljoin(url, a["href"])
        for a in doc.select("a[href]")
        if "reviewerreport" in a["href"].lower()
    ]
    if d.startswith("10.1186/") and links and d in text:
        return [i, url, len(set(links)), hashlib.sha256(b).hexdigest()]
    if d.startswith("10.1371") and "Peer-reviewed" in text and d in text:
        return [i, url, 0, hashlib.sha256(b).hexdigest()]


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        items = [u for u in pool.map(reports, papers) if u]
    print([(r[0], r[2]) for r in items])
    write(world / "peer.json", items)
