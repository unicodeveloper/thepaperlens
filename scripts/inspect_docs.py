from zipfile import ZipFile
from pathlib import Path
from lxml import etree as et

for f in Path("work").glob("*.docx"):
    with ZipFile(f) as archive:
        root = et.fromstring(
            archive.read("word/document.xml"),
            et.XMLParser(resolve_entities=False, no_network=True),
        )
        lines = [
            "".join(el.xpath('.//*[local-name()="t"]/text()'))
            for el in root.xpath('//*[local-name()="p"]')
        ]
        f.with_suffix(".txt").write_text("\n".join(lines))
