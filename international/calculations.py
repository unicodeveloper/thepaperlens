"""Conservative text screens. Flagged candidates stay private until passage-level review."""

from sources import *
from scipy.stats import t, chi2, f, norm as normal
import math

rx = re.compile(
    r"(?<!\w)(?P<test>F|t|χ²|χ2|χ\s*2|chi[- ]?square(?:d)?|r)\s*\(\s*(?P<n>\d{1,6}(?:\.\d+)?)(?:\s*[,;]\s*(?P<m>\d{1,6}(?:\.\d+)?))?\s*\)\s*=\s*(?P<stat>[-+]?(?:\d+(?:\.\d+)?|\.\d+))\s*[,;:]?\s*p\s*(?P<op>[<>=≤≥])\s*(?P<p>0?\.\d{1,7}|1\.0+)(?![\d.eE]| *[x×])",
    re.I,
)
ratio = re.compile(
    r"(?<![\w.,/+−-])(?P<num>\d{1,3}(?:,\d{3}){1,2}|\d{1,7})\s*(?:/|\bout of\b|\bof\b)\s*(?P<den>\d{1,3}(?:,\d{3}){1,2}|\d{1,7})\s*\(\s*(?P<pct>\d{1,3}(?:\.\d+)?)\s*%\s*\)",
    re.I,
)
reverse = re.compile(
    r"(?<![\w.,/+−-])(?P<pct>\d{1,3}(?:\.\d+)?)\s*%\s*\(\s*(?P<num>\d{1,7})\s*(?:/|\bout of\b|\bof\b)\s*(?P<den>\d{1,7})\s*\)",
    re.I,
)
ci = re.compile(
    r"\b(?P<tag>RR|OR|IRR|HR|AOR|aHR|SMD|MD|WMD|odds ratio|risk ratio|hazard ratio|prevalence ratio)\s*(?:[=:,]\s*)?(?P<est>-?\d+\.\d+)\s*[;,(\[]+\s*95\s*%\s*(?:CI|confidence interval)\s*[\[(:,=]*\s*(?P<lo>-?\d+\.\d+)\s*(?:-|to|,|;)\s*(?P<hi>-?\d+\.\d+)",
    re.I,
)


def unit(s):
    return 10 ** (-len(s.split(".")[1])) if "." in s else 1


def textpages(i):
    t = (world / (i + ".txt")).read_text()
    for n, page in enumerate(t.split("\f"), 1):
        yield n, " ".join(page.translate(str.maketrans("−–—  ", "---  ")).split())


def score(m):
    z = m.groupdict()
    if "pct" in z:
        a, b = [int(z[k].replace(",", "")) for k in ("num", "den")]
        v = float(z["pct"])
        if b < 2 or a > b or v > 100:
            return
        result = 100 * a / b
        return (
            "percent",
            f"{a}/{b}",
            z["pct"],
            round(result, 7),
            abs(result - v) <= 0.5 * unit(z["pct"]) + 1e-9,
        )
    if "est" in z:
        est, lo, hi = [float(z[k]) for k in ("est", "lo", "hi")]
        return (
            "interval",
            z["tag"] + " " + z["est"],
            z["lo"] + " to " + z["hi"],
            None,
            lo <= est <= hi,
        )
    test = z["test"].lower()
    n = float(z["n"])
    mval = z["m"]
    v = float(z["stat"])
    pv = float(z["p"])
    op = z["op"]
    if (
        n <= 0
        or abs(v) > 1e6
        or bool(mval) != (test == "f")
        or (mval and not float(mval))
    ):
        return
    if test == "t":
        fn = lambda x: t.sf(abs(x), n) * 2
    elif test == "r":
        if abs(v) >= 1:
            return
        fn = lambda x: (
            0 if abs(x) >= 1 else t.sf(abs(x) * math.sqrt(n / (1 - x * x)), n) * 2
        )
    elif test == "f":
        fn = lambda x: f.sf(x, n, float(mval))
    else:
        fn = lambda x: chi2.sf(x, n)
    delta = unit(z["stat"]) / 2
    vs = [fn(v + u) for u in (-delta, 0, delta)]
    if min(v - delta, v + delta) < 0 < max(v - delta, v + delta):
        vs.append(fn(0))
    eps = 0.5 * unit(z["p"])
    same = (
        (min(vs) <= pv + eps and max(vs) >= pv - eps)
        if op == "="
        else min(vs) <= pv
        if op in ("<", "≤")
        else max(vs) >= pv
    )
    df = z["n"] + ("," + mval if mval else "")
    return (
        "test",
        test + "(" + df + ")=" + z["stat"],
        op + z["p"],
        float("%.9g" % vs[1]),
        bool(same),
    )


def run():
    output = {}
    private = []
    for i in papers:
        found = []
        seen = set()
        for page, text in textpages(i):
            for rule in (ratio, reverse, rx, ci):
                for m in rule.finditer(text):
                    result = score(m)
                    if not result or result[:3] in seen:
                        continue
                    # Two running page headers precede a percentage across a line break.
                    if (i, page, result[1]) in {
                        ("AR04", 5, "5/19"),
                        ("PH10", 12, "12/34"),
                    }:
                        continue
                    seen.add(result[:3])
                    found.append([page, *result])
                    if not result[-1]:
                        private.append(
                            [
                                i,
                                page,
                                *result,
                                text[max(0, m.start() - 96) : m.end() + 87],
                            ]
                        )
        output[i] = found
    write(world / "candidates.json", private)
    write(world / "numbers.json", output)
    print(
        "matches",
        Counter(r[1] for rows in output.values() for r in rows),
        "papers",
        sum(bool(x) for x in output.values()),
        "review",
        len(private),
    )


if __name__ == "__main__":
    run()
