"""Checks the parts of a layout that move, against a real COBOL compiler: tables that change length, SYNC, floating point,
and spaces whose meaning changes from record to record. GnuCOBOL writes the files, the engine reads them back in every
framing a transfer leaves behind. SYNC is checked up to 9 digits: past that GnuCOBOL lines up on 8 bytes and IBM on 4. Nor is SYNC in a table's rows: IBM
puts the row's hidden bytes at its end and GnuCOBOL in front of its last field. The engine follows IBM's manual, whose
own example is in refuses.js. A changing table never shares a layout here with SYNC or REDEFINES: once a table slides,
GnuCOBOL 3.1 loses the hidden bytes and leaves a hole for every REDEFINES. Those pairs are checked byte by byte in refuses.js.
Usage: python3 shapes.py [how many layouts] [seed]"""
import json, random, struct, subprocess, sys, tempfile
from pathlib import Path
ENGINE = str(Path(__file__).resolve().parent.parent / "engine/proof.js")
N, SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 40, int(sys.argv[2]) if len(sys.argv) > 2 else 1
rng = random.Random(SEED)
READ = r"""
const P=require(process.argv[1]),fs=require('fs'),j=JSON.parse(fs.readFileSync(0)),l=P.parseLayout(j.layout);
const views={};for(const a of l.areas)views[a.id]=j.rule;
console.log(JSON.stringify(j.files.map((x)=>{try{const f=P.openFixed(new Uint8Array(fs.readFileSync(x.file)),l,{views});
if(l.areas.length&&x.codes){const a=l.areas[0],c=P.codes(new Uint8Array(fs.readFileSync(x.file)),l,a.id,j.rule.on);for(const e of c)if(!e.fits.includes(j.rule.map[e.code]))throw Error('codes: '+JSON.stringify(c));}
return {how:f.how,enc:f.encoding,float:f.float,rows:Array.from({length:f.count},(_,r)=>Object.fromEntries(f.columns.map(c=>{const v=c.read(r);return [c.name,v===P.NONE?null:v===P.BAD?'BAD':String(v)]})))}}catch(e){return {err:e.message}}})));
"""
def hfp(v, n):  # the textbook way: a fraction times a power of 16
    if not v: return bytes(n)
    s, v, e = (128 if v < 0 else 0), abs(v), 64
    while v >= 1: v /= 16; e += 1
    while v < 1 / 16: v *= 16; e -= 1
    return bytes([s | e]) + int(v * 16 ** (2 * (n - 1))).to_bytes(n - 1, "big")
