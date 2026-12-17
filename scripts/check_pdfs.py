"""Verify key passages in six hash-pinned publisher PDFs. Requires Poppler."""

import hashlib
import json
import subprocess
import unicodedata
from fetch import get, manifest, folder

# PDF page numbers, counted from one. Short anchors locate cells or words, not
# full quotations. Read the actual page when interpreting columns and notes.
checks = {
    "dentpdf.out": {
        5: ["692.4 ± 245.9 seconds (95% CI: 351.6–499.3"],
        7: ["605.1–779.6", "425.5 351.6–499.3"],
        8: ["Conventional 22 (66.7%) 6 (18.2%) 5 (15.2%)", "10.278 0.994"],
    },
    "tbpdf.out": {
        8: ["Physical Health Questionnaire", "scores were lowest among"],
        10: [
            "Patient Health Questionnaire",
            "Completed treatment/cured 1.82",
            "Loss to follow-up/death 1.64",
        ],
    },
    "mobile.pdf": {
        1: ["blood sugar reduction (F = 3.308", "HDL increase (F = 3.357"],
        4: ["incompatibility (n = 9) and withdrawal (n = 11)"],
        8: ["Height 162.27 13.03", "Weight 84.53 17.58", "BMI 26.22 6.53"],
        10: ["glucose (F = 3.354", "HDL (F = 3.308", "LDL (F = 2.850, p = 0.025)"],
        11: [
            "0.362 0.025*",
            "3.308 0.039*",
            "3.354 0.038*",
            "1044.500 0.025*",
            "889.000 0.265",
        ],
    },
    "bfpub.pdf": {
        1: ["t=2.92, p<0.001"],
        3: ["fractions of a day"],
        5: [
            "2.92 1.58 1.36-1.84 <0.001",
            "3.01 1.55 1.33-1.60 <0.001",
            "Standard deviation ≡ standard error",
        ],
    },
    "bf2.pdf": {
        1: ["t = 2.32, p < 0.001", "t = 7.75, p < 0.001"],
        5: [
            "2.32 < 0.001*",
            "7.76 < 0.001*",
            "*Fisher’s exact P - value, t-test is for numerical variables",
        ],
    },
    "hyo.pdf": {
        8: [
            "143.4 ± 7.2 140.6 ± 7.9 2.1 (0.04)",
            "295.1 ± 29.0 293.6 ± 29.5 0.3 (0.8)",
        ],
        9: [
            "Yes 4 (6.3) 7 (10.9) 0.3",
            "Birth Asphyxia 2 (33.3)",
            "Infant of Diabetic mother 3 (50.0)",
            "Observation 0 (0.0)",
            "Others 1 (16.7)",
        ],
    },
}


def norm(x):
    return "".join(unicodedata.normalize("NFKC", x).split()).replace("\u00ad", "")


records = []
for key, lookup in checks.items():
    result = get(key)
    pdf = folder / key
    sha = hashlib.sha256(pdf.read_bytes()).hexdigest() if pdf.exists() else None
    if sha != manifest[key]["sha256"]:
        raise ValueError(result)
    pages = (
        subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"])
        .decode()
        .split("\f")
    )
    for n, items in lookup.items():
        missing = [i for i in items if norm(i) not in norm(pages[n - 1])]
        if missing:
            raise ValueError((key, n, missing))
    records.append(
        dict(
            source=key,
            url=manifest[key]["url"],
            sha256=sha,
            pages=list(lookup),
            anchors=sum(map(len, lookup.values())),
            passed=True,
        )
    )
print(json.dumps(records, indent=2))
