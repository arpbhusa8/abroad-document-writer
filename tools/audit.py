"""Reproduce a privacy-safe audit of this archive only. No student text is saved."""

import sys, csv, zipfile, re, statistics
from xml.etree import ElementTree as ET
from collections import Counter

sections = [
    24,
    32,
    34,
    38,
    43,
    45,
    48,
    50,
    52,
    53,
    54,
    56,
    57,
    58,
    59,
    60,
    63,
    69,
    71,
    72,
    77,
    79,
    85,
    89,
    99,
]
w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
with zipfile.ZipFile(sys.argv[1]) as f:
    tree = ET.fromstring(f.read("word/document.xml"))
s = 1
flags = Counter()
data = {i: [] for i in sections}
for n, p in enumerate(tree.iter(w + "p"), 1):
    t = "".join(x.text or "" for x in p.iter(w + "t")).strip()
    flags["paragraphs with **"] += "**" in t
    for phrase in [
        "I have been actively involved in community and cultural activities",
        "My strongest ties are in Nepal",
    ]:
        flags[phrase] += t.lower().count(phrase.lower())
    if s in data and t and n not in [1970, 2269, 2270, 3276]:
        if re.match(
            r"^(?:\d\. )?(Give details of|Explain why the applicant|Explain how completing)",
            t,
        ):
            data[s].append([])
            t = t.split("include. ", 1)[1] if n == 3407 else ""
        if t and not t.lower().startswith(("http", "supporting link")):
            data[s][-1].extend(t.split())
    if p.find(".//" + w + "sectPr") is not None:
        s += 1
assert s == 99 and n == 4223, (
    "The archive changed. Review section boundaries before using these figures."
)
writer = csv.writer(sys.stdout)
writer.writerow(["Section", "Circumstances", "Course", "Benefit", "Other", "Above 150"])
counts = []
for s, ans in data.items():
    row = list(map(len, ans))
    assert len(row) == 4 and min(row) > 0, (s, row)
    writer.writerow([s, *row, sum(v > 150 for v in row)])
    counts += row
print(
    flags,
    len(counts),
    statistics.median(counts),
    sum(x > 150 for x in counts),
    sum(140 <= x <= 150 for x in counts),
    file=sys.stderr,
)
