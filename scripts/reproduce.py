"""Run from workspace root. Emit aggregate statistics only. No downloaded code is run."""

import hashlib, json, math, re, sys, warnings
from pathlib import Path
from zipfile import ZipFile
from itertools import combinations
from math import comb
import pandas as pd
import numpy as np
import pyreadstat
from scipy import stats as s
from lxml import etree as et
from fetch import manifest, folder


def verified(k):
    p = folder / k
    if hashlib.sha256(p.read_bytes()).hexdigest() != manifest[k]["sha256"]:
        raise ValueError("Input hash differs: " + k)
    return p


def paired(a, b):
    z = s.ttest_rel(a, b)
    return dict(t=float(z.statistic), p=float(z.pvalue))


def exact(table):
    # Fisher-Freeman-Halton probability ordering using integer weights.
    a, b = table
    cols = [i + j for i, j in zip(a, b)]
    n = sum(a)
    weight = lambda row: math.prod(comb(m, k) for m, k in zip(cols, row))
    obs = weight(a)
    weights = [
        weight((i, j, n - i - j))
        for i in range(cols[0] + 1)
        for j in range(cols[1] + 1)
        if 0 <= n - i - j <= cols[2]
    ]
    assert sum(weights) == comb(sum(cols), n)
    return sum(x for x in weights if x <= obs) / sum(weights)


def tails():
    out = []
    for label, counts, printed_g, printed_p in json.loads(
        Path("evidence/table5.json").read_text()
    ):
        test = s.chi2_contingency(counts, lambda_="log-likelihood")
        # Independent closed form for the upper tail with two degrees of freedom.
        upper = math.exp(-test.statistic / 2)
        assert test.dof == 2 and abs(upper - test.pvalue) < 1e-12
        assert (
            round(test.statistic, 3) == printed_g and round(1 - upper, 3) == printed_p
        )
        out.append(
            dict(
                label=label,
                LR=test.statistic,
                printed=printed_p,
                upper=upper,
                lower=1 - upper,
                exact=exact(counts),
            )
        )
    return out


def dental():
    p = verified("dental.xlsx")
    with ZipFile(p) as z:
        assert not any("vbaProject" in i for i in z.namelist())
        xml = et.fromstring(
            z.read("xl/worksheets/sheet1.xml"), et.XMLParser(resolve_entities=False)
        )
        assert not xml.xpath('//*[local-name()="f"]')
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore", message="Unknown extension is not supported.*"
        )
        d = pd.read_excel(p, usecols="B,L:M,O:P,T:U,W:X,AA:AD")
    assert len(d) == 33
    a, b = d.cmcr_franklrating, d.conven_franklrating
    assert (b - a == d.fratingdiff).all() and (
        d.cmcr_timetaken - d.conven_timetaken == d.timediff
    ).all()
    cross = pd.crosstab(a, b).reindex(index=[2, 3, 4], columns=[2, 3, 4]).to_numpy()
    assert cross.sum() == 33
    age = pd.crosstab(d.age >= 10, a).values.tolist()
    g = s.chi2_contingency(age, lambda_="log-likelihood")
    plus, minus = int((b > a).sum()), int((a > b).sum())
    assert set(b - a) == {-1, 0, 1}
    result = {
        "n": len(d),
        "rating_rows_cmcr_columns_conventional_234": cross.tolist(),
        "table4_pearson_as_printed": s.chi2_contingency(
            [[3, 19, 11], [22, 6, 5]]
        ).statistic,
        "cmcr_counts": cross.sum(1).tolist(),
        "conventional_counts": cross.sum(0).tolist(),
        "paper_counts": [[3, 19, 11], [22, 6, 5]],
        "minimum_changed_conventional_ratings": int(
            abs(cross.sum(0) - [22, 6, 5]).sum() / 2
        ),
        "conventional_higher_equal_lower": [plus, int((a == b).sum()), minus],
        "paired_exact_p": s.binomtest(plus, plus + minus).pvalue,
        "age_by_cmcr": age,
        "LR": g.statistic,
        "LR_p": g.pvalue,
        "exact_age_p": exact(age),
        "time_means": [d.cmcr_timetaken.mean(), d.conven_timetaken.mean()],
        "time": paired(d.cmcr_timetaken, d.conven_timetaken),
    }
    for k in ("conven", "cmcr"):
        assert (
            d[k + "_beforebacteria"] - d[k + "_afterbacteria"] == d[k + "_diffraw"]
        ).all()
    # Not tagged TNTC. This is a conditional reconstruction, not an identified exclusion log.
    d = d[(d.cmcr_beforebacteria > 0) & (d.conven_beforebacteria > 0)]
    assert len(d) == 30
    result["positive_baselines_n"] = len(d)
    result["cmcr_before_after"] = paired(d.cmcr_beforebacteria, d.cmcr_afterbacteria)
    result["conventional_before_after"] = paired(
        d.conven_beforebacteria, d.conven_afterbacteria
    )
    result["max_conventional_after"] = int(d.conven_afterbacteria.max())
    result["cmcr_pct_mean"] = (100 * d.cmcr_diffraw / d.cmcr_beforebacteria).mean()
    for key, replace in [
        ("as_deposited", 8100002),
        ("omit_max", None),
        ("hypothetical_digit_removal", 810000),
    ]:
        v = d.conven_afterbacteria.replace(
            8100002, np.nan if replace is None else replace
        )
        c = 100 * (1 - v / d.conven_beforebacteria)
        m = 100 * (1 - d.cmcr_afterbacteria / d.cmcr_beforebacteria)
        result[key] = dict(
            n=int(c.count()),
            mean_pct_conventional=c.mean(),
            mean_pct_cmcr=m[c.notna()].mean(),
            **paired(m[c.notna()], c.dropna()),
        )
    return result


