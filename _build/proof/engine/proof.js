// The Proof Machine's engine: reads a COBOL layout, decodes two files, and compares them record by record.
// No libraries. Runs the same in a browser and in Node. All amounts are whole-number (BigInt) arithmetic.
(function (root) {
'use strict';

class ProofError extends Error {}
const fail = (msg) => { throw new ProofError(msg); };

/* ---------- character sets ---------- */
// Code page 037, one 4-digit Unicode value per byte. The other pages are listed as differences from it.
const CP037 = '0000000100020003009c00090086007f0097008d008e000b000c000d000e000f0010001100120013009d000a00080087001800190092008f001c001d001e001f00800081008200830084000a0017001b00880089008a008b008c0005000600070090009100160093009400950096000400980099009a009b00140015009e001a002000a000e200e400e000e100e300e500e700f100a2002e003c0028002b007c002600e900ea00eb00e800ed00ee00ef00ec00df00210024002a0029003b00ac002d002f00c200c400c000c100c300c500c700d100a6002c0025005f003e003f00f800c900ca00cb00c800cd00ce00cf00cc0060003a002300400027003d002200d800610062006300640065006600670068006900ab00bb00f000fd00fe00b100b0006a006b006c006d006e006f00700071007200aa00ba00e600b800c600a400b5007e0073007400750076007700780079007a00a100bf00d000dd00de00ae005e00a300a500b700a900a700b600bc00bd00be005b005d00af00a800b400d7007b00410042004300440045004600470048004900ad00f400f600f200f300f5007d004a004b004c004d004e004f00500051005200b900fb00fc00f900fa00ff005c00f70053005400550056005700580059005a00b200d400d600d200d300d5003000310032003300340035003600370038003900b300db00dc00d900da009f';
const CP_DIFF = {"1047": {"37": 133, "95": 94, "173": 91, "176": 172, "186": 221, "187": 168, "189": 93}, "500": {"74": 91, "79": 33, "90": 93, "95": 94, "176": 162, "186": 172, "187": 124}, "1140": {"159": 8364}};
const TABLES = {};
function table(enc) {
  if (TABLES[enc]) return TABLES[enc];
  const t = new Array(256);
  if (enc === 'ascii') for (let i = 0; i < 256; i++) t[i] = String.fromCharCode(i);
  else {
    if (enc !== '037' && !CP_DIFF[enc]) fail('Unknown character set: ' + enc);
    for (let i = 0; i < 256; i++) t[i] = String.fromCharCode(parseInt(CP037.substr(i * 4, 4), 16));
    if (enc !== '037') for (const k in CP_DIFF[enc]) t[k] = String.fromCharCode(CP_DIFF[enc][k]);
  }
  return (TABLES[enc] = t);
}

/* ---------- copybook ---------- */
function statements(text) {
  const lines = text.replace(/\r\n?/g, '\n').split('\n').map((l) => l.replace(/\t/g, '    '));
  const used = lines.filter((l) => l.trim());
  if (!used.length) fail('The layout is empty.');
  // Punched-card format: columns 1 to 6 are a sequence number, 7 is a marker, 73 on is ignored.
  const first = used.find((l) => l[6] !== '*' && l[6] !== '/');
  const fixed = !!first && used.every((l) => l.length < 7 || ' *-/dD'.includes(l[6])) && /^\s*\d\d?\s/.test(first.slice(7));
  let out = '';
  for (const raw of lines) {
    let l = raw;
    if (fixed) {
      if (l[6] === '*' || l[6] === '/') continue;
      const cont = l[6] === '-';
      l = l.slice(7, 72);
      if (cont) { out = out.replace(/\s+$/, '') + l.trim().replace(/^["']/, ''); continue; }
    } else if (/^\s*[*\/]/.test(l)) continue;
    // a "*>" comment, unless it sits inside a quoted value
    let q = null;
    for (let i = 0; i < l.length; i++) {
      if (q) { if (l[i] === q) q = null; } else if (l[i] === '"' || l[i] === "'") q = l[i];
      else if (l[i] === '*' && l[i + 1] === '>') { l = l.slice(0, i); break; }
    }
    out += '\n' + l;
  }
  const list = []; let cur = '', q = null;
  for (let i = 0; i < out.length; i++) {
    const c = out[i];
    if (q) { cur += c; if (c === q) q = null; continue; }
    if (c === '"' || c === "'") { q = c; cur += c; continue; }
    if (c === '.' && (i + 1 === out.length || /\s/.test(out[i + 1]))) { if (cur.trim()) list.push(cur.trim()); cur = ''; continue; }
    cur += c;
  }
  if (cur.trim()) fail('The layout stops in the middle of a line. The last piece has no period after it: "' + cur.trim().slice(0, 40) + '"');
  return list;
}

function picture(pic, name) {
  const s = pic.toUpperCase().replace(/(CR|DB|[A-Z0-9$,.+\-*\/])\((\d+)\)/g, (_, c, n) => {
    if (+n > 100000) fail(name + ': the picture is too long.');
    return c.repeat(+n);
  });
  if (/[()]/.test(s)) fail(name + ': I can’t read the picture ' + pic + '.');
  if (/^[XA9B0\/]+$/.test(s) && /[XA]/.test(s)) return { kind: 'text', len: s.length };
  if (/^[NG]+$/.test(s)) return { kind: 'left', len: s.length * 2, why: 'two-byte characters' };
  if (/^S?[9V]+$/.test(s) && /9/.test(s) && (s.match(/V/g) || []).length < 2) {
    const v = s.indexOf('V'), digits = (s.match(/9/g) || []).length;
    return { kind: 'number', digits, scale: v < 0 ? 0 : s.length - v - 1, signed: s[0] === 'S' };
  }
  if (/^S?[9VP]+$/.test(s)) return { kind: 'left', digits: (s.match(/9/g) || []).length, why: 'a P in its picture' };
  if (/^[Z9*$,.+\-B0\/VCRD]+$/.test(s)) {
    const len = s.replace(/V/g, '').length, pt = Math.max(s.lastIndexOf('.'), s.indexOf('V'));
    const scale = pt < 0 ? 0 : (s.slice(pt + 1).replace(/(CR|DB|[+\-])$/, '').match(/[Z9*$+\-]/g) || []).length;
    if (s.includes('V') || /[B0\/]/.test(s)) return { kind: 'left', len, why: 'an edited picture I can’t read (' + pic + ')' };
    return { kind: 'edited', len, scale };
  }
  fail(name + ': I can’t read the picture ' + pic + '.');
}

const USAGE = [
  [/\b(?:COMP|COMPUTATIONAL)-3\b|\bPACKED-DECIMAL\b/, 'packed'],
  [/\b(?:COMP|COMPUTATIONAL)-1\b/, 'float4'], [/\b(?:COMP|COMPUTATIONAL)-2\b/, 'float8'],
  [/\b(?:COMP|COMPUTATIONAL)-(?:6|X|N)\b/, 'refuse'],
  [/\b(?:COMP|COMPUTATIONAL)(?:-[45])?(?![-\w])|\bBINARY(?![-\w])/, 'binary'],
  [/\b(?:POINTER|INDEX|OBJECT|PROCEDURE-POINTER|FUNCTION-POINTER)(?![-\w])/, 'refuse'],
  [/\b(?:DISPLAY-1|NATIONAL|UTF-8)(?![-\w])/, 'refuse'], [/\bDISPLAY(?![-\w])/, 'display'],
];

function parseLayout(text) {
  const items = [];
  for (const st of statements(text)) {
    let s = st.replace(/\s+/g, ' ');
    if (/^COPY\b/i.test(s)) fail('This layout pulls in another one ("' + s.slice(0, 40) + '"). Paste that one in where the COPY line is.');
    if (/^(EXEC|SELECT|FD|SD|WORKING|FILE|DATA|LINKAGE|LOCAL)\b/i.test(s)) fail('This has program code in it ("' + s.slice(0, 30) + '"). Paste only the record layout, starting at its 01 line.');
    let m = /^(\d{1,2})(?: |$)/.exec(s);
    if (!m) fail('I expected a level number, like 05, at "' + s.slice(0, 40) + '"');
    const level = +m[1];
    if (level === 88 || level === 66) continue;
    if (!((level >= 1 && level <= 49) || level === 77)) fail('Level ' + m[1] + ' isn’t a COBOL level number.');
    s = s.slice(m[0].length);
    const vi = s.search(/(?<![-\w:])VALUES?(?![-\w:])/i); // the starting value never changes the shape of the record
    let rest = s;
    if (vi >= 0) {
      const before = s.slice(0, vi), after = s.slice(vi).replace(/^VALUES?( IS)?\s+(ALL\s+)?("[^"]*"|'[^']*'|\S+)/i, '');
      rest = before + ' ' + after;
    }
    let name = 'FILLER';
    m = /^([:A-Z0-9][:\w-]*)/i.exec(rest);
    if (m && !/^(PIC|PICTURE|REDEFINES|OCCURS|USAGE|COMP(UTATIONAL)?(-[1-6X])?|BINARY|PACKED-DECIMAL|DISPLAY|SIGN|SYNC(HRONIZED)?|JUST(IFIED)?|BLANK)$/i.test(m[1])) { name = m[1].toUpperCase(); rest = rest.slice(m[0].length); }
    const U = ' ' + rest.toUpperCase() + ' ';
    const it = { level, name, children: [] };
    if (/ SYNC(HRONIZED)? /.test(U)) fail(name + ': the layout uses SYNC, which adds hidden bytes. I can’t read that yet.');
    if (/ DEPENDING /.test(U)) fail(name + ': this record changes length (OCCURS DEPENDING ON). I can only read records that are all the same length.');
    if ((m = / REDEFINES ([:\w-]+)/.exec(U))) it.redefines = m[1];
    if ((m = / OCCURS (\d+)( TO )?/.exec(U))) { if (m[2]) fail(name + ': this record changes length. I can only read records that are all the same length.'); it.occurs = +m[1]; if (!it.occurs) fail(name + ': OCCURS 0 isn’t valid.'); }
    else if (/ OCCURS /.test(U)) fail(name + ': I can’t read its OCCURS.');
    if ((m = / PIC(?:TURE)?(?: IS)? (\S+)/.exec(U))) it.pic = m[1];
    else if (/ PIC(TURE)? /.test(U)) fail(name + ': the picture is missing.');
    const noPic = U.replace(/ PIC(?:TURE)?(?: IS)? \S+/, ' ').replace(/ REDEFINES \S+/, ' ').replace(/ INDEXED (BY )?\S+/, ' ').replace(/ (ASCENDING|DESCENDING) (KEY )?(IS )?\S+/, ' ');
    for (const [rx, u] of USAGE) if (rx.test(noPic)) { it.usage = u; break; }
    if (it.usage === 'refuse') fail(name + ': I can’t read that kind of field (' + noPic.trim().slice(0, 40) + ').');
    if ((m = / (LEADING|TRAILING)( SEPARATE)?/.exec(noPic))) it.sign = (m[1] === 'LEADING' ? 'lead' : 'trail') + (m[2] ? 'sep' : '');
    it.blank = / BLANK /.test(noPic);
    items.push(it);
  }
  const roots = [], stack = [];
  for (const it of items) {
    if (it.level === 77) fail('Level 77 lines are single fields, not part of a record. Take them out.');
    while (stack.length && stack[stack.length - 1].level >= it.level) stack.pop();
    if (stack.length) {
      const p = stack[stack.length - 1];
      if (p.pic) fail(p.name + ' has a picture and also has ' + it.name + ' under it. Check the level numbers.');
      p.children.push(it);
    } else roots.push(it);
    stack.push(it);
  }
  let rootList = roots;
  if (roots.filter((r) => r.level === 1).length > 1) fail('There are ' + roots.length + ' records here (' + roots.map((r) => r.name).slice(0, 4).join(', ') + '). Paste one record at a time.');
  if (roots.length && roots[0].level === 1 && roots.length > 1) fail('I found a line outside the 01 record: ' + roots[1].name + '.');
  const fields = [], areas = [];

  // Give every item its size, then walk again to give every field its place.
  function size(it, usage, sign) {
    it.u = it.usage || usage; it.s = it.sign || sign;
    if (it.pic) {
      if (it.children.length) fail(it.name + ': check its level number.');
      const p = picture(it.pic, it.name); it.p = p;
      if (p.kind === 'number' || (p.kind === 'left' && p.digits)) {
        const d = p.digits;
        if (d > 31) fail(it.name + ': more than 31 digits.');
        if (it.u === 'packed') { p.len = (d >> 1) + 1; p.store = 'packed'; }
        else if (it.u === 'binary') { if (d > 18) fail(it.name + ': a binary number with more than 18 digits.'); p.len = d < 5 ? 2 : d < 10 ? 4 : 8; p.store = 'binary'; }
        else if (it.u === 'float4' || it.u === 'float8') fail(it.name + ': COMP-1 and COMP-2 don’t take a picture.');
        else { p.sign = p.signed ? it.s || 'trail' : 'none'; p.len = d + (/sep$/.test(p.sign) ? 1 : 0); p.store = 'zoned'; }
      } else if (it.u === 'packed' || it.u === 'binary') fail(it.name + ': a ' + it.pic + ' picture can’t be stored that way.');
      it.one = p.len;
    } else if (!it.children.length) {
      if (it.u === 'float4' || it.u === 'float8') { it.p = { kind: 'left', len: it.u === 'float4' ? 4 : 8, why: 'floating point' }; it.one = it.p.len; }
      else fail(it.name + ' has no picture and nothing under it.');
    } else {
      let at = 0;
      it.children.forEach((c, i) => {
        size(c, it.u, it.s);
        if (c.redefines) {
          let j = i - 1;
          while (j >= 0 && it.children[j].name !== c.redefines) j--;
          if (j < 0) fail(c.name + ' redefines ' + c.redefines + ', which isn’t just above it.');
          let b = it.children[j]; while (b.base) b = b.base;
          c.base = b; c.rel = b.rel; (b.views = b.views || [b]).push(c);
          at = Math.max(at, c.rel + c.total);
        } else { c.rel = at; at += c.total; }
      });
      it.one = at;
    }
    it.total = it.one * (it.occurs || 1);
    if (it.total > 1048576) fail('This record is over 1 MB long. Check the layout.');
  }
  const rootItem = roots.length === 1 && !roots[0].pic ? roots[0] : { level: 0, name: 'RECORD', children: rootList };
  if (rootItem.redefines) fail('Paste the record that ' + rootItem.name + ' redefines, with this one under it.');
  size(rootItem, undefined, undefined);

  const hard = (it) => it.children.length ? it.children.some(hard) : !(it.p.kind === 'text' || it.p.store === 'zoned' || it.p.kind === 'edited');
  function walk(it, base, idx, view) {
    for (let k = 0; k < (it.occurs || 1); k++) {
      const ix = it.occurs ? idx.concat(k + 1) : idx, off = base + k * it.one;
      if (it.children.length) for (const c of it.children) {
        let v = view;
        if (c.views) {
          let a = areas.find((x) => x.item === c);
          if (!a) {
            a = { id: areas.length, item: c, name: c.name, sizes: c.views.map((x) => x.total), views: c.views.map((x) => x.name) };
            a.len = Math.max(...a.sizes);
            // If any reading holds packed or binary numbers, the right one can depend on the record. Don't guess.
            a.view = c.views.some(hard) ? -1 : 0;
            areas.push(a);
          }
          v = view.concat([[a.id, 0]]);
        } else if (c.base) {
          const a = areas.find((x) => x.item === c.base);
          v = view.concat([[a.id, c.base.views.indexOf(c)]]);
        }
        walk(c, off + c.rel, ix, v);
      } else {
        if (fields.length >= 5000) fail('This layout has more than 5,000 fields. That’s past what I can read.');
        const f = Object.assign({ name: it.name + (ix.length ? '(' + ix.join(',') + ')' : ''), off, view }, it.p);
        if (it.p.kind === 'number') { delete f.kind; f.kind = it.p.store; }
        f.pic = it.pic || ''; f.blankIsZero = f.kind === 'edited' && (it.blank || !/9/.test(it.pic.replace(/\(\d+\)/g, ''))); f.filler = it.name === 'FILLER';
        fields.push(f);
      }
    }
  }
  walk(rootItem, 0, [], []);
  const seen = {};
  for (const f of fields) if (!f.filler) seen[f.name] = (seen[f.name] || 0) + 1;
  const n = {};
  for (const f of fields) if (seen[f.name] > 1) { n[f.name] = (n[f.name] || 0) + 1; f.label = f.name + ' #' + n[f.name]; } else f.label = f.name;
  return { name: rootItem.name, length: rootItem.total, fields, areas: areas.map(({ id, name, len, sizes, views, view }) => ({ id, name, len, sizes, views, view })) };
}
// The fields that are read once a reading is chosen for every shared area.
const activeFields = (layout) => layout.fields.filter((f) => f.view.every(([a, v]) => layout.areas[a].view === v));

/* ---------- finding the records in a file ---------- */
function frame(bytes, layout) {
  const L = layout.length, size = bytes.length;
  if (!size) fail('This file is empty.');
  const words = !layout.fields.some((f) => f.kind === 'packed' || f.kind === 'binary' || f.kind === 'left');
  // Each record starts with its own length (RDW).
  if (size >= 4 && ((bytes[0] << 8) | bytes[1]) >= 5 && bytes[2] === 0 && bytes[3] === 0) {
    let at = 0, starts = [], same = true;
    while (at + 4 <= size) {
      const n = (bytes[at] << 8) | bytes[at + 1];
      if (n < 5 || bytes[at + 2] || bytes[at + 3] || at + n > size) break;
      if (n !== L + 4) same = false;
      starts.push(at + 4); at += n;
    }
    if (at === size && (same || starts.length > 1)) {
      if (!same) fail('The records in this file aren’t all ' + L + ' bytes long, which is what the layout says. I can only read records that are all the same length.');
      return { starts, how: 'each record starts with its length' };
    }
  }
  // Regular line ends after every record.
  for (const [nl, how] of [[[13, 10], 'one record per line'], [[10], 'one record per line'], [[0x15], 'one record per line'], [[0x25], 'one record per line']]) {
    const step = L + nl.length, count = Math.floor((size + nl.length) / step);
    if (!count || (count * step !== size && count * step - nl.length !== size)) continue;
    let ok = true;
    for (let i = 0; i < count && ok; i++) for (let j = 0; j < nl.length; j++) { const p = i * step + L + j; if (p < size && bytes[p] !== nl[j]) { ok = false; break; } }
    if (ok && (count > 1 || size === step)) return { starts: Array.from({ length: count }, (_, i) => i * step), how };
  }
  // Plain text whose lines lost their trailing spaces.
  if (words && bytes.includes(10)) {
    const starts = [], ends = [];
    let at = 0;
    while (at < size) {
      let e = bytes.indexOf(10, at); if (e < 0) e = size;
      let stop = e; if (stop > at && bytes[stop - 1] === 13) stop--;
      if (stop - at > L) fail('Line ' + (starts.length + 1) + ' is ' + (stop - at) + ' characters long and the layout says ' + L + '.');
      if (stop > at || e < size - 1) { starts.push(at); ends.push(stop); }
      at = e + 1;
    }
    return { starts, ends, how: 'one record per line' };
  }
  if (size % L === 0) return { starts: Array.from({ length: size / L }, (_, i) => i * L), how: 'one after another' };
  fail('This file is ' + size.toLocaleString('en-US') + ' bytes and the layout says ' + L + ' bytes a record. That comes out to ' + Math.floor(size / L).toLocaleString('en-US') + ' records with ' + (size % L) + ' bytes left over, so either the layout belongs to a different file or the file changed on the way here.');
}

function guessEncoding(bytes, frames, fields) {
  const text = fields.filter((f) => f.kind === 'text' || f.kind === 'zoned' || f.kind === 'edited');
  let a = 0, e = 0;
  const step = Math.max(1, Math.floor(frames.starts.length / 300));
  for (let i = 0; i < frames.starts.length; i += step) for (const f of text) {
    for (let p = frames.starts[i] + f.off, z = Math.min(p + Math.min(f.len, 60), bytes.length); p < z; p++) {
      const b = bytes[p];
      if (b === 0x20 || (b >= 0x30 && b <= 0x39) || (b >= 0x41 && b <= 0x5a) || (b >= 0x61 && b <= 0x7a)) a++;
      if (b === 0x40 || (b >= 0xf0 && b <= 0xf9) || (b >= 0xc1 && b <= 0xc9) || (b >= 0xd1 && b <= 0xd9) || (b >= 0xe2 && b <= 0xe9) || (b >= 0x81 && b <= 0x89) || (b >= 0x91 && b <= 0x99) || (b >= 0xa2 && b <= 0xa9)) e++;
    }
  }
  return e > a ? '037' : 'ascii';
}

/* ---------- reading one field ---------- */
const BAD = Symbol('unreadable');
const TEN = [1n]; for (let i = 1; i < 80; i++) TEN[i] = TEN[i - 1] * 10n;

function readPacked(b, p, len) {
  let v = 0, big = null; // plain numbers hold 15 digits exactly; longer ones switch to BigInt
  if (len > 8) big = 0n;
  for (let i = 0; i < len - 1; i++) {
    const h = b[p + i] >> 4, l = b[p + i] & 15;
    if (h > 9 || l > 9) return BAD;
    if (big === null) v = v * 100 + h * 10 + l; else big = big * 100n + BigInt(h * 10 + l);
  }
  const h = b[p + len - 1] >> 4, s = b[p + len - 1] & 15;
  if (h > 9 || s < 10) return BAD;
  const n = big === null ? BigInt(v * 10 + h) : big * 10n + BigInt(h);
  return s === 13 || s === 11 ? -n : n;
}
function readBinary(b, p, len, signed) {
  let n = 0n;
  if (len <= 4) { let v = 0; for (let i = 0; i < len; i++) v = v * 256 + b[p + i]; if (signed && b[p] & 128) v -= len === 2 ? 65536 : 4294967296; return BigInt(v); }
  for (let i = 0; i < len; i++) n = (n << 8n) | BigInt(b[p + i]);
  return signed && b[p] & 128 ? n - (1n << BigInt(len * 8)) : n;
}
function readZoned(b, p, f, ebcdic) {
  let neg = false, start = p, n = f.digits, s = '';
  if (f.sign === 'leadsep' || f.sign === 'trailsep') {
    const c = b[f.sign === 'leadsep' ? p : p + n];
    if (c === (ebcdic ? 0x60 : 0x2d)) neg = true; else if (c !== (ebcdic ? 0x4e : 0x2b)) return BAD;
    if (f.sign === 'leadsep') start = p + 1;
  }
  const at = f.sign === 'lead' ? 0 : f.sign === 'trail' ? n - 1 : -1;
  for (let i = 0; i < n; i++) {
    const c = b[start + i];
    let d;
    if (ebcdic) {
      d = c & 15; const z = c >> 4;
      if (d > 9) return BAD;
      if (i === at) { if (z < 10) return BAD; neg = z === 13 || z === 11; } else if (z !== 15) return BAD;
    } else if (c >= 0x30 && c <= 0x39) d = c - 48;
    else if (i === at) { // signs punched over the last digit, as they look after a text conversion
      if (c === 0x7b) d = 0; else if (c >= 0x41 && c <= 0x49) d = c - 0x40;
      else if (c === 0x7d) { d = 0; neg = true; } else if (c >= 0x4a && c <= 0x52) { d = c - 0x49; neg = true; }
      else if (c >= 0x70 && c <= 0x79) { d = c - 0x70; neg = true; } else return BAD;
    } else return BAD;
    s += d;
  }
  const v = BigInt(s); return neg ? -v : v;
}
// A number written out for people: 1,234.56  -12.00  (12.00)  12.00-  12.00CR  $5.00
function parseWritten(t) {
  let s = t.trim().toUpperCase(), neg = false, m;
  if ((m = /^\((.*)\)$/.exec(s))) { neg = true; s = m[1].trim(); }
  else if ((m = /^(.*?)\s*(CR|DB|-|\+)$/.exec(s))) { neg = m[2] !== '+'; s = m[1].trim(); }
  else if ((m = /^\$?\s*([-+])\s*(.*)$/.exec(s))) { neg = m[1] === '-'; s = (s[0] === '$' ? '$' : '') + m[2]; }
  s = s.replace(/^\$\s*/, '').replace(/^\*+/, '');
  if (!/^(\d{1,3}(,\d{3})+|\d+)?(\.\d*)?$/.test(s) || !/\d/.test(s)) return BAD;
  s = s.replace(/,/g, '');
  const dot = s.indexOf('.');
  let frac = dot < 0 ? '' : s.slice(dot + 1).replace(/0+$/, '');
  const v = BigInt((dot < 0 ? s : s.slice(0, dot)) + frac || '0');
  return { v: neg ? -v : v, scale: frac.length };
}

/* ---------- the two kinds of file ---------- */
function openFixed(bytes, layout, opt = {}) {
  const fr = frame(bytes, layout), fields = activeFields(layout).filter((f) => !f.filler);
  const enc = opt.encoding && opt.encoding !== 'auto' ? opt.encoding : guessEncoding(bytes, fr, layout.fields);
  const T = table(enc), eb = enc !== 'ascii';
  const src = { type: 'fixed', bytes, layout, encoding: enc, how: fr.how, size: bytes.length, starts: fr.starts, ends: fr.ends };
  src.count = fr.starts.length;
  const text = (r, f) => {
    let p = fr.starts[r] + f.off, z = p + f.len;
    if (fr.ends) z = Math.min(z, fr.ends[r]);
    const pad = eb ? 0x40 : 0x20;
    while (z > p && bytes[z - 1] === pad) z--;
    let s = ''; for (; p < z; p++) s += T[bytes[p]];
    return s;
  };
  src.columns = fields.map((f) => ({
    name: f.label, field: f, kind: f.kind === 'text' ? 'text' : f.kind === 'left' ? 'left' : 'number', scale: f.scale || 0, why: f.why,
    text: (r) => text(r, f),
    read: f.kind === 'text' ? (r) => text(r, f)
      : (r) => {
        const p = fr.starts[r] + f.off;
        if (fr.ends && p + f.len > fr.ends[r] && f.kind !== 'edited') return BAD;
        if (f.kind === 'packed') return readPacked(bytes, p, f.len);
        if (f.kind === 'binary') return readBinary(bytes, p, f.len, f.signed);
        if (f.kind === 'zoned') return readZoned(bytes, p, f, eb);
        const t = text(r, f);
        if (f.blankIsZero && !t.trim()) return 0n;
        const w = parseWritten(t);
        if (w === BAD || w.scale > f.scale) return BAD;
        return w.v * TEN[f.scale - w.scale];
      },
    where: (r) => ({ byte: fr.starts[r] + f.off, len: f.len, hex: Array.from(bytes.subarray(fr.starts[r] + f.off, Math.min(fr.starts[r] + f.off + f.len, fr.ends ? fr.ends[r] : Infinity)), (x) => x.toString(16).padStart(2, '0').toUpperCase()).join(' ') }),
  }));
  src.leftOut = layout.areas.filter((a) => a.view < 0).map((a) => ({ name: a.name, why: 'the layout gives this space ' + a.views.length + ' different meanings' }));
  for (const a of layout.areas) if (a.view >= 0 && a.sizes[a.view] < a.len) src.leftOut.push({ name: a.name, why: 'only the first ' + a.sizes[a.view] + ' of its ' + a.len + ' bytes were compared' });
  const spare = activeFields(layout).filter((f) => f.filler).reduce((n, f) => n + f.len, 0);
  if (spare) src.leftOut.push({ name: 'FILLER', why: spare + (spare === 1 ? ' byte' : ' bytes') + ' the layout doesn’t name' });
  if (!layout.fields.some((f) => !f.filler)) fail('Every field in this layout is FILLER.');
  return src;
}

function splitTable(text) {
  const head = text.slice(0, 5000).split(/\r\n|\n|\r/)[0];
  const sep = [',', '\t', '|', ';'].map((c) => [c, head.split(c).length]).sort((a, b) => b[1] - a[1])[0];
  if (sep[1] < 2) fail('The first line of this file should be the column names, with a comma, tab, | or ; between them. I found one column.');
  const d = sep[0], rows = []; let row = [], cell = '', q = false, was = false;
  for (let i = 0; i <= text.length; i++) {
    const c = text[i];
    if (q) { if (c === undefined) fail('A quote mark in this file is never closed.'); if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; continue; }
    if (c === '"' && cell === '' && !was) { q = was = true; continue; }
    if (c === d) { row.push(cell); cell = ''; was = false; continue; }
    if (c === '\n' || c === '\r' || c === undefined) {
      if (c === '\r' && text[i + 1] === '\n') i++;
      row.push(cell); cell = ''; 
      if (row.length > 1 || row[0] !== '' || was) rows.push(row);
      row = []; was = false; continue;
    }
    cell += c;
  }
  return { sep: d, rows };
}
function openTable(bytes) {
  let text;
  const at = bytes[0] === 0xff && bytes[1] === 0xfe ? 'utf-16le' : bytes[0] === 0xfe && bytes[1] === 0xff ? 'utf-16be' : null;
  if (at) text = new TextDecoder(at).decode(bytes);
  else { try { text = new TextDecoder('utf-8', { fatal: true }).decode(bytes); } catch (e) { text = new TextDecoder('windows-1252').decode(bytes); } }
  if (!text.trim()) fail('This file is empty.');
  const { sep, rows } = splitTable(text), names = rows.shift().map((x) => x.trim());
  if (!rows.length) fail('This file has column names and no records.');
  const dup = names.find((x, i) => names.findIndex((y) => plain(y) === plain(x)) !== i);
  if (dup !== undefined) fail('Two columns are both called "' + dup + '".');
  const src = { type: 'table', sep, size: bytes.length, count: rows.length, rows, how: 'columns', leftOut: [] };
  src.columns = names.map((name, c) => ({
    name, kind: 'written', text: (r) => (rows[r][c] || '').replace(/ +$/, ''), raw: (r) => rows[r][c] || '', where: () => ({ column: c + 1 }),
  }));
  return src;
}

/* ---------- lining the two files up ---------- */
const plain = (s) => s.toUpperCase().replace(/[^A-Z0-9]/g, '');
function pairColumns(old, neu, map = {}) {
  const pairs = [], leftOut = old.leftOut.map((x) => ({ ...x, side: 'old' })), used = new Set();
  for (const x of neu.leftOut) if (!leftOut.some((y) => y.name === x.name && y.why === x.why)) leftOut.push({ ...x, side: 'new' });
  // A field can be absent because it sits in a redefined space whose meaning nobody picked.
  const hidden = (src, name) => { const f = src.layout && src.layout.fields.find((x) => plain(x.label) === plain(name) && x.view.length); return f ? 'it’s one of the meanings of ' + src.layout.areas[f.view[0][0]].name + ', and that one isn’t picked' : null; };
  old.columns.forEach((o, i) => {
    let j;
    if (map[o.name] !== undefined) j = map[o.name] === null ? -1 : neu.columns.findIndex((n) => n.name === map[o.name]);
    else j = neu.columns.findIndex((n) => plain(n.name) === plain(o.name));
    if (o.kind === 'left') { leftOut.push({ name: o.name, side: 'old', why: o.why }); if (j >= 0) used.add(j); return; }
    if (j < 0) { leftOut.push({ name: o.name, side: 'old', why: map[o.name] === null ? 'you left it out' : hidden(neu, o.name) || 'it isn’t in the new file' }); return; }
    if (used.has(j)) fail('The new file’s column "' + neu.columns[j].name + '" is matched to two fields.');
    used.add(j);
    const n = neu.columns[j];
    if (n.kind === 'left') { leftOut.push({ name: o.name, side: 'new', why: n.why }); return; }
    pairs.push({ name: o.name, old: o, neu: n, number: o.kind === 'number' || n.kind === 'number' });
  });
  neu.columns.forEach((n, j) => { if (!used.has(j) && !leftOut.some((x) => plain(x.name) === plain(n.name))) leftOut.push({ name: n.name, side: 'new', why: hidden(old, n.name) || 'it isn’t in the old file' }); });
  return { pairs, leftOut };
}

// Reads both sides of a pair as whole numbers at one shared scale.
function numeric(pair, old, neu) {
  const side = (c, src) => {
    if (c.kind === 'number') return { scale: c.scale, get: c.read };
    const like = pair.old.field, ymd = like && like.kind === 'zoned' && like.digits === 8 && !like.scale;
    const get = (r) => {
      const t = c.text(r), m = ymd && /^(\d{4})-(\d\d)-(\d\d)(?:[T ]00:00(:00(\.0+)?)?)?$/.exec(t.trim());
      if (m) { pair.dates = true; return { v: BigInt(m[1] + m[2] + m[3]), scale: 0 }; }
      return parseWritten(t);
    };
    let scale = 0;
    for (let r = 0; r < src.count; r++) { const w = get(r); if (w !== BAD && w.scale > scale) scale = w.scale; }
    if (scale > 30) fail(c.name + ' has a number with more than 30 decimal places.');
    return { scale, written: get };
  };
  const a = side(pair.old, old), b = side(pair.neu, neu), S = Math.max(a.scale, b.scale);
  pair.scale = S;
  const at = (x) => x.written ? (r) => { const w = x.written(r); return w === BAD ? BAD : w.v * TEN[S - w.scale]; }
    : x.scale === S ? x.get : (r) => { const v = x.get(r); return v === BAD ? BAD : v * TEN[S - x.scale]; };
  pair.a = at(a); pair.b = at(b);
}

const looksMoney = (p) => p.number && p.old.scale === 2 && !/RATE|PCT|PERC|APR|FACTOR|HOURS|QTY/.test(plain(p.name));
function guessKey(pairs, old, from, to) {
  const score = (p) => (/(ACCT|ACCOUNT|LOAN|POLICY|CASE|CUST|MEMBER|EMP|CLAIM|PARCEL|CLIENT)?(NUMBER|NUM|NBR|NO|ID|KEY)$/.test(plain(p.name)) ? 4 : 0) + (/ACCT|ACCOUNT|KEY/.test(plain(p.name)) ? 2 : 0) + (p.number && p.old.scale ? -9 : 0);
  const list = pairs.map((p, i) => [p, score(p) - i / 1000]).sort((x, y) => y[1] - x[1]).slice(0, 12);
  const named = list.filter(([p]) => score(p) > 0);
  for (const [p] of named.length ? named.slice(0, 1) : list.slice(0, 1)) { // never slide over to a second choice without saying so
    if (score(p) < 0) continue;
    const seen = new Set(); let ok = true;
    for (let r = from; r < to; r++) { const v = p.number ? p.a(r) : p.old.text(r); if (v === BAD || v === '' || seen.has(v)) { ok = false; break; } seen.add(v); }
    if (ok) return [p.name];
    fail(p.name + ' isn’t different on every record, so it can’t match them up alone. Pick what to match on below and compare again.');
  }
  return [];
}

// opt: map {old name: new name or null}, key [names] or 'position', money [names], skip {oldFirst, oldLast, newFirst, newLast}
function* compareSteps(old, neu, opt = {}) {
  const { pairs, leftOut } = pairColumns(old, neu, opt.map);
  if (!pairs.length) fail('None of the field names in the two files match. Tell me which ones go together.');
  for (const p of pairs) { if (p.number) numeric(p, old, neu); else { p.a = p.old.text; p.b = p.neu.text; } yield 0; }
  const sk = Object.assign({ oldFirst: 0, oldLast: 0, newFirst: 0, newLast: 0 }, opt.skip);
  const o0 = sk.oldFirst, o1 = old.count - sk.oldLast, n0 = sk.newFirst, n1 = neu.count - sk.newLast;
  if (o1 <= o0 || n1 <= n0) fail('There are no records left after skipping the first and last ones.');
  if (neu.rows) for (let r = n0; r < n1; r++) if (neu.rows[r].length !== neu.columns.length) fail('Record ' + (r + 1) + ' of the new file has ' + neu.rows[r].length + (neu.rows[r].length === 1 ? ' column' : ' columns') + ' and the first line has ' + neu.columns.length + '. If it’s a heading or a total, skip it below and compare again.');
  const byPlace = opt.key === 'position';
  let key = byPlace ? [] : (opt.key && opt.key.length ? opt.key : guessKey(pairs, old, o0, o1));
  if (!byPlace && !key.length) fail('I couldn’t find a field that’s different on every record. Pick what to match on below and compare again.');
  const keyPairs = key.map((k) => pairs.find((p) => p.name === k) || fail(k + ' has to be in both files to match records on it.'));
  const money = pairs.filter((p) => p.number && !key.includes(p.name) && (opt.money ? opt.money.includes(p.name) : looksMoney(p)));
  const stats = pairs.map((p) => ({ name: p.name, number: p.number, scale: p.scale || 0, key: key.includes(p.name), money: money.includes(p), changed: 0, unreadOld: 0, unreadNew: 0, totalOld: 0n, totalNew: 0n, high: 0n, highCount: 0, low: 0n, lowCount: 0, missing: 0n, extra: 0n, sameBytes: 0 }));

  const id = (r, side) => {
    let s = '';
    for (let i = 0; i < keyPairs.length; i++) { const p = keyPairs[i], v = side ? p.b(r) : p.a(r); if (v === BAD) return null; s += (i ? '\u0001' : '') + v; }
    return s;
  };
  // Where each key lives in the new file. A repeated key keeps a list, so a record written twice shows up as extra.
  const place = new Map(), pick = new Int32Array(old.count).fill(-1), taken = new Uint8Array(neu.count);
  let repeatOld = 0, repeatNew = 0, badKeyOld = 0, badKeyNew = 0, work = 0;
  if (byPlace) for (let i = 0; o0 + i < o1 && n0 + i < n1; i++) { pick[o0 + i] = n0 + i; taken[n0 + i] = 1; }
  else {
    for (let r = n0; r < n1; r++) {
      const k = id(r, 1);
      if (k === null) badKeyNew++;
      else { const h = place.get(k); if (h === undefined) place.set(k, r); else { repeatNew++; if (Array.isArray(h)) h.push(r); else place.set(k, [h, r]); } }
      if (!(++work % 5000)) yield 0.05 + 0.25 * (r - n0) / (n1 - n0);
    }
    const seen = new Map();
    for (let r = o0; r < o1; r++) {
      const k = id(r, 0);
      if (k === null) { badKeyOld++; continue; }
      const c = seen.get(k) || 0; if (c) repeatOld++; seen.set(k, c + 1);
      const h = place.get(k), at = h === undefined ? undefined : Array.isArray(h) ? h[c] : c ? undefined : h;
      if (at !== undefined) { pick[r] = at; taken[at] = 1; }
      if (!(++work % 5000)) yield 0.3 + 0.2 * (r - o0) / (o1 - o0);
    }
  }
  const findings = [], K = pairs.length;
  let paired = 0, changed = 0, missing = 0, extra = 0, unread = 0, prev = -1, sameOrder = true;
  for (let r = o0; r < o1; r++) {
    const n = pick[r], bad = [];
    let hurt = false;
    for (let i = 0; i < K; i++) {
      const p = pairs[i], s = stats[i], a = p.a(r);
      if (p.number) { if (a === BAD) s.unreadOld++; else s.totalOld += a; }
      if (n < 0) { if (p.number && a !== BAD) s.missing += a; continue; }
      const b = p.b(n);
      if (p.number && b === BAD) s.unreadNew++;
      if (a === BAD || b === BAD) {
        // Not a number in either file, but the very same bytes: nothing changed, and nothing was proved either.
        if (a === b && old.encoding === neu.encoding && p.old.field && p.neu.field && p.old.field.pic === p.neu.field.pic && p.old.field.kind === p.neu.field.kind && p.old.where(r).hex === p.neu.where(n).hex) s.sameBytes++;
        else { bad.push(i); hurt = true; }
        continue;
      }
      if (a !== b) {
        bad.push(i); s.changed++;
        if (p.number) { const d = b - a; if (d > 0n) { s.high += d; s.highCount++; } else { s.low -= d; s.lowCount++; } }
      }
    }
    if (n < 0) { missing++; findings.push({ kind: 'missing', o: r, n: -1, fields: [] }); }
    else {
      paired++;
      if (n < prev) sameOrder = false; prev = n;
      if (bad.length) { changed++; findings.push({ kind: hurt ? 'unreadable' : 'different', o: r, n, fields: bad }); }
    }
    if (hurt) unread++;
    if (!(++work % 2000)) yield 0.5 + 0.45 * (r - o0) / (o1 - o0);
  }
  for (let r = n0; r < n1; r++) {
    const on = taken[r];
    for (let i = 0; i < K; i++) {
      const p = pairs[i], s = stats[i]; if (!p.number) continue;
      const b = p.b(r);
      if (b === BAD) { if (!on) s.unreadNew++; continue; }
      s.totalNew += b; if (!on) s.extra += b;
    }
    if (!on) { extra++; findings.push({ kind: 'extra', o: -1, n: r, fields: [] }); }
    if (!(++work % 5000)) yield 0.95 + 0.05 * (r - n0) / (n1 - n0);
  }
  if (!paired) {
    const a = keyPairs.map((p) => p.old.text(o0)).join(' '), b = keyPairs.map((p) => p.neu.text(n0)).join(' ');
    fail('Not one record in the old file has a partner in the new one. The first ' + (key[0] || 'record') + ' is "' + a + '" in the old file and "' + b + '" in the new one.' + (/^0/.test(a) && a.replace(/^0+/, '') === b.trim() ? ' The new file lost the zeros at the front.' : ''));
  }
  for (const s of stats) if (s.sameBytes) leftOut.push({ name: s.name, side: 'both', why: 'in ' + s.sameBytes.toLocaleString('en-US') + (s.sameBytes === 1 ? ' record it isn’t' : ' records it isn’t') + ' a number, and the bytes are the same in both files' });
  const clean = !findings.length;
  return {
    verdict: clean ? (leftOut.length ? 'match-with-gaps' : 'match') : 'differs',
    countOld: o1 - o0, countNew: n1 - n0, skip: sk, paired, changed, missing, extra, unread, repeatOld, repeatNew, badKeyOld, badKeyNew,
    key, byPlace, sameOrder, stats, pairs, leftOut, findings, money: money.map((m) => m.name), rowOffset: { old: o0, neu: n0 }, old, neu,
  };
}
function compare(old, neu, opt) { const it = compareSteps(old, neu, opt); let s; while (!(s = it.next()).done); return s.value; }

function fixedPoint(v, scale, commas) {
  const neg = v < 0n; let s = (neg ? -v : v).toString().padStart(scale + 1, '0');
  let a = scale ? s.slice(0, -scale) : s; const f = scale ? '.' + s.slice(-scale) : '';
  if (commas) a = a.replace(/\B(?=(\d{3})+$)/g, ',');
  return (neg ? '-' : '') + a + f;
}
// What one record holds in one pair of fields, on one side, ready to show.
function show(res, i, r, side) {
  const p = res.pairs[i], c = side ? p.neu : p.old;
  if (!p.number) return { text: (c.raw || c.text)(r), read: true };
  const v = (side ? p.b : p.a)(r);
  if (v === BAD) { const w = c.where(r); return { text: w.hex !== undefined ? w.hex : c.raw(r), read: false, hex: w.hex !== undefined }; }
  // An account number keeps the zeros in front that its layout gives it.
  const f = p.old.field;
  if (res.stats[i].key && !p.scale && f && f.digits && v >= 0n) return { text: String(v).padStart(f.digits, '0'), value: v, read: true };
  return { text: fixedPoint(v, p.scale, !res.stats[i].key && p.scale > 0), value: v, read: true };
}

// Most packed fields unreadable is the mark of a file that was sent as text instead of binary.
function textTransferHint(res) {
  for (const [side, src] of [['old', res.old], ['neu', res.neu]]) {
    if (src.type !== 'fixed') continue;
    const packed = res.pairs.map((p, i) => [p[side === 'old' ? 'old' : 'neu'], res.stats[i]]).filter(([c]) => c.field && c.field.kind === 'packed');
    if (packed.some(([, s]) => (side === 'old' ? s.unreadOld : s.unreadNew) > src.count / 2)) return side === 'old' ? 'old' : 'new';
  }
  return null;
}

const api = { looksMoney, ProofError, parseLayout, activeFields, openFixed, openTable, pairColumns, compare, compareSteps, fixedPoint, show, textTransferHint, BAD, parseWritten, table };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Proof = api;
})(typeof self !== 'undefined' ? self : globalThis);
