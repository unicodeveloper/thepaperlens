"""Independent checks. Run from the audit root after scripts/fetch.py.
No imported first-pass calculations. Raw data never leave memory in this script.
"""

import hashlib, json, warnings, math, statistics as st
from pathlib import Path
from math import comb, exp, log, sqrt, erfc, isclose, fsum
from collections import Counter
from itertools import product
import openpyxl
import pyreadstat
from scipy.integrate import quad
from scipy.optimize import brentq


def load(name):
    return json.loads(Path("evidence/" + name + ".json").read_text())


manifest = load("sources")


def checked(name):
    x = Path("work") / name
    assert hashlib.sha256(x.read_bytes()).hexdigest() == manifest[name]["sha256"]
    return x


def close(x, y):
    assert isclose(x, y, rel_tol=1e-9, abs_tol=1e-15), (x, y)


def survival(t, df):
    # Integrate the normalized t density instead of using the distribution's CDF.
    coef = exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / sqrt(math.pi * df)
    return (
        2
        * quad(
            lambda x: coef * (1 + x * x / df) ** (-(df + 1) / 2),
            abs(t),
            math.inf,
            epsabs=1e-24,
        )[0]
    )


def interval(mean, se, df, alpha):
    e = brentq(lambda x: survival(x, df) - alpha, 0, 10) * se
    return [mean - e, mean + e]


def two_rows(table):
    n = sum(map(sum, table))
    cols = list(map(sum, zip(*table)))
    ratio = pearson = 0
    for row in table:
        for v, c in zip(row, cols):
            e = sum(row) * c / n
            if v:
                ratio += 2 * v * log(v / e)
            pearson += (v - e) ** 2 / e
    # condition on row and column margins. Equal or less probable tables, ties included
    s = sum(table[0])

    def prob(row):
        return math.prod(comb(m, v) for m, v in zip(cols, row))

    weights = [prob(r) for r in product(*(range(m + 1) for m in cols)) if sum(r) == s]
    assert sum(weights) == comb(n, s)
    return dict(
        G=ratio,
        upper=exp(-ratio / 2),
        pearson=pearson,
        exact=sum(v for v in weights if v <= prob(table[0])) / sum(weights),
    )


with warnings.catch_warnings():
    warnings.simplefilter("ignore", UserWarning)
    book = openpyxl.load_workbook(
        checked("dental.xlsx"), read_only=True, data_only=False
    )
    assert len(book.sheetnames) == 1
    raw = book.active.iter_rows(values_only=True)
    header = next(raw)
    # Select fields by names, not by treatment blocks. Never copy identifiers.
    fields = [
        "age",
        "sex",
        "cmcr_franklrating",
        "conven_franklrating",
        "fratingdiff",
        "cmcr_timetaken",
        "conven_timetaken",
        "cmcr_beforebacteria",
        "conven_beforebacteria",
        "cmcr_afterbacteria",
        "conven_afterbacteria",
    ]
    ix = list(map(header.index, fields))
    obs = [[row[i] for i in ix] for row in raw]
    book.close()
