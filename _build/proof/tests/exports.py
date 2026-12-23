"""Checks the exports: DB2 unloads read through their LOAD statement, VSAM files read out of IDCAMS PRINT listings, and
two-byte text read through a code page. The files are made here from known rows by code that shares nothing with the engine.
The LOAD statements and listings follow IBM's manuals. None came off a real mainframe.
Usage: python3 exports.py [trials] [seed]"""
import json, random, struct, subprocess, sys, tempfile
from pathlib import Path
ENGINE = Path(__file__).resolve().parent.parent / "engine"
N, SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 40, int(sys.argv[2]) if len(sys.argv) > 2 else 1
rng = random.Random(SEED)
READ = r"""
const P=require(process.argv[1]+'/proof.js'),fs=require('fs'),z=require('zlib'),two=require(process.argv[1]+'/twobyte.json').two;
for(const k in two)P.setTwoByte(k,z.inflateRawSync(Buffer.from(two[k],'base64')));
console.log(JSON.stringify(JSON.parse(fs.readFileSync(0)).map((j)=>{try{const f=P.openFixed(new Uint8Array(fs.readFileSync(j.file)),P.parseLayout(j.layout),{encoding:j.enc});
return {how:f.how,enc:f.encoding,rows:Array.from({length:f.count},(_,r)=>Object.fromEntries(f.columns.map(c=>{const v=c.kind==='text'||c.kind==='written'?c.text(r):c.kind==='left'?c.why:c.read(r);return [c.name,v===P.NONE?null:v===P.BAD?'BAD':String(v)]})))}}catch(e){return {err:e.message+(e instanceof P.ProofError?'':e.stack)}}})));
"""
E = lambda s: s.encode("cp037")
def packed(v, n): s = str(abs(v)).zfill(2 * n - 1) + ("d" if v < 0 else "c"); return bytes.fromhex(s)
def iconv(s, cp): return subprocess.run(["iconv", "-f", "UTF-8", "-t", cp], input=s.encode(), capture_output=True, check=True).stdout
def hfp8(v):
    if not v: return bytes(8)
    s, v, e = (128 if v < 0 else 0), abs(v), 64
    while v >= 1: v /= 16; e += 1
    while v < 1 / 16: v *= 16; e -= 1
    return bytes([s | e]) + int(v * 16 ** 14).to_bytes(7, "big")
def listing(recs, form, cc, enc, said=True):
    out = [("1" if cc else "") + "IDCAMS  SYSTEM SERVICES                                           TIME: 02:00:00        12/23/26     PAGE      1", (" " if cc else ""), ("0" if cc else "") + "LISTING OF DATA SET -PROD.ACCT.KSDS"]
    c = " " if cc else ""
    for i, r in enumerate(recs):
        out.append(("0" if cc else "") + ("KEY OF RECORD - " + r[:8].hex().upper() if form != "RBA" else f"RBA OF RECORD - {i * len(r)}"))
        if form == "HEX": h = r.hex().upper(); out += [c + h[k:k + 120] for k in range(0, len(h), 120)]
        else:
            for k in range(0, len(r), 32):
                x = r[k:k + 32]; h = [x[q:q + 4].hex().upper() for q in range(0, len(x), 4)]
                chars = "".join(ch if ch.isprintable() and ord(ch) < 127 else "." for ch in x.decode("cp037"))
                out.append(c + f"{k:06X}  " + (" ".join(h[:4]) + "   " + " ".join(h[4:])).ljust(74) + f"  *{chars.ljust(32)}*")
        if i % 9 == 8: out += [("1" if cc else "") + "IDCAMS  SYSTEM SERVICES                                           TIME: 02:00:00        12/23/26     PAGE     " + str(i), c]
    if said: out.append(("0" if cc else "") + f"IDC0005I NUMBER OF RECORDS PROCESSED WAS {len(recs)}")
    if enc == "fixed": return b"".join(E(l.ljust(125)) for l in out)
    t = "\r\n".join(out) + "\r\n"; return t.encode() if enc == "pc" else E(t.replace("\r\n", "\x85"))