class Gen:
    def __init__(s): s.lines, s.n, s.sync = [], 0, True
    def leaf(s, lvl, kinds):
        k = rng.choice(kinds); s.n += 1; name = f"{rng.choice(['AMT', 'CODE', 'QTY', 'NOTE'])}-{s.n}"; pad = " " * (lvl // 2)
        if k == "x": f = dict(k=k, n=rng.randint(1, 7)); d = f"PIC X({f['n']})"
        elif k in ("f4", "f8"): f = dict(k=k); d = "COMP-1" if k == "f4" else "COMP-2"
        else:
            f = dict(k=k, d=rng.randint(1, 9)); f["s"] = rng.randint(0, min(2, f["d"] - 1)); w = f["d"] - f["s"]
            d = f"PIC S9({w})" + (f"V9({f['s']})" if f["s"] else "") + {"z": "", "p": " COMP-3", "b": " COMP", "bs": " COMP SYNC"}[k]
        f["name"] = name; s.lines.append(f"       {pad}{lvl:02d}  {name} {d}."); return f
def value(f):
    if f["k"] == "x": return "".join(rng.choice("ABCDEXYZ0123") for _ in range(f["n"]))
    if f["k"] in ("f4", "f8"): return rng.choice([0, 1, -1, 123.45, 0.1, 99999.5, 0.0625, rng.randint(-99999, 99999) / 100])
    return rng.choice([0, 10 ** f["d"] - 1, rng.randint(0, 10 ** f["d"] - 1)]) * rng.choice([1, -1])
def lit(f, v):
    if f["k"] == "x": return f"'{v}'"
    if f["k"] in ("f4", "f8"): return repr(v)
    a = str(abs(v)).zfill(f["s"] + 1); return ("-" if v < 0 else "") + (a[:-f["s"]] + "." + a[-f["s"]:] if f["s"] else a)
checked, files, bad, hows, text = 0, 0, [], {}, []
for t in range(N):
    g, items = Gen(), []; L = g.lines; L.append("       01  REC.")
    L.append("           05  ITEM-ID PIC 9(5)."); L.append("           05  KIND PIC X.")
    u = [rng.choice(["PIC 99", "PIC 9(4) COMP", "PIC S9(3) COMP-3"]) for _ in "12"]
    L.append(f"           05  CNT-1 {u[0]}."); L.append(f"           05  CNT-2 {u[1]}.")
    flat, tail = ["x", "z", "p", "b", "f4", "f8"], None
    odd = rng.random() < .7; area = not odd and rng.random() < .8; sync = not odd and rng.random() < .8
    first = flat + (["bs"] * 6 if sync else [])
    for _ in range(rng.randint(1, 3)): items.append(("one", g.leaf(5, first)))
    if sync:  # a group with SYNC in it
        g.n += 1; L.append(f"           05  FIX-{g.n}."); items.extend(("one", f) for f in [g.leaf(10, flat if not q else first) for q in range(rng.randint(2, 4))])
    if area:
        L.append("           05  SPACE-A PIC X(12)."); L.append("           05  SPACE-B REDEFINES SPACE-A."); b = [g.leaf(10, ["p", "z"])]
        L.append("               10  FILLER PIC X(1)."); L.append("           05  SPACE-C REDEFINES SPACE-A."); c = [g.leaf(10, ["b"]), g.leaf(10, ["p"])]
        items.append(("area", b, c))
    moved = False
    if odd:
        for c in range(rng.randint(1, 2)):
            g.n += 1; top = rng.randint(2, 6); L.append(f"           05  TAB-{g.n} OCCURS {rng.randint(0, 1)} TO {top} TIMES"); L.append(f"               DEPENDING ON CNT-{c + 1}.")
            items.append(("tab", top, c, [g.leaf(10, flat) for _ in range(rng.randint(1, 3))])); moved = True
            if rng.random() < .7: items.append(("one", g.leaf(5, flat)))
    if not moved or rng.random() < .8: items.append(("one", g.leaf(5, ["x", "p"])))
    caps = [max([i[1] for i in items if i[0] == "tab" and i[2] == k] or [3]) for k in (0, 1)]
    prog = ["       IDENTIFICATION DIVISION.", "       PROGRAM-ID. O.", "       DATA DIVISION.", "       WORKING-STORAGE SECTION."] + L + ["       01 LN PIC 9(6).", "       PROCEDURE DIVISION."]
    want = []; R = 7; text.append(L)
    for r in range(R):
        cnt, kind, row = [rng.randint(0 if r else 1, x) for x in caps], rng.choice("ABC"), {}
        for q in range(2):  # OCCURS 1 TO n can't hold 0
            if any("OCCURS 1 TO" in x for x in L): cnt[q] = max(1, cnt[q])
        prog += ["           MOVE LOW-VALUES TO REC.", f"           MOVE {caps[0]} TO CNT-1.", f"           MOVE {caps[1]} TO CNT-2.", f"           MOVE {r + 1} TO ITEM-ID.", f"           MOVE '{kind}' TO KIND.", f"           MOVE {cnt[0]} TO CNT-1.", f"           MOVE {cnt[1]} TO CNT-2."]
        def put(f, ref):
            v = value(f); prog.extend([f"           MOVE {lit(f, v)}", f"             TO {ref}."]); row[ref] = v if f["k"] in ("f4", "f8") else str(v)
        for i in items:
            if i[0] == "one": put(i[1], i[1]["name"])
            elif i[0] == "tab":
                for k in range(1, i[1] + 1):
                    for f in i[3]:
                        ref = f"{f['name']}({k})"
                        if i[2] is None or k <= cnt[i[2]]: put(f, ref)
                        else: row[ref] = None
            else:
                for q, group in (("B", i[1]), ("C", i[2])):
                    for f in group:
                        if kind == q: put(f, f["name"])
                        else: row[f["name"]] = None
                if kind == "A": prog.append("           MOVE 'PLAIN WORDS' TO SPACE-A."); row["SPACE-A"] = "PLAIN WORDS"
                else: row["SPACE-A"] = None
        prog += ["           MOVE FUNCTION LENGTH(REC) TO LN.", "           DISPLAY 'LEN=' LN '=' REC '=END'."]; want.append(row)
    prog.append("           STOP RUN.")
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "o.cbl").write_text("\n".join(prog) + "\n")
        c = subprocess.run(["cobc", "-x", "-std=ibm", "-fodoslide", "-o", "o", "o.cbl"], cwd=d, capture_output=True, text=True)
        if c.returncode: print(c.stderr[:900]); print("\n".join(L)); raise SystemExit("COBOL would not compile")
        out, recs, p = subprocess.run(["./o"], cwd=d, capture_output=True).stdout, [], 0  # its exit code means nothing: GnuCOBOL returns leftovers here
        while p < len(out):
            assert out[p:p + 4] == b"LEN=", out[p:p + 20]; n = int(out[p + 4:p + 10]); recs.append(out[p + 11:p + 11 + n]); p += 11 + n + 5
        assert len(recs) == R
        rdw = b"".join(struct.pack(">HH", len(x) + 4, 0) + x for x in recs)
        plans = {"back to back": b"".join(recs), "rdw": rdw, "rdw without itself": b"".join(struct.pack(">HH", len(x), 0) + x for x in recs),
                 "blocks": b"".join(struct.pack(">HH", len(b) + 4, 0) + b for b in [b"".join(struct.pack(">HH", len(x) + 4, 0) + x for x in recs[i:i + 3]) for i in range(0, R, 3)]), "line ends": b"\n".join(recs) + b"\n"}
        todo = []
        for k, v in plans.items(): (d / k).write_bytes(v); todo.append(dict(file=str(d / k), codes=k == "rdw"))
        res = subprocess.run(["node", "-e", READ, ENGINE], input=json.dumps(dict(layout="\n".join(L) + "\n", files=todo, rule=dict(on="KIND", map=dict(A=0, B=1, C=2)))), capture_output=True, text=True)
        if res.returncode: print(res.stderr[-900:]); raise SystemExit("engine stopped")
        for k, got in zip(plans, json.loads(res.stdout)):
            files += 1
            if "err" in got: bad.append((t, k, got["err"])); continue
            hows[got["how"]] = hows.get(got["how"], 0) + 1
            if len(got["rows"]) != R: bad.append((t, k, "records", len(got["rows"]))); continue
            for r in range(R):
                for ref, v in want[r].items():
                    checked += 1; w = got["rows"][r].get(ref, "no such field")
                    ok = w is None if v is None else (w not in (None, "BAD", "no such field") and abs(float(w) - v) <= abs(v) * 1e-6) if isinstance(v, float) or isinstance(v, int) else w == v
                    if not ok: bad.append((t, k, r, ref, "want", v, "got", w, got["float"], next(x for x in L if ref.split("(")[0] in x).strip()))