def compare(x, groups):
    g = [v.dropna().values for _, v in x.groupby(groups)]
    n = sum(map(len, g))
    mse = sum((len(v) - 1) * np.var(v, ddof=1) for v in g) / (n - 3)
    stats = [dict(n=len(v), mean=v.mean(), sd=v.std(ddof=1), se=s.sem(v)) for v in g]
    p = []
    for i, j in combinations(range(3), 2):
        t = abs(g[i].mean() - g[j].mean()) / math.sqrt(
            mse * (1 / len(g[i]) + 1 / len(g[j]))
        )
        p.append(min(1, 6 * s.t.sf(t, n - 3)))
    return dict(n=n, groups=stats, F=s.f_oneway(*g).statistic, bonferroni_p_12_13_23=p)


def tuberculosis():
    cols = ["PHQBASE", "PHQ1", "PHQ2", "PHQ3"]
    d, m = pyreadstat.read_sav(
        str(verified("tb.sav")), usecols=["arm", "outcome", "outrec"] + cols
    )
    d = d[d.arm.isin([1, 2])]
    assert (
        len(d) == 442
        and (d.outcome.map({1: 1, 3: 1, 2: 2, 4: 2, 5: 3}) == d.outrec).all()
    )
    v = d[cols]
    assert v.PHQBASE.notna().all()
    locf = v.ffill(axis=1)
    byarm = lambda z: z.groupby(d.arm).sum().astype(int).tolist()
    return dict(
        n_by_arm=d.groupby("arm").size().tolist(),
        below_5=byarm(v.PHQBASE < 5),
        any_missing=byarm(v.isna().any(axis=1)),
        missing_final=byarm(v.PHQ3.isna()),
        other_than_completed_cured=byarm(d.outrec != 1),
        observed_final_in_other_groups=int(((d.outrec != 1) & v.PHQ3.notna()).sum()),
        complete_case_medians=v.dropna().groupby(d.arm).median().values.tolist(),
        locf_medians=locf.groupby(d.arm).median().values.tolist(),
        observed=compare(v.PHQ3, d.outrec),
        locf=compare(locf.PHQ3, d.outrec),
    )


