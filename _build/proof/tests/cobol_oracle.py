"""Checks the engine's layout reader and number reader against a real COBOL compiler.
Makes random record layouts, has GnuCOBOL write files from them and print what each field holds,
then asks the engine to read the same files. Runs each file as written and in EBCDIC.
Usage: python3 cobol_oracle.py [how many layouts] [seed]"""
import json, random, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
N, SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 60, int(sys.argv[2]) if len(sys.argv) > 2 else 1
rng = random.Random(SEED)
READ = r"""
const P=require(process.argv[1]),fs=require('fs');
const j=JSON.parse(fs.readFileSync(0));const l=P.parseLayout(j.layout);
l.areas.forEach((a,i)=>a.view=j.views[a.name]??a.view);
const f=P.openFixed(new Uint8Array(fs.readFileSync(j.file)),l,{encoding:j.enc});
console.log(JSON.stringify({length:l.length,guess:P.openFixed(new Uint8Array(fs.readFileSync(j.file)),l).encoding,rows:Array.from({length:f.count},(_,r)=>f.columns.map(c=>{const v=c.read(r);return [c.name,v===P.BAD?'BAD':String(v),c.where(r).byte-r*l.length,c.where(r).len]}))}));
"""
def field(i, level):
    kind = rng.choice(["x", "zoned", "zoned", "packed", "packed", "binary", "edited"])
    name = f"{rng.choice(['ACCT','VALUE-DT','COMPANY','BAL','SYNC-ID','PIC-NO'])}-{i}"
    if kind == "x":
        n = rng.randint(1, 14)
        return dict(name=name, kind="x", n=n, pic=rng.choice([f"X({n})", "X" * n]), use="")
    if kind == "edited":
        return dict(name=name, kind="edited", d=9, s=2, signed=True, pic=rng.choice(["-(7)9.99", "Z,ZZZ,ZZ9.99-", "$$,$$$,$$9.99CR", "+ZZZZZZ9.99"]), use="")
    d = rng.randint(1, 18); s = rng.randint(0, min(d, 6)); signed = rng.random() < .7
    whole = d - s
    p = ("S" if signed else "") + (f"9({whole})" if whole else "") + ("V" + rng.choice([f"9({s})", "9" * s]) if s else "")
    use = {"zoned": rng.choice(["", " DISPLAY", " USAGE IS DISPLAY"]), "packed": rng.choice([" COMP-3", " PACKED-DECIMAL", " USAGE IS COMP-3", " COMPUTATIONAL-3"]),
           "binary": rng.choice([" COMP", " BINARY", " COMP-4", " USAGE COMPUTATIONAL"])}[kind]
    if kind == "zoned" and signed: use += rng.choice(["", " SIGN LEADING", " SIGN IS TRAILING SEPARATE CHARACTER", " SIGN LEADING SEPARATE"])
    if rng.random() < .2: use += "\n                 VALUE ZERO"
    return dict(name=name, kind=kind, d=d, s=s, signed=signed, pic=p, use=use)
