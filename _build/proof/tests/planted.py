"""Plants known differences in made-up bank files, then checks the engine finds exactly those and nothing else.
Every expected number comes from the list of what was planted. Usage: python3 planted.py [trials] [seed]"""
import json, random, subprocess, sys, tempfile
from decimal import Decimal
from pathlib import Path
ENGINE = str(Path(__file__).resolve().parent.parent / "engine/proof.js")
trials, seed = int(sys.argv[1]) if len(sys.argv) > 1 else 60, int(sys.argv[2]) if len(sys.argv) > 2 else 1
OLD = """       01  NIGHT-REC.
           05  ACCT-NO        PIC X(10).
           05  HOLDER         PIC X(20).
           05  BAL            PIC S9(9)V99 COMP-3.
           05  FEE            PIC S9(5)V99.
           05  DAYS-OVER      PIC S9(4) COMP.
           05  LAST-DATE      PIC 9(8).
"""
NEW = """       01  NEW-REC.
           05  FEE            PIC S9(5)V99 SIGN TRAILING SEPARATE.
           05  ACCT-NO        PIC X(10).
           05  LAST-DATE      PIC 9(8).
           05  BAL            PIC -(9)9.99.
           05  DAYS-OVER      PIC S9(4) SIGN LEADING SEPARATE.
           05  HOLDER         PIC X(20).
"""
def packed(n, size): return bytes.fromhex(str(abs(n)).zfill(size * 2 - 1) + ("d" if n < 0 else "c"))
def zoned(n, w): s = str(abs(n)).zfill(w); return bytes([0xF0 | int(c) for c in s[:-1]] + [(0xD0 if n < 0 else 0xC0) | int(s[-1])])
def e(s, w): return s.ljust(w).encode("cp037")
def old_bytes(r): return e(r["ACCT-NO"], 10) + e(r["HOLDER"], 20) + (r.get("raw") or packed(r["BAL"], 6)) + zoned(r["FEE"], 7) + r["DAYS-OVER"].to_bytes(2, "big", signed=True) + e(str(r["LAST-DATE"]), 8)
def money(n): s = str(abs(n)).zfill(3); return ("-" if n < 0 else "") + s[:-2] + "." + s[-2:]
def new_fixed(r):
    s = lambda n, w: str(abs(n)).zfill(w)
    sg = lambda n: "-" if n < 0 else "+"
    return (s(r["FEE"], 7) + sg(r["FEE"]) + r["ACCT-NO"].ljust(10) + str(r["LAST-DATE"]) + ("?" * 13 if r.get("raw") else money(r["BAL"]).rjust(13)) + sg(r["DAYS-OVER"]) + s(r["DAYS-OVER"], 4) + r["HOLDER"].ljust(20)).encode()
def new_csv(r, rng):
    m = lambda n: rng.choice([money(n), f"{Decimal(n)/100:,.2f}", f"{Decimal(n)/100:.4f}"] + ([f"({money(-n)})"] if n < 0 else []))
    q = lambda s: '"' + s.replace('"', '""') + '"'
    d = str(r["LAST-DATE"])
    return ",".join([q(r["HOLDER"]), r["ACCT-NO"], "n/a" if r.get("raw") else q(m(r["BAL"])), q(m(r["FEE"])), str(r["DAYS-OVER"]), rng.choice([d, f"{d[:4]}-{d[4:6]}-{d[6:]}"])]).encode()
