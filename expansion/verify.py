"""Second calculation from original files, separate from audit.py. Run after audit.py --verify."""

import hashlib, math, re, json, statistics
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import pyreadstat
from scipy.special import betainc
from scipy.integrate import quad

if not __debug__:
    raise SystemExit("Enable assertions")
base = Path(__file__).resolve().parent
M = json.loads((base / "sources.json").read_text())


def file(k):
    p = base.parent / "work" / "papers" / k
    assert hashlib.sha256(p.read_bytes()).hexdigest() == M[k]["sha256"]
    return p


def approx(x, y):
    assert math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12), (x, y)


# No fitted or imported scoring model. Reconstruct from labels and counts.
p = file("students.sav")
_, meta = pyreadstat.read_sav(str(p), metadataonly=True)
flags = [
    f
    for f, d in meta.variable_value_labels.items()
    if d == {0: "Incorrect", 1: "Correct"}
]
assert len(flags) == 9
cols = [
    "Study_level_binned",
    "Level",
    "Knowledgeeeeeeeeeeescore",
    "Knowledge_categorised",
    "Howdoyoukeepyourmedicineswhileathome",
    "Gender",
    "Categorised_age",
    "CollegeFaculty",
    "Haveyouusedthismedicineformalariabefore",
    "Howlongagohaveyouusedtheantimalarial",
]
data, _ = pyreadstat.read_sav(str(p), usecols=flags + cols)
sums = []
for row in data.to_dict("records"):
    a = sum(row[k] for k in flags if not k.startswith("Numberof"))
    b = sum(row[k] for k in flags if not k.startswith("Howdoyoukeep")) + (
        row[cols[4]] == 3
    )
    assert row[cols[2]] == a and row[cols[3]] == 1 + (a >= 4) + (a >= 6)
    assert row[cols[0]] == 1 + (row[cols[1]] > 300)
    sums.append([int(a), int(b)] + [int(row[cols[i]]) for i in [5, 6, 0, 7, 8, 9]])
assert len(sums) == 392
assert [sum(v[i] for v in sums) for i in [0, 1]] == [1396, 1518]
assert [sum(v[i] ** 2 for v in sums) for i in [0, 1]] == [5496, 6448]
assert sum(s[0] != s[1] for s in sums) == 190


# Direct computation from sums and sums of squares. F upper tail via beta integral.
def stats(i, k, codes):
    groups = [[r[i] for r in sums if r[k] == v] for v in codes]
    ns = list(map(len, groups))
    totals = list(map(sum, groups))
    means = [x / n for x, n in zip(totals, ns)]
    ss = [sum(v * v for v in g) - x * x / n for x, g, n in zip(totals, groups, ns)]
    df = len(groups) - 1
    df2 = sum(ns) - len(groups)
    between = sum(x * x / n for x, n in zip(totals, ns)) - sum(totals) ** 2 / sum(ns)
    F = between * df2 / (df * sum(ss))
    prob = betainc(df2 / 2, df / 2, df2 / (df2 + df * F))
    if df == 1:
        integrand = lambda z: (1 + z * z / df2) ** (-(df2 + 1) / 2)
        approx(
            prob,
            quad(integrand, math.sqrt(F), math.inf)[0]
            / quad(integrand, 0, math.inf)[0],
        )
    return means, [math.sqrt(a / (b - 1)) for a, b in zip(ss, ns)], prob


R = {}
for k, (group, codes) in enumerate(
    zip(
        ["sex", "age", "year", "course", "prior_use", "recency"],
        [[1, 2], [1, 2, 3], [1, 2], [2, 1, 3], [1, 2], [0, 1, 2, 3, 4]],
    ),
    2,
):
    R[group] = [stats(i, k, codes) for i in [0, 1]]

