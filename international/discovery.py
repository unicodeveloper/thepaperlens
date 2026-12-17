"""Summarise saved Valyu searches. Fresh searches are optional and can incur charges."""

from sources import *
import os


def archive():
    data = {}
    for i, p in papers.items():
        attempts = []
        for name in ["valyu-", "retryval-"]:
            f = world / (name + i + ".json")
            if not f.exists():
                continue
            r = read(f)
            assert r["args"]["query"] == p["title"]
            exact = any(doi(lead.get("doi")) == p["doi"] for lead in r["leads"])
            assert exact == r["exact"]
            attempts.append(
                dict(
                    args=r["args"],
                    status=r["status"],
                    leads=len(r["leads"]),
                    matchedDOI=p["doi"] if exact else None,
                )
            )
        assert attempts
        data[i] = attempts
    write("international/valyu.json", data)


if __name__ == "__main__":
    if "--archive" in sys.argv:
        archive()
    data = read("international/valyu.json")
    print(
        len(data),
        "title queries",
        sum(bool(v[-1]["matchedDOI"]) for v in data.values()),
        "matched by DOI",
        Counter(v[-1]["status"] for v in data.values()),
    )
    if "--live" in sys.argv:
        selected = sys.argv[sys.argv.index("--live") + 1]
        keys = list(data) if selected == "all" else [selected]
        for i in keys:
            r = requests.post(
                "https://api.valyu.ai/v1/search",
                headers={"X-API-Key": os.environ["VALYU_API_KEY"]},
                json=data[i][0]["args"],
                timeout=60,
            )
            r.raise_for_status()
            hits = r.json().get("results") or []
            print(
                i,
                len(hits),
                "hits",
                [
                    "https://doi.org/" + papers[i]["doi"]
                    for h in hits
                    if doi(
                        h.get("doi")
                        or (h.get("metadata") or {}).get("doi")
                        or h.get("url")
                    )
                    == papers[i]["doi"]
                ][:1],
            )
            time.sleep(1)
