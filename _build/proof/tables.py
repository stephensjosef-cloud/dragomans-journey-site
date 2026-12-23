"""Makes the mainframe character tables for Japanese, Korean and Chinese from the system's iconv (Linux, glibc).
Writes engine/twobyte.json: the one-byte half of each code page as text, the two-byte half packed (raw deflate, base64).
Run only to change the tables. The page build reads the file it wrote. Usage: python3 _build/proof/tables.py"""
import base64, ctypes, json, zlib
from pathlib import Path
c = ctypes.CDLL(None); c.iconv_open.restype = ctypes.c_void_p; c.iconv.restype = ctypes.c_size_t
c.iconv.argtypes = [ctypes.c_void_p] * 5
def opened(cp): return c.iconv_open(b"UTF-16BE", cp.encode())
def conv(cd, raw):
    a, b = ctypes.create_string_buffer(raw), ctypes.create_string_buffer(16)
    ip, op = ctypes.c_void_p(ctypes.addressof(a)), ctypes.c_void_p(ctypes.addressof(b)); il, ol = ctypes.c_size_t(len(raw)), ctypes.c_size_t(16)
    r = c.iconv(cd, ctypes.byref(ip), ctypes.byref(il), ctypes.byref(op), ctypes.byref(ol)); c.iconv(cd, None, None, None, None)
    return int.from_bytes(b.raw[:2], "big") if r != ctypes.c_size_t(-1).value and il.value == 0 and ol.value == 14 else 0
def pairs(cp):
    cd = opened(cp); return [conv(cd, bytes([14, h, l, 15])) for h in range(0x41, 0xff) for l in range(0x41, 0xff)]
out = {"one": {}, "two": {}}
for n in (930, 939, 933, 935, 937):
    cd = opened(f"IBM{n}"); out["one"][n] = "".join("%04x" % (0xfffd if i and not v else v) for i in range(256) for v in [conv(cd, bytes([i])) if i not in (14, 15) else i])
assert pairs("IBM930") == pairs("IBM939")
for lang, n in (("ja", 939), ("ko", 933), ("zh-Hans", 935), ("zh-Hant", 937)):
    t = [0 if 0xe000 <= v < 0xf900 else v for v in pairs(f"IBM{n}")]  # characters a company made up itself stay unknown
    z = zlib.compressobj(9, 8, -15); out["two"][lang] = base64.b64encode(z.compress(bytes(v >> 8 for v in t) + bytes(v & 255 for v in t)) + z.flush()).decode()
p = Path(__file__).resolve().parent / "engine/twobyte.json"; p.write_text(json.dumps(out)); print(p, p.stat().st_size, "bytes")
