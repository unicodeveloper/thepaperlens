"""Check transcriptions against public JATS, independently recompute, and compare the saved record."""

from reproduce import (
    verified,
    et,
    Path,
    json,
    tails,
    papers,
    dental,
    tuberculosis,
    trace,
    registered,
)

root = et.parse(
    str(verified("12810845.xml")), et.XMLParser(resolve_entities=False, no_network=True)
)
rows = [
    ["".join(cell.itertext()).strip() for cell in row]
    for row in root.xpath('//table-wrap[@id="pone.0339771.t005"]//tr')
]
stated = json.loads(Path("evidence/table5.json").read_text())
for i, (_, table, g, p) in zip([4, 7, 11, 14], stated):
    assert [float(x) for x in rows[i][-2:]] == [g, p]
    assert [
        [int(cell.split()[0]) for cell in row[3:6]] for row in rows[i : i + 2]
    ] == table
expected = json.loads(Path("evidence/results.json").read_text())
actual = dict(
    table5=tails(),
    papers=papers(),
    dental=dental(),
    TB=tuberculosis(),
    static_trace=trace(),
    registry=registered(),
)


def check(a, b):
    if isinstance(b, dict):
        assert set(a) == set(b)
        for k in b:
            check(a[k], b[k])
    elif isinstance(b, list):
        assert len(a) == len(b)
        for x, y in zip(a, b):
            check(x, y)
    elif isinstance(b, float):
        import math

        assert math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-18), (a, b)
    else:
        assert a == b, (a, b)


check(json.loads(json.dumps(actual)), expected)
print(
    "Verified Table 5 against Europe PMC XML and all aggregate results against the saved run."
)
