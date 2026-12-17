"""Read public data as inert inputs and emit aggregate comparisons only. Run with Python 3.11."""

import argparse, json, hashlib, subprocess, math, re, statistics as stats
from pathlib import Path
from collections import Counter
from itertools import product
from fractions import Fraction
import time
import pyreadstat, openpyxl, numpy as np
from scipy import stats as st
from bs4 import BeautifulSoup

BASE = Path(__file__).resolve().parent
CACHE = BASE.parent / "work" / "papers"
MANIFEST = json.loads((BASE / "sources.json").read_text())


def get(name):
    spec = MANIFEST[name]
    path = CACHE / name
    if path.exists():
        b = path.read_bytes()
    else:
        b = subprocess.check_output(
            [
                "curl",
                "-qfsSL",
                "--proto",
                "=https",
                "--proto-redir",
                "=https",
                "--retry",
                "4",
                "--retry-delay",
                "5",
                "--max-time",
                "65",
                spec["url"],
            ]
        )
    if hashlib.sha256(b).hexdigest() != spec["sha256"]:
        raise RuntimeError("Recheck upstream. Different bytes for " + name)
    if not path.exists():
        path.write_bytes(b)
    return path


def pdf(name):
    return (
        subprocess.check_output(["pdftotext", "-layout", get(name), "-"])
        .decode()
        .split("\f")
    )


def norm(s):
    return "".join(s.split()).replace("\u00ad", "").replace("\u200b", "")


def anchor(pages, page, *items):
    for item in items:
        if norm(item) not in norm(pages[page - 1]):
            raise ValueError((page, item))