# Transcribe the age table separately, then weight using SEER Segi values per 100,000.
women = [0, 0, 0, 0, 2, 0, 1, 2, 1, 3, 2, 3, 2, 1]
men = [0, 0, 0, 0, 0, 1, 7, 12, 8, 7, 9, 4, 3, 2]
wn = [1970, 1661, 1272, 1578, 2037, 1956, 1487, 1290, 1018, 838, 544, 341, 195, 164]
mn = [1684, 1407, 1020, 1273, 1494, 1747, 1556, 1278, 1050, 890, 578, 386, 168, 127]
world = [
    11580,
    7927,
    7607,
    7147,
    6588,
    6038,
    5368,
    4548,
    3719,
    2959,
    2209,
    1520,
    910,
    635,
]
segi = [
    11600,
    8000,
    6000,
    6000,
    6000,
    6000,
    5000,
    4000,
    4000,
    3000,
    2000,
    1000,
    500,
    500,
]


def rate(c, n, b):
    return math.fsum(i / j * k for i, j, k in zip(c, n, b)) * 100000 / sum(b)


def both(a, b):
    return [x + y for x, y in zip(a, b)]


rates = [
    [
        rate(c, n, b)
        for c, n in [(both(women, men), both(wn, mn)), (women, wn), (men, mn)]
    ]
    for b in [world, segi]
]

# Read numeric coverage and study labels from workbook XML without spreadsheet execution.
with ZipFile(file("specimens.xlsx")) as z:
    strings = [
        "".join(el.itertext()) for el in ET.fromstring(z.read("xl/sharedStrings.xml"))
    ]
    sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    cells = {}
    for el in sheet.findall(".//{*}c"):
        r = el.attrib["r"]
        if re.fullmatch(r"(C|S|U|X)\d+", r) and int(re.sub(r"\D", "", r)) > 3:
            v = el.findtext("{*}v")
            if v is not None:
                cells[r] = strings[int(v)] if el.get("t") == "s" else float(v)
    samples = [k[1:] for k in cells if k.startswith("X")]
    assert len(samples) == 202
    here = [r for r in samples if cells["C" + r] == "Herein"]
    assert len(here) == 169
    wide = [r for r in here if cells["S" + r] == "SHxSC"]
    assert (
        len(wide) == 37
        and sum(cells["U" + r].strip().lower() != "other" for r in wide) == 33
    )

    def ranges(rs):
        a = sorted(cells["X" + i] for i in rs)
        return [len(a), a[0], (a[len(a) // 2] + a[(len(a) - 1) // 2]) / 2, a[-1]]


# Other computations use only the transcribed summary numbers.
z = [99.9, 97.1, 0]
mean = sum(z) / 3
ss = sum(v * v for v in z) - 3 * mean * mean
assert round(mean, 2) == 65.67 and (z[0] + z[1]) / 2 == 98.5
assert 13138 / 10000 < 2.5
A = json.loads((base / "results.json").read_text())
for name, values in R.items():
    for k, (means, sd, p) in zip(["saved", "alternative"], values):
        recorded = A["students"]["groups"][name][k]
        for a, b in zip(
            means + sd + [p], recorded["mean"] + recorded["sd"] + [recorded["p"]]
        ):
            approx(a, b)
for k, arr in zip(["table2_world", "table3"], rates):
    for a, b in zip(arr, A["lagos"]["standardized"][k]):
        approx(a, b)
assert (
    ranges(samples) == A["genetics"]["coverage_all"]
    and ranges(here) == A["genetics"]["coverage_here"]
)
for k, d in [("sample_sd", 2), ("population_sd", 3)]:
    approx(math.sqrt(ss / d), A["chemistry"]["turbidity_with_zero"][k])
# Independent nearest-integer reconstruction, followed by a rounding check.
rows = A["naija"]["country_rows_n_percentage_correct"]
answers = [round(n * p / 100) for n, p, _ in rows]
assert (
    len(answers) == 54 and sum(answers) == 2681 and sum(n for n, _, _ in rows) == 6689
)
assert all(round(100 * x / n, 1) == pct for x, (n, pct, _) in zip(answers, rows))
assert round(2681 / 6689 * 100, 1) == 40.1 and round(100 * 45 / 125, 1) == 36
assert [sum(col) for col in zip(*A["naija"]["table1"])] == [161, 140, 121, 106, 90]
print(
    "Independent score, p-value, age, workbook, turbidity and benchmark checks passed."
)
