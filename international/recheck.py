"""Independent checks. No pandas, SciPy, or study code. Public arithmetic only unless --sources."""

import csv, io, hashlib, json, re, sys
from statistics import median
from pathlib import Path
from math import erfc, sqrt, exp, log1p
from datetime import datetime
from collections import Counter, defaultdict
from bisect import bisect_left, bisect_right
import requests


def dual(x, y):
    # Count wins and half of all ties using binary search, independently of SciPy.
    m, n = len(x), len(y)
    u2 = sum(bisect_left(y, v) + bisect_right(y, v) for v in x)
    t = sum(k**3 - k for k in Counter(x + y).values())
    sd = sqrt(m * n / 12 * (m + n + 1 - t / ((m + n) * (m + n - 1))))
    return (
        u2 / 2,
        erfc((abs(u2 / 2 - m * n / 2) - 0.5) / sd / sqrt(2)),
        u2 / (m * n) - 1,
    )


def ranktest():
    a = json.loads(Path("international/intervals.json").read_text())
    series = {}
    for path, digest in a["hashes"].items():
        data = requests.get(a["source"] + path, timeout=60).content
        assert hashlib.sha256(data).hexdigest() == digest
        sets = defaultdict(list)
        for r in csv.DictReader(io.StringIO(data.decode("utf8"))):
            sets[(r["repository_owner"], r["repository_name"], r["file_path"])].append(
                datetime.fromisoformat(
                    r["commit_date"].replace("Z", "+00:00")
                ).timestamp()
            )
        name = path.split("/")[-1].split("_")[0]
        series[name] = sorted(
            b - t
            for times in sets.values()
            for t, b in zip(sorted(times), sorted(times)[1:])
        )
        ref = a["methods"]["per_repository"]["summary"][name]
        assert (
            len(series[name]) == ref["n"]
            and abs(median(series[name]) / 3600 - ref["median"]) < 1e-8
        )
    for comp in a["methods"]["per_repository"]["tests"]:
        u, p, delta = dual(series[comp["first"]], series[comp["second"]])
        assert (
            abs(u - comp["u"]) < 1e-6
            and abs(p / comp["p"] - 1) < 1e-8
            and abs(delta - comp["delta"]) < 1e-10
        )
        print(comp["first"], comp["second"], u, p, delta)


def calculations():
    assert [round(100 * n / 36, 2) for n in [20, 16]] == [55.56, 44.44]
    assert [round(100 * n / 36) for n in [19, 17]] == [53, 47]
    assert sum([108300, 126500, 101900, 96800, 112700, 94600]) == 106800 * 6
    assert round(8000 / 189, 2) == 42.33 and round(8000 / 127, 2) == 62.99
    assert [round(n / 70 * 100, 2) for n in [9, 60]] == [12.86, 85.71]
    assert round(exp(-0.01 / 2), 6) == 0.995012
    assert round(exp(-0.01499 / 2), 3) == 0.993
    assert round(exp(-32 * log1p(1.19 / 32)), 6) == 0.310862
    # Simpson integration of the t density via angular substitution for US03.
    import math

    def integral(x, n=12000):
        h = x / n
        return (
            sum(
                (1 if j in (0, n) else 4 if j % 2 else 2) * math.cos(j * h) ** 199
                for j in range(n + 1)
            )
            * h
            / 3
        )

    value = 1 - integral(math.atan(1.9 / math.sqrt(200))) / integral(math.pi / 2)
    assert round(value, 6) == 0.058872
    print("Independent arithmetic checks passed.")


if __name__ == "__main__":
    calculations()
    if "--sources" in sys.argv:
        ranktest()
