"""would-you-sign-it.html (T-88): where its numbers come from.
Runs a made-up bank's month-end through the real COBOL and the real AI translation (run1),
and writes the numbers the page shows to night.json. Not part of the site's build.
Usage: python3 bank.py <path to a clone of cobol-behavioral-equivalence> <output folder>
The COBOL runs under GnuCOBOL on the ordinary copy of the file. No IBM mainframe was involved."""
import sys, json, math, random, shutil, tempfile
from decimal import Decimal as D
from pathlib import Path
R, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(R / "checker"))
from records import record, random_accounts, mainframe_format, RECORD_LENGTH as L
import check
T = Path(tempfile.mkdtemp())
check.build(["cobc", "-x", "-std=ibm", "-I", R/"cobol", "-o", T/"acct", R/"cobol/ACCTPROC.cbl"])
check.build_java(R/"run1", T/"r1")
# run1 with the one setting its author would change first: the character set its reports use
src = T/"run1_037"; shutil.copytree(R/"run1", src); codec = src/"CobolCodec.java"; text = codec.read_text(encoding="utf-8")
assert text.count('Charset.forName("ISO-8859-1")') == 1
codec.write_text(text.replace('Charset.forName("ISO-8859-1")', 'Charset.forName("IBM037")'), encoding="utf-8")
check.build_java(src, T/"r1_037")
cobol = lambda data: check.run([str(T/"acct")], data)
java = lambda data: check.run(["java", "-cp", str(T/"r1"), "legacybridge.demo.AcctProc"], data)

# (name, balance in cents, rate in hundred-thousandths, who they are in the story)
PEOPLE = [("IRENE OKAFOR", 6140000, 4100), ("WALT DEMPSEY", 21850000, 4250), ("LUPE ARREDONDO", 384216, 2500),
          ("TOMASZ BIELAK", 1290550, 3500), ("JUNE HATHAWAY", 47118, 1500)]
rng = random.Random(1987)
FIRST = "ANN BEN CARLA DEV ELLEN FRANK GRETA HUGO IDA JOEL KIM LEO MARTA NED OLGA PETE ROSE SAM TESS VIC".split()
LAST = "ABBOTT BURKE COLE DIAZ EASTON FOSS GREER HOLT IVES JENSEN KERR LOWE MOSS NOLAN ORTIZ PIKE QUINN REED STONE TRAN VANCE WEBB".split()
rows = []
for i in range(8412):
    num = f"{40010000 + i * 7:010d}"
    if i < len(PEOPLE):
        rows.append(record(num, "D", PEOPLE[i][1], PEOPLE[i][2], name=PEOPLE[i][0].encode()))
        continue
    name = f"{rng.choice(FIRST)} {rng.choice(LAST)}".encode()
    p = rng.random()
    if p < .26:
        rows.append(record(num, "L", int(math.exp(rng.gauss(14.3, .9))), rng.choice([5250, 6125, 6875, 7500]), name=name))
    elif p < .28:
        rows.append(record(num, "D", -rng.randint(500, 40000), 0, days=rng.randint(1, 40), name=name))
    else:
        rows.append(record(num, "D", min(25000000, int(math.exp(rng.gauss(13.0, 1.4)))), rng.choice([1500, 2500, 3500, 4100, 4250]), name=name))
pc = b"".join(rows); mf = mainframe_format(pc); n = len(rows)
(OUT/"tonight-pc.dat").write_bytes(pc); (OUT/"tonight-mainframe.dat").write_bytes(mf)
def unpack(b): h = b.hex(); v = int(h[:-1]); return D(-v if h[-1] == "d" else v) / 100
start = [unpack(pc[i*L+41:i*L+47]) for i in range(n)]
kind = [chr(pc[i*L+40]) for i in range(n)]
old, new = cobol(pc), java(mf)
fixed = check.run(["java", "-cp", str(T/"r1_037"), "legacybridge.demo.AcctProc"], mf)
fl = [x for x in fixed.output.decode("cp037").replace("\x85", "\n").split("\n") if "BAL=" in x]
ol, nl = old.output.decode("latin-1").rstrip("\n").split("\n"), new.output.decode("latin-1").rstrip("\n").split("\n")
bal = lambda ls: [D(x.split("BAL=")[1].strip()) for x in ls[:-1]]
ob, nb = bal(ol), bal(nl)
paid = [i for i in range(n) if ob[i] != start[i]]
assert all(kind[i] == "D" and ob[i] > start[i] for i in paid)
a2 = random_accounts(seed=2); c2, j2 = cobol(a2), java(a2)
a1 = random_accounts(); c1, j1 = cobol(a1), java(a1)
one = record(balance=20057, apr=3500); c3, j3 = cobol(one), java(one)
hx = lambda b: b.hex(" ").upper()
F = {"number": (0, 10), "name": (10, 22), "type": (40, 41), "balance": (41, 47), "rate": (47, 51)}
night = {
 "accounts": n, "deposits": kind.count("D"), "loans": kind.count("L"), "savers": len(paid),
 "old_interest": str(sum(ob[i]-start[i] for i in range(n))), "new_interest": str(sum(nb[i]-start[i] for i in range(n))),
 "new_savers_paid": sum(nb[i] != start[i] for i in range(n)),
 "old_exit": old.code, "new_exit": new.code, "new_error": new.error, "old_total": ol[-1], "new_total": nl[-1],
 "people": [{"name": PEOPLE[i][0], "before": str(start[i]), "old": str(ob[i]), "new": str(nb[i]), "rate": PEOPLE[i][2]/1000,
             "owed": str(ob[i]-start[i]), "old_line": ol[i], "new_line": nl[i]} for i in range(len(PEOPLE))],
 "fixed": {"exit": fixed.code, "accounts": len(fl), "first_line": fl[0], "paid": sum(D(x.split("BAL=")[1].strip()) != start[i] for i, x in enumerate(fl)),
           "numbers_clean": all(x.startswith(ol[i][:10]) for i, x in enumerate(fl))},
 "test_1": {"lines": len(c1.output.splitlines()), "same": c1.output == j1.output},
 "test_2": {"lines": len(c2.output.splitlines()), "same": c2.output == j2.output},
 "by_hand": {"start": "200.57", "rate": 3.5, "cobol": c3.output.decode("latin-1").split("\n")[0], "java": j3.output.decode("latin-1").split("\n")[0]},
 "bytes": {k: [hx(pc[a:b]), hx(mf[a:b])] for k, (a, b) in F.items()},
}
(OUT/"night.json").write_text(json.dumps(night, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(night, indent=1, ensure_ascii=False))