WORDS = {"IBM939": ["東京都", "山田太郎", "銀行口座", "カタカナ", "ひらがな"], "IBM930": ["大阪府", "支払済"], "IBM933": ["서울특별시", "은행계좌", "김철수"], "IBM935": ["北京市", "银行账户", "张伟"], "IBM937": ["台北市", "銀行帳戶", "陳小明"]}
jobs, wants, kinds = [], [], []
with tempfile.TemporaryDirectory() as d:
    def job(kind, layout, data, want, enc=None):
        f = Path(d) / str(len(jobs)); f.write_bytes(data); jobs.append(dict(file=str(f), layout=layout, enc=enc)); wants.append(want); kinds.append(kind)
    for t in range(N):
        # a DB2 unload, padded (one length) and not padded (each record its own length)
        pad = t % 2 == 0; cols, specs, at, types = [], [], 1, []
        for i in range(rng.randint(3, 9)):
            k = rng.choice(["CHAR", "VARCHAR", "SMALLINT", "INTEGER", "BIGINT", "DECIMAL", "DATE", "FLOAT"]); null = rng.random() < .4
            a, b = rng.randint(1, 12), 0
            if k == "DECIMAL": a = rng.randint(2, 18); b = rng.randint(0, min(4, a - 1))
            ln = {"CHAR": a, "VARCHAR": a + 2, "SMALLINT": 2, "INTEGER": 4, "BIGINT": 8, "DECIMAL": a // 2 + 1, "DATE": 10, "FLOAT": 8}[k]
            cols.append((f"COL_{i}", k, a, b, null, ln)); typ = {"CHAR": f"CHAR({a})", "VARCHAR": f"VARCHAR({a})", "DECIMAL": f"DECIMAL({a}, {b})", "DATE": "DATE"}.get(k, k)
            types.append(f'"COL_{i}" {typ}' + ("" if null else " NOT NULL"))
            say = {"CHAR": f"CHAR({a})", "VARCHAR": "VARCHAR", "DECIMAL": "DECIMAL PACKED" if t % 3 else f"DECIMAL({a}, {b})", "DATE": "DATE EXTERNAL(10)"}.get(k, k)
            if t % 4 == 0:  # the shape DSNTIAUL writes, with the null mark after the column
                specs.append(f"COL_{i} POSITION({at}{'' if k == 'VARCHAR' or t % 3 == 0 else f':{at + ln - 1}'}) {say}" + (f" NULLIF({at + ln})='?'" if null else "")); at += ln + null
            else:  # the shape UNLOAD writes, with a mark column in front
                if null: specs.append(f' DSN_NULL_IND_{i:05d} POSITION({at if pad else "*"}) CHAR(1)'); at += 1
                specs.append(f' "COL_{i}" POSITION({at if pad else "*"}{f":{at + ln - 1}" if pad and k != "VARCHAR" else ""}) {say}' + (f"\n   NULLIF(DSN_NULL_IND_{i:05d})=X'FF'" if null else "")); at += ln
        tiaul = t % 4 == 0; rows, want = [], []
        for _ in range(12):
            rec, w = b"", {}
            for n, k, a, b, null, ln in cols:
                gone = null and rng.random() < .3; v = None
                if k in ("CHAR", "VARCHAR"): v = "".join(rng.choice("ABCxyz 019") for _ in range(rng.randint(0, a))).rstrip(); x = E(v.ljust(a)) if k == "CHAR" else struct.pack(">H", len(v)) + E(v.ljust(a) if pad or tiaul else v)
                elif k == "DATE": v = f"20{rng.randint(10, 26)}-0{rng.randint(1, 9)}-1{rng.randint(0, 9)}"; x = E(v)
                elif k == "FLOAT": v = rng.randint(-10**8, 10**8) / 100; x = hfp8(v)
                elif k == "DECIMAL": v = rng.randint(-10**a + 1, 10**a - 1); x = packed(v, ln)
                else: h = 256 ** ln // 2; v = rng.randint(-h, h - 1); x = v.to_bytes(ln, "big", signed=True)
                if gone: v = None; x = bytes(ln) if k != "VARCHAR" or pad or tiaul else bytes(2)
                rec += (b"" if tiaul or not null else b"\xff" if gone else b"\0") + x + ((E("?") if gone else E(" ") if False else b"\0") if tiaul and null else b""); w[n] = v
            rows.append(rec); want.append(w)
        ddl = "" if t % 3 == 0 else "EXEC SQL DECLARE PROD.ACCT TABLE\n ( " + ",\n   ".join(types) + "\n ) END-EXEC.\n"
        if tiaul and t % 3: ddl = "CREATE TABLE PROD.ACCT (" + ", ".join(types) + ") IN DB.TS;\n"
        load = ("LOAD DATA LOG NO INDDN SYSREC00 INTO TABLE\n    PROD.ACCT\n   (\n   " if tiaul else 'LOAD DATA INDDN SYSREC   LOG NO  RESUME YES\n EBCDIC  CCSID(00037,00000,00000)\n INTO TABLE\n "PROD".\n "ACCT"\n WHEN(00001:00002) = X\'0003\'\n ( ') + ",\n ".join(specs) + "\n )\n"
        if not tiaul: load = load.replace("WHEN(00001:00002) = X'0003'\n ", "")
        same = len({len(r) for r in rows}) == 1
        data = b"".join(rows) if (pad or tiaul) and same else b"".join(struct.pack(">HH", len(r) + 4, 0) + r for r in rows)
        if not ddl and cols[-1][1] == "VARCHAR" and same and (pad or tiaul): want = "DECLARE or CREATE TABLE"  # nothing says how long the padding is, so it has to ask
        job("DB2 unload", ddl + load, data, want)
        # a VSAM listing
        n = rng.choice([20, 32, 33, 64, 90, 150]); recs = [E(f"{i:08d}") + packed(rng.randint(-10**8, 10**8), 5) + bytes(rng.randint(0, 255) for _ in range(n - 13)) for i in range(25)]
        lay = f"01 R.\n05 K PIC X(8).\n05 AMT PIC S9(7)V99 COMP-3.\n05 RAW PIC X({n - 13}).\n"
        want = [dict(K=r[:8].decode("cp037"), AMT=str(int(r[8:13].hex()[:-1]) * (-1 if r[12] & 15 == 13 else 1))) for r in recs]
        job("VSAM listing", lay, listing(recs, rng.choice(["DUMP", "HEX", "RBA"]), t % 2, ["pc", "ebcdic", "fixed"][t % 3]), want)
        # two-byte text, alone and mixed into ordinary text
        cp = rng.choice(list(WORDS)); lang = [w for w in WORDS[cp]]; data, want = b"", []
        for i in range(8):
            a, b = rng.choice(lang), rng.choice(lang); x = iconv(a, cp); assert x[0] == 14 and x[-1] == 15
            g = x[1:-1] + b"\x40\x40" * (8 - (len(x) - 2) // 2); mix = "NO 1 " + b + " END" if i % 2 else b; m = iconv(mix, cp).ljust(40, b"\x40"); u = a.encode("utf-16-be") + b"\0\x20" * (8 - len(a))
            data += E(f"{i:05d}") + g + m + u; want.append(dict(ID=str(i), G=a, M=mix, U=a))
        job("two-byte text", "01 R.\n05 ID PIC 9(5).\n05 G PIC G(8) USAGE DISPLAY-1.\n05 M PIC X(40).\n05 U PIC N(8) USAGE NATIONAL.\n", data, want, cp[3:])
    run = subprocess.run(["node", "-e", READ, str(ENGINE)], input=json.dumps(jobs), capture_output=True, text=True)
    if run.returncode: print(run.stderr[-900:]); raise SystemExit("engine stopped")
    tally, bad = {}, []
    for j, w, k, g in zip(jobs, wants, kinds, json.loads(run.stdout)):
        c = tally.setdefault(k, [0, 0]); c[0] += 1
        if isinstance(w, str): bad += [] if w in g.get("err", "") else [(k, "should have asked", g)]; continue
        if "err" in g or len(g["rows"]) != len(w): bad.append((k, g.get("err", "records"), j["layout"])); continue
        for a, b in zip(w, g["rows"]):
            for n, v in a.items():
                c[1] += 1; x = b.get(n, "no such field")
                if not ((x is None) if v is None else x not in (None, "BAD", "no such field") and abs(float(x) - v) <= abs(v) * 2 ** -52 if isinstance(v, float) else x == str(v)): bad.append((k, n, "want", v, "got", x, g["how"], j["layout"]))
for k, (f, v) in tally.items(): print(f"{k}: {f} files, {v} values")
print(len(bad), "wrong")
for b in bad[:4]: print(*b)
sys.exit(bool(bad))