if bad and "-v" in sys.argv: print("\n".join(text[bad[0][0]]))
print(f"{N} layouts in {files} files, {checked} field values checked, {len(bad)} wrong"); print(hows)
for b in bad[:10]: print(b)
# floating point as a mainframe stores it, made here from the definition
vals = [round(rng.randint(-10**7, 10**7) / 100, 2) for _ in range(200)] + [0, 1, -1, .1, 1e-5, 123456.0]
with tempfile.TemporaryDirectory() as d:
    todo = []
    for form, a, b in (("hfp", lambda v: hfp(v, 4), lambda v: hfp(v, 8)), ("be", lambda v: struct.pack(">f", v), lambda v: struct.pack(">d", v)), ("le", lambda v: struct.pack("<f", v), lambda v: struct.pack("<d", v))):
        f = Path(d) / form; f.write_bytes(b"".join(b"%05d" % i + a(v) + b(v) for i, v in enumerate(vals))); todo.append(dict(file=str(f)))
    res = json.loads(subprocess.run(["node", "-e", READ, ENGINE], input=json.dumps(dict(layout="01 R.\n05 I PIC X(5).\n05 S COMP-1.\n05 D COMP-2.\n", files=todo, rule={})), capture_output=True, text=True, check=True).stdout)
    off = 0
    for form, g in zip(("hfp", "be", "le"), res):
        if g.get("float") != form: off += 1; print("floating point read as", g.get("float"), g.get("err"), "and it was", form); continue
        for v, row in zip(vals, g["rows"]): off += abs(float(row["S"]) - v) > abs(v) * 2 ** -20 or abs(float(row["D"]) - v) > abs(v) * 2 ** -52
    print(f"floating point: {len(vals) * 6} values in three storage forms, {off} wrong")
sys.exit(bool(bad or off))
