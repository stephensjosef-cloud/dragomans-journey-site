"""Guards the build queue's size and its archive parts (T-56, QUEUE-SLIM-1).

Run from _build/:  python3 tools/test_queue.py
Exits 1 on any failure, 0 with one PASS line.
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TRIP = os.path.normpath(os.path.join(HERE, "..", "trip"))
QUEUE = os.path.join(TRIP, "QUEUE.md")
CAP = 120_000
HEADER = "<!-- Moved word for word from _build/trip/QUEUE.md"
HEAD_RE = re.compile(r"^## (T-\d+)\b.*$", re.M)
LINE_RE = re.compile(r"^- `(QUEUE-archive-\d+\.md)`: (.+)$")

fails = []


def read(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8")


def headings(text):
    return [(m.group(1), m.group(0)) for m in HEAD_RE.finditer(text)]


size = os.path.getsize(QUEUE)
queue = read(QUEUE)
print(f"trip/QUEUE.md: {size} bytes (cap {CAP})")

# (a) size
if size >= CAP:
    fails.append(f"(a) trip/QUEUE.md is {size} bytes, not under {CAP}")

# Archive section of QUEUE.md
listed = {}
m = re.search(r"^## Archive\s*$(.*?)^---\s*$", queue, re.M | re.S)
if not m:
    fails.append("(b) QUEUE.md has no '## Archive' section before its '---' line")
else:
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line:
            continue
        lm = LINE_RE.match(line)
        if not lm:
            fails.append(f"(b) Archive line not understood: {line}")
            continue
        listed[lm.group(1)] = [t.strip() for t in lm.group(2).split(",") if t.strip()]

parts = sorted(
    (os.path.basename(p) for p in glob.glob(os.path.join(TRIP, "QUEUE-archive-*.md"))),
    key=lambda n: int(re.search(r"(\d+)", n).group(1)),
)
texts = {name: read(os.path.join(TRIP, name)) for name in parts}

# (b) every listed T-number is in the part named, and every part is listed
for name, tnums in listed.items():
    if name not in texts:
        fails.append(f"(b) Archive section names {name}, which does not exist")
        continue
    found = [t for t, _ in headings(texts[name])]
    for t in tnums:
        if t not in found:
            fails.append(f"(b) {t} is listed under {name} but has no '## {t}' heading there")
    for t in found:
        if t not in tnums:
            fails.append(f"(b) {name} holds {t}, which its Archive line does not list")
for name in parts:
    if name not in listed:
        fails.append(f"(b) {name} is not listed in QUEUE.md's Archive section")

# (c) every part starts with the header
for name, text in texts.items():
    if not text.startswith(HEADER):
        fails.append(f"(c) {name} does not start with the move header")

# (d) no T-number has a heading in more than one file
seen = {}
for name, text in [("QUEUE.md", queue)] + list(texts.items()):
    for t, _ in headings(text):
        seen.setdefault(t, []).append(name)
for t, where in seen.items():
    if len(where) > 1:
        fails.append(f"(d) {t} has a heading in more than one place: {', '.join(where)}")

# (e) nothing GATED is archived
for name, text in texts.items():
    for t, line in headings(text):
        if "GATED" in line:
            fails.append(f"(e) {t} in {name} has GATED in its heading")

if fails:
    for f in fails:
        print("FAIL", f)
    sys.exit(1)
print(f"PASS test_queue: QUEUE.md {size} bytes, {len(parts)} archive parts, {len(seen)} items, none GATED in an archive")
sys.exit(0)
