"""Static source inspection only. No checkout, installation, import or execution of study code."""

from sources import *
from texts import load

repos = {
    "AR02": "Laouen/THOI",
    "FR03": "EQ15T/optical_qrc",
    "DE12": "caozhong14/HMM_diabetes",
    "IT01": "aMa2210/LLM_CounterLettersWithoutFT",
    "NL08": "dutchconnectomelab/lesionnetworkmapping",
    "ES07": "ccalvosa/dana_vlc_attribution",
    "GB02": "lujainibrahim/warm_ai_2025",
    "GB06": "matthewnour/technological_folie_a_deux",
    "CA02": "Software-Evolution-Analytics-Lab-SEAL/LLM_Refactoring_Evaluation",
    "JP02": "woraamy/Agent-Context-File-Analysis",
    "JP03": "Mont9165/Agent_Refactoring_Analysis",
    "JP04": "mmikuu/OnTheUseOfAgenticCoding",
    "KR08": "flamecracker/EFLQA",
    "NL07": "jumelet/multiblimp",
    "CN03": "hustvl/Senna",
}
rng = re.compile(
    r"(?i)\b(?:np\.(?:random|rand)|numpy\.random|random\.(?:rand\w*|choice|uniform|sample|gauss|seed|shuffle)|Math\.random|torch\.rand\w*|set\.seed|rnorm|runif|rbinom|rpois|rng\.\w+|randn?|sample|datasample|random_state|bootstrap|randsample|permutation|shuffle)\s*(?:\.|\(|=)"
)
base = world / "source"
base.mkdir(exist_ok=True)


def inspect(i):
    repo = repos[i]
    root = "https://api.github.com/repos/" + repo
    cached = base / (i + ".json")
    if cached.exists():
        return read(cached)
    tree = getjson(root + "/git/trees/HEAD", dict(recursive=1), attempts=1)
    if not tree.get("sha"):
        return dict(repo=repo, files=[])
    sha = tree["sha"]  # Each downloaded file must also match its blob ID.
    files = sorted(
        (
            f
            for f in tree["tree"]
            if f.get("type") == "blob"
            and f["size"] < 1250000
            and re.search(r"\.(py|ipynb|r|m|js|ts|do|jl|Rmd|sas|sps)$", f["path"], re.I)
            and not re.search(
                r"(^|/)(venv|dist|node_modules|vendor|build|\.venv|site-packages)/",
                f["path"],
            )
        ),
        key=lambda f: (
            not bool(
                re.search(
                    "analys|main|table|result|simulat|plot|figure|dataset|data_gen|experiment",
                    f["path"],
                    re.I,
                )
            ),
            len(f["path"]),
        ),
    )

    def scan(f):
        path = f["path"]
        if ".." in path or path.startswith("/"):
            return
        data = load(
            "https://raw.githubusercontent.com/"
            + repo
            + "/"
            + sha
            + "/"
            + quote(path, safe="/"),
            limit=1300000,
        )
        if (
            not data
            or hashlib.sha1(
                b"blob " + str(len(data)).encode() + b"\0" + data
            ).hexdigest()
            != f["sha"]
        ):
            return
        text = data.decode("utf-8", "replace")
        if path.endswith(".ipynb"):
            try:
                text = "\n".join(
                    "".join(c.get("source", []))
                    for c in json.loads(text)["cells"]
                    if c.get("cell_type") == "code"
                )
            except (ValueError, KeyError):
                return
        digest_b = hashlib.sha256(data).hexdigest()
        (base / (digest_b + ".txt")).write_text(text)
        return dict(
            file=path,
            sha256=digest_b,
            lines=[n for n, s in enumerate(text.splitlines(), 1) if rng.search(s)],
        )

    with ThreadPoolExecutor(4) as pool:
        scanned = [f for f in pool.map(scan, files[:80]) if f]
    obj = dict(
        repo=repo,
        revision=sha,
        eligible=len(files),
        files=scanned,
        truncated=bool(tree.get("truncated")),
    )
    write(cached, obj)
    return obj


if __name__ == "__main__":
    data = {}
    for i in repos:
        data[i] = inspect(i)
        files = data[i]["files"]
        print(i, len(files), sum(len(f["lines"]) for f in files), flush=True)
    write("international/code.json", data)
