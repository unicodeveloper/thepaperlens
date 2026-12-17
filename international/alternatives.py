"""Alternative identifier candidates remain separate from printed DOI strings."""

from followup import *


def shorter(d):
    return re.split(
        r"/(?:figures?|tables?|abstract|full|metrics|asset|pdf|citations?|s\d+|supplementary-material|article|html|tab|references|download)\b|;[a-z]+:|\?",
        dash(d),
        1,
        flags=re.I,
    )[0]


def search():
    ids = [
        r
        for r in read(world / "reviewed.json")
        if r["key"]
        in [
            "CA11-7",
            "EG05-43",
            "EG09-40",
            "EG10-21",
            "EG11-58",
            "ET01-184",
            "ET01-194",
            "ET01-197",
            "DE11-26",
            "GH03-68",
            "GH03-76",
            "GH09-36",
            "GH12-50",
            "IT03-53",
            "IT03-172",
            "PH02-52",
            "ES09-33",
            "UG12-116",
        ]
    ]
    hits = {}
    for r in ids:
        f = world / ("possible-" + r["key"] + ".json")
        if not f.exists():
            s = re.split("https?://", r["cited"])[0]
            data = getjson(
                "https://api.crossref.org/works",
                {
                    "query.bibliographic": s[:255],
                    "rows": 4,
                    "select": "DOI,title,author,issued,container-title,volume,page",
                },
                timeout=18,
            )
            time.sleep(1.15)
            if not data.get("message"):
                continue
            write(f, data["message"]["items"])
        hits[r["key"]] = read(f)
    write(world / "candidates-doi.json", hits)


if __name__ == "__main__":
    maybe = [
        shorter(d)
        for d, code in read(world / "handles.json").items()
        if code == 100 and shorter(d) != d and valid(shorter(d))
    ]
    other(maybe, "short")
    search()
