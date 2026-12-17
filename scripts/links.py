from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from lxml import etree as et
import json, re, subprocess

p = Path("work")
p.mkdir(exist_ok=True)
ids = """12774343 13668710 13375587 13445884 12810845 13270621 13641716 13385170 13866502 13869014 13593004 12865988 13488088 13863033 13592818 13866526 13592570 13248357 13456857 13595612 13183113 12826275 13464393 13295920 13037315 13623184 13542659 12951476 13778008 13135630 13656580 13825234 13825242 13527802 13103284""".split()


def parse(i):
    f = p / (i + ".xml")
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC" + i + "/fullTextXML"
    if not f.exists() or f.stat().st_size < 2000:
        subprocess.run(
            ["curl", "-sSL", "--max-time", "35", "--retry", "1", url, "-o", str(f)]
        )
    try:
        root = et.fromstring(
            f.read_bytes(), et.XMLParser(resolve_entities=False, no_network=True)
        )
    except Exception:
        return [i, "unavailable"]
    txt = lambda x: " ".join("".join(x.itertext()).split())
    aff = [txt(x) for x in root.findall(".//front//aff") if "Nigeria" in txt(x)]
    urls = [
        x
        for x in set(root.xpath('//@*[local-name()="href"]'))
        if re.search(
            r"github|osf\.|zenodo|figshare|dryad|mendeley|dataverse|\.csv|\.xlsx|\.sav|\.zip|\.do$|\.r$|\.py$|\.dta|\.Rmd",
            x,
            re.I,
        )
    ]
    av = [
        txt(x)
        for x in root.findall(".//p")
        if re.search(
            r"data (availability|are|is|can)|available (on|at|from)|github|zenodo|figshare|analysis code|code availab",
            txt(x),
            re.I,
        )
        and len(txt(x)) < 1100
    ]
    (p / (i + ".txt")).write_text(
        "\n".join(txt(x) for x in root.xpath("//p|//tr|//aff|//title"))
    )
    return [i, aff, sorted(urls), av]


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        rows = list(pool.map(parse, ids))
    Path("work/links.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r[0], str(r[1])[:65], str(r[2:3])[:190])