def scores():
    pp = pdf("students.pdf")
    anchor(pp, 1, "Afe Babalola University", "22.2% correctly", "p = 0.001")
    anchor(pp, 4, "8 were scored", "maximum possible knowledge score was 8")
    anchor(pp, 6, "211 53.80", "181 46.20")
    anchor(pp, 7, "372 (94.90)", "254 (64.80)", "138 (35.20)")
    anchor(
        pp,
        8,
        "three hundred and two students (77%)",
        "211 (70.80)",
        "181 (29.20)",
        "<0.001",
        "286 (73.00)",
    )
    assert "How many tablets do you take" in " ".join(
        " ".join(pdf("questionnaire")).split()
    )
    # Columns numbered from zero. Only score items, institution, group codes and year are selected.
    path = get("students.sav")
    _, meta = pyreadstat.read_sav(str(path), metadataonly=True)
    idx = [1, 2, 3, 4, 10, 11, 14, 16, 18, 20, 22, 24, 26, 28, 29, 30, 31, 32, 33, 34]
    names = meta.column_names
    data, _ = pyreadstat.read_sav(
        str(path), usecols=[names[i] for i in idx], output_format="dict"
    )
    x = {i: np.asarray(data[names[i]], float) for i in idx}
    assert all(np.isfinite(a).all() and len(a) == 392 for a in x.values())
    assert "open space" in meta.variable_value_labels[names[29]][3]
    assert np.array_equal(x[30], x[29] == 1) and np.array_equal(x[32] == 1, x[4] <= 300)
    assert [int(sum(x[2] == j)) for j in (1, 3, 2)] == [105, 158, 129]
    assert all(set(x[i]) == {0, 1} for i in range(14, 31, 2))
    saved = x[34]
    assert np.array_equal(saved, sum(x[i] for i in range(16, 31, 2)))
    assert np.array_equal(x[31], np.where(saved >= 6, 3, np.where(saved >= 4, 2, 1)))
    counts = [int(sum(x[31] == j)) for j in [1, 2, 3]]
    assert counts == [175, 200, 17]
    # Each group is in the printed order, including science before arts in Table 4.
    blocks = [
        ("sex", 1, [1, 2], [(163, 3.74, 1.225), (229, 3.97, 1.188)], "0.070"),
        (
            "age",
            33,
            [1, 2, 3],
            [(203, 3.78, 1.233), (171, 3.98, 1.191), (18, 3.89, 1.023)],
            "0.270",
        ),
        ("year", 32, [1, 2], [(211, 3.69, 1.229), (181, 4.08, 1.149)], "<0.001"),
        (
            "course",
            3,
            [2, 1, 3],
            [(138, 3.77, 1.142), (66, 3.80, 1.417), (188, 3.97, 1.172)],
            "0.280",
        ),
        ("prior_use", 10, [1, 2], [(373, 3.90, 1.202), (19, 3.32, 1.204)], "0.040"),
        (
            "recency",
            11,
            [0, 1, 2, 3, 4],
            [
                (106, 3.93, 1.181),
                (107, 4.06, 1.243),
                (81, 3.75, 1.230),
                (79, 3.79, 1.137),
                (19, 3.32, 1.204),
            ],
            "0.090",
        ),
    ]

    def analyze(s, k, keys):
        a = [s[x[k] == z] for z in keys]
        out = {
            "n": list(map(len, a)),
            "mean": [float(z.mean()) for z in a],
            "sd": [float(z.std(ddof=1)) for z in a],
        }
        if len(keys) == 2:
            out["p"] = float(st.ttest_ind(*a, equal_var=True).pvalue)
            out["welch_p"] = float(st.ttest_ind(*a, equal_var=False).pvalue)
        else:
            out["p"] = float(st.f_oneway(*a).pvalue)
        return out

    # Exploratory. Search all subsets of eight non-storage indicators plus five
    # storage choices (no item or one of the four possible answers), unit weights.
    # The acceptable total interval follows from rounding each mean to .01.
    limits = {}
    for key, _, _, rows, _ in blocks:
        for n, mean, sd in rows:
            anchor(pp, 8, f"{mean:.2f} ± {sd:.3f}")
        limits[key] = [
            [math.ceil(n * (avg - 0.005) - 1e-9), math.floor(n * (avg + 0.005) + 1e-9)]
            for n, avg, _ in rows
        ]
    assert limits["year"] == [[778, 779], [738, 739]]
    assert limits["recency"][3] == [300, 299]  # empty interval for 79 integer scores
    masks = []
    target = []
    for _, k, keys, rows, _ in blocks:
        for key, (_, avg, sd) in zip(keys, rows):
            masks.append(x[k] == key)
            target.append((avg, sd))
    masks = np.array(masks, float)
    n = masks.sum(axis=1)
    candidates = []
    for bits in product([0, 1], repeat=8):
        a = sum(x[14 + 2 * j] * v for j, v in enumerate(bits))
        for opt in range(5):
            t = a + (x[29] == opt)
            totals = masks @ t
            means = totals / n
            sds = np.sqrt(np.maximum(0, ((masks @ (t * t)) - totals**2 / n) / (n - 1)))
            match = np.sum(
                np.abs(np.c_[means, sds] - target) <= [0.005000001, 0.000500001]
            )
            if match >= 33:
                candidates.append([list(bits), opt, int(t.sum()), int(match)])
    assert candidates == [[[1] * 8, 3, 1518, 33]]
    trial = saved + x[14] - x[30] + (x[29] == 3)
    comparison = {}
    for name, k, keys, rows, printed in blocks:
        a, b = (analyze(s, k, keys) for s in [saved, trial])
        assert a["n"] == b["n"] == [r[0] for r in rows]
        comparison[name] = dict(printed=rows, printed_p=printed, saved=a, alternative=b)

    def matches(field, j, dec):
        return sum(
            round(v, dec) == row[j]
            for b in comparison.values()
            for v, row in zip(b["alternative"][field], b["printed"])
        )

    assert matches("mean", 1, 2) == 16 and matches("sd", 2, 3) == 17
    assert int(saved.sum()) == 1396 and int(trial.sum()) == 1518
    assert np.count_nonzero(saved != trial) == 190
    # Even the largest difference and smallest SDs inside the printed
    # rounding intervals give a two-sided equal-variance p above .001.
    lower_p = float(
        st.ttest_ind_from_stats(3.685, 1.2285, 211, 4.085, 1.1485, 181).pvalue
    )
    assert 0.001014 < lower_p < 0.001015
    return dict(
        n=len(saved),
        categories=counts,
        stored_sum=int(saved.sum()),
        alternate_sum=int(trial.sum()),
        pooled_p_lower_bound_from_rounding=lower_p,
        changed=int(sum(saved != trial)),
        correct_file=[int(x[i].sum()) for i in list(range(16, 31, 2)) + [14]],
        storage_response_counts=[int(sum(x[29] == q)) for q in range(1, 5)],
        year_percent=[100 * n / 392 for n in (211, 181)],
        tested_rules=1280,
        rules_matching_at_least_33_of_34=candidates,
        integer_total_bounds_by_row=limits,
        matching_means=16,
        matching_sds=17,
        groups=comparison,
    )