def papers():
    # Discover Public Health Tables 3, 6 and results prose. Use upper rounding endpoints,
    # SDs without finite-population shrinkage. Assumes matched ordinary BMI in kg/m^2.
    h, sh, w, sw, b, sb = 1.62275, 0.13035, 84.535, 17.585, 26.225, 6.535
    upper = h * h * b + sh * (math.sqrt(w * b + sw * sb) + h * sb)
    fcheck = lambda f: dict(
        F=f,
        p147=s.f.sf(f, 2, 147),
        p146=s.f.sf(f, 2, 146),
        lower_bound_p_df2_any_denominator=math.exp(-f - 0.0005),
    )
    # BMC Table 2, IJHMR Table III. Two-sided t tests at printed arm sizes.
    tests = {}
    for name, n, m, t, x, y, a, c in [
        ("household", 89, 90, 2.32, 32.3, 22.2, 33, 24.1),
        ("community", 89, 90, 7.76, 79.8, 40.9, 38.1, 28.4),
        ("breastfeeding_ITT", 87, 88, 2.92, 2.4, 1.3, 3.1, 1.7),
        ("breastfeeding_PP", 87, 84, 3.01, 2.2, 1.2, 2.5, 1.6),
    ]:
        tests[name] = dict(
            df=n + m - 2,
            t=t,
            p=2 * s.t.sf(t, n + m - 2),
            min_one_sided_p_allowing_rounding=s.norm.sf(t + 0.005),
            welch_p_from_rounded_inputs=s.ttest_ind_from_stats(
                x, a, n, y, c, m, equal_var=False
            ).pvalue,
        )
    # IJHMR Tables IV and V. Median constraints assume the medians are exact.
    tests["household_by_day_seven"] = 4 + 32
    tests["printed_below_day_one"] = sum([7, 31, 38, 31])
    tests["max_below_day_one_if_exact_medians"] = 87 // 2 + 88 // 2
    # Port Harcourt Table 6. More than one indication per admission is possible.
    return dict(
        ldl_table=fcheck(0.362),
        ldl_text=fcheck(2.850),
        sbp_control=fcheck(5.818),
        bmi_implied_weight_upper_kg=upper,
        weight_min_kg=84.525,
        bayelsa=tests,
        NICU=dict(
            admitted=[4, 7],
            indication_totals=[2 + 3 + 0 + 1, 4 + 1 + 2 + 0],
            fisher_lower=s.fisher_exact([[4, 60], [7, 57]], alternative="less").pvalue,
            fisher_two_sided=s.fisher_exact([[4, 60], [7, 57]]).pvalue,
        ),
    )


def trace():
    data = verified("stata.txt").read_bytes()
    with ZipFile(verified("cq.zip")) as z:
        archived = z.read(next(x for x in z.namelist() if x.endswith(".do")))
    assert data == archived
    lines = data.decode("utf8", errors="replace").splitlines()
    markers = {
        200: "rowtotal",
        265: "set obs",
        272: "expand",
        285: "merge 1:1",
        376: "CHD_all",
        465: "recode",
        473: "xtgee",
    }
    for line, key in markers.items():
        assert key in lines[line - 1]
    pattern = r"\b(?:runiform\w*|rnormal|rbinomial|rpoisson|rand\w*|set seed|simulate|bsample|bootstrap|drawnorm|sample|impute)\b"
    with ZipFile(verified("help3.docx")) as z:
        xml = et.fromstring(
            z.read("word/document.xml"), et.XMLParser(resolve_entities=False)
        )
        text = "".join(xml.xpath('//*[local-name()="t"]/text()'))
    assert all(
        x in text
        for x in ["1.26 (0.64, 2.47)", "1.17 (0.60, 2.27)", "19 (29.2%)", "16 (24.6%)"]
    )
    return dict(
        archive_matches=True,
        markers=markers,
        matched_lines=[
            i for i, v in enumerate(lines, 1) if re.search(pattern, v, re.I)
        ],
        coronary_pct=[100 * 88 / 151, 100 * 47 / 145],
        help_healed_pct=[100 * 16 / 65, 100 * 19 / 65],
    )


def registered():
    r = json.loads(verified("NCT04518293.json").read_bytes())["resultsSection"]
    start = r["participantFlowModule"]["periods"][-1]["milestones"][0]["achievements"]
    endpoint = r["outcomeMeasuresModule"]["outcomeMeasures"][0]
    assert [x["title"] for x in endpoint["groups"][1:]] == [
        "Dual - TA",
        "Dual - TI",
        "Dual - AI",
    ]
    contrasts = {x["groupIds"][1]: float(x["paramValue"]) for x in endpoint["analyses"]}
    return dict(
        dual_arm_n=sum(int(x["numSubjects"]) for x in start if x["groupId"] != "FG000"),
        triple_minus_dual=contrasts,
        implied_TI_minus_TA=round(contrasts["OG001"] - contrasts["OG002"], 2),
        implied_TI_minus_AI=round(contrasts["OG003"] - contrasts["OG002"], 2),
    )


if __name__ == "__main__":
    out = {"table5": tails(), "papers": papers()}
    if "--paper-only" not in sys.argv:
        out.update(
            dental=dental(),
            TB=tuberculosis(),
            static_trace=trace(),
            registry=registered(),
        )
    print(json.dumps(out, indent=2, allow_nan=False))
