"""Recheck the public editorial and citation evidence. Run from the audit root."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess, json, hashlib, gzip, sys
from bs4 import BeautifulSoup

catalog = {
    "Kano article": (
        "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0339771",
        ["peer-reviewed research article", "without displaying negative behaviour"],
    ),
    "TB article": (
        "https://journals.plos.org/mentalhealth/article?id=10.1371/journal.pmen.0000636",
        ["peer-reviewed research article", "persons with HIV", "Rouf and colleagues"],
    ),
    "TB reference 11": (
        "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0224724",
        ["adult primary care patients", "GHQ-12", "Indonesia"],
    ),
    "Staff article": (
        "https://link.springer.com/article/10.1186/s12982-026-02497-7",
        [
            "Workplace stress and its impact",
            "10.1037/edu0000187",
            "daily target of 10,000 steps",
            "150 min of moderate",
        ],
    ),
    "Reference 18 DOI": (
        "https://api.crossref.org/works/10.1037/edu0000187",
        ["Impacts of the CARE for Teachers program", "Jennings", "1010-1028"],
    ),
    "Reference 18 title page": (
        "https://files.eric.ed.gov/fulltext/ED641497.pdf",
        [
            "Impacts of the CARE for Teachers program",
            "Patricia A. Jennings",
            "10.1037/edu0000187",
        ],
    ),
    "Discover Public Health": (
        "https://link.springer.com/journal/12982/submission-guidelines",
        ["single-anonymous peer review"],
    ),
    "Bayelsa breastfeeding journal": (
        "https://ijhmr.com/about/",
        ["peer reviewed international journal"],
    ),
    "Bayelsa recovery history": (
        "https://link.springer.com/article/10.1186/s12884-026-09376-8/peer-review",
        ["Author comments", "20 May 2026", "Reviewer Report"],
    ),
    "Hyoscine journal": (
        "https://www.scirp.org/journal/FAQ?JournalID=2435",
        ["peer-review process", "Journal of Biosciences and Medicines"],
    ),
    "Hyoscine trial": (
        "https://www.scirp.org/pdf/jbm_2153652.pdf",
        [
            "equivalence randomized clinical trial",
            "labour in nulliparous women was unaffected",
            "295.1",
            "293.6",
            "fetal heart rate",
        ],
    ),
    "Bayelsa March paper": (
        "https://ijhmr.com/wp-content/uploads/2026/03/2.pdf",
        ["within the first hour", "PACTR202509662932971", "<1 day", "chewing gums"],
    ),
    "Bayelsa June paper": (
        "https://link.springer.com/article/10.1186/s12884-026-09376-8",
        ["PACTR202509662932971", "household", "chewing gums"],
    ),
}


def read(spec):
    k, (url, phrases) = spec
    try:
        b = subprocess.run(
            [
                "curl",
                "--proto",
                "=https",
                "--compressed",
                "-fsSL",
                "--max-time",
                "60",
                "--retry",
                "2",
                url,
            ],
            capture_output=True,
            check=True,
        ).stdout
        if b.startswith(b"\x1f\x8b"):
            b = gzip.decompress(b)
        if url.endswith(".pdf"):
            t = subprocess.run(
                ["pdftotext", "-", "-"], input=b, capture_output=True, check=True
            ).stdout.decode()
        elif "api.crossref" in url:
            m = json.loads(b)["message"]
            t = m["title"][0] + " " + m["author"][0]["family"] + " " + m["page"]
        else:
            t = " ".join(BeautifulSoup(b, "html.parser").stripped_strings)
        t = " ".join(t.split()).lower()
        return dict(
            source=k,
            url=url,
            sha256=hashlib.sha256(b).hexdigest(),
            checks={s: s.lower() in t for s in phrases},
        )
    except Exception as e:
        return dict(source=k, url=url, error=str(e))


if __name__ == "__main__":
    anchors = {
        "ReviewerReport_V3_R6": ["chewing gums", "06 Apr 2026"],
        "ReviewerReport_V5_R1": ["clarity of the information", "17 May 2026"],
        "ReviewerReport_V5_R5": ["addressed all my comments", "23 May 2026"],
        "ReviewerReport_V5_R6": [
            "recommend rejection",
            "study design and execution",
            "20 May 2026",
        ],
        "AuthorComment_V5": [
            "at least one of the functions",
            "part of the ultra-short stay protocol",
        ],
    }
    catalog.update(
        {
            k: (
                link,
                anchors.get(
                    k,
                    ["Reviewer", "report"]
                    if k.startswith("Reviewer")
                    else ["protocol"],
                ),
            )
            for k, link in json.loads(
                Path("evidence/review-links.json").read_text()
            ).items()
        }
    )
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(read, catalog.items()))
    print(json.dumps(results, indent=2))
    if any("error" in x or not all(x["checks"].values()) for x in results):
        sys.exit(1)