jobs, expects = [], []
tmp = tempfile.TemporaryDirectory(); T = Path(tmp.name)
for t in range(trials):
    rng = random.Random(seed * 1000 + t); n = rng.choice([1, 2, 50, 400, 1500])
    old = [{"ACCT-NO": f"{4000000 + i * 7:010d}", "HOLDER": rng.choice(["ANN BURKE", "O'HARA, PAT", "JOSE \"PEPE\" DIAZ", "KIM & SON"]) + str(i % 90), "BAL": rng.choice([0, -1, 1, rng.randint(-10**6, 10**11 - 10)]),
            "FEE": rng.randint(-9999, 9999999), "DAYS-OVER": rng.randint(-9999, 9999), "LAST-DATE": 20260101 + rng.randint(0, 27)} for i in range(n)]
    fmt = rng.choice(["same", "fixed", "lines", "csv"])
    new = [dict(r) for r in old]
    want = dict(changed=0, missing=0, extra=0, unread=0, fields={k: dict(changed=0, high=0, low=0) for k in ("HOLDER", "BAL", "FEE", "DAYS-OVER", "LAST-DATE")}, first=None)
    hit = rng.sample(range(n), rng.randint(0, min(n - 1, 40))) if n > 1 else []; dead = set(); extra = []; firsts = []
    for i in hit:
        k = rng.choice(["cent", "fee", "name", "days", "date", "sign", "drop", "twice", "junk", "two"]); r = new[i]; f = want["fields"]
        def num(name, v):
            d = v - old[i][name]
            if not d: return False
            r[name] = v; f[name]["changed"] += 1; f[name]["high" if d > 0 else "low"] += abs(d); return True
        ok = True
        if k == "cent": ok = num("BAL", r["BAL"] + rng.choice([-1, 1]))
        elif k == "sign": ok = num("BAL", -r["BAL"])
        elif k == "fee": ok = num("FEE", rng.randint(-9999, 9999999))
        elif k == "days": ok = num("DAYS-OVER", rng.randint(-9999, 9999))
        elif k == "date": ok = num("LAST-DATE", r["LAST-DATE"] + 100)
        elif k == "two": a, b = num("BAL", r["BAL"] // 2 - 7), num("FEE", 0); ok = a or b
        elif k == "name": r["HOLDER"] = r["HOLDER"].lower(); f["HOLDER"]["changed"] += 1
        elif k == "drop": dead.add(i); want["missing"] += 1; firsts.append(i); continue
        elif k == "twice": extra.append(dict(r)); want["extra"] += 1; continue
        elif k == "junk": r["raw"] = b"\x40" * 6; want["unread"] += 1
        if ok: want["changed"] += 1; firsts.append(i)
    rows = [r for i, r in enumerate(new) if i not in dead]
    want["totals"] = [sum(r["BAL"] for r in old), sum(r["BAL"] for r in rows + extra if not r.get("raw"))]
    want["first"] = min(firsts) if firsts else None
    if rng.random() < .3: rng.shuffle(rows)
    rows += extra
    if fmt == "same": body = b"".join(map(old_bytes, rows))
    elif fmt == "fixed": body = b"".join(map(new_fixed, rows))
    elif fmt == "lines": body = b"\r\n".join(new_fixed(r).rstrip() for r in rows) + b"\r\n"
    else: body = b"\xef\xbb\xbfHolder,Acct_No,Bal,FEE,days_over,Last Date\n" + b"\n".join(new_csv(r, rng) for r in rows) + b"\n"
    (T / f"{t}.old").write_bytes(b"".join(map(old_bytes, old))); (T / f"{t}.new").write_bytes(body)
    jobs.append(dict(old=str(T / f"{t}.old"), new=str(T / f"{t}.new"), fmt=fmt)); expects.append(want)
JS = r"""
const P=require(process.argv[1]),fs=require('fs'),j=JSON.parse(fs.readFileSync(0));
console.log(JSON.stringify(j.jobs.map(x=>{const b=f=>new Uint8Array(fs.readFileSync(f));
 const L=P.parseLayout(j.OLD),o=P.openFixed(b(x.old),L),n=x.fmt==='csv'?P.openTable(b(x.new)):P.openFixed(b(x.new),P.parseLayout(x.fmt==='same'?j.OLD:j.NEW));
 let r;try{r=P.compare(o,n)}catch(e){return {error:e.message}}
 const f={};let tot;for(const s of r.stats)if(!s.key){f[s.name]={changed:s.changed,high:Number(s.high),low:Number(s.low),scale:s.scale};if(s.name==='BAL'){const k=10n**BigInt(s.scale-2);tot=[Number(s.totalOld/k),Number(s.totalNew/k)];f.BAL.high/=Number(k);f.BAL.low/=Number(k)}}
 for(const s of r.stats)if(s.number&&!s.key&&!s.unreadNew&&s.totalOld-s.missing-s.low+s.high+s.extra!==s.totalNew)throw Error('totals do not tie out: '+s.name);
 if(f.FEE.scale>2){f.FEE.high/=100;f.FEE.low/=100}
 return {key:r.key,verdict:r.verdict,changed:r.changed,missing:r.missing,extra:r.extra,unread:r.unread,fields:f,totals:tot,first:(r.findings.find(z=>z.o>=0)||{o:null}).o,left:r.leftOut.length}})));
"""
out = json.loads(subprocess.run(["node", "-e", JS, ENGINE], input=json.dumps(dict(jobs=jobs, OLD=OLD, NEW=NEW)), capture_output=True, text=True, check=True).stdout)
wrong = planted = 0; count = {}
for t, (g, w, j) in enumerate(zip(out, expects, jobs)):
    count[j["fmt"]] = count.get(j["fmt"], 0) + 1; planted += w["changed"] + w["missing"] + w["extra"]
    if "error" in g: print(t, j["fmt"], g); wrong += 1; continue
    for f in g["fields"].values(): f.pop("scale")
    verdict = "differs" if w["changed"] + w["missing"] + w["extra"] else "match"
    same = all(g[k] == w[k] for k in ("changed", "missing", "extra", "unread", "fields", "totals", "first")) and g["verdict"] == verdict and g["key"] == ["ACCT-NO"]
    if not same: wrong += 1; print(t, j["fmt"], "\n got ", g, "\n want", w) if wrong < 4 else None
print(f"{trials} pairs of files {count}, {planted} planted differences, {wrong} pairs read wrong")
sys.exit(bool(wrong))
