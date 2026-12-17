"""Readable links to every paper, source version and individual evidence panel."""

from sources import *


def md(s):
    return (
        html.escape(s)
        .replace("|", "&#124;")
        .replace("[", "&#91;")
        .replace("]", "&#93;")
        .replace("\n", " ")
    )


def render():
    data = read("international/audit.json")
    countries = read("evidence/regions.json")
    lines = [
        "# The Paper Lens · Paper register",
        "",
        "[Report](REPORT.md) · [Reference comparisons](LINKS.md) · [Methods](README.md) · [Evidence](audit.json)",
        "",
        "Select a paper ID to open its audit on the website. A title opens the journal record. The version column links to the text used for checks. Institutions reflect selected affiliations. Counts are Crossref entries, including repeats. A dash means we did not find a deposited list.",
        "",
    ]
    links = [
        "# The Paper Lens · 18 links to check",
        "",
        "[Report](REPORT.md) · [Paper register](PAPERS.md) · [Full citation ledger](references.csv)",
        "",
        "Each row carries the label **Correction suggested** for one bibliography link. The topics are paraphrases. The number after the ID is the position in the Crossref deposit. It can differ from the printed reference number. Open the PDF to see the exact entry. A suggested match is a lead based on a title search. A dash means we offer no substitute. Check the intended source and the surrounding claim separately.",
        "",
        "| Paper and entry | Printed topic | Where the printed DOI leads | Possible title match |",
        "| --- | --- | --- | --- |",
    ]
    for i, p in papers.items():
        v = data[i]
        cc = i[:2]
        if i.endswith("01"):
            lines.extend(
                [
                    "## " + countries[cc][0],
                    "",
                    "| Audit | Paper and affiliations | Checked version | Peer review evidence | References |",
                    "| --- | --- | --- | --- | ---: |",
                ]
            )
        evidence = v["peer"]
        label = evidence["label"]
        if "url" in evidence:
            label = f"[{label}]({evidence['url']})"
        title = md(p["title"])
        href = f"https://the-paper-lens.pages.dev/?country={cc}&paper={i}"
        schools = md(" · ".join(p["institutions"].values()))
        lines.append(
            f"| [{i}]({href}) | [{title}](https://doi.org/{p['doi']}) <br>{schools} | [{v['version']}]({v['source']}) | {label} | {v['references']['entries'] or '—'} |"
        )
        if i.endswith("12"):
            lines.append("")
        for x in v["pairs"]:
            alt = x["alternative"]
            match = f"[{alt}](https://doi.org/{alt})" if alt else "—"
            links.append(
                f"| [{i} · {x['n']}]({href}) | [PDF p. {x['page']}]({v['source']}#page={x['page']}) · {x['printed']} | [{x['target']}](https://doi.org/{x['doi']}) · [OpenAlex]({x['record']}) | {match} |"
            )
    for name, parts in [("PAPERS", lines), ("LINKS", links)]:
        Path("international/" + name + ".md").write_text(
            "\n".join(parts).strip() + "\n"
        )


if __name__ == "__main__":
    render()
