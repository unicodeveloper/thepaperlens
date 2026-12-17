"""Recompute JP02 interval claims from public CSVs using independent rank calculations."""

from texts import *
from io import BytesIO
import pandas as pd
from scipy.stats import mannwhitneyu
from itertools import combinations

repo = read("international/code.json")["JP02"]
base = (
    "https://raw.githubusercontent.com/" + repo["repo"] + "/" + repo["revision"] + "/"
)


def fetch(path):
    b = load(base + path)
    assert b, path
    return b


def run():
    groups = {k: {} for k in ("file_only", "per_repository", "trimmed", "whole_days")}
    hashes = {}
    notebook = next(
        f for f in repo["files"] if f["file"].endswith("RQ3_mannwithu.ipynb")
    )
    nb = fetch(notebook["file"])
    assert hashlib.sha256(nb).hexdigest() == notebook["sha256"]
    cells = json.loads(nb)["cells"]
    assert (
        "create_dummy_df" in "".join(cells[9]["source"])
        and "".join(cells[21]["source"]).count("read_csv") == 3
    )
    assert all(not c.get("outputs") and c.get("execution_count") is None for c in cells)
    for name in ["agents", "copilot-instructions", "claude"]:
        path = "datasets/derived/commits/" + name + "_commit_changes.csv"
        data = fetch(path)
        hashes[path] = hashlib.sha256(data).hexdigest()
        x = pd.read_csv(
            BytesIO(data),
            usecols=["repository_owner", "repository_name", "file_path", "commit_date"],
        )
        x["when"] = pd.to_datetime(x["commit_date"], format="mixed", utc=True)
        x = x.sort_values(["file_path", "when"])
        delta = x.groupby("file_path").when.diff().dt.total_seconds().dropna() / 3600
        groups["file_only"][name] = delta
        group = ["repository_owner", "repository_name", "file_path"]
        per = x.groupby(group).when.diff().dt.total_seconds().dropna() / 3600
        groups["per_repository"][name] = per
        q1, q3 = per.quantile([0.25, 0.75])
        groups["trimmed"][name] = per[
            per.between(q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1))
        ]
        groups["whole_days"][name] = per // 24
    stats = {k: calculate(v) for k, v in groups.items()}
    write(
        "international/intervals.json", dict(source=base, hashes=hashes, methods=stats)
    )


def calculate(groups):
    summary = {
        k: dict(
            n=int(len(v)),
            median=float(v.median()),
            zeros=int((v == 0).sum()),
            positiveMedian=float(v[v > 0].median()),
        )
        for k, v in groups.items()
    }
    tests = []
    for a, b in combinations(groups, 2):
        x, y = groups[a], groups[b]
        test = mannwhitneyu(x, y, alternative="two-sided")
        # Second formula for Cliff's delta counts strict wins minus losses, ties neutral.
        ys = y.sort_values().values
        diff = (
            ys.searchsorted(x, side="left") + ys.searchsorted(x, side="right") - len(ys)
        ).sum()
        cliff = float(diff / (len(x) * len(y)))
        assert abs(cliff - (2 * test.statistic / (len(x) * len(y)) - 1)) < 1e-10
        tests.append(
            dict(
                first=a,
                second=b,
                u=float(test.statistic),
                p=float(test.pvalue),
                delta=cliff,
            )
        )
    print(
        [(k, v["n"], round(v["median"], 3)) for k, v in summary.items()],
        [(round(v["p"], 6), round(v["delta"], 4)) for v in tests],
    )
    return dict(summary=summary, tests=tests)


if __name__ == "__main__":
    run()