checked = 0; bad = []
for t in range(N):
    fields, lines, i, order = [], ["       01  TEST-REC."], 0, []
    lines.append("000100*    A COMMENT WITH A PERIOD. AND 'QUOTES")
    groups = rng.randint(2, 5)
    for g in range(groups):
        occ = rng.choice([0, 0, 0, 2, 3])
        redef = g and rng.random() < .25
        lines.append(f"           05  GRP-{g}{f' OCCURS {occ} TIMES' if occ else ''}.")
        for _ in range(rng.randint(1, 4)):
            f = field(i, 10); i += 1
            if rng.random() < .15:
                lines.append(f"               10  FILLER   PIC X({rng.randint(1,5)}).")
            c2 = "" if rng.random() < .8 else " " * 3
            lines.append(f"               10  {f['name']}  PIC{c2 or ' '}{f['pic']}"); lines.append(f"                 {f['use'].strip()}." if f['use'] else "                 .")
            for k in range(1, (occ or 1) + 1):
                fields.append((f, f"{f['name']}({k})" if occ else f["name"], g))
    copy = "\n".join(lines) + "\n"
    R = 4; prog = ["       IDENTIFICATION DIVISION.", "       PROGRAM-ID. ORACLE.", "       ENVIRONMENT DIVISION.", "       INPUT-OUTPUT SECTION.", "       FILE-CONTROL.",
        "           SELECT F ASSIGN TO 'OUT.DAT'", "               ORGANIZATION IS SEQUENTIAL.", "       DATA DIVISION.", "       FILE SECTION.", "       FD  F.", copy.rstrip("\n"),
        "       WORKING-STORAGE SECTION.", "       01  N  PIC 9(9).", "       PROCEDURE DIVISION.", "           OPEN OUTPUT F."]
    want = []
    for r in range(R):
        prog.append("           MOVE SPACES TO TEST-REC.")
        row = []
        for f, ref, g in fields:
            if f["kind"] == "x":
                v = "".join(rng.choice("ABCXYZ abc0189-.&") for _ in range(f["n"])).rstrip() or "Q"
                prog += [f"           MOVE", f"             '{v}'", f"             TO {ref}."]; row.append((ref, v))
            else:
                m = 10 ** f["d"] - 1
                n = rng.choice([0, 1, m, rng.randint(0, m), rng.randint(0, min(m, 99999))])
                if f["signed"] and rng.random() < .5: n = -n
                a = str(abs(n)).zfill(f["s"] + 1); lit = ("-" if n < 0 else "") + (a[:-f["s"]] + "." + a[-f["s"]:] if f["s"] else a)
                prog += ["           MOVE", f"             {lit}", f"             TO {ref}."]
                if f["kind"] == "edited":  # what the picture can hold: 7 whole digits
                    n = (abs(n) % 10**9) * (-1 if n < 0 else 1)
                    if "$" in f["pic"]: n = (abs(n) % 10**9) * (-1 if n < 0 else 1)
                    if f["pic"].startswith("-("): n = (abs(n) % 10**9) * (-1 if n < 0 else 1)
                row.append((ref, str(n)))
        prog.append("           WRITE TEST-REC."); want.append(row)
    prog += ["           MOVE LENGTH OF TEST-REC TO N.", "           DISPLAY N.", "           CLOSE F.", "           STOP RUN."]
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "o.cbl").write_text("\n".join(prog) + "\n")
        c = subprocess.run(["cobc", "-x", "-std=ibm", "-o", "o", "o.cbl"], cwd=d, capture_output=True, text=True)
        if c.returncode: print(c.stderr[:800]); print(copy); raise SystemExit("COBOL would not compile")
        n = int(subprocess.run(["./o"], cwd=d, capture_output=True, text=True, check=True).stdout.strip()[:9])
        pc = (d / "OUT.DAT").read_bytes()
        for enc in ("ascii", "037"):
            data = bytearray(pc)
            if enc == "037":  # change the text and the digits, leave packed and binary bytes alone, as a mainframe stores them
                probe = json.loads(subprocess.run(["node", "-e", READ, str(HERE.parent / "engine/proof.js")], input=json.dumps(dict(layout=copy, file=str(d / "OUT.DAT"), enc="ascii", views={})), capture_output=True, text=True, check=True).stdout)
                kinds = {ref: f for f, ref, g in fields}; mask = bytearray(b"\1" * n)
                for name, _, off, ln in probe["rows"][0]:
                    if kinds[name]["kind"] in ("packed", "binary"): mask[off:off + ln] = b"\0" * ln
                for p in range(len(data)):
                    if not mask[p % n]: continue
                    b = pc[p]
                    data[p] = 0xD0 | (b & 15) if 0x70 <= b <= 0x79 else bytes([b]).decode("latin-1").encode("cp037")[0]
                for name, _, off, ln in probe["rows"][0]:  # plus signs: a mainframe marks them C on the digit that carries the sign
                    f = kinds[name]
                    if f["kind"] == "zoned" and f["signed"] and "SEPARATE" not in f["use"]:
                        at = off if "LEADING" in f["use"] else off + ln - 1
                        for r in range(R):
                            q = r * n + at
                            if data[q] >> 4 == 15: data[q] = 0xC0 | (data[q] & 15)
            (d / "use.dat").write_bytes(data)
            out = subprocess.run(["node", "-e", READ, str(HERE.parent / "engine/proof.js")], input=json.dumps(dict(layout=copy, file=str(d / "use.dat"), enc=enc, views={})), capture_output=True, text=True)
            if out.returncode: print(out.stderr[-600:]); print(copy); raise SystemExit("engine stopped")
            got = json.loads(out.stdout)
            if got["length"] != n: bad.append((t, "length", got["length"], n))
            for r in range(R):
                g = {x[0]: x[1] for x in got["rows"][r]}
                for ref, v in want[r]:
                    checked += 1
                    if g.get(ref) != v: bad.append((t, enc, r, ref, next(f["pic"] + f["use"] for f, x, _ in fields if x == ref), "want", v, "got", g.get(ref)))
print(f"{N} layouts, {checked} field values checked, {len(bad)} wrong")
for b in bad[:12]: print(b)
sys.exit(bool(bad))