def age_rates():
    pp = pdf("lagos.pdf")
    anchor(pp, 1, "University of Lagos")
    anchor(pp, 16, "68,755", "80,700", "193 (150", "329 (249")
    anchor(pp, 17, "WHO World", "63,600", "86 (50", "277 (207")

    def data(p):
        rows = []
        for l in pp[p - 1].splitlines():
            fields = l.replace(",", "").split()
            if (
                len(fields) == 6
                and re.fullmatch(r"\d\d-\d\d|≥85", fields[0])
                and all(t.isdigit() for t in fields[1:])
            ):
                rows.append(list(map(int, fields[1:])))
        assert len(rows) == 14
        return np.array(rows).T

    # Table 2 has four numerical columns, Table 3 five.
    r = []
    for l in pp[15].splitlines():
        f = l.replace(",", "").split()
        if len(f) == 5 and re.fullmatch(r"\d\d-\d\d|≥85", f[0]):
            r.append(list(map(int, f[1:])))
    assert len(r) == 14
    c, n, w, e = np.array(r).T
    fc, fn, mc, mn, s = data(17)
    assert np.array_equal(c, fc + mc) and np.array_equal(n, fn + mn)
    assert [c.sum(), n.sum(), fc.sum(), fn.sum(), mc.sum(), mn.sum()] == [
        70,
        31009,
        17,
        16351,
        53,
        14658,
    ]
    assert [w.sum(), e.sum(), s.sum()] == [68755, 80700, 63600]
    table = BeautifulSoup(get("seer.html").read_bytes(), "html.parser").select("table")[
        -1
    ]
    rows = [
        [u.get_text(strip=True) for u in tr.select("th,td")]
        for tr in table.select("tr")
    ]
    assert "Segi 1960" in rows[0][3] and "WHO 2000-2025" in rows[0][8]
    seg = np.array([int(u[3].replace(",", "")) for u in rows[5:-1]])
    # 18-19 contributes two fifths of age 15-19 by a uniform-within-band assumption.
    assert np.array_equal(np.r_[seg[0] * 0.4 + seg[1], seg[2:]], s * 10)

    def rate(z, d, b):
        return float(
            sum(Fraction(int(x * y), int(t)) for x, t, y in zip(z, d, b))
            * 100000
            / int(b.sum())
        )

    out = {
        k: [rate(a, b, u) for a, b in [(c, n), (fc, fn), (mc, mn)]]
        for k, u in [("table2_world", w), ("table2_europe", e), ("table3", s)]
    }
    assert [
        round(out["table2_world"][0]),
        round(out["table2_europe"][0]),
        *map(round, out["table3"][1:]),
    ] == [193, 329, 86, 277]
    assert all(
        a in norm("".join(pp))
        for a in ["positives(67)", "positives(502)", "negatives(596)", "negatives(3)"]
    )
    return dict(
        standardized=out,
        crude=[100000 * a / b for a, b in [(70, 31009), (17, 16351), (53, 14658)]],
        table2=r,
        table3=np.array([fc, fn, mc, mn, s]).T.tolist(),
        segi_per_million_15plus=seg.tolist(),
        n_verified=569 + 599,
        negative_fraction=599 / (31009 - 569),
        sensitivity_verified=67 / 70,
        specificity_verified=596 / (596 + 502),
    )