assert len(obs) == 33 and all(x[3] - x[2] == x[4] for x in obs)
counts = lambda vals: [vals.count(i) for i in (2, 3, 4)]
gel, drill = [counts([x[k] for x in obs]) for k in [2, 3]]
table4 = [[3, 19, 11], [22, 6, 5]]
assert gel == table4[0] and drill == [5, 15, 13]
gaps = [abs(a - b) for a, b in zip(drill, table4[1])]
diff = Counter(x[4] for x in obs)
assert diff == {-1: 6, 0: 21, 1: 6}
assert sum(gaps) // 2 == 17
assert math.isclose(two_rows(table4)["pearson"], 23.45)
tails = []
for k, (label, table, g, p) in enumerate(load("table5")):
    got = two_rows(table)
    assert round(got["G"], 3) == g and round(1 - got["upper"], 3) == p
    in_file = [
        counts(
            [
                x[2 + k // 2]
                for x in obs
                if (x[0] >= 10 if k % 2 else x[1] == "Male") == flag
            ]
        )
        for flag in [False, True]
    ]
    assert (
        in_file
        == [
            [[2, 9, 2], [1, 10, 9]],
            [[3, 12, 2], [0, 7, 9]],
            [[1, 8, 4], [4, 7, 9]],
            [[4, 9, 4], [1, 6, 9]],
        ][k]
    )
    assert (table == in_file) == (k == 1)
    tails.append(
        dict(
            label=label,
            printed=p,
            **got,
            article_counts=table,
            file_counts=in_file,
            file_matches=table == in_file,
        )
    )
times = {}
for label, values in [
    ("gel", [x[5] for x in obs]),
    ("drill", [x[6] for x in obs]),
    ("paired_difference", [x[5] - x[6] for x in obs]),
]:
    avg = st.mean(values)
    se = st.stdev(values) / sqrt(len(values))
    times[label] = dict(mean=avg, ci95=interval(avg, se, 32, 0.05))
assert [round(v, 1) for v in times["gel"]["ci95"]] == [605.1, 779.6]
assert [round(v, 1) for v in times["paired_difference"]["ci95"]] == [351.6, 499.3]
bact = [100 * (x[10] / x[8] - x[9] / x[7]) for x in obs if min(x[7:9]) > 0]
assert len(bact) == 30
bt = st.mean(bact) / st.stdev(bact) * sqrt(len(bact))

cols = ["arm", "outcome", "PHQBASE", "PHQ1", "PHQ2", "PHQ3"]
tab, meta = pyreadstat.read_sav(
    str(checked("tb.sav")), usecols=cols, output_format="dict"
)
# Regroup original labels instead of using outrec. Look backwards rather than filling a matrix.
groups = [
    {"treatment completed", "cured"},
    {"loss to follow-up", "death"},
    {"transferred"},
]
arm_sizes = Counter()
missing = Counter()
excluded = 0
data = {a: [[], [], []] for a in ["observed", "locf"]}
for arm, out, *v in zip(*(tab[c] for c in cols)):
    if arm not in [1, 2]:
        excluded += 1
        continue
    arm_sizes[arm] += 1
    (group,) = [
        i
        for i, g in enumerate(groups)
        if meta.variable_value_labels["outcome"][out] in g
    ]
    available = [x for x in v if x is not None and math.isfinite(x)]
    if v[-1] is not None and math.isfinite(v[-1]):
        data["observed"][group].append(v[-1])
    else:
        missing[arm] += 1
    data["locf"][group].append(available[-1])
assert arm_sizes == {1: 216, 2: 226} and missing == {1: 27, 2: 31} and excluded == 13


def one_way(rows):
    grand = st.mean(sum(rows, []))
    between = sum(len(g) * (st.mean(g) - grand) ** 2 for g in rows)
    within = sum(sum((val - st.mean(g)) ** 2 for val in g) for g in rows)
    df = sum(map(len, rows)) - 3
    mse = within / df
    means = list(map(st.mean, rows))
    sd = list(map(st.stdev, rows))
    adj = []
    for i, j in [(0, 1), (0, 2), (1, 2)]:
        statistic = (means[i] - means[j]) / sqrt(
            mse * (1 / len(rows[i]) + 1 / len(rows[j]))
        )
        adj.append(min(1.0, 3 * survival(statistic, df)))
    return dict(
        n=list(map(len, rows)), means=means, sd=sd, F=between / 2 / mse, adjusted=adj
    )


tb = {k: one_way(rows) for k, rows in data.items()}
assert [
    int(v * 100) / 100 for v in tb["observed"]["means"] + [tb["observed"]["F"]]
] == [1.82, 1.64, 7.33, 25.78]
# Recompute with upward endpoints. The RHS is a conditional bound, not an attainable maximum.
h, sh, w, sw, b, sb = 1.62275, 0.13035, 84.535, 17.585, 26.225, 6.535
rhs = h * h * b + sh * sqrt(w * b + sw * sb) + h * sh * sb
assert rhs < 84.525
ldl = [(1 + 2 * f / 147) ** (-147 / 2) for f in (0.362, 2.850)]


# Normal reference only. Table 7 omits row-specific n, tie pattern and any adjustment.
def ucheck(u, n=50, m=48):
    delta = abs(u - n * m / 2)
    sigma = sqrt(n * m * (n + m + 1) / 12)
    return dict(
        U=u,
        p_approx=erfc(delta / sigma / sqrt(2)),
        p_continuity=erfc((delta - 0.5) / sigma / sqrt(2)),
    )


staff = dict(
    weight_rhs=rhs,
    ldl_p=ldl,
    steps=ucheck(889),
    ldl_pair=ucheck(1044.5),
    figure1_loss=[4 + 4 + 0, 1 + 2 + 9],
    section23_loss=[9, 11],
)
bay = {
    k: survival(v, df)
    for k, v, df in [
        ("breastfeeding_ITT", 2.92, 173),
        ("breastfeeding_PP", 3.01, 169),
        ("household", 2.32, 177),
        ("community", 7.76, 177),
    ]
}
# Hypergeometric with 11 admissions and two groups of 64.
masses = [comb(64, k) * comb(64, 11 - k) for k in range(12)]
assert sum(masses) == comb(128, 11)
labour = dict(
    lower=sum(masses[:5]) / sum(masses),
    two=sum(x for x in masses if x <= masses[4]) / sum(masses),
    ci90_minutes=interval(295.1 - 293.6, sqrt((29**2 + 29.5**2) / 64), 126, 0.1),
)

# Only compare to the first implementation after the independent calculations finish.
old = load("results")
for row, expected in zip(tails, old["table5"]):
    for k in ["exact", "upper"]:
        close(row[k], expected[k])
close(survival(bt, 29), old["dental"]["as_deposited"]["p"])
for k, calc in tb.items():
    source = old["TB"][k]
    close(calc["F"], source["F"])
    for i, g in enumerate(source["groups"]):
        assert calc["n"][i] == g["n"]
        close(calc["means"][i], g["mean"])
        close(calc["sd"][i], g["sd"])
        close(calc["adjusted"][i], source["bonferroni_p_12_13_23"][i])
for k, v in bay.items():
    close(v, old["papers"]["bayelsa"][k]["p"])
for k, v in zip(["ldl_table", "ldl_text"], ldl):
    close(v, old["papers"][k]["p147"])
close(rhs, old["papers"]["bmi_implied_weight_upper_kg"])
close(labour["two"], old["papers"]["NICU"]["fisher_two_sided"])
close(labour["lower"], old["papers"]["NICU"]["fisher_lower"])
print(
    json.dumps(
        dict(
            dental=dict(
                tails=tails,
                gel=gel,
                drill=drill,
                seconds=times,
                positive_baseline_p=survival(bt, 29),
            ),
            tb=tb,
            staff=staff,
            bayelsa=bay,
            labour=labour,
        ),
        indent=2,
        allow_nan=False,
    )
)
