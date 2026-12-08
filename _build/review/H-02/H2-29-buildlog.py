"""CONSISTENCY. Built on 2027-02-04, work.html says "N things finished since Oct 5, 2026", but the 120-day cut that
day (Oct 7) has already dropped the Oct 6 line, so N doesn't match the lines shipped since the date it names
(the "since" date is the Monday of the oldest week, the cut falls mid-week). Runs in a scratch copy.
Exits 1 while the count disagrees with its own "since" date."""
import datetime, json, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import copy, board, work_text, fail, ok
f = copy()
rc, out = board(f, ["build"], "2027-02-04")
if rc != 0:
    fail("board.py build failed: " + out.strip()[-200:])
m = re.search(r"(\d+) things finished since ([A-Z][a-z]{2}) (\d+), (\d{4})", work_text(f))
if not m:
    ok("no count line on the page")
since = datetime.datetime.strptime(" ".join(m.groups()[1:]), "%b %d %Y").date()
st = json.loads((f / "_build/studio.json").read_text(encoding="utf-8"))
gated = {p["id"] for p in st["products"] if p.get("gate") is not None}
real = sum(1 for e in json.loads((f / "_build/shipped.json").read_text(encoding="utf-8"))["entries"]
           if e["project"] not in gated and datetime.date.fromisoformat(e["date"]) >= since)
if int(m.group(1)) != real:
    fail('on 2027-02-04 the page says "%s"; shipped.json has %d shown lines since then' % (m.group(0), real))
ok("the count matches its date")