def genetics(history=False):
    for key, page1, page2 in [
        ("g1.pdf", 9, 9),
        ("g2.pdf", 8, 8),
        ("genetics.pdf", 8, 9),
    ]:
        if MANIFEST[key].get("history") and not history:
            continue
        pages = pdf(key)
        anchor(pages, 1, "University of Benin", "University of Ilorin")
        anchor(pages, page1, "5.2-43x", "median 43.7x")
        anchor(pages, page2, "37/132", "25%")
    anchor(pages, 8, "34 sequences")
    anchor(pages, 10, "203 individuals")
    anchor(pages, 15, "0.931", "0.004")
    book = openpyxl.load_workbook(get("specimens.xlsx"), read_only=True, data_only=True)
    sh = book.active
    # Read only non-identifying category labels and summary coverage used by the paper.
    fields = {
        col: [
            r[0]
            for r in sh.iter_rows(min_row=2, min_col=col, max_col=col, values_only=True)
        ]
        for col in (3, 5, 19, 21, 24)
    }
    book.close()
    assert fields[3][0] == "Reference" and "Coverage" in fields[24][0]
    vals = list(zip(*(row[2:] for row in fields.values())))
    here = [v for v in vals if v[0] == "Herein"]
    assert (
        len(vals) == 202
        and len(here) == 169
        and all((v[0] == "Herein") == (v[1] == "Nigeria") for v in vals)
    )
    assert Counter(v[2] for v in here) == {
        "SHxSH": 66,
        "SHxSC": 37,
        "SCxSC": 29,
        "SBxSB": 37,
    }
    broad = [v for v in here if v[2] == "SHxSC"]
    other = sum(v[3].strip().lower() == "other" for v in broad)
    assert other == 4 and len(broad) == 37

    def coverage(rr):
        a = [v[4] for v in rr]
        return [len(a), min(a), stats.median(a), max(a)]

    # The notebook is JSON only. No execution, importing, or rendering of code or rich output.
    cells = json.loads(get("stats.ipynb").read_text())["cells"]
    text = "".join(cells[11]["outputs"][0]["text"])
    assert re.search(r"No. Observations:\s+132\b", text) and re.search(
        r"R-squared:\s+0.931\b", text
    )
    assert "5.30e-64" in text
    calls = [
        i
        for i, cell in enumerate(cells)
        if cell["cell_type"] == "code"
        and re.search(
            r"\b(random|randn?|seed|simulate|sample|bootstrap)\b",
            "".join(cell["source"]),
            re.I,
        )
    ]
    return dict(
        coverage_all=coverage(vals),
        coverage_here=coverage(here),
        other_rows=len(vals) - len(here),
        mixed=len(broad),
        other_in_mixed=other,
        percent_broad=len(broad) / 132 * 100,
        percent_narrow=(len(broad) - other) / 132 * 100,
        stored_ols=dict(n=132, r_squared=0.931, p=5.30e-64),
        notebook_keyword_cells=calls,
    )


def chemistry():
    pp = pdf("chem.pdf")
    anchor(pp, 1, "Lagos State University")
    anchor(pp, 4, "06°569′N", "03°253′E")
    anchor(
        pp, 5, "100 mL", "in 1 mL", "2.5, 5.0, 10.0, 25.0, and 50.0", "interpolation"
    )
    anchor(
        pp,
        6,
        "99.9 97.1 ND",
        "65.67 ±",
        "49.51",
        "ND not determined",
        "410.11 432.20 476.16",
        "33.03",
    )
    anchor(
        pp,
        7,
        "13.138 ND 3.720",
        "0.989 0.834 0.833",
        "ND 0.835 0.884",
        "ND recorded as zero",
    )

    def metrics(v):
        return dict(
            values=v,
            mean=stats.mean(v),
            population_sd=stats.pstdev(v),
            sample_sd=stats.stdev(v),
        )

    compounds = [
        metrics(v)
        for v in [[13.138, 0, 3.720], [0.989, 0.834, 0.833], [0, 0.835, 0.884]]
    ]
    assert [round(t["mean"], 2) for t in compounds] == [5.62, 0.89, 0.57]
    assert [round(t["population_sd"], d) for t, d in zip(compounds, [2, 3, 3])] == [
        5.53,
        0.073,
        0.406,
    ]
    # Original concentration in micrograms/L times 0.100 L, divided by 1 mL.
    concentrations = [c * 0.1 for m in compounds for c in m["values"] if c]
    assert len(concentrations) == 7 and max(concentrations) < 2.5
    anchor(pp, 9, "0.9 ± 0.1 µg/L", "12.0 ± 3.0 µg/L")
    anchor(pp, 12, "Ecological risk assessment", "10.18535/ijsrm/v10i5.ec02")
    anchor(pp, 13, "10.5897/JECE2015.0364")
    anchor(pp, 14, "1.096 min")
    anchor(pp, 15, "Diclofenac was below the detection threshold")
    anchor(pdf("stress.pdf"), 1, "10.18535/ijsrm/v10i5.ec02", "Stress Detection")
    water = pdf("water.pdf")
    anchor(
        water,
        1,
        "10.18535/ijsrm/v10i5.c1",
        "Ecological Risk Assessment",
        "1.261-5.035ng / L for ibuprofen",
    )
    anchor(water, 6, "Table 2.", "5.035±0.4", "2.20", "2.24ng / L")
    cited = pdf("ref15.pdf")
    anchor(cited, 1, "10.5897/JECE2015.0364")
    anchor(cited, 5, "Table 3. Analyses of 6 water samples", "Ibuprofen")
    anchor(cited, 6, "Table 4. The analyses of ten sewage sludge samples")
    assert not re.search("acetaminophen|paracetamol", norm("".join(cited)), re.I)
    return dict(
        ibuprofen_ng_L=dict(
            attributed_mean=0.9 * 1000,
            cited_table_mean=2.20,
            cited_prose_mean=2.24,
            cited_maximum=5.035,
        ),
        turbidity_measured=metrics([99.9, 97.1]),
        turbidity_with_zero=metrics([99.9, 97.1, 0]),
        dissolved_solids=metrics([410.11, 432.20, 476.16]),
        compounds=compounds,
        nominal_extract_ug_per_ml=concentrations,
    )


