"""Second-source checks of bibliography leads. No accusation follows from a score."""

from references import *
import subprocess
from difflib import SequenceMatcher


def assess():
    rows = read(world / "conflicts.json")
    cr = other([r[2] for r in rows], "review")
    candidates = []
    for i, n, d, a, t, b, _ in rows:
        rec = cr.get(d, {})
        key = f"{i}-{n}"
        title = (rec.get("title") or [""])[0]
        text = (world / (i + ".txt")).read_text()
        meta = read(world / (i + ".json"))
        if meta["fmt"] == "pdf":
            text = subprocess.run(
                ["pdftotext", "-raw", str(world / (i + ".pdf")), "-"],
                capture_output=True,
            ).stdout.decode("utf8", "replace")
        pages = []
        for pg, s in enumerate(text.split("\f"), 1):
            if d in re.sub(r"[\s\u200b-\u200f\ufeff\u00ad]", "", dash(s)).lower():
                pages.append(pg)
        candidates.append(
            dict(
                key=key,
                id=i,
                position=n,
                doi=d,
                provider=a,
                cited=t,
                oaTitle=b,
                depositTitle=title,
                version=meta["kind"],
                pages=pages,
            )
        )
    write(world / "reviewed.json", candidates)
    print(
        "crossref", len(cr), "literal links", sum(bool(x["pages"]) for x in candidates)
    )


def registration():
    f = world / "registry.json"
    if not f.exists():
        x = getjson("https://clinicaltrials.gov/api/v2/studies/NCT06963957", {})
        assert "protocolSection" in x
        write(f, x)
    r = read(f)
    p = r["protocolSection"]
    print(
        "registry",
        p["identificationModule"]["briefTitle"],
        p["statusModule"]["studyFirstPostDateStruct"],
        p["designModule"]["enrollmentInfo"],
        p["statusModule"].get("startDateStruct"),
        r.get("hasResults"),
    )
    print("primary", p["outcomesModule"]["primaryOutcomes"][0]["measure"])


if __name__ == "__main__":
    assess()
    registration()