def naija():
    by_version = []
    for v in [1, 2, 3]:
        pages = pdf(f"naija{v}.pdf")
        assert ("Obafemi Awolowo University" in pages[0]) == (v >= 2)
        text = "\n".join(pages)
        region = text.split("Algeria")[-1].split("Table 9:")[0]
        countries = []
        # Check every rounded entry by exhaustive integer enumeration.
        for n, pct in re.findall(r"(1[12]\d)\s+(\d+\.\d)", region):
            n = int(n)
            target = Fraction(pct)
            solutions = [
                i
                for i in range(n + 1)
                if abs(Fraction(i * 100, n) - target) <= Fraction(1, 20)
            ]
            assert len(solutions) == 1
            countries.append([n, float(target), solutions[0]])
        assert len(countries) == 54
        assert [sum(z[k] for z in countries) for k in (0, 2)] == [6689, 2681]
        by_version.append(countries)
    assert by_version[0] == by_version[1] == by_version[2]
    anchor(pages, 13, "15 to 49 years")
    anchor(pages, 16, "Nigeria 125 36.0", "2681/6689")
    anchor(pages, 12, "National Population Commission")
    source = pdf("ndhs.pdf")
    anchor(source, 2, "National Population Commission")
    anchor(source, 3, "39,050 women age 15–49")
    rows = [
        [28, 26, 29, 31, 22],
        [28, 26, 21, 25, 24],
        [29, 23, 25, 25, 19],
        [15, 17, 13, 9, 5],
        [18, 16, 8, 8, 5],
        [17, 14, 7, 2, 2],
        [15, 11, 12, 6, 8],
        [11, 7, 6, 0, 5],
    ]
    for row in rows:
        anchor(pages, 5, " ".join(map(str, row)))
    means = [stats.mean(r) for r in zip(*rows)]
    assert list(map(lambda a: round(a, 1), means)) == [20.1, 17.5, 15.1, 13.2, 11.2]
    for lang, p in zip(["English", "Pidgin", "Hausa", "Igbo", "Yorùbá"], means):
        anchor(pages, 14, lang + " " + str(round(p, 1)))
    return dict(
        country_rows_n_percentage_correct=countries,
        total=6689,
        correct=2681,
        percent=100 * 2681 / 6689,
        nigeria=45,
        table1=rows,
        language_means=means,
        english_minus_yoruba=means[0] - means[-1],
        versions_checked=3,
    )


def main():
    if not __debug__:
        raise SystemExit("Run without -O. Checks require assertions.")
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Compare the calculation with the saved aggregate record.",
    )
    parser.add_argument(
        "--history",
        action="store_true",
        help="Also verify both bioRxiv PDFs. The preprint server sometimes rate-limits repeated downloads.",
    )
    args = parser.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    for k, v in MANIFEST.items():
        if (v["core"] or (args.history and v.get("history"))) and not (
            CACHE / k
        ).exists():
            time.sleep(1.25)
            get(k)
    calculated = dict(
        students=scores(),
        lagos=age_rates(),
        genetics=genetics(args.history),
        chemistry=chemistry(),
        naija=naija(),
    )
    if not args.verify:
        print(json.dumps(calculated, allow_nan=False, indent=2))
        return

    def compare(a, b):
        if isinstance(a, dict):
            assert a.keys() == b.keys()
            for k in a:
                compare(a[k], b[k])
        elif isinstance(a, (list, tuple)):
            assert len(a) == len(b)
            for u, v in zip(a, b):
                compare(u, v)
        elif isinstance(a, float):
            assert math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-13)
        else:
            assert a == b

    compare(calculated, json.loads((BASE / "results.json").read_text()))
    print(
        "Five studies verified against the pinned source files and saved aggregate results."
    )


if __name__ == "__main__":
    main()
