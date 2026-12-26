// The Proof Machine's engine: reads a COBOL layout, decodes two files, and compares them record by record.
// No libraries. Runs the same in a browser and in Node. All amounts are whole-number (BigInt) arithmetic.
(function (root) {
'use strict';

class ProofError extends Error {}
const fail = (msg, about) => { const e = new ProofError(msg); if (about) e.about = about; throw e; }; // about: 'letters' when picking the character set is the way out

/* ---------- character sets ---------- */
// Code page 037, one 4-digit Unicode value per byte. The other pages are listed as differences from it.
const CP037 = '0000000100020003009c00090086007f0097008d008e000b000c000d000e000f0010001100120013009d008500080087001800190092008f001c001d001e001f00800081008200830084000a0017001b00880089008a008b008c0005000600070090009100160093009400950096000400980099009a009b00140015009e001a002000a000e200e400e000e100e300e500e700f100a2002e003c0028002b007c002600e900ea00eb00e800ed00ee00ef00ec00df00210024002a0029003b00ac002d002f00c200c400c000c100c300c500c700d100a6002c0025005f003e003f00f800c900ca00cb00c800cd00ce00cf00cc0060003a002300400027003d002200d800610062006300640065006600670068006900ab00bb00f000fd00fe00b100b0006a006b006c006d006e006f00700071007200aa00ba00e600b800c600a400b5007e0073007400750076007700780079007a00a100bf00d000dd00de00ae005e00a300a500b700a900a700b600bc00bd00be005b005d00af00a800b400d7007b00410042004300440045004600470048004900ad00f400f600f200f300f5007d004a004b004c004d004e004f00500051005200b900fb00fc00f900fa00ff005c00f70053005400550056005700580059005a00b200d400d600d200d300d5003000310032003300340035003600370038003900b300db00dc00d900da009f';
const CP_DIFF = {"1047": {"95": 94, "173": 91, "176": 172, "186": 221, "187": 168, "189": 93}, "500": {"74": 91, "79": 33, "90": 93, "95": 94, "176": 162, "186": 172, "187": 124}, "1140": {"159": 8364}};
// The one-byte halves of the Asian pages, whole. Their two-byte halves come in twobyte.js.
const CP_FULL = {"930": "0000000100020003009c00090086007f0097008d008e000b000c000d000e000f0010001100120013009d008500080087001800190092008f001c001d001e001f00800081008200830084000a0017001b00880089008a008b008c0005000600070090009100160093009400950096000400980099009a009b00140015009e001a0020ff61ff62ff63ff64ff65ff66ff67ff68ff6900a3002e003c0028002b007c0026ff6aff6bff6cff6dff6eff6ffffdff70fffd002100a5002a0029003b00ac002d002f00610062006300640065006600670068fffd002c0025005f003e003f005b0069006a006b006c006d006e006f00700060003a002300400027003d0022005dff71ff72ff73ff74ff75ff76ff77ff78ff79ff7a0071ff7bff7cff7dff7eff7fff80ff81ff82ff83ff84ff85ff86ff87ff88ff890072fffdff8aff8bff8c007e203eff8dff8eff8fff90ff91ff92ff93ff94ff950073ff96ff97ff98ff99005e00a2005c007400750076007700780079007aff9aff9bff9cff9dff9eff9f007b004100420043004400450046004700480049fffdfffdfffdfffdfffdfffd007d004a004b004c004d004e004f005000510052fffdfffdfffdfffdfffdfffd0024fffd0053005400550056005700580059005afffdfffdfffdfffdfffdfffd0030003100320033003400350036003700380039fffdfffdfffdfffdfffd009f", "939": "0000000100020003009c00090086007f0097008d008e000b000c000d000e000f0010001100120013009d008500080087001800190092008f001c001d001e001f00800081008200830084000a0017001b00880089008a008b008c0005000600070090009100160093009400950096000400980099009a009b00140015009e001a0020fffdff61ff62ff63ff64ff65ff66ff67ff6800a2002e003c0028002b007c0026ff69ff6aff6bff6cff6dff6eff6fff70ff7100210024002a0029003b00ac002d002fff72ff73ff74ff75ff76ff77ff78ff79fffd002c0025005f003e003fff7aff7bff7cff7dff7eff7fff80ff81ff820060003a002300400027003d0022fffd006100620063006400650066006700680069ff83ff84ff85ff86ff87ff88fffd006a006b006c006d006e006f007000710072ff89ff8aff8bff8cff8dff8e203e007e0073007400750076007700780079007aff8fff90ff91005bff92ff93005e00a300a5ff94ff95ff96ff97ff98ff99ff9aff9bff9cff9d005dff9eff9f007b004100420043004400450046004700480049fffdfffdfffdfffdfffdfffd007d004a004b004c004d004e004f005000510052fffdfffdfffdfffdfffdfffd005cfffd0053005400550056005700580059005afffdfffdfffdfffdfffdfffd0030003100320033003400350036003700380039fffdfffdfffdfffdfffd009f", "933": "0000000100020003009c00090086007f0097008d008e000b000c000d000e000f0010001100120013009d008500080087001800190092008f001c001d001e001f00800081008200830084000a0017001b00880089008a008b008c0005000600070090009100160093009400950096000400980099009a009b00140015009e001a0020fffdffa0ffa1ffa2ffa3ffa4ffa5ffa6ffa700a2002e003c0028002b007c0026fffdffa8ffa9ffaaffabffacffadffaeffaf00210024002a0029003b00ac002d002fffb0ffb1ffb2ffb3ffb4ffb5ffb6ffb700a6002c0025005f003e003f005bfffdffb8ffb9ffbaffbbffbcffbdffbe0060003a002300400027003d0022005d006100620063006400650066006700680069ffc2ffc3ffc4ffc5ffc6ffc7fffd006a006b006c006d006e006f007000710072ffcaffcbffccffcdffceffcf203e007e0073007400750076007700780079007affd2ffd3ffd4ffd5ffd6ffd7005efffd005cfffdfffdfffdfffdfffdfffdfffdffdaffdbffdcfffdfffdfffd007b004100420043004400450046004700480049fffdfffdfffdfffdfffdfffd007d004a004b004c004d004e004f005000510052fffdfffdfffdfffdfffdfffd20a9fffd0053005400550056005700580059005afffdfffdfffdfffdfffdfffd0030003100320033003400350036003700380039fffdfffdfffdfffdfffd009f", "935": "0000000100020003009c00090086007f0097008d008e000b000c000d000e000f0010001100120013009d008500080087001800190092008f001c001d001e001f00800081008200830084000a0017001b00880089008a008b008c0005000600070090009100160093009400950096000400980099009a009b00140015009e001a0020fffdfffdfffdfffdfffdfffdfffdfffdfffd00a3002e003c0028002b007c0026fffdfffdfffdfffdfffdfffdfffdfffdfffd002100a5002a0029003b00ac002d002ffffdfffdfffdfffdfffdfffdfffdfffd00a6002c0025005f003e003ffffdfffdfffdfffdfffdfffdfffdfffdfffd0060003a002300400027003d0022fffd006100620063006400650066006700680069fffdfffdfffdfffdfffdfffdfffd006a006b006c006d006e006f007000710072fffdfffdfffdfffdfffdfffd007e203e0073007400750076007700780079007afffdfffdfffdfffdfffdfffd005efffd005cfffdfffdfffdfffdfffdfffdfffd005b005dfffdfffdfffdfffd007b004100420043004400450046004700480049fffdfffdfffdfffdfffdfffd007d004a004b004c004d004e004f005000510052fffdfffdfffdfffdfffdfffd0024fffd0053005400550056005700580059005afffdfffdfffdfffdfffdfffd0030003100320033003400350036003700380039fffdfffdfffdfffdfffd009f", "937": "0000000100020003009c00090086007f0097008d008e000b000c000d000e000f0010001100120013009d008500080087001800190092008f001c001d001e001f00800081008200830084000a0017001b00880089008a008b008c0005000600070090009100160093009400950096000400980099009a009b00140015009e001a0020fffdfffdfffdfffdfffdfffdfffdfffdfffd00a2002e003c0028002b007c0026fffdfffdfffdfffdfffdfffdfffdfffdfffd00210024002a0029003b00ac002d002ffffdfffdfffdfffdfffdfffdfffdfffd00a6002c0025005f003e003ffffdfffdfffdfffdfffdfffdfffdfffdfffd0060003a002300400027003d0022fffd006100620063006400650066006700680069fffdfffdfffdfffdfffdfffdfffd006a006b006c006d006e006f007000710072fffdfffdfffdfffdfffdfffdfffd007e0073007400750076007700780079007afffdfffdfffdfffdfffdfffd005efffdfffdfffdfffdfffdfffdfffdfffdfffd005b005dfffdfffdfffdfffd007b004100420043004400450046004700480049fffdfffdfffdfffdfffdfffd007d004a004b004c004d004e004f005000510052fffdfffdfffdfffdfffdfffd005cfffd0053005400550056005700580059005afffdfffdfffdfffdfffdfffd0030003100320033003400350036003700380039fffdfffdfffdfffdfffd009f"};
const TWO = { 930: 'ja', 939: 'ja', 933: 'ko', 935: 'zh-Hans', 937: 'zh-Hant' };
const PC_TWO = { ja: 'shift_jis', ko: 'euc-kr', 'zh-Hans': 'gbk', 'zh-Hant': 'big5' }; // the same languages after a text conversion
const TABLES = {}, DOUBLE = {};
function table(enc) {
  if (TABLES[enc]) return TABLES[enc];
  const t = new Array(256);
  if (enc === 'ascii' || enc === 'utf8') for (let i = 0; i < 256; i++) t[i] = String.fromCharCode(i);
  else {
    const full = CP_FULL[enc];
    if (!full && enc !== '037' && !CP_DIFF[enc]) fail('Unknown character set: ' + enc);
    for (let i = 0; i < 256; i++) t[i] = String.fromCharCode(parseInt((full || CP037).substr(i * 4, 4), 16));
    if (!full && enc !== '037') for (const k in CP_DIFF[enc]) t[k] = String.fromCharCode(CP_DIFF[enc][k]);
  }
  return (TABLES[enc] = t);
}
// Two-byte tables arrive unpacked: for each language 190 x 190 characters, all the high bytes and then all the low ones.
function setTwoByte(lang, raw) { const n = raw.length / 2, a = new Uint16Array(n); for (let i = 0; i < n; i++) a[i] = (raw[i] << 8) | raw[n + i]; DOUBLE[lang] = a; }
function pairText(b, p, z, lang) {
  const T = DOUBLE[lang]; if (!T) fail('The two-byte character table didn’t load.');
  let s = '';
  for (; p + 1 < z; p += 2) {
    const h = b[p], l = b[p + 1];
    if (h === 0x40 && l === 0x40) { s += '\u3000'; continue; }
    const u = h > 0x40 && h < 0xff && l > 0x40 && l < 0xff ? T[(h - 0x41) * 190 + l - 0x41] : 0;
    s += u ? String.fromCharCode(u) : '\ufffd';
  }
  return s;
}

/* ---------- copybook ---------- */
// What sits past column 72 of a card is its number or a remark, unless the line was never a card and simply runs long.
const WORDS = /(^|[\s)])(PIC(TURE)?|COMP(UTATIONAL)?(-\d)?|BINARY|PACKED-DECIMAL|DISPLAY|OCCURS|TIMES|DEPENDING|INDEXED|ASCENDING|DESCENDING|VALUES?|USAGE|REDEFINES|REPLACING|SIGN|LEADING|TRAILING|SEPARATE|SYNC(HRONIZED)?|JUST(IFIED)?|BLANK)(?![-\w])/i;
function past72(l) {
  const left = l.slice(7, 72).trimEnd(), right = l.slice(72), t = right.trim();
  if (!t || /\*>/.test(left)) return '';
  const field = /^\d\d?\s+[:A-Z0-9]/i.test(t) && WORDS.test(t);
  if (/\.$/.test(left)) return field ? right : ''; // the line was finished already
  const quote = ['"', "'"].some((q) => left.split(q).length % 2 === 0 && right.includes(q));
  const cut = l[71] !== ' ' && right[0] !== ' ' && /[().]/.test(t); // a word that runs over the edge, like X(1|0).
  const wants = /(^|\s)(REDEFINES|OCCURS|TO|PIC(TURE)?|IS|ON|BY|VALUES?|USAGE|COPY|\d\d?)$/i.test(left) && /[-.]/.test(t); // a name out there, not a card number
  if (!(t[0] === '.' || field || quote || cut || wants || WORDS.test(t) || /==/.test(t))) return '';
  return quote || field ? right : right.replace(/^(.*?\.)(\s.*)$/, '$1'); // and what comes after its period is a remark again
}
// Takes the card columns and the comments off, and leaves plain text.
function clean(text) {
  const lines = text.replace(/\r\n?/g, '\n').split('\n').map((l) => l.replace(/\t/g, '    '))
    .filter((l) => !/^(\S{6})?\s*(EJECT|SKIP[123]|TITLE\s+(["']).*\3)\s*\.?\s*$/i.test(l.slice(0, 72))) // these only space out a printed listing
    .map((l) => l.replace(/^(?:\d{6})?\s*(?:\+\+INCLUDE|-INC)\s+([\w$#@-]+).*$/i, '       COPY $1.')); // Panvalet's and Librarian's own COPY
  const used = lines.filter((l) => l.trim());
  if (!used.length) fail('The layout is empty.');
  // Punched-card format: columns 1 to 6 are a sequence number, 7 is a marker, 73 on is ignored.
  // A line with nothing but its number says nothing about the format, so the first line that holds something decides.
  // A level number inside the first six columns, with a name after it, means these aren't cards: "01 H." with "        05 K PIC X." under it.
  const note = (l) => l[6] === '*' || l[6] === '/', first = used.find((l) => !note(l) && l.slice(7, 72).trim());
  const fixed = !!first && used.every((l) => l.length < 7 || ' *-/dD'.includes(l[6])) && /^\s*(\d\d?|COPY|EXEC)\s/i.test(first.slice(7)) && !used.some((l) => /^ {0,4}\d\d? +(?!\d\d? )[:A-Z]/i.test(l) && /^ {0,4}\d\d? /.test(l.slice(0, 7)));
  let out = '';
  for (const raw of lines) {
    let l = raw;
    if (fixed) {
      if ('*/dD'.includes(l[6])) continue; // comments, and debugging lines, which IBM's compiler skips too
      const cont = l[6] === '-';
      l = l.slice(7, 72) + past72(l);
      if (cont) { out = out.replace(/\s+$/, '') + l.trim().replace(/^["']/, ''); continue; }
    } else {
      l = l.replace(/^\d{6}(?=[ *\/]|$)/, ''); // a line number: no level has six digits
      if (/^\s*[*\/]/.test(l)) continue;
    }
    // a "*>" comment, unless it sits inside a quoted value
    let q = null;
    for (let i = 0; i < l.length; i++) {
      if (q) { if (l[i] === q) q = null; } else if (l[i] === '"' || l[i] === "'") q = l[i];
      else if (l[i] === '*' && l[i + 1] === '>') { l = l.slice(0, i); break; }
    }
    out += '\n' + l;
  }
  return out;
}

// COPY, with REPLACING, and EXEC SQL INCLUDE. A copybook nobody has given us yet is listed in the error's "needs".
const PSEUDO = '==[\\s\\S]*?==|"[^"]*"|\'[^\']*\'|[^\\s.]+';
const COPY = new RegExp('"[^"]*"|\'[^\']*\'|(?<![-\\w])COPY\\s+("[^"]+"|\'[^\']+\'|[\\w$#@-]+)(?:\\s+(?:OF|IN)\\s+[\\w$#@-]+)?(?:\\s+SUPPRESS)?(\\s+REPLACING((?:\\s+(?:(?:LEADING|TRAILING)\\s+)?(?:' + PSEUDO + ')\\s+BY\\s+(?:' + PSEUDO + '))+))?\\s*\\.(?=\\s|$)|EXEC\\s+SQL\\s+INCLUDE\\s+([\\w$#@-]+)\\s+END-EXEC\\s*\\.?', 'gi');
const bookName = (n) => n.replace(/["']/g, '').replace(/^.*[\/\\]/, '').replace(/\.\w+$/, '').toUpperCase();
function replaceWords(text, list) {
  // Every pair is looked for at each spot, in order, and what was put in is never looked at again.
  const quote = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), W = '[-\\w]';
  const parts = list.map(([how, from]) => {
    const f = from.trim().split(/\s+/).map(quote).join('\\s+');
    const before = /^[-\w]/.test(from.trim()) && how !== 'TRAILING' ? '(?<!' + W + ')' : '', after = /[-\w]$/.test(from.trim()) && how !== 'LEADING' ? '(?!' + W + ')' : '';
    return '(' + before + f + after + ')';
  });
  if (!parts.length) return text;
  return text.replace(new RegExp('"[^"]*"|\'[^\']*\'|' + parts.join('|'), 'gi'), (m, ...g) => { const k = g.slice(0, parts.length).findIndex((x) => x !== undefined); return k < 0 ? m : list[k][2]; });
}
function expand(text, books, depth, needs, used) {
  if (depth > 20) fail('These copybooks pull each other in without end.');
  return text.replace(COPY, (m, name, _r, rep, inc) => {
    const n = name || inc; if (!n) return m;
    const key = bookName(n), src = books[key];
    if (src === undefined) { if (!needs.includes(key)) needs.push(key); return ' '; }
    if (!used.includes(key)) used.push(key);
    let body = clean(src);
    const list = [];
    if (rep) {
      const one = new RegExp('(?:(LEADING|TRAILING)\\s+)?(' + PSEUDO + ')\\s+BY\\s+(' + PSEUDO + ')', 'gi'); let x;
      const bare = (s) => /^==/.test(s) ? s.slice(2, -2) : s;
      while ((x = one.exec(rep))) { if (!bare(x[2]).trim()) fail('COPY ' + key + ' replaces nothing with something. Check its REPLACING.'); list.push([(x[1] || '').toUpperCase(), bare(x[2]), bare(x[3])]); }
      body = replaceWords(body, list);
    }
    return '\n' + expand(body, books, depth + 1, needs, used) + '\n';
  });
}

function statements(out) {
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
  if (/^G+$/.test(s)) return { kind: 'text', len: s.length * 2, chars: 'pair' };
  if (/^N+$/.test(s)) return { kind: 'text', len: s.length * 2, chars: 'n' };
  if (/^S?[9V]+$/.test(s) && /9/.test(s) && (s.match(/V/g) || []).length < 2) {
    const v = s.indexOf('V'), digits = (s.match(/9/g) || []).length;
    return { kind: 'number', digits, scale: v < 0 ? 0 : s.length - v - 1, signed: s[0] === 'S' };
  }
  if (/^S?[9VP]+$/.test(s)) return { kind: 'left', digits: (s.match(/9/g) || []).length, why: 'a P in its picture' };
  if (/^[Z9*$,.+\-B0\/VCRD]+$/.test(s)) {
    const len = s.replace(/V/g, '').length, pt = Math.max(s.lastIndexOf('.'), s.indexOf('V'));
    const scale = pt < 0 ? 0 : (s.slice(pt + 1).replace(/(CR|DB|[+\-])$/, '').match(/[Z9*$+\-]/g) || []).length;
    if (s.includes('V') || /[B0\/]/.test(s)) return { kind: 'left', len, why: 'an edited picture I can’t read (' + pic + ')' };
    const float = ['$', '+', '-'].find((c) => s.split(c).length > 2); // a mark that moves takes up one place itself
    return { kind: 'edited', len, scale, digits: (s.match(/[Z9*]/g) || []).length + (float ? s.split(float).length - 2 : 0) };
  }
  fail(name + ': I can’t read the picture ' + pic + '.');
}

const USAGE = [
  [/\b(?:COMP|COMPUTATIONAL)-3\b|\bPACKED-DECIMAL\b/, 'packed'],
  [/\b(?:COMP|COMPUTATIONAL)-1\b/, 'float4'], [/\b(?:COMP|COMPUTATIONAL)-2\b/, 'float8'],
  [/\b(?:COMP|COMPUTATIONAL)-(?:6|X|N)\b/, 'refuse'],
  [/\b(?:COMP|COMPUTATIONAL)-5(?![-\w])/, 'native'],
  [/\b(?:COMP|COMPUTATIONAL)(?:-4)?(?![-\w])|\bBINARY(?![-\w])/, 'binary'],
  [/\b(?:POINTER|INDEX|OBJECT|PROCEDURE-POINTER|FUNCTION-POINTER)(?![-\w])/, 'refuse'],
  [/\bDISPLAY-1(?![-\w])/, 'pair'], [/\bNATIONAL(?![-\w])/, 'national'], [/\bUTF-8(?![-\w])/, 'refuse'], [/\bDISPLAY(?![-\w])/, 'display'],
];
const MAXLEN = 1048576;

// text: the layout, or the LOAD statement DB2 writes with an unload. opt.books: {NAME: copybook text} for the COPY lines in it.
function parseLayout(text, opt = {}) {
  const body = clean(text);
  if (/(^|\s)LOAD\s+DATA\b/i.test(body) && /\bINTO\s+TABLE\b/i.test(body)) return parseLoad(body);
  const books = {}, needs = [], used = opt.used || [];
  for (const k in opt.books || {}) if ((opt.books[k] || '').trim()) books[bookName(k)] = opt.books[k];
  // DB2's DCLGEN puts a DECLARE TABLE in front of the layout. It describes the same columns, so it can go.
  const whole = expand(body, books, 0, needs, used).replace(/EXEC\s+SQL\s+DECLARE\b[\s\S]*?END-EXEC\s*\.?/gi, ' ');
  if (needs.length) { const e = new ProofError('This layout pulls in ' + needs.slice(0, 5).join(', ') + '. Paste ' + (needs.length === 1 ? 'that copybook' : 'those copybooks') + ' below and compare again.'); e.needs = needs; e.used = used; throw e; }
  const items = [];
  for (const st of statements(whole)) {
    let s = st.replace(/[,;](?=\s|$)/g, ' ').replace(/\s+/g, ' ').trim(); // a comma or semicolon in front of a space counts as a space
    if (/^COPY\b/i.test(s)) fail('I can’t read this COPY line: "' + s.slice(0, 60) + '"');
    if (/^(EXEC|SELECT|FD|SD|WORKING|FILE|DATA|LINKAGE|LOCAL)\b/i.test(s)) fail('This has program code in it ("' + s.slice(0, 30) + '"). Paste only the record layout, starting at its 01 line.');
    let m = /^(\d{1,2})(?: |$)/.exec(s);
    if (!m) fail('I expected a level number, like 05, at "' + s.slice(0, 40) + '"');
    const level = +m[1];
    // Two pictures in one piece, or a second level number, means a period got lost, and the next field would vanish with it.
    const runs = () => fail('The line for ' + (/^\S+/.exec(s) || ['a field'])[0].toUpperCase() + ' has no period at the end, so it runs into the next field.');
    s = s.slice(m[0].length);
    if ((' ' + s.replace(/"[^"]*"|'[^']*'/g, ' ') + ' ').toUpperCase().split(/ PIC(?:TURE)? /).length > (level === 88 || level === 66 ? 1 : 2)) runs();
    const said = s.toUpperCase(); if (level === 88 || level === 66) { if (items.length) items[items.length - 1].said += ' / ' + said; continue; } // said: all of what the layout says about a line, so two layouts can be held to the same words
    if (!((level >= 1 && level <= 49) || level === 77)) fail('Level ' + m[1] + ' isn’t a COBOL level number.');
    const vi = s.search(/(?<![-\w:])VALUES?(?![-\w:])/i); // the starting value never changes the shape of the record
    let rest = s;
    if (vi >= 0) {
      const before = s.slice(0, vi), after = s.slice(vi).replace(/^VALUES?( IS)?\s+(ALL\s+)?([A-Z]{0,2}"(?:[^"]|"")*"|[A-Z]{0,2}'(?:[^']|\'\')*'|\S+)/i, '');
      rest = before + ' ' + after;
    }
    let name = 'FILLER';
    m = /^([:A-Z0-9][:\w-]*)/i.exec(rest);
    if (m && !/^(PIC|PICTURE|REDEFINES|OCCURS|USAGE|COMP(UTATIONAL)?(-[1-6X])?|BINARY|PACKED-DECIMAL|DISPLAY(-1)?|NATIONAL|GROUP-USAGE|SIGN|SYNC(HRONIZED)?|JUST(IFIED)?|BLANK)$/i.test(m[1])) { name = m[1].toUpperCase(); rest = rest.slice(m[0].length); }
    const U = ' ' + rest.toUpperCase() + ' ';
    const it = { level, name, said, children: [], sync: / SYNC(HRONIZED)? /.test(U) };
    if ((m = / REDEFINES ([:\w-]+)/.exec(U))) it.redefines = m[1];
    if ((m = / OCCURS (?:(\d+) TO )?(\d+|UNBOUNDED)(?: TIMES)?(?: DEPENDING(?: ON)? ([:\w-]+))?/.exec(U))) {
      if (m[2] === 'UNBOUNDED') fail(name + ': OCCURS UNBOUNDED has no upper limit, so I can’t read it.');
      it.occurs = +m[2]; if (!it.occurs) fail(name + ': OCCURS 0 isn’t valid.');
      if (/ DEPENDING /.test(U)) { if (!m[3]) fail(name + ': I can’t read its DEPENDING ON.'); it.least = m[1] ? +m[1] : 1; it.on = m[3]; if (/ DEPENDING (ON )?\S+ (OF|IN) /.test(U)) it.onOf = / DEPENDING (?:ON )?\S+ (?:OF|IN) (\S+)/.exec(U)[1]; }
      else if (m[1]) fail(name + ': its OCCURS has two numbers and no DEPENDING ON.');
    } else if (/ OCCURS /.test(U)) fail(name + ': I can’t read its OCCURS.');
    if ((m = / PIC(?:TURE)?(?: IS)? (\S+)/.exec(U))) it.pic = m[1];
    else if (/ PIC(TURE)? /.test(U)) fail(name + ': the picture is missing.');
    const noPic = U.replace(/ PIC(?:TURE)?(?: IS)? \S+/, ' ').replace(/ REDEFINES \S+/, ' ').replace(/ DEPENDING (ON )?\S+( (OF|IN) \S+)?/, ' ').replace(/ INDEXED (BY )?\S+/, ' ').replace(/ (ASCENDING|DESCENDING) (KEY )?(IS )?\S+/, ' ');
    if (/ \d\d? [:A-Z]/.test(noPic.replace(/ OCCURS (\d+ TO )?\d+( TIMES)?/, ' '))) runs();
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
      p.children.push(it); it.up = p;
    } else roots.push(it);
    stack.push(it);
  }
  const ones = roots.filter((r) => r.level === 1);
  if (ones.length && ones.length < roots.length) fail('I found a line outside the 01 record: ' + roots.find((r) => r.level !== 1).name + '.');
  const tops = ones.length > 1 ? ones : [roots.length === 1 && !roots[0].pic ? roots[0] : { level: 0, name: 'RECORD', children: roots }];
  if (ones.length === 1 && tops[0].redefines) fail('Paste the record that ' + tops[0].name + ' redefines, with this one under it.');

  // Give every item its size, then walk again to give every field its place.
  // SYNC follows IBM's rule: hidden bytes go in front of the item (in front of its group, when it comes first there),
  // and at the end of each table row, so every row lines up the same way.
  const need = (it) => { if (it.children.length) return need(it.children[0]); return it.align; };
  const most = (it) => it.children.length ? Math.max(...it.children.map(most)) : it.align;
  function types(it, usage, sign, sync) {
    it.u = it.usage || usage; if (it.u === 'native') { it.u = 'binary'; it.native = true; } else if (!it.usage && it.up && it.up.native) it.native = true; it.s = it.sign || sign; it.y = it.sync || sync; it.align = 1;
    if (it.children.length && !it.pic) { it.children.forEach((c) => types(c, it.u, it.s, it.y)); return; }
    if (it.pic) {
      const p = picture(it.pic, it.name); it.p = p;
      if (p.kind === 'number' || (p.kind === 'left' && p.digits)) {
        const d = p.digits;
        if (d > 31) fail(it.name + ': more than 31 digits.');
        if (it.u === 'packed') { p.len = (d >> 1) + 1; p.store = 'packed'; }
        else if (it.u === 'binary') { if (d > 18) fail(it.name + ': a binary number with more than 18 digits.'); p.len = d < 5 ? 2 : d < 10 ? 4 : 8; p.store = 'binary'; p.native = !!it.native; if (it.y) it.align = d < 5 ? 2 : 4; }
        else if (it.u === 'float4' || it.u === 'float8') fail(it.name + ': COMP-1 and COMP-2 don’t take a picture.');
        else if (it.u === 'national') { it.p = { kind: 'left', len: 2 * (d + (/sep$/.test(it.s || '') && p.signed ? 1 : 0)), why: 'a number written in two-byte characters' }; }
        else { p.sign = p.signed ? it.s || 'trail' : 'none'; p.len = d + (/sep$/.test(p.sign) ? 1 : 0); p.store = 'zoned'; }
      } else if (it.u === 'packed' || it.u === 'binary') fail(it.name + ': a ' + it.pic + ' picture can’t be stored that way.');
      else if (p.kind === 'text' && p.chars) p.chars = p.chars === 'n' && it.u !== 'pair' ? 'national' : 'pair';
      else if (it.u === 'national') { if (p.kind === 'text') { p.len *= 2; p.chars = 'national'; } else { p.kind = 'left'; p.len *= 2; p.why = 'a number written in two-byte characters'; } }
      it.fixedLen = it.p.len;
    } else if (it.u === 'float4' || it.u === 'float8') { it.p = { kind: 'float', len: it.u === 'float4' ? 4 : 8 }; it.fixedLen = it.p.len; if (it.y) it.align = it.p.len; }
    else fail(it.name + ' has no picture and nothing under it.');
  }
  const varies = (it) => !!it.on || it.children.some(varies);
  function size(it, pos, loose) { // pos: where it starts, counted from the start of the record. loose: a table before it changes length
    it.pos = pos;
    if (it.p) it.one = it.fixedLen;
    else {
      let at = 0;
      it.children.forEach((c, i) => {
        if (c.redefines) {
          let j = i - 1;
          while (j >= 0 && it.children[j].name !== c.redefines) j--;
          if (j < 0) fail(c.name + ' redefines ' + c.redefines + ', which isn’t just above it.');
          let b = it.children[j]; while (b.base) b = b.base;
          size(c, b.pos, loose);
          if (varies(c) || varies(b)) fail(c.name + ': OCCURS DEPENDING ON inside a REDEFINES. I can’t read that.');
          c.base = b; c.rel = b.rel; (b.views = b.views || [b]).push(c);
          at = Math.max(at, c.rel + c.total);
        } else {
          const n = need(c), gap = (n - (pos + at) % n) % n;
          if (loose && most(c) > 1) fail(c.name + ' is SYNC and comes after a table that changes length. I can’t read that.');
          at += gap; size(c, pos + at, loose); c.gap = gap; c.rel = at; at += c.total;
          if (varies(c)) loose = true;
        }
      });
      if ((it.occurs || 0) > 1 && most(it) > 1 && it.children.some(varies)) fail(it.name + ' has a SYNC field and a table that changes length in the same row. I can’t read that.');
      if (it.occurs) { const m = most(it); at += (m - at % m) % m; }
      it.one = at;
    }
    if (it.occurs && it.occurs > 1 && it.p && it.align > 1 && it.one % it.align) it.one += it.align - it.one % it.align;
    it.total = it.one * (it.occurs || 1);
    if (it.total > MAXLEN) fail('This record is over 1 MB long. Check the layout.');
  }
  const fields = [], areas = [], hidden = [];
  const hard = (it) => it.children.length ? it.children.some(hard) : !(it.p.kind === 'text' && !it.p.chars || it.p.store === 'zoned' || it.p.kind === 'edited');
  if (tops.length > 1) areas.push({ id: 0, item: null, root: true, name: 'The record', views: tops.map((x, i) => x.name === 'FILLER' ? 'Record ' + (i + 1) : x.name), view: -1 });
  // A shared space is known by the name of its first reading. When that's FILLER, a reason given for the spare room would cover it, so it gets a name of its own.
  const spaceName = (c) => { if (c.name !== 'FILLER') return c.name; const first = (it) => { for (const x of it.children) { const n = x.name !== 'FILLER' ? x.name : first(x); if (n) return n; } return null; }, v = c.views.find((x) => x.name !== 'FILLER'); return 'FILLER with ' + (v ? v.name : c.views.map(first).find(Boolean) || 'no names in it'); };
  // Which bytes of one reading a field with a name holds, and which ones only FILLER does.
  function unnamed(c, views) {
    const paint = (it, at, map) => { for (let k = 0; k < (it.occurs || 1); k++) { const from = at + k * it.one; if (it.children.length) { for (const x of it.children) paint(x, from + x.rel, map); } else for (let i = 0; i < it.one; i++) if (it.name !== 'FILLER') map[from + i] = 2; else if (!map[from + i]) map[from + i] = 1; } return map; };
    const [first, ...rest] = views.map((v) => paint(v, 0, new Uint8Array(Math.max(...views.map((x) => x.total)))));
    return first.some((x, i) => x === 1 && rest.some((m) => m[i] === 2));
  }
  function walk(it, base, idx, view, place, steps, top) {
    // steps: how to work the place out again when tables change length
    for (let k = 0; k < (it.occurs || 1); k++) {
      const ix = it.occurs ? idx.concat(k + 1) : idx, off = base + k * it.one;
      if (it.children.length) {
        // DCLGEN writes a VARCHAR column as a length and a text, both at level 49.
        const v49 = it.children.length === 2 && it.children.every((c) => c.level === 49) && it.children[0].p && it.children[0].p.store === 'binary' && it.children[0].p.len === 2 && it.children[1].p && it.children[1].p.kind === 'text' && !it.children[1].occurs;
        if (v49) { add(it, { kind: 'text', chars: it.children[1].p.chars, len: it.children[1].p.len + 2, counted: true }, off, ix, view, top); continue; }
        for (const c of it.children) {
          let v = view;
          if (c.views) {
            let a = areas.find((x) => x.item === c);
            if (!a) {
              a = { id: areas.length, item: c, name: spaceName(c), sizes: c.views.map((x) => x.total), views: c.views.map((x) => x.name), depth: ix.length, top };
              a.len = Math.max(...a.sizes);
              // If any reading holds packed or binary numbers, the right one can depend on the record. Don't guess.
              // The same goes when the first reading calls some of the space FILLER and another one has a name for it: that isn't spare room.
              a.view = c.views.some(hard) || unnamed(c, c.views) ? -1 : 0;
              areas.push(a);
            }
            v = view.concat([[a.id, 0, ix]]);
          } else if (c.base) {
            const a = areas.find((x) => x.item === c.base);
            v = view.concat([[a.id, c.base.views.indexOf(c), ix]]);
          }
          walk(c, off + c.rel, ix, v, place, steps, top);
        }
      } else add(it, it.p, off, ix, view, top);
    }
  }
  function add(it, p, off, ix, view, top) {
    if (fields.length >= 5000) fail('This layout has more than 5,000 fields. That’s past what I can read.');
    const f = Object.assign({ i: fields.length, item: it, ix, top, base: it.name, name: it.name + (ix.length ? '(' + ix.join(',') + ')' : ''), off, view }, p);
    if (p.kind === 'number') { delete f.kind; f.kind = p.store; }
    f.pic = it.pic || ''; f.blankIsZero = f.kind === 'zoned' ? it.blank : f.kind === 'edited' && (it.blank || !/9/.test(it.pic.replace(/\(\d+\)/g, ''))); f.filler = it.name === 'FILLER';
    fields.push(f);
  }
  tops.forEach((r, n) => { types(r); size(r, 0, false); walk(r, 0, [], tops.length > 1 ? [[0, n, []]] : [], null, null, n); });
  for (const a of areas.filter((x) => x.item && x.name)) { const l = areas.filter((x) => x.item && x.name === a.name); if (l.length > 1) { const q = apartBy(l.map((x) => { const p = []; for (let u = x.item.up; u; u = u.up) p.push(u.name); return p; }), 'the record'), name = a.name; l.forEach((x, i) => { x.name = name + q[i]; }); } }
  if (tops.length > 1) { areas[0].sizes = tops.map((r) => r.total); areas[0].len = Math.max(...areas[0].sizes); }

  // Tables that change length: find the field that holds each count. IBM needs it ahead of the table, in one fixed place.
  const loose = tops.map((r) => varies(r)), counts = tops.map(() => []);
  if (loose.some(Boolean)) {
    const find = (it, n) => {
      const all = fields.filter((f) => f.top === n && f.base === it.on && !f.ix.length && (!it.onOf || under(f.item, it.onOf)));
      if (!all.length) fail(it.name + ' depends on ' + it.on + ', which isn’t a plain field in this record. I need it in the record to know where each record ends.');
      if (all.length > 1) fail('Two fields are called ' + it.on + ', so I can’t tell which one ' + it.name + ' depends on.');
      const f = all[0];
      if (!['packed', 'binary', 'zoned'].includes(f.kind) || f.scale) fail(it.on + ' has to be a whole number to count ' + it.name + '.');
      if (f.view.length > (tops.length > 1 ? 1 : 0)) fail(it.on + ' counts ' + it.name + ' and also sits in a REDEFINES. I can’t read that.');
      return f;
    };
    const under = (it, name) => { for (let u = it.up; u; u = u.up) if (u.name === name) return true; return false; };
    const visit = (it, n, seen) => { if (it.on) { const f = find(it, n); if (seen.moving || f.off >= it.pos) fail(it.on + ' has to come before ' + it.name + ', ahead of any table that changes length.'); it.count = f; if (!counts[n].includes(f)) counts[n].push(f); } it.children.forEach((c) => visit(c, n, seen)); };
    tops.forEach((r, n) => {
      visit(r, n, {});
      // the count field itself can't sit behind a table that moves it
      for (const f of counts[n]) { const mover = first(r); if (mover && f.off >= mover.pos) fail(f.name + ' comes after a table that changes length, so its place can’t be known.'); }
    });
  }
  function first(it) { if (it.on) return it; for (const c of it.children) { const x = first(c); if (x) return x; } return null; }

  // Where every field of one record sits, for one set of counts. -1: this record doesn't have it.
  function shape(n, values) {
    const at = new Int32Array(fields.length).fill(-1), top = tops[n]; let id = fields.findIndex((f) => f.top === n);
    const len = (it) => { // one row of it
      if (!it.children.some(varies)) return it.one;
      let s = 0; const at = new Map();
      for (const c of it.children) {
        if (c.base) { s = Math.max(s, at.get(c.base) + total(c)); continue; }
        s += c.gap || 0; at.set(c, s); s += total(c);
      }
      return s;
    };
    const times = (it) => it.on ? values[counts[n].indexOf(it.count)] : it.occurs || 1;
    const total = (it) => len(it) * times(it);
    const go = (it, base, on) => {
      const one = len(it), t = times(it);
      for (let k = 0; k < (it.occurs || 1); k++) {
        const here = on && k < t, off = base + (here ? k * one : 0);
        if (it.p || fields[id].item === it) { at[id++] = here ? off : -1; continue; }
        let s = 0; const rel = new Map();
        for (const c of it.children) {
          if (c.base) { const p = varies(it) ? rel.get(c.base) : c.rel; go(c, off + p, here); s = Math.max(s, p + total(c)); continue; }
          if (varies(it)) { s += c.gap || 0; rel.set(c, s); go(c, off + s, here); s += total(c); }
          else { rel.set(c, c.rel); go(c, off + c.rel, here); }
        }
      }
    };
    go(top, 0, true);
    return { at, len: total(top) };
  }
  labels(fields, tops);
  const out = { name: tops[0].name, length: Math.max(...tops.map((r) => r.total)), fields, areas: areas.map(({ id, item, name, len, sizes, views, view, root, depth, top }) => ({ id, item, name, len, sizes, views, view, root, depth: depth || 0, top })) };
  out.moves = loose.some(Boolean); out.lens = tops.map((r) => r.total);
  if (out.moves) { out.shape = shape; out.counts = counts; out.limits = counts.map((l, n) => l.map((f) => { let lo = 0, hi = Infinity; const v = (it) => { if (it.count === f) { lo = Math.max(lo, 0); hi = Math.min(hi, it.occurs); } it.children.forEach(v); }; v(tops[n]); return [lo, hi]; })); }
  out.books = used; out.sync = items.some((i) => i.align > 1);   // The layout's lines in order: how deep each one stands and everything it says, named values too.
  const deep = (i) => { let d = 0; for (let u = i.up; u; u = u.up) if (!tops.includes(u)) d++; return d; }; out.order = items.map((i) => tops.includes(i) ? tops.length > 1 ? '|' : '' : deep(i) + ' ' + i.said).filter(Boolean).join('. ');
  return out;
}
// What to put after a name so that no two are the same. paths: the groups each one is in, from the inside out. A number comes last, and only for two in one group.
function apartBy(paths, none) {
  const most = Math.max(...paths.map((p) => p.length)); for (let d = 1; d <= most; d++) { const l = paths.map((p) => ' of ' + (p.slice(0, d).join(' of ') || none)); if (new Set(l).size === l.length) return l; }
  const n = {}; return paths.map((p) => { const g = p.length ? ' of ' + p.join(' of ') : most ? ' of ' + none : ''; n[g] = (n[g] || 0) + 1; return g + ' #' + n[g]; });
}
// The name each field goes by. In a file with several kinds of record, a field two kinds share keeps one name.
// Two fields with one name go by the groups they're in, the way COBOL tells them apart: AMT of DEBIT. Their order in the layout can't tell them apart, since two layouts can have the groups the other way round.
function labels(fields, tops) {
  const same = new Map(), one = (f) => f.item || f; // one line of the layout, however many times it occurs
  for (const f of fields) { f.label = f.name; if (!f.filler) { const k = f.top + ' ' + f.base; if (!same.has(k)) same.set(k, new Map()); same.get(k).set(one(f), ''); } }
  // The 01 on top isn't part of the name. A layout can leave it out, and then the 05s are still groups. A group called FILLER goes by something in it.
  const inside = (u, not) => { for (const x of u.children) { const n = x.name !== 'FILLER' && !not(x.name) ? x.name : inside(x, not); if (n) return n; } return null; }, holdsName = (u, n) => u.children.some((x) => x.name === n || holdsName(x, n)), within = (a, b) => { for (let u = a; u; u = u.up) if (u === b) return true; return false; };
  // The name has to be in that one alone. When two of them have a DATE in front, it says nothing about which is which.
  const called = (u, not, all) => { if (u.name !== 'FILLER') return u.name; const rest = all.filter((g) => !within(g, u) && !within(u, g)), n = inside(u, (x) => x === not || rest.some((g) => holdsName(g, x))); return 'FILLER' + (n ? ' with ' + n : ''); };
  const guessed = new Set(); // the ones that no name tells apart: "the record" and "FILLER" aren't names somebody gave
  for (const m of same.values()) if (m.size > 1) {
    const l = [...m.keys()], ups = l.map((x) => { const p = []; for (let u = x.up; u; u = u.up) if (!tops.includes(u)) p.push(u); return p; }), all = [...new Set(ups.flat())].filter((u) => u.name === 'FILLER'), paths = ups.map((p, i) => p.map((u) => called(u, l[i].name, all))), q = apartBy(paths, 'the record'), real = paths.map((p) => p.filter((n) => n !== 'FILLER').join(' of '));
    l.forEach((x, i) => { x.groups = paths[i].filter((n) => n !== 'FILLER'); m.set(x, q[i]); if (real.indexOf(real[i]) !== real.lastIndexOf(real[i])) guessed.add(x); });
  }
  for (const f of fields) if (!f.filler) f.label += same.get(f.top + ' ' + f.base).get(one(f));
  const like = (f) => (f.kind === 'text' || f.kind === 'left' || f.kind === 'float' ? f.kind : 'number') + (f.scale || 0), kinds = {};
  for (const f of fields) if (!f.filler) (kinds[f.label] = kinds[f.label] || new Set()).add(like(f));
  const top = (n) => tops[n].name && tops[n].name !== 'FILLER' && tops.filter((t) => t.name === tops[n].name).length === 1 ? tops[n].name : 'record ' + (n + 1);
  for (const f of fields) if (!f.filler) { f.byPlace = guessed.has(one(f)); if (kinds[f.label].size > 1) { const t = top(f.top); f.label += ' in ' + t; if (/^record \d+$/.test(t)) f.byPlace = true; } } // byPlace: nothing but its place tells it from another one
}

/* ---------- a DB2 unload's own description of itself ---------- */
function parseLoad(body) {
  const up = body.replace(/\s+/g, ' ');
  // a DECLARE TABLE or CREATE TABLE pasted with it gives the decimal places and the longest VARCHARs
  const types = {};
  for (const m of up.matchAll(/(?:DECLARE\s+\S+\s+TABLE|CREATE\s+TABLE\s+\S+(?:\s*\.\s*\S+)?)\s*\(((?:[^()]|\([^()]*\))*)\)/gi)) for (const c of m[1].split(/,(?![^(]*\))/)) {
    const x = /^\s*("[^"]+"|\S+)\s+([A-Z]+)(?:\s*\(\s*(\d+)\s*(?:,\s*(\d+)\s*)?\))?/i.exec(c);
    const tab = /(?:TABLE)\s+(\S+(?:\s*\.\s*[^\s(]+)?)|DECLARE\s+(\S+)/i.exec(/^DECLARE/i.test(m[0]) ? m[0].replace(/^DECLARE\s+(\S+)\s+TABLE/i, 'TABLE $1') : m[0])[1].replace(/["\s]/g, '').split('.').pop().toUpperCase();
    if (x) (types[tab] = types[tab] || {})[x[1].replace(/"/g, '').toUpperCase()] = { type: x[2].toUpperCase(), a: +x[3], b: +(x[4] || 0) };
  }
  const load = up.slice(up.search(/LOAD\s+DATA/i)), at = [...load.matchAll(/INTO\s+TABLE/gi)].map((m) => m.index), head = load.slice(0, at[0]);
  const odd = /\bFORMAT\s+(?!DELIMITED)(\w+)/i.exec(load);
  if (odd) fail('This unload is in DB2’s own ' + odd[1].toUpperCase() + ' format, which only DB2 can read. Unload it again without FORMAT ' + odd[1].toUpperCase() + '.');
  if (/\bCONTINUEIF\b/i.test(load)) fail('This LOAD statement joins records with CONTINUEIF. I can’t read that.');
  const page = /\bUNICODE\b/i.test(head) ? 'utf8' : /\bASCII\b/i.test(head) ? 'ascii' : null, ccsid = /CCSID\s*\(\s*0*(\d+)/i.exec(head);
  const encoding = page || (ccsid && ({ 37: '037', 1047: '1047', 500: '500', 1140: '1140', 290: '930', 1027: '939', 833: '933', 836: '935', 1390: '930', 5026: '930', 1399: '939', 5035: '939', 5123: '939', 1364: '933', 1388: '935', 1371: '937', 1159: '937', 1208: 'utf8', 367: 'ascii' })[ccsid[1]]) || null;
  const tops = [], fields = [], when = [];
  at.forEach((from, n) => {
    const part = load.slice(from, at[n + 1]);
    const name = (/INTO\s+TABLE\s+((?:"[^"]*"|[^\s."(]+)(?:\s*\.\s*(?:"[^"]*"|[^\s."(]+))?)/i.exec(part) || [, 'TABLE ' + (n + 1)])[1].replace(/["\s]/g, '').split('.').pop().toUpperCase();
    const w = /WHEN\s*\(\s*(\d+)\s*(?::\s*(\d+)\s*)?\)\s*=\s*(?:X'([0-9A-F]+)'|'([^']*)')/i.exec(part);
    if (!w && /\bWHEN\b/i.test(part)) fail('I can’t read the WHEN in this LOAD statement.');
    when.push(w && { off: +w[1] - 1, hex: w[3] && w[3].toUpperCase(), text: w[4], len: w[3] ? w[3].length / 2 : w[4].length });
    let s = part.replace(/WHEN\s*\([^)]*\)\s*=\s*(X?'[^']*'|\S+)/i, ' '), i = s.indexOf('(', s.toUpperCase().indexOf(name)), d = 0, j = i;
    if (i < 0) fail('This LOAD statement has no list of columns.');
    for (; j < s.length; j++) { if (s[j] === '(') d++; else if (s[j] === ')' && !--d) break; }
    if (d) fail('This LOAD statement stops in the middle.');
    tops.push({ name });
    const start = fields.length; let prev = null;
    for (const raw of s.slice(i + 1, j).split(/,(?![^(]*\))/)) {
      const c = raw.trim(); if (!c) continue;
      const m = /^("[^"]+"|[^\s(]+)\s*(.*)$/.exec(c); if (!m) fail('I can’t read this column in the LOAD statement: "' + c.slice(0, 40) + '"');
      const col = m[1].replace(/"/g, '').toUpperCase(); let r = m[2];
      const p = /POSITION\s*\(\s*(\*|\d+)\s*(?:\+\s*(\d+)\s*)?(?::\s*(\d+)\s*)?\)/i.exec(r), nul = /NULLIF\s*\(?\s*\(?\s*"?([\w$#@]+)"?\s*(?::\s*\d+\s*)?\)?\s*=\s*(X'([0-9A-F]+)'|'([^']*)')/i.exec(r);
      r = r.replace(/POSITION\s*\([^)]*\)/i, ' ').replace(/(NULLIF|DEFAULTIF)\b.*$/i, ' ').trim().toUpperCase();
      const f = { i: fields.length, ix: [], top: n, view: [], base: col, name: col, pic: r, off: -1, len: 0, scale: 0, signed: true, filler: false };
      const T = (types[name] || (at.length === 1 && Object.keys(types).length === 1 ? Object.values(types)[0] : {}))[col] || {}, size = /\(\s*(\d+)\s*(?:,\s*(\d+)\s*)?\)/.exec(r), a = size ? +size[1] : 0, b = size && size[2] !== undefined ? +size[2] : null;
      const left = (why, len) => { f.kind = 'left'; f.why = why; f.len = len || 0; f.raw = /raw bytes|large object|row number/.test(why); };
      const span = p && p[3] ? +p[3] - (p[1] === '*' ? 0 : +p[1]) + 1 : 0;
      const kind = r.replace(/\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();
      if (/\b(CLOBF|BLOBF|DBCLOBF|CLOB|BLOB|DBCLOB|XML)\b/.test(kind)) { left('a large object, and DB2 keeps those in files of their own', span || a || 0); if (/^VAR/.test(kind)) { f.counted = true; f.len = (a || 0) + 2; f.open = !a; } }
      else if (/^DECFLOAT EXTERNAL/.test(kind)) Object.assign(f, { kind: 'text', len: span || a, asNumber: true });
      else if (/^DECFLOAT/.test(kind)) left('a DECFLOAT number', span || (a === 16 || T.a === 16 ? 8 : 16));
      else if (/^(VARCHAR|LONG VARCHAR)\b/.test(kind)) Object.assign(f, { kind: 'text', counted: true, len: (T.a || a || 0) + 2, open: !(T.a || a) });
      else if (/^(VARGRAPHIC|LONG VARGRAPHIC)\b/.test(kind)) Object.assign(f, { kind: 'text', counted: true, chars: page === 'utf8' ? 'national' : 'pair', len: (T.a || a || 0) * 2 + 2, open: !(T.a || a) });
      else if (/^GRAPHIC/.test(kind)) Object.assign(f, { kind: 'text', chars: page === 'utf8' ? 'national' : 'pair', len: span || a * 2 });
      else if (/^SMALLINT(?! EXT)/.test(kind)) Object.assign(f, { kind: 'binary', digits: 5, len: 2 });
      else if (/^BIGINT(?! EXT)/.test(kind)) Object.assign(f, { kind: 'binary', digits: 19, len: 8 });
      else if (/^(INTEGER|INT|SMALLINT|BIGINT|DECIMAL|DEC|FLOAT) EXTERNAL/.test(kind)) { const sc = b !== null ? b : T.type && /^(DEC|DECIMAL|NUM|NUMERIC)$/.test(T.type) ? T.b : /^INT|^SMALL|^BIG/.test(kind) ? 0 : null; Object.assign(f, /^FLOAT/.test(kind) || sc === null ? { kind: 'text', len: span || a, asNumber: true } : { kind: 'edited', len: span || a, scale: sc, implied: b !== null }); }
      else if (/^INT/.test(kind)) Object.assign(f, { kind: 'binary', digits: 10, len: 4 });
      else if (/^DEC\w* ZONED/.test(kind)) Object.assign(f, { kind: 'zoned', digits: span || a, len: span || a, scale: b !== null ? b : T.b || 0, sign: 'trail' });
      else if (/^DEC/.test(kind)) {
        const digits = T.a || (span ? 0 : a), len = span || (digits >> 1) + 1, sc = b !== null ? b : T.type ? T.b : null;
        if (sc === null) left('the LOAD statement doesn’t say how many decimal places it has. Paste the table’s DECLARE or CREATE TABLE with it', len);
        else Object.assign(f, { kind: 'packed', digits: digits || len * 2 - 1, len, scale: sc });
      } else if (/^(FLOAT|REAL|DOUBLE)/.test(kind)) Object.assign(f, { kind: 'float', len: span || (/^REAL/.test(kind) || (a && a < 22) ? 4 : 8) });
      else if (/^(DATE|TIME|TIMESTAMP)/.test(kind)) Object.assign(f, { kind: 'text', len: span || a || (/^DATE/.test(kind) ? 10 : /^TIMESTAMP/.test(kind) ? 26 : 8) });
      else if (/^CHAR/.test(kind) || (!kind && span)) Object.assign(f, { kind: 'text', len: span || a || 1 });
      else if (/^BINARY/.test(kind)) left('raw bytes', span || a);
      else if (/^ROWID/.test(kind)) Object.assign(f, { kind: 'text', counted: true, len: 42 }), left('a row number DB2 made up', 42), f.counted = true;
      else fail(col + ': I can’t read a DB2 ' + (kind || 'column with no type') + ' column yet.');
      if (/BIT DATA/.test(r)) left('raw bytes', f.len);
      if (!f.len) fail(col + ': the LOAD statement doesn’t say how long it is.');
      f.off = p && p[1] !== '*' ? +p[1] - 1 : prev && prev.fixed ? prev.off + prev.len + +(p && p[2] || 0) : prev ? -1 : 0;
      if (p && p[1] === '*') f.skip = +(p[2] || 0);
      f.follows = !(p && p[1] !== '*'); f.fixed = f.off >= 0 && !(f.counted && f.follows) && !f.open;
      if (/^DSN_NULL_IND/.test(col)) f.filler = true;
      if (nul) f.nul = { ref: nul[1].toUpperCase(), hex: nul[3] && nul[3].toUpperCase(), text: nul[4] };
      fields.push(f); prev = f;
    }
    // a VARCHAR whose length nobody gave runs up to whatever comes next
    const mine = fields.slice(start); if (!mine.length) fail('This LOAD statement has no list of columns.');
    mine.forEach((f, k) => {
      if (f.nul) { if (/^\d+$/.test(f.nul.ref)) f.nul.off = +f.nul.ref - 1; else { f.nul.field = mine.find((x) => x.base === f.nul.ref); if (!f.nul.field) fail(f.base + ': its NULLIF names ' + f.nul.ref + ', which isn’t in the list.'); } }
      if (f.open && f.off >= 0) { const nx = mine.slice(k + 1).find((x) => !x.follows), lim = [nx && nx.off, f.nul && f.nul.off > f.off ? f.nul.off : null].filter((x) => x > f.off); if (lim.length) { f.len = Math.min(...lim) - f.off; f.open = false; } }
    });
  });
  if (tops.length > 1 && when.some((w) => !w)) fail('This LOAD statement fills ' + tops.length + ' tables and doesn’t say how to tell their records apart.');
  const areas = tops.length > 1 ? [{ id: 0, root: true, name: 'The record', views: tops.map((x) => x.name), view: { hex: when }, depth: 0 }] : [];
  if (areas.length) for (const f of fields) f.view = [[0, f.top, []]];
  labels(fields, tops);
  // DB2 puts a byte beside each column that can be null. When no column says it reads that byte, what it holds is news.
  const idle = fields.filter((f) => f.filler && !fields.some((x) => x.top === f.top && x.nul && (x.nul.field === f || x.nul.off >= f.off && x.nul.off < f.off + f.len && f.off >= 0))).map((f) => f.name);
  // a file whose VARCHARs aren't padded: every place after the first one moves
  const moves = fields.some((f) => (f.follows && f.off < 0) || f.open || f.counted);
  const span = tops.map((_, n) => Math.max(...fields.filter((f) => f.top === n).map((f) => Math.max(f.off + f.len, f.nul && f.nul.off !== undefined ? f.nul.off + 1 : 0))));
  const open = tops.map((_, n) => fields.some((f) => f.top === n && (f.open || (f.follows && f.off < 0))));
  const out = { name: tops[0].name, length: Math.max(...span), lens: span, fields, areas, db2: true, idle, encoding, order: load.slice(at[0]).trim().toUpperCase(), moves: false, openEnd: open.some(Boolean), when, books: [] };
  out.float = /\bFLOAT\s*\(\s*IEEE\s*\)/i.test(head) ? 'be' : 'hfp'; // LOAD takes IBM's own unless it says otherwise
  if (ccsid && !encoding) out.ccsid = ccsid[1];
  // bytes between the columns that no column names
  out.holes = tops.reduce((sum, _, n) => {
    if (open[n]) return sum;
    const used = new Uint8Array(span[n]), w = when[n]; if (w) used.fill(1, w.off, w.off + w.len);
    for (const f of fields) if (f.top === n) { used.fill(1, f.off, f.off + f.len); if (f.nul && f.nul.off !== undefined) used[f.nul.off] = 1; }
    return sum + used.reduce((s, x) => s + !x, 0);
  }, 0);
  if (moves) out.trace = (b, p, z, n) => { // walks one record, since each place depends on the lengths before it
    const pos = new Int32Array(fields.length).fill(-1); let next = 0;
    for (const f of fields) {
      if (f.top !== n) continue;
      const off = f.follows ? next + (f.skip || 0) : f.off; pos[f.i] = off;
      let len = f.len;
      if (f.counted) { if (p + off + 2 > z) return { at: pos, len: -1 }; const c = (b[p + off] << 8) | b[p + off + 1]; len = 2 + c * (f.chars ? 2 : 1); }
      next = off + len;
    }
    return { at: pos, len: next };
  };
  if (/FORMAT\s+DELIMITED/i.test(load)) {
    const mark = (w, d) => { const m = new RegExp(w + "\\s+(?:X'([0-9A-F]{2})'|'(.)')", 'i').exec(load); return m ? (m[1] ? { hex: parseInt(m[1], 16) } : { ch: m[2] }) : { ch: d }; };
    out.delimited = { sep: mark('COLDEL', ','), quote: mark('CHARDEL', '"'), point: mark('DECPT', '.') };
  }
  return out;
}
// The fields that are read once a reading is chosen for every shared area.
const isRule = (v) => v !== null && typeof v === 'object';
const activeFields = (layout) => layout.fields.filter((f) => f.view.every(([a, v]) => isRule(layout.areas[a].view) || layout.areas[a].view === v));

/* ---------- finding the records in a file ---------- */
const LINES = [[13, 10], [10], [0x15], [0x25], [13, 0x25], [13, 0x15], [13]];
const comma = (n) => n.toLocaleString('en-US');
// measure(p, z) says how long the record starting at p is: {len}, {len: -1} when nobody can know, or {err} when it can't be a record.
function frame(bytes, layout, measure, varied) {
  const L = layout.length, size = bytes.length;
  if (!size) fail('This file is empty.');
  const words = !layout.fields.some((f) => /^(packed|binary|left|float)$/.test(f.kind) || f.chars || f.counted);
  let why = null;
  const fits = (starts, ends) => { // does every record hold what the layout needs?
    for (let i = 0; i < starts.length; i++) {
      const m = measure(starts[i], ends[i]), n = ends[i] - starts[i];
      if (m.err) { why = why || 'Record ' + comma(i + 1) + ': ' + m.err; return false; }
      if (m.len > n) { why = why || 'Record ' + comma(i + 1) + ' is ' + n + ' bytes long and the layout needs ' + m.len + '.'; return false; }
      if (!varied && n !== L) return false;
    }
    return true;
  };
  // Each record starts with its own length (RDW). IBM counts the 4 length bytes in it and some PC compilers don't. Blocks can carry a length too (BDW).
  if (size >= 5 && bytes[2] === 0 && bytes[3] === 0) for (const [block, extra] of [[1, 0], [0, 0], [0, 4]]) { // blocks first: a file of blocks also reads as one long record per block
    let at = 0, stop = 0; const starts = [], ends = [];
    while (at + 4 <= size) {
      if (block && at === stop) { const n = (bytes[at] << 8) | bytes[at + 1]; if (n < 9 || bytes[at + 2] || bytes[at + 3] || at + n > size) break; stop = at + n; at += 4; }
      const n = ((bytes[at] << 8) | bytes[at + 1]) + extra;
      if (n < 5 || bytes[at + 2] || bytes[at + 3] || at + n > (block ? stop : size)) break;
      starts.push(at + 4); ends.push(at + n); at += n;
    }
    if (at !== size || !starts.length) continue;
    if (fits(starts, ends)) return { starts, ends, how: 'each record starts with its length' };
    if (starts.length > 1 && !extra) {
      if (varied) fail(why);
      fail('The records in this file aren’t all ' + L + ' bytes long, which is what the layout says. If their length really does change, the layout is missing the part that says so.');
    }
  }
  if (varied) {
    why = null;
    // One after another, each as long as its own counts say, with or without a line end between them.
    for (const nl of words ? [...LINES, []] : [[], ...LINES]) { // text with line ends is lines, even when it could also be cut up without them
      let at = 0, bad = false; const starts = [], ends = [];
      while (at < size) {
        const m = measure(at, size);
        if (m.err || m.len < 1 || at + m.len > size) { bad = true; if (!nl.length && !why) why = 'Record ' + comma(starts.length + 1) + ': ' + (m.err || (m.len < 0 ? 'nothing in it says where it ends.' : 'the file stops before the record does.')); break; }
        starts.push(at); at += m.len; ends.push(at);
        if (nl.length && at < size) { if (nl.some((c, j) => bytes[at + j] !== c)) { bad = true; break; } at += nl.length; }
      }
      const empty = (i) => { for (let p = starts[i]; p < ends[i]; p++) if (bytes[p] && bytes[p] !== 0x40 && bytes[p] !== 0x20 && bytes[p] !== 0x30 && bytes[p] !== 0xf0) return false; return true; };
      if (!bad && !nl.length && size % L === 0 && starts.some((_, i) => empty(i))) { // records of one length, filled out with zeros
        const slots = Array.from({ length: size / L }, (_, i) => i * L); if (fits(slots, slots.map((s) => s + L))) return { starts: slots, ends: slots.map((s) => s + L), how: 'one after another, ' + L + ' bytes each' }; why = null;
      }
      if (!bad && (!nl.length || starts.length > 1 || ends[0] < size)) return { starts, ends, how: nl.length ? 'one record per line' : 'one after another, each as long as its own counts say' };
    }
  }
  // Regular line ends after every record.
  for (const nl of LINES) {
    const step = L + nl.length, count = Math.floor((size + nl.length) / step);
    if (!count || (count * step !== size && count * step - nl.length !== size)) continue;
    let ok = true;
    for (let i = 0; i < count && ok; i++) for (let j = 0; j < nl.length; j++) { const p = i * step + L + j; if (p < size && bytes[p] !== nl[j]) { ok = false; break; } }
    if (!ok || !(count > 1 || size === step)) continue;
    const starts = Array.from({ length: count }, (_, i) => i * step);
    if (!varied || fits(starts, starts.map((s) => s + L))) return { starts, ends: varied ? starts.map((s) => s + L) : undefined, how: 'one record per line' };
  }
  // Plain text whose lines lost their trailing spaces.
  if (words && bytes.includes(10)) {
    const starts = [], ends = [];
    let at = 0;
    while (at < size) {
      let e = bytes.indexOf(10, at); if (e < 0) e = size;
      let stop = e; if (stop > at && bytes[stop - 1] === 13) stop--;
      const m = varied ? measure(at, stop) : { len: L };
      if (m.err) fail('Line ' + comma(starts.length + 1) + ': ' + m.err);
      if (m.len >= 0 && stop - at > Math.max(m.len, varied ? L : 0)) fail('Line ' + comma(starts.length + 1) + ' is ' + (stop - at) + ' characters long and the layout says ' + m.len + '.');
      if (stop > at || e < size - 1) { starts.push(at); ends.push(stop); }
      at = e + 1;
    }
    return { starts, ends, cut: true, how: 'one record per line' };
  }
  if (size % L === 0) {
    const starts = Array.from({ length: size / L }, (_, i) => i * L);
    if (!varied) return { starts, how: 'one after another' };
    const first = why; why = null;
    if (fits(starts, starts.map((s) => s + L))) return { starts, ends: starts.map((s) => s + L), how: 'one after another, ' + L + ' bytes each' };
    why = first || why;
  }
  if (layout.openEnd && layout.fields.some((f) => f.open)) fail('I can’t find where each record ends. The LOAD statement doesn’t say how long ' + layout.fields.filter((f) => f.open).pop().name + ' can get. Paste the table’s DECLARE or CREATE TABLE with it.');
  if (varied) fail('I can’t find where each record ends. ' + (why || 'The layout and the file don’t fit together.') + ' Either the layout belongs to a different file or the file changed on the way here.');
  fail('This file is ' + comma(size) + ' bytes and the layout says ' + L + ' bytes a record. That comes out to ' + comma(Math.floor(size / L)) + ' records with ' + (size % L) + ' bytes left over, so either the layout belongs to a different file or the file changed on the way here.');
}

// A VSAM file printed by IDCAMS (PRINT, in DUMP or HEX format), turned back into the bytes it was printed from.
const HEADING = /^(KEY OF RECORD|RBA OF RECORD|RELATIVE RECORD NUMBER|RECORD SEQUENCE NUMBER)\s*-\s*\S/;
function unprint(bytes) {
  const look = (T) => { let s = ''; const n = Math.min(bytes.length, 6000); for (let i = 0; i < n; i++) s += T[bytes[i]]; return s; };
  const hit = (s) => /(^|[\r\n\u0085]|\s)[ 01-]?(KEY OF RECORD|RBA OF RECORD|RELATIVE RECORD NUMBER|RECORD SEQUENCE NUMBER)\s*-\s*[0-9A-F]/.test(s) && (/LISTING OF|IDCAMS/.test(s) || /[\r\n\u0085][ 01-]?\s*000000 +[0-9A-F]{2,8}/.test(s) || /[\r\n\u0085][ 01-]?[0-9A-F]{8,}\s*[\r\n\u0085]/.test(s));
  let T = table('ascii');
  if (!hit(look(T))) { T = table('037'); const s = look(T); if (!hit(s) && !(/LISTING OF|IDCAMS/.test(s) && /(KEY|RBA) OF RECORD/.test(s))) return null; }
  let text = ''; { const parts = []; for (let i = 0; i < bytes.length; i += 8192) { let s = ''; for (let j = i; j < Math.min(bytes.length, i + 8192); j++) s += T[bytes[j]]; parts.push(s); } text = parts.join(''); }
  let lines = text.split(/\r\n|[\r\n\u0085]/);
  if (lines.length < 3) { // no line ends at all: print files are 121, 125, 133 or 137 wide
    const w = [121, 125, 133, 137, 120, 132].find((n) => text.length % n === 0 && HEADING.test(((text.match(new RegExp('[\\s\\S]{' + n + '}', 'g')) || []).find((l) => HEADING.test(l.slice(1)) || HEADING.test(l)) || '').replace(/^[ 01-](?=[KR])/, '')));
    if (w) lines = text.match(new RegExp('[\\s\\S]{' + w + '}', 'g'));
  }
  const marked = lines.some((l) => /^[ 01+-]/.test(l) && HEADING.test(l.slice(1))); // the first column tells the printer how to move
  const out = [], starts = [], ends = []; let open = false, said = null, dump = 0, hex = 0, kept = 0;
  const shut = () => { if (!open) return; if (out.length === starts[starts.length - 1]) fail('Record ' + comma(starts.length) + ' of this listing has no bytes under it that I can read. Print it again with DUMP or HEX. CHARACTER loses bytes.'); ends.push(out.length); };
  for (const raw of lines) {
    const l = (marked ? raw.slice(1) : raw).replace(/\s+$/, ''); let m;
    if (!l) continue;
    if (HEADING.test(l)) { shut(); open = true; starts.push(out.length); hex = 0; continue; }
    if ((m = /NUMBER OF RECORDS PROCESSED WAS (\d+)/.exec(l))) { said = +m[1]; continue; }
    if (!open) continue;
    const at = out.length - starts[starts.length - 1];
    if ((m = /^\s*([0-9A-F]{6})\s+((?:[0-9A-F]{2,8}\s+)+)\*/.exec(l))) {
      if (parseInt(m[1], 16) !== at) fail('Record ' + comma(starts.length) + ' of this listing jumps from byte ' + at + ' to byte ' + parseInt(m[1], 16) + ', so a line is missing.');
      const h = m[2].replace(/\s+/g, ''); if (h.length % 2) fail('Record ' + comma(starts.length) + ' of this listing has half a byte in it.');
      for (let i = 0; i < h.length; i += 2) out.push(parseInt(h.substr(i, 2), 16)); dump++; continue;
    }
    if (/^[0-9A-F]+$/.test(l) && l.length % 2 === 0 && (l.length >= 2) && !dump) { for (let i = 0; i < l.length; i += 2) out.push(parseInt(l.substr(i, 2), 16)); hex++; kept++; continue; }
    if (/^\s*(IDCAMS|LISTING OF|IDC\d)/.test(l) || /\bPAGE\s+\d+/.test(l)) continue;
    if (dump || kept) fail('I can’t read this line of the listing, in record ' + comma(starts.length) + ': "' + l.slice(0, 50) + '"');
    fail('This listing was printed in CHARACTER format, which loses bytes. Print it again with DUMP or HEX.');
  }
  shut();
  if (said !== null && said !== starts.length) fail('The listing says it printed ' + comma(said) + ' records and I found ' + comma(starts.length) + '.');
  return { bytes: Uint8Array.from(out), starts, ends, how: 'an IDCAMS listing', said };
}

/* ---------- reading one field ---------- */
const BAD = Symbol('unreadable'), NONE = Symbol('not in this record');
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
      if (i === at) { if (z < 10) return BAD; neg = z === 13 || z === 11; } else if (z !== 15 && !(z === 12 && f.sign === 'none' && i === n - 1 && !f.view.length)) return BAD; // an unsigned number can still end with IBM’s plus sign. Not where the layout also has other names for the bytes: there 12C can be letters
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
function unsigned(t) { // takes the sign and the dollar mark off
  const bare = (x) => x.replace(/^ +| +$/g, ''); let s = bare(t).toUpperCase(), neg = false, m; // spaces only: a tab or a line break is something else that's in there
  if ((m = /^\((.*)\)$/.exec(s))) { neg = true; s = bare(m[1]); }
  else if ((m = /^(.*?) *(CR|DB|-|\+)$/.exec(s))) { neg = m[2] !== '+'; s = bare(m[1]); }
  else if ((m = /^\$? *([-+]) *(.*)$/.exec(s))) { neg = m[1] === '-'; s = (s[0] === '$' ? '$' : '') + m[2]; }
  return { neg, s: s.replace(/^\$ */, '').replace(/^\*+/, '') };
}
// powers: only where a program wrote the number out, beside a real number field. In a letters field 1E3 is a branch or a product code, not a thousand.
function parseWritten(t, powers) {
  let { neg, s } = unsigned(t), m;
  if (powers && (m = /^(\d+)(?:\.(\d*))?E([-+]?\d{1,2})$/.exec(s))) { // 0E-7 and 1.5E3, the way Java writes some decimals
    let d = m[1] + (m[2] || ''), k = (m[2] || '').length - +m[3]; if (k < 0) { d += '0'.repeat(-k); k = 0; } while (k && d.endsWith('0')) { d = d.slice(0, -1); k--; }
    const v = BigInt(d || '0'); if (v && k > 30) return BAD; return { v: neg ? -v : v, scale: v ? k : 0 };
  }
  if (!/^(\d{1,3}(,\d{3})+|\d+)?(\.\d*)?$/.test(s) || !/\d/.test(s)) return BAD;
  s = s.replace(/,/g, '');
  const dot = s.indexOf('.');
  let frac = dot < 0 ? '' : s.slice(dot + 1).replace(/0+$/, '');
  const v = BigInt((dot < 0 ? s : s.slice(0, dot)) + frac || '0');
  return { v: neg ? -v : v, scale: frac.length };
}

/* ---------- floating point (COMP-1, COMP-2) ---------- */
const FLOATS = { hfp: 'IBM’s own floating point', be: 'IEEE floating point', le: 'IEEE floating point, PC byte order' };
// How finely each kind can tell two numbers apart: as a share of the number at worst, and the exact step at one number.
const grain = (len, form) => len === 4 ? (form === 'hfp' ? 2 ** -20 : 2 ** -23) : 2 ** -52;
// Everything below is worked out exactly, in whole numbers: a value is n times 2 to the b, over 10 to the d.
// A floating point field's own number, and the next number that field could hold in the direction of another one.
function held(hex, len, form) {
  const pairs = hex.match(/[0-9A-F]{2}/gi) || ['0']; if (form === 'le') pairs.reverse(); const w = BigInt('0x' + pairs.join('')), bits = BigInt(len * 8), sign = (w >> (bits - 1n)) & 1n;
  if (form === 'hfp') { const digits = (len - 1) * 2; let m = w & ((1n << BigInt(digits * 4)) - 1n), e = Number((w >> BigInt(digits * 4)) & 127n) - 64 - digits; while (m && m < 1n << BigInt(digits * 4 - 4)) { m <<= 4n; e--; } return { m, b: e * 4, neg: !!sign, low: 1n << BigInt(digits * 4 - 4), down: 4, cuts: true }; }
  const p = len === 4 ? 23 : 52, E = Number((w >> BigInt(p)) & BigInt(len === 4 ? 255 : 2047)), f = w & ((1n << BigInt(p)) - 1n), bias = (len === 4 ? 127 : 1023) + p;
  return { m: E ? f | (1n << BigInt(p)) : f, b: (E || 1) - bias, neg: !!sign, low: E > 1 ? 1n << BigInt(p) : -1n, down: 1 };
}
const together = (...l) => { const b = Math.min(...l.map((x) => x.b)), d = Math.max(...l.map((x) => x.d || 0)); return l.map((x) => (x.n << BigInt(x.b - b)) * 10n ** BigInt(d - (x.d || 0))).concat([[b, d]]); }; // the same yardstick for all of them
const gap = (x) => (x < 0n ? -x : x);
// Is h what a field ends up holding when the number w is stored in it? digits: how many digits it takes to write w.
// It has to be the nearest number the field could hold. IBM's own kind can also just cut off what doesn't fit, as long as w is no longer than what the field is good for.
function holds(h, len, w, digits) {
  const n = h.neg ? -h.m : h.m; if (!h.m) return w.n === 0n;
  const [a, b] = together({ n, b: h.b }, w); if (a === b) return true; if ((a < 0n) !== (b < 0n) || !b) return false;
  const away = gap(b) > gap(a), next = away ? { n: (h.m + 1n) * (h.neg ? -1n : 1n), b: h.b } : h.m === h.low ? { n: ((h.m << BigInt(h.down)) - 1n) * (h.neg ? -1n : 1n), b: h.b - h.down } : { n: (h.m - 1n) * (h.neg ? -1n : 1n), b: h.b };
  const [x, y, z, unit] = together({ n, b: h.b }, w, next), off = gap(x - y);
  if (tooFar(off, unit)) return false; const half = gap(z - y); // halfway between two, IBM goes up and the others go to the even one
  return off < half || off === half && (h.cuts ? !away : !(h.m & 1n)) || !!h.cuts && away && digits <= (len === 4 ? 7 : 16) && off < gap(z - x);
}
// Whatever a field can't hold, half a cent is the most that's passed over.
const tooFar = (off, [b, d]) => b < 0 ? off * 200n > 10n ** BigInt(d) << BigInt(-b) : (off << BigInt(b)) * 200n > 10n ** BigInt(d);
const digitsOf = (n) => gap(n).toString().replace(/0+$/, '').length;
const cell = new DataView(new ArrayBuffer(8));
function readFloat(b, p, len, form) {
  if (form === 'hfp') {
    let m = 0; for (let i = 1; i < len; i++) m = m * 256 + b[p + i];
    if (len === 8 && m > Number.MAX_SAFE_INTEGER) { let n = 0n; for (let i = 1; i < 8; i++) n = (n << 8n) | BigInt(b[p + i]); m = Number(n); }
    return m ? (b[p] & 128 ? -1 : 1) * m * 16 ** ((b[p] & 127) - 64 - (len - 1) * 2) : 0;
  }
  for (let i = 0; i < len; i++) cell.setUint8(i, b[p + i]);
  const v = len === 4 ? cell.getFloat32(0, form === 'le') : cell.getFloat64(0, form === 'le');
  return Number.isFinite(v) ? v : BAD;
}
// The fewest digits that still name this number, given how finely it's stored.
function shortest(v, eps) { for (let d = 1; d < 17; d++) { const t = +v.toPrecision(d); if (Math.abs(t - v) <= Math.abs(v) * eps) return d; } return 17; }
// Real numbers are mostly short ones like 123.45, and the wrong way of reading them makes long ones. That tells the three ways apart.
function guessFloat(bytes, spots, eb) {
  const best = Object.keys(FLOATS).map((form) => {
    let score = 0, n = 0;
    for (const [p, len] of spots) {
      let zero = true; for (let i = 0; i < len; i++) if (bytes[p + i]) zero = false;
      if (zero) continue;
      const v = readFloat(bytes, p, len, form); n++;
      if (v === BAD) { score += 40; continue; }
      const a = Math.abs(v);
      score += v ? shortest(v, grain(len, form)) : 40; if (a && (a < 1e-9 || a > 1e15)) score += 20;
      if (form === 'hfp' && !(bytes[p + 1] >> 4)) score += 10;
    }
    return [n ? score / n + (form === (eb ? 'hfp' : 'le') ? 0 : form === 'hfp' ? 1.2 : 0.6) : form === (eb ? 'hfp' : 'le') ? 0 : 1, form, n];
  }).sort((a, b) => a[0] - b[0]);
  // Too close to call: the numbers look as good read another way.
  return { form: best[0][1], sure: best[0][2] === 0 || best[1][0] - best[0][0] > 1.5, score: Object.fromEntries(best.map(([s, f, n]) => [f, s * n])) };
}
// A number beside a floating point one, written any way parseWritten takes, or with a power of ten. Commas count only where they split thousands: 1,2345 isn't 12345.
const plainReal = (t) => { const { neg, s } = unsigned(t); return s.length < 1000 && /^(\d{1,3}(,\d{3})+|\d+)?(\.\d*)?(E[-+]?\d{1,9})?$/.test(s) && /^[\d,.]*\d/.test(s) ? (neg ? '-' : '') + s.replace(/,/g, '') : null; };
const parseReal = (t) => { const s = plainReal(t), e = s && /E[-+]?(\d+)$/.exec(s); return s === null || e && +e[1] > 400 ? BAD : Number(s); };

/* ---------- the two kinds of file ---------- */
const PC_SETS = Object.values(PC_TWO);
const isEbcdic = (enc) => !(enc === 'ascii' || enc === 'utf8' || PC_SETS.includes(enc));
const DECODERS = {};
const decode = (enc, b) => (DECODERS[enc] = DECODERS[enc] || new TextDecoder(enc === 'utf8' ? 'utf-8' : enc, { ignoreBOM: true })).decode(b); // a byte order mark inside a field is three bytes that somebody put there

// Everything it takes to read a file with a layout, for one character set.
function reader(bytes, layout, enc, form, little) { // little: COMP-5 with its small end first, the way a PC stores it
  const T = table(PC_SETS.includes(enc) ? 'ascii' : enc), eb = isEbcdic(enc), lang = TWO[enc], pad = eb ? 0x40 : 0x20;
  const strange = (h, l) => '\ufffd(' + ((h << 8) | l).toString(16).toUpperCase().padStart(4, '0') + ')'; // keeps two different unknown characters different
  const one = (b) => T[b] === '\ufffd' ? '\ufffd(' + b.toString(16).toUpperCase() + ')' : T[b];
  const pairs = (p, z) => { let s = ''; for (; p + 1 < z; p += 2) { const c = pairText(bytes, p, p + 2, lang); s += c === '\ufffd' ? strange(bytes[p], bytes[p + 1]) : c; } if (p < z) s += '\ufffd(half a character, ' + bytes[p].toString(16).toUpperCase() + ')'; return s; };
  function words(f, p, z) {
    if (f.counted) {
      const n = ((bytes[p] << 8) | bytes[p + 1]) * (f.chars ? 2 : 1);
      if (n > f.len - 2 && !f.open || p + 2 + n > z) return BAD;
      p += 2; z = p + n;
    }
    if (f.chars === 'national') { let s = ''; for (; p + 1 < z; p += 2) s += String.fromCharCode((bytes[p] << 8) | bytes[p + 1]); return s.replace(/[ \u3000]+$/, ''); }
    if (f.chars === 'pair' && eb) return pairs(p, z).replace(/[ \u3000]+$/, '');
    if (!f.counted || eb) while (z > p && bytes[z - 1] === pad) z--;
    if (enc === 'utf8' || PC_SETS.includes(enc)) { for (let i = p; i < z; i++) if (bytes[i] > 127) { const s = decode(enc, bytes.subarray(p, z)).replace(/[ \u3000]+$/, ''); return s.includes('\ufffd') ? s + '(' + hexOf(bytes, p, z) + ')' : s; } }
    let s = '';
    if (lang) { // one-byte text with two-byte stretches in it, each between a shift-out and a shift-in
      while (p < z) { if (bytes[p] !== 0x0e) { s += one(bytes[p++]); continue; } let e = ++p; while (e < z && bytes[e] !== 0x0f) e += 2; s += pairs(p, Math.min(e, z)); if (e >= z) s += '\ufffd(cut off)'; p = e + 1; }
      return s.replace(/[ \u3000]+$/, '');
    }
    for (; p < z; p++) s += one(bytes[p]);
    return s.replace(/ +$/, '');
  }
  function value(f, p, z) { // the number in one field, as a whole number at the field's scale
    if (f.kind === 'zoned' && f.blankIsZero) { let i = p; const e = Math.min(p + f.len, z); while (i < e && bytes[i] === pad) i++; if (i >= e) return 0n; }
    if (p + f.len > z && f.kind !== 'edited') return BAD;
    if (f.kind === 'packed') return readPacked(bytes, p, f.len);
    if (f.kind === 'binary') { if (!f.native || !little) return readBinary(bytes, p, f.len, f.signed); return readBinary(Uint8Array.from(bytes.subarray(p, p + f.len)).reverse(), 0, f.len, f.signed); } // COMP-5 off a PC has its bytes the other way round
    if (f.kind === 'zoned') return readZoned(bytes, p, f, eb);
    if (f.kind === 'float') return readFloat(bytes, p, f.len, form);
    if (lang) for (let i = p; i < Math.min(p + f.len, z); i++) if (bytes[i] === 0x0e || bytes[i] === 0x0f) return BAD; // a shift to two-byte letters has no place in a number
    const t = words(f, p, Math.min(p + f.len, z));
    if (f.blankIsZero && /^ *$/.test(t)) return 0n;
    const w = parseWritten(t);
    if (w === BAD || w.scale > f.scale) return BAD;
    if (f.implied && !t.includes('.')) return w.v; // DB2 puts the point in by itself when the data has none
    return w.v * TEN[f.scale - w.scale];
  }
  // What a deciding field says, written the way a person would write it: "A", "02"
  function code(f, p, z) {
    if (p < 0) return '';
    if (f.kind === 'text') { const t = words(f, p, Math.min(p + f.len, z)); return t === BAD ? '' : t; }
    const v = value(f, p, z); if (v === BAD) return 'X\'' + hexOf(bytes, p, Math.min(p + f.len, z)).replace(/ /g, '') + '\'';
    return f.kind === 'zoned' ? (v < 0n ? '-' : '') + String(v < 0n ? -v : v).padStart(f.digits, '0') : String(v);
  }
  return { T, eb, words, value, code };
}
const hexOf = (b, p, z) => Array.from(b.subarray(p, z), (x) => x.toString(16).padStart(2, '0').toUpperCase()).join(' ');

// The fields that could say which meaning a shared space has: short, plain, and not inside it.
function deciders(layout, area) {
  const seen = new Set(), least = Math.min(...layout.lens);
  return layout.fields.filter((f) => {
    if (f.filler || f.scale || f.chars || f.counted || !(f.kind === 'text' ? f.len <= 12 : /^(zoned|packed|binary)$/.test(f.kind) && f.digits <= 9)) return false;
    if (area.root ? f.ix.length || f.view.length > 1 || f.off + f.len > least : f.top !== area.top || f.ix.length > area.depth || f.view.some(([a]) => a === area.id || !(layout.areas[a].root))) return false;
    const k = area.root ? f.off + ' ' + f.len : f.base; if (seen.has(k)) return false; seen.add(k); return true;
  }).map((f) => area.root ? f.label : f.base);
}

// Where every field of every record is.
function locate(bytes, layout, enc, form, given, opt) {
  const R = reader(bytes, layout, enc, form, opt.little), F = layout.fields, root = layout.areas[0] && layout.areas[0].root ? layout.areas[0] : null;
  const rule = root && isRule(root.view) ? root.view : null;
  if (root && root.view === -1) { const e = new ProofError('This layout holds ' + root.views.length + ' kinds of record. Pick the field that says which is which, and compare again.'); e.choose = 0; throw e; }
  const decide = rule && !rule.hex ? F.find((f) => f.label === rule.on) : null;
  if (rule && !rule.hex && !decide) fail('There’s no field called ' + rule.on + ' in this layout.');
  const odd = new Map(); // codes nobody gave a meaning
  const belongs = (w, p) => w.hex ? hexOf(bytes, p + w.off, p + w.off + w.len).replace(/ /g, '') === w.hex : [...w.text].every((c, i) => R.T[bytes[p + w.off + i]] === c);
  const alone = !root && layout.when && layout.when[0];
  const kind = (p, z) => {
    if (alone && !belongs(alone, p)) return -2;
    if (!root) return 0;
    if (!rule) return root.view;
    if (rule.hex) return rule.hex.findIndex((w) => belongs(w, p));
    const c = p + decide.off + decide.len > z ? '' : R.code(decide, p + decide.off, z), v = Object.prototype.hasOwnProperty.call(rule.map, c) ? rule.map[c] : undefined;
    return v === undefined ? { code: c } : v;
  };
  const offs = Int32Array.from(F, (f) => f.off), cache = new Map();
  const place = (p, z) => {
    const n = kind(p, z);
    if (typeof n === 'object') return opt.probe ? { n: -1, at: offs, len: -1 } : { err: decide.name + ' says "' + n.code + '", and you haven’t said what kind of record that is.' };
    if (n < 0) return n === -2 || rule.hex ? { err: 'it doesn’t match any table in the LOAD statement.' } : { n, at: offs, len: -1 };
    if (layout.trace) {
      const t = layout.trace(bytes, p, z, n); t.n = n;
      if (t.len < 0) return { err: 'it stops in the middle of a field.' };
      return t;
    }
    if (!layout.moves || !layout.counts[n].length) return { n, at: offs, len: layout.lens[n] };
    const counts = [];
    for (let i = 0; i < layout.counts[n].length; i++) {
      const f = layout.counts[n][i], v = R.value(f, p + f.off, z);
      if (v === BAD) return { err: f.name + ' isn’t a number (' + hexOf(bytes, p + f.off, Math.min(p + f.off + f.len, z)) + '), so I can’t tell how long the record is.' };
      if (v < 0n || v > BigInt(layout.limits[n][i][1])) return { err: f.name + ' says ' + v + ' and its table holds up to ' + layout.limits[n][i][1] + '.' };
      counts.push(Number(v));
    }
    const k = n + ':' + counts; let s = cache.get(k);
    if (!s) { s = layout.shape(n, counts); s.n = n; if (cache.size < 2000) cache.set(k, s); }
    return s;
  };
  const varied = layout.moves || layout.openEnd || !!layout.trace || new Set(layout.lens).size > 1 || !!rule || !!alone;
  let fr;
  if (given) {
    fr = given;
    for (let i = 0; i < fr.starts.length; i++) {
      const m = varied ? place(fr.starts[i], fr.ends[i]) : { len: layout.length }, n = fr.ends[i] - fr.starts[i];
      if (m.err) fail('Record ' + comma(i + 1) + ': ' + m.err);
      if (m.len > n || (!varied && m.len !== n)) fail('Record ' + comma(i + 1) + ' is ' + n + ' bytes long and the layout says ' + m.len + '.');
    }
  } else fr = frame(bytes, layout, place, varied);
  const S = fr.starts, end = (r) => fr.ends ? fr.ends[r] : S[r] + layout.length;
  let lastR = -1, last = null;
  const spot = (r) => { if (r !== lastR) { last = varied ? place(S[r], end(r)) : { n: 0, at: offs, len: layout.length }; last = last.err ? { n: -1, at: offs, len: -1 } : last; lastR = r; } return last; };
  // Which meaning a shared space has in this record, when another field decides.
  const near = new Map();
  const nearest = (a, on, ix, top) => {
    const k = a + '|' + ix; let f = near.get(k);
    if (f === undefined) { // the one closest to the space it decides, going out one group at a time
      const all = F.filter((x) => x.base === on && x.top === top && x.ix.every((v, i) => v === ix[i]) && !x.view.some(([b]) => b === a));
      const far = (x) => { let n = 0; for (let g = layout.areas[a].item.up; g; g = g.up, n++) for (let u = x.item.up; u; u = u.up) if (u === g) return n; return n; };
      const by = all.map((x) => [far(x), x]).sort((x, y) => x[0] - y[0] || y[1].ix.length - x[1].ix.length);
      if (by.length > 1 && by[0][0] === by[1][0] && by[0][1].item !== by[1][1].item) fail('Two fields called ' + on + ' are equally close to ' + layout.areas[a].name + ', so I can’t tell which one it goes by.');
      f = by.length ? by[0][1] : null; near.set(k, f);
    }
    if (!f) fail('There’s no field called ' + on + ' that ' + layout.areas[a].name + ' can go by.');
    return f;
  };
  const codeAt = (r, a, on, ix, top) => { const f = nearest(a, on, ix, top), o = spot(r).at[f.i]; return o < 0 || spot(r).n !== top ? null : R.code(f, S[r] + o, end(r)); };
  const plainSpot = !varied && !layout.areas.some((a) => isRule(a.view)) && !F.some((f) => f.nul);
  const pos = plainSpot ? (r, f) => S[r] + f.off : (r, f) => {
    const s = spot(r); if (s.n !== f.top) return -1;
    const o = s.at[f.i]; if (o < 0) return -1;
    for (const [a, v, ix] of f.view) {
      const w = layout.areas[a].view; if (!isRule(w) || layout.areas[a].root) continue;
      const c = codeAt(r, a, w.on, ix, f.top); if (c === null || !Object.prototype.hasOwnProperty.call(w.map, c) || w.map[c] !== v) return -1;
    }
    if (f.nul) {
      const q = S[r] + (f.nul.field ? s.at[f.nul.field.i] : f.nul.off), want = f.nul.hex, len = want ? want.length / 2 : f.nul.text.length;
      let is = true; for (let i = 0; i < len; i++) if (want ? bytes[q + i] !== parseInt(want.substr(i * 2, 2), 16) : R.T[bytes[q + i]] !== f.nul.text[i]) is = false;
      if (is) return -1;
    }
    return S[r] + o;
  };
  return { R, fr, end, spot, pos, codeAt, plainSpot };
}

function guessEncoding(bytes, layout, W) {
  const text = layout.fields.filter((f) => (f.kind === 'text' && f.chars !== 'national' && f.chars !== 'pair') || f.kind === 'zoned' || f.kind === 'edited');
  let a = 0, e = 0;
  const count = W.fr.starts.length, step = Math.max(1, Math.floor(count / 300));
  for (let i = 0; i < count; i += step) for (const f of text) {
    if (f.off < 0 && W.plainSpot) continue;
    let p = W.plainSpot || W.spot(i).n < 0 ? W.fr.starts[i] + f.off : W.spot(i).n === f.top && W.spot(i).at[f.i] >= 0 ? W.fr.starts[i] + W.spot(i).at[f.i] : -1;
    if (p < 0) continue;
    if (f.counted) p += 2;
    for (let z = Math.min(p + Math.min(f.len - (f.counted ? 2 : 0), 60), f.counted ? p + ((bytes[p - 2] << 8) | bytes[p - 1]) : Infinity, W.end(i)); p < z; p++) {
      const b = bytes[p];
      if (b === 0x20 || (b >= 0x30 && b <= 0x39) || (b >= 0x41 && b <= 0x5a) || (b >= 0x61 && b <= 0x7a)) a++;
      if (b === 0x40 || (b >= 0xf0 && b <= 0xf9) || (b >= 0xc1 && b <= 0xc9) || (b >= 0xd1 && b <= 0xd9) || (b >= 0xe2 && b <= 0xe9) || (b >= 0x81 && b <= 0x89) || (b >= 0x91 && b <= 0x99) || (b >= 0xa2 && b <= 0xa9)) e++;
    }
  }
  return e > a || (e === a && layout.db2) ? '037' : 'ascii';
}

// Ordinary text with accents in it is UTF-8 when all of its text fields read as UTF-8. When some do and some don't, a wrong guess could hide a garbled name, so it asks.
function inUtf8(bytes, layout, W, leave, sure) {
  const F = activeFields(layout).filter((f) => f.kind === 'text' && !f.chars && !f.filler && !(leave && (leave(f.label) || leave(f.base)))), t = new TextDecoder('utf-8', { fatal: true }); let good = 0, bad = 0, half = 0;
  if (!F.length) return false;
  for (let r = 0; r < W.fr.starts.length; r++) for (const f of F) {
    let p = W.pos(r, f), z = Math.min(p + f.len, W.end(r)); if (p < 0) continue;
    if (f.counted) { z = Math.min(z, p + 2 + ((bytes[p] << 8) | bytes[p + 1])); p += 2; }
    let high = false; for (let i = p; i < z; i++) if (bytes[i] > 127 && bytes[i] !== 255) { high = true; break; } // X'FF' is HIGH-VALUES, not a letter
    if (high) { try { t.decode(bytes.subarray(p, z)); good++; } catch (e) { try { new TextDecoder('utf-8', { fatal: true }).decode(bytes.subarray(p, z), { stream: true }); half++; } catch (e2) { bad++; } } }
  }
  if (good && !bad) return true; if (bad && !good || !half && !good) return false;
  if (sure) return good > bad; // every byte gets compared anyway
  fail((good ? 'Some of the accented letters in this file read as UTF-8 and some don’t' : 'The only accented letters in this file are at the very end of a field, and they could be UTF-8 letters cut in half') + ', so I can’t tell which character set it’s in. Above, pick UTF-8, or ASCII if every letter takes one byte, and compare again.', 'letters');
}
// opt: encoding, float ('hfp', 'be', 'le'), views ({area id: a number, or {on: field, map: {code: number}}})
function openFixed(bytes, layout, opt = {}) {
  const size = bytes.length, want = opt.encoding && opt.encoding !== 'auto' ? opt.encoding : layout.encoding || null;
  if (opt.views) layout = Object.assign({}, layout, { areas: layout.areas.map((a) => opt.views[a.id] === undefined ? a : Object.assign({}, a, { view: opt.views[a.id] })) });
  if (layout.delimited) return openDelimited(bytes, layout, want);
  const listing = unprint(bytes); if (listing) bytes = listing.bytes;
  const native = activeFields(layout).filter((f) => f.native && !f.filler), nativeCount = layout.fields.some((f) => f.native), one = (enc, little) => { const w = locate(bytes, layout, enc, opt.float || 'hfp', listing, Object.assign({}, opt, { little })); w.little = little; return w; };
  const build = (enc) => {
    if (isEbcdic(enc) || !nativeCount) return one(enc, false);
    if (opt.little !== undefined) return one(enc, opt.little); // somebody said which way
    // COMP-5 is stored the way the computer it's on does it, and a file doesn't say which way that is. The right way round gives the smaller numbers.
    let err; const [a, b] = [true, false].map((l) => { try { return one(enc, l); } catch (e) { if (!(e instanceof ProofError)) throw e; err = err || e; return null; } }); if (!a && !b) throw err; if (!a || !b) return a || b;
    const size = (w) => { const R = reader(bytes, layout, enc, 'hfp', w.little), S = w.fr.starts, step = Math.max(1, Math.floor(S.length / 400)), all = []; let n = 0; for (let r = 0; r < S.length; r += step) for (const f of native) { const p = w.pos(r, f); if (p < 0 || p + f.len > w.end(r)) continue; const v = R.value(f, p, w.end(r)); all.push(v); n += (v < 0n ? -v : v).toString(2).length + ((v < 0n ? -v : v) >= TEN[f.digits] ? 10 : 0); } return [n, all]; };
    const [x, av] = size(a), [y, bv] = size(b), w = y < x ? b : a; w.unsureEnds = av.some((v, i) => v !== bv[i]) && Math.min(x, y) >= 0.85 * Math.max(x, y); return w;
  };
  let enc = want, W;
  if (want) W = build(want);
  else {
    // The character set and the places of the fields can hang on each other, so try both and keep the one that holds up.
    const go = (e) => { try { const w = build(e); return { w, is: guessEncoding(bytes, layout, w) }; } catch (err) { if (!(err instanceof ProofError)) throw err; return { err }; } };
    const x = go('037');
    if (x.w && x.is === '037') { W = x.w; enc = '037'; }
    else { const y = go('ascii'); if (y.w && (y.is === 'ascii' || !x.w)) { W = y.w; enc = 'ascii'; } else if (x.w) { W = x.w; enc = '037'; } else { let hi = 0; for (let i = 0; i < Math.min(size, 20000); i++) hi += bytes[i] >= 0xc1 && bytes[i] <= 0xf9 ? 1 : 0; throw hi * 4 > Math.min(size, 20000) ? x.err : y.err; } }
  }
  if (!want && enc === 'ascii' && inUtf8(bytes, layout, W, opt.leave, opt.everyByte)) { enc = 'utf8'; W = build(enc); }
  const { fr, pos, end } = W, S = fr.starts, eb = isEbcdic(enc);
  const live = activeFields(layout).filter((f) => !f.filler), floats = live.filter((f) => f.kind === 'float');
  let form = opt.float && opt.float !== 'auto' ? opt.float : layout.float || null, guess = null;
  if (floats.length) {
    if (!form) { const spots = [], step = Math.max(1, Math.floor(S.length / 400)); for (let r = 0; r < S.length; r += step) for (const f of floats) { const p = pos(r, f); if (p >= 0 && p + f.len <= end(r)) spots.push([p, f.len]); } guess = guessFloat(bytes, spots, eb); form = guess.form; }
  }
  const R = reader(bytes, layout, enc, form || 'hfp', W.little);
  const src = { type: 'fixed', bytes, layout, encoding: enc, how: fr.how, size, starts: S, ends: fr.ends, count: S.length, float: floats.length ? form : null, floatGuess: guess, little: !!W.little, native: nativeCount && !isEbcdic(enc), listing: !!listing, rules: [], at: pos, spot: W.spot, codeAt: W.codeAt };
  const by = new Map(); for (const f of live) { if (!by.has(f.label)) by.set(f.label, []); by.get(f.label).push(f); }
  const lost = (f) => f.kind === 'left' ? f.why : f.chars === 'pair' && enc !== 'utf8' && !TWO[enc] && !PC_SETS.includes(enc) ? 'two-byte characters, and I don’t know the language. Pick the character set above' : undefined;
  src.columns = [...by.values()].map((list) => {
    const f = list[0], at = list.length === 1 ? (r) => f : (r) => list.find((x) => pos(r, x) >= 0) || f, why = list.map(lost).find(Boolean);
    const text = (r) => { const g = at(r), p = pos(r, g); if (p < 0) return NONE; return R.words(g, p, g.open ? end(r) : Math.min(p + g.len, end(r))); };
    const written = !!f.asNumber, where = (r) => { const g = at(r), p = pos(r, g); return p < 0 ? { byte: -1, len: 0, hex: '' } : { byte: p, len: g.len, hex: hexOf(bytes, p, Math.min(p + g.len, end(r))) }; };
    return {
      name: f.label, field: f, fieldAt: at, byPlace: list.some((x) => x.byPlace), strange: written && TWO[enc] ? (r) => { const w = where(r); return / 0[EF]/.test(' ' + w.hex) ? SHIFTS : ''; } : undefined, kind: why ? 'left' : written ? 'written' : f.kind === 'text' ? 'text' : f.kind === 'float' ? 'float' : 'number', numberish: written, scale: f.scale || 0, why,
      gaps: !W.plainSpot, form, single: f.kind === 'float' && list.some((x) => x.len === 4), len: (r) => at(r).len, text,
      read: f.kind === 'text' ? text : (r) => { const g = at(r), p = pos(r, g); return p < 0 ? NONE : R.value(g, p, fr.ends ? end(r) : Infinity); },
      where,
    };
  });
  const out = src.leftOut = [];
  for (const a of layout.areas) {
    if (a.view === -1) { out.push({ name: a.name, why: 'the layout gives this space ' + a.views.length + ' different meanings' }); continue; }
    if (!isRule(a.view)) { if (a.sizes && a.sizes[a.view] < a.len && !a.root) out.push({ name: a.name, why: 'only the first ' + a.sizes[a.view] + ' of its ' + a.len + ' bytes were compared' }); continue; }
    if (a.view.hex) { src.rules.push({ name: a.name, hex: true, views: a.views }); continue; }
    // Count what the deciding field said, so the report can say what each code was read as.
    const seen = new Map(), spots = a.root ? [[]] : layout.fields.filter((f) => f.view.some(([b]) => b === a.id)).reduce((m, f) => { const ix = f.view.find(([b]) => b === a.id)[2]; if (!m.some((x) => x + '' === ix + '')) m.push(ix); return m; }, []);
    const decide = a.root ? layout.fields.find((f) => f.label === a.view.on) : null;
    for (let r = 0; r < S.length; r++) for (const ix of spots) { const c = a.root ? R.code(decide, S[r] + decide.off, end(r)) : W.codeAt(r, a.id, a.view.on, ix, a.top || 0); if (c !== null) seen.set(c, (seen.get(c) || 0) + 1); }
    src.rules.push({ name: a.name, root: a.root, on: a.view.on, views: a.views, codes: [...seen].map(([code, count]) => ({ code, count, view: Object.prototype.hasOwnProperty.call(a.view.map, code) ? a.view.map[code] : -1 })) });
    for (const [c, n] of seen) { const v = Object.prototype.hasOwnProperty.call(a.view.map, c) ? a.view.map[c] : -1; if (v < 0) out.push({ name: a.name, why: 'in ' + comma(n) + (n === 1 ? ' place ' : ' places ') + a.view.on + ' is "' + c + '", and you gave that no meaning' }); }
    if (!a.root && a.sizes.some((x) => x < a.len)) out.push({ name: a.name, why: 'some of its meanings are shorter than the space, and the bytes past their end weren’t compared' });
  }
  const spare = activeFields(layout).filter((f) => f.filler && f.kind).reduce((n, f) => n + f.len, 0);
  if (spare && !layout.db2) out.push({ name: 'FILLER', why: spare + (spare === 1 ? ' byte' : ' bytes') + ' the layout doesn’t name' });
  for (const n of layout.idle || []) out.push({ name: n, why: 'DB2 says here whether a column is null, and the LOAD statement has no NULLIF that reads it' });
  if (layout.holes) out.push({ name: 'Unnamed bytes', why: comma(layout.holes) + (layout.holes === 1 ? ' byte' : ' bytes') + ' in each record that no column in the LOAD statement covers' });
  if (layout.ccsid && !(opt.encoding && opt.encoding !== 'auto')) out.push({ name: 'Letters', why: 'the LOAD statement says CCSID ' + layout.ccsid + ', which I don’t have, so some letters may read wrong' });
  if (W.unsureEnds) out.push({ name: 'COMP-5', why: 'the numbers make sense with their bytes either way round, and I took them ' + (W.little ? 'low byte first, the way a PC stores them' : 'high byte first') + '. Pick the right one in the settings' });
  if (guess && !guess.sure) out.push({ name: 'Floating point', why: 'the numbers make sense read more than one way, and I took them as ' + FLOATS[form] + '. Pick the right one in the settings' });
  if (layout.sync) { let hid = 0; const rules = layout.areas.filter((a) => isRule(a.view) && !a.root), tries = [new Map()]; for (const a of rules) a.views.forEach((_, v) => tries.push(new Map([[a.id, v]])));
    layout.lens.forEach((L, n) => { if (layout.areas[0] && layout.areas[0].root && layout.areas[0].view === -1) return; hid += Math.max(...tries.map((pick) => {
      const used = new Uint8Array(L), starts = new Map();
      for (const f of layout.fields) if (f.top === n) {
        if (f.view.every(([a, v]) => { const w = layout.areas[a].view; return layout.areas[a].root || (isRule(w) ? (pick.get(a) || 0) === v : Math.max(w, 0) === v); })) used.fill(1, f.off, f.off + f.len);
        for (const [a, , ix] of f.view) if (!layout.areas[a].root) { const k = a + '|' + ix, s = starts.get(k); if (!s || f.off < s[0]) starts.set(k, [f.off, a]); }
      }
      for (const [off, a] of starts.values()) { const w = layout.areas[a], v = isRule(w.view) ? pick.get(a) || 0 : w.view; if (v < 0) used.fill(1, off, off + w.len); else used.fill(1, off + w.sizes[v], off + w.len); }
      return used.reduce((s, x) => s + !x, 0);
    })); }); if (hid) out.push({ name: 'SYNC', why: hid + (hid === 1 ? ' hidden byte' : ' hidden bytes') + ' the layout adds to line numbers up' }); }
  if (fr.ends) { let long = 0; for (let r = 0; r < S.length; r++) { const l = W.spot(r).len; if (l < 0) continue; for (let p = S[r] + l; p < end(r); p++) if (bytes[p] && bytes[p] !== (eb ? 0x40 : 0x20)) { long++; break; } } if (long) out.push({ name: 'Record ends', why: comma(long) + (long === 1 ? ' record holds' : ' records hold') + ' more after the last field in the layout' }); }
  if (!layout.fields.some((f) => !f.filler)) fail('Every field in this layout is FILLER.');
  return src;
}

// Every code a deciding field holds, how often, and which meanings fit all of those records' numbers.
function codes(bytes, layout, areaId, on, opt = {}) {
  const area = layout.areas[areaId], views = {}; for (const a of layout.areas) views[a.id] = (opt.views || {})[a.id] !== undefined ? opt.views[a.id] : a.view;
  views[areaId] = { on, map: {} };
  const src = openFixed(bytes, layout, Object.assign({}, opt, { views, probe: true })), F = layout.fields, R = reader(src.bytes, layout, src.encoding, src.float || 'hfp', src.little), seen = new Map();
  const inside = area.views.map((_, v) => F.filter((f) => !f.filler && /^(packed|zoned|binary|edited|text)$/.test(f.kind) && !f.chars && f.view.some(([a, w]) => a === areaId && w === v) && f.view.every(([a, w]) => a === areaId || area.root || isRule(layout.areas[a].view) || layout.areas[a].view === w)));
  const W = locate(src.bytes, src.layout, src.encoding, src.float || 'hfp', src.listing ? src : null, { probe: true, little: src.little });
  const key = area.root ? F.find((f) => f.label === on) : null;
  const okText = (f, p, z) => { for (; p < z; p++) { const b = src.bytes[p]; if (b < (isEbcdic(src.encoding) ? 0x40 : 0x20)) return f.len > 0 && src.encoding in TWO && (b === 14 || b === 15); } return true; };
  for (let r = 0; r < src.count; r++) {
    const s = W.spot(r), z = W.end(r), groups = new Map();
    for (let v = 0; v < inside.length; v++) for (const f of inside[v]) { const ix = area.root ? [] : f.view.find(([a]) => a === areaId)[2], k = ix + ''; if (!groups.has(k)) groups.set(k, { ix, ok: inside.map(() => true) }); const o = area.root ? f.off : s.at[f.i]; if (o < 0) { groups.get(k).gone = true; continue; } const p = src.starts[r] + o; if (p + f.len > z || (f.kind === 'text' ? !okText(f, p, p + f.len) : R.value(f, p, z) === BAD)) groups.get(k).ok[v] = false; }
    for (const g of groups.values()) {
      if (g.gone) continue;
      const c = area.root ? R.code(key, src.starts[r] + key.off, z) : W.codeAt(r, areaId, on, g.ix, area.top || 0); if (c === null) continue;
      let e = seen.get(c); if (!e) { if (seen.size >= 40) fail(on + ' has more than 40 different values, so it can’t be the field that decides. Pick another one.'); seen.set(c, e = { code: c, count: 0, fits: inside.map(() => true), exact: inside.map(() => area.root && !!src.ends && !layout.moves) }); }
      e.count++; g.ok.forEach((ok, v) => { if (!ok) e.fits[v] = false; if (e.exact[v] && z - src.starts[r] !== layout.lens[v]) e.exact[v] = false; });
    }
  }
  return [...seen.values()].sort((a, b) => a.code < b.code ? -1 : 1).map((e) => ({ code: e.code, count: e.count, fits: e.fits.map((x, i) => x ? i : -1).filter((i) => i >= 0), exact: e.exact })).map(({ code, count, fits, exact }) => {
    // Suggest a meaning only when it's the one that fits, or the one that fits and is as long as the record.
    const same = fits.filter((i) => exact[i]); return { code, count, fits, best: fits.length === 1 ? fits[0] : same.length === 1 ? same[0] : -1 };
  });
}

// The same text with every two-byte letter as its two bytes, and the shifts around it. Two codes can stand for one letter, so the letters alone don't show that the bytes differ.
const POINT = ' (with a point)', SHIFTS = ' (with shift codes)', OUTSIDE = '\udfff'; // OUTSIDE stands for a space between a closing quote mark and the end of the cell. It's no letter, so it can't be mistaken for one
const inside = (t) => t.replace(/[ \udfff]+$/, '');
function twoByteText(bytes, enc) {
  const T = table(PC_SETS.includes(enc) ? 'ascii' : enc), wide = (b) => String.fromCharCode(0xe000 + b), out = []; let s = '', p = 0; const z = bytes.length;
  while (p < z) {
    if (s.length > 65536) { out.push(s); s = ''; }
    if (!isEbcdic(enc)) { if (bytes[p] < 0x80) s += String.fromCharCode(bytes[p++]); else { s += wide(bytes[p++]); if (p < z && bytes[p - 1] !== 0x80 && !(enc === 'shift_jis' && bytes[p - 1] >= 0xa0 && bytes[p - 1] < 0xe0)) s += wide(bytes[p++]); } continue; }
    if (bytes[p] !== 0x0e) { const b = bytes[p++]; s += T[b] === '\ufffd' ? wide(b) : T[b]; continue; }
    s += wide(0x0e); let e = ++p; while (e < z && bytes[e] !== 0x0f) e += 2; for (; p < Math.min(e, z); p++) s += wide(bytes[p]); if (e < z) s += wide(0x0f); p = e + 1;
  }
  return out.join('') + s;
}
function openDelimited(bytes, layout, want) {
  let zero = 0, hi = 0; for (let i = 0; i < Math.min(bytes.length, 5000); i++) { zero += bytes[i] >= 0x20 && bytes[i] < 0x7f; hi += bytes[i] >= 0x81 && bytes[i] <= 0xf9; }
  let enc = want || (hi > zero ? '037' : 'utf8'); const T = table(PC_SETS.includes(enc) ? 'ascii' : enc), eb = isEbcdic(enc), utf8 = () => { try { return new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes); } catch (e) { return null; } };
  if (!bytes.length) fail('This file is empty.');
  // Two letters that can't be read must never come out as the same one.
  let text; if (eb) { const b = new Uint8Array(bytes.length + 1); b.set(bytes); b[bytes.length] = 0x4b; text = reader(b, layout, enc).words({ len: b.length }, 0, b.length); if (text.endsWith('.')) text = text.slice(0, -1); } // a dot after the end, so the spaces there aren't taken off
  else if (PC_SETS.includes(enc)) { text = decode(enc, bytes); if (text.includes('\ufffd')) fail('Some of the letters in this file don’t belong to its character set (' + enc + '). Pick the right one above and compare again.', 'letters'); }
  else { text = enc === 'ascii' ? null : utf8(); if (text === null) { if (want === 'utf8') fail('This file isn’t UTF-8 all through. Pick ASCII above if every letter takes one byte, and compare again.', 'letters'); enc = 'ascii'; text = new TextDecoder('windows-1252').decode(bytes); } }
  const bom = text[0] === '\ufeff'; if (bom) text = text.slice(1);
  const mark = (m) => m.hex === undefined ? m.ch : T[m.hex], cols = layout.fields.filter((f) => !f.filler);
  // X'15' ends a line in EBCDIC. In ordinary text that character ends one only in a file that has no other line ends, and beside those it's part of a cell.
  const nel = eb || !/[\n\r]/.test(text), one = cols.length === 1, split = (t) => splitTable(t, mark(layout.delimited.sep), mark(layout.delimited.quote), { nel, one }).rows, rows = split(text), kept = TWO[enc] || PC_SETS.includes(enc) ? split(twoByteText(bytes, enc)) : null;
  rows.forEach((x, i) => { if (x.length !== cols.length) fail('Record ' + comma(i + 1) + ' has ' + x.length + ' columns and the LOAD statement lists ' + cols.length + '.'); });
  const tail = !!kept && kept.length !== rows.length; // shift codes on a line of their own, which hold no letter
  const src = { type: 'fixed', layout, encoding: enc, how: 'a delimited unload', size: bytes.length, count: rows.length, bytes, leftOut: tail ? [{ name: 'The end of the file', why: 'shift codes with no letters between them' }] : [], rules: [], rows, delimited: true, nel, one, text, bom, sep: mark(layout.delimited.sep), quote: mark(layout.delimited.quote), point: mark(layout.delimited.point) };
  if (bom && enc !== 'utf8') enc = src.encoding = 'utf8';
  src.columns = cols.map((f, c) => {
    // Where the LOAD statement says DECPT ',' a point in a number isn't a decimal point, and 1.234 isn't 1,234.
    const num = f.kind !== 'text' && !f.raw || !!f.asNumber, point = src.point, strange = (r) => !num || rows[r][c] === null ? '' : point !== '.' && rows[r][c].includes('.') ? POINT : kept && kept[r] && /[\ue00e\ue00f]/.test(kept[r][c]) ? SHIFTS : '', text = (r) => rows[r][c] === null ? NONE : num && point !== '.' && !strange(r) ? inside(rows[r][c]).replace(point, '.') : inside(rows[r][c]);
    return { name: f.label, field: undefined, kind: f.kind === 'float' ? 'float' : 'written', numberish: num && f.kind !== 'float', blankNone: true, gaps: true, single: f.len === 4, strange, text, raw: (r) => rows[r][c] === null ? NONE : rows[r][c], stored: (r) => { const x = kept && kept[r] ? kept[r][c] : rows[r][c]; return x === null || x === undefined ? NONE : x; }, read: (r) => { const s = text(r); return s === NONE || !s ? NONE : strange(r) ? BAD : parseReal(s); }, where: () => ({ column: c + 1 }) };
  });
  return src;
}

function splitTable(text, given, mark = '"', { nel = false, one = false } = {}) { // one: the file has a single column, so an empty line is a record with nothing in it
  const head = text.slice(0, 5000).split(/\r\n|\n|\r/)[0];
  const sep = [',', '\t', '|', ';'].map((c) => [c, head.split(c).length]).sort((a, b) => b[1] - a[1])[0];
  if (!given && sep[1] < 2) fail('The first line of this file should be the column names, with a comma, tab, | or ; between them. I found one column.');
  const d = given || sep[0], rows = []; let row = [], cell = '', q = false, was = false, from = 0, odd = false; // odd: something stands between the closing mark and the end of the cell, so the marks aren't around the value and the cell is kept as it's written
  for (let i = 0; i <= text.length; i++) {
    const c = text[i];
    if (q) { if (c === undefined) fail('A quote mark in this file is never closed.'); if (c === mark) { if (text[i + 1] === mark) { cell += mark; i++; } else q = false; } else cell += c; continue; }
    if (c === mark && cell === '' && !was) { q = was = true; from = i; odd = false; continue; }
    if (was && odd && (c === d || c === '\n' || c === '\r' || c === undefined || (nel && c === '\u0085'))) { cell = text.slice(from, i); odd = false; }
    if (c === d) { row.push(given && !was && cell === '' ? null : cell); cell = ''; was = false; continue; }
    if (c === '\n' || c === '\r' || c === undefined || (nel && c === '\u0085')) {
      if (c === '\r' && (text[i + 1] === '\n' || nel && text[i + 1] === '\u0085')) i++;
      row.push(given && !was && cell === '' ? null : cell); cell = '';
      if (row.length > 1 || row[0] || was || (one && c !== undefined)) rows.push(row);
      row = []; was = false; continue;
    }
    if (was && c === ' ' && !odd) { cell += OUTSIDE; continue; } if (was) odd = true; cell += c;
  }
  return { sep: d, rows };
}
function openTable(bytes) {
  let text;
  const at = bytes[0] === 0xff && bytes[1] === 0xfe ? 'utf-16le' : bytes[0] === 0xfe && bytes[1] === 0xff ? 'utf-16be' : null;
  if (at) try { text = new TextDecoder(at, { fatal: true }).decode(bytes); } catch (e) { fail('This table is in UTF-16 and part of it is damaged, so I can’t read all of its letters.'); }
  else { try { text = new TextDecoder('utf-8', { fatal: true }).decode(bytes); } catch (e) { text = new TextDecoder('windows-1252').decode(bytes); } }
  if (!text.trim()) fail('This file is empty.');
  const { sep, rows } = splitTable(text), heads = rows.shift(), names = heads.map((x) => inside(x).trim());
  if (!rows.length) fail('This file has column names and no records.');
  const dup = names.find((x, i) => names.findIndex((y) => y.toUpperCase() === x.toUpperCase()) !== i);
  if (dup !== undefined) fail('Two columns are both called "' + dup + '".');
  const src = { type: 'table', sep, size: bytes.length, count: rows.length, rows, how: 'columns', leftOut: [] };
  src.columns = names.map((name, c) => ({
    name, head: heads[c], kind: 'written', text: (r) => inside(rows[r][c] || ''), raw: (r) => rows[r][c] || '', where: () => ({ column: c + 1 }),
  }));
  return src;
}

/* ---------- lining the two files up ---------- */
const plain = (s) => s.toUpperCase().replace(/[^A-Z0-9]/g, '');
// Which new column goes with each old one: the same name first, then the same name written another way (D(1,11), d_1_11),
// then the same letters and digits alone (ACCTNO). Letters alone can fit two, like D(1,11) and D(11,1), and then neither is picked.
const turned = (a, b) => { const x = a.match(/\d+/g) || [], y = b.match(/\d+/g) || []; return x.length === y.length && x.some((n, i) => +n !== +y[i]); }; // D(1,11) and d_11_1
function sameNames(olds, news, map) {
  const at = olds.map(() => -1), used = new Set();
  for (const how of [(s) => s.trim().toUpperCase(), (s) => s.toUpperCase().replace(/[^A-Z0-9]+/g, '-').replace(/^-|-$/g, ''), plain]) {
    const by = new Map(), mine = new Map(), put = (m, k, i) => { if (m.has(k)) m.get(k).push(i); else m.set(k, [i]); };
    news.forEach((n, j) => { if (!used.has(j)) put(by, how(n), j); });
    olds.forEach((o, i) => { if (at[i] < 0 && map[o] === undefined) put(mine, how(o), i); });
    for (const [k, i] of mine) { const j = by.get(k); if (k && i.length === 1 && j && j.length === 1 && !turned(olds[i[0]], news[j[0]])) { at[i[0]] = j[0]; used.add(j[0]); } }
  }
  return at;
}
function pairColumns(old, neu, map = {}, soft = false) { // soft: skip a pick that can't stand, so the settings can still be drawn
  const pairs = [], leftOut = old.leftOut.map((x) => ({ ...x, side: 'old' })), used = new Set();
  for (const x of neu.leftOut) if (!leftOut.some((y) => y.name === x.name && y.why === x.why)) leftOut.push({ ...x, side: 'new' });
  // A field can be absent because it sits in a redefined space whose meaning nobody picked.
  const hidden = (src, name) => { const f = src.layout && src.layout.fields.find((x) => plain(x.label) === plain(name) && x.view.length); return f ? 'it’s one of the meanings of ' + src.layout.areas[f.view[0][0]].name + ', and that one isn’t picked' : null; };
  const given = new Set(), wide = Object.assign(Object.create(null), map); for (const k in wide) if (wide[k] === null) delete wide[k]; // a field somebody left out still has a partner, and the reason covers the two of them
  const same = sameNames(old.columns.map((c) => c.name), neu.columns.map((c) => c.name), wide);
  // The reason was given for one name. RATE-PCT and RATE_PCT are one name. RATE and RATE % aren't, and neither are FEE$ and FEE%.
  const marks = (s) => s.replace(/\(\s*\d+(\s*,\s*\d+)*\s*\)/g, '').replace(/[A-Z0-9\s\-_.]/gi, ''), alike = (o, n) => marks(o) === marks(n);
  // Two fields that only their place in the layout tells apart go together when the two layouts have the same names in the same order. Otherwise the first one here can be the second one there.
  const loose = new Set(), loosed = new Set(), unsure = 'the layout has another field by this name, and only their order tells them apart. Pair them on the web page, under “Which fields go together”, and compare again'; if (old.layout && neu.layout && old.layout.order !== neu.layout.order) same.forEach((j, i) => { if (j >= 0 && [old.columns[i], neu.columns[j]].some((c) => c.byPlace)) { same[i] = -1; loose.add(i); loosed.add(j); } });
  // AMT of INT can sit in YTD in one layout and in MTD in the other. When a group around it belongs to another field by the same name over there, nobody can say it's the same field.
  const moved = new Set(), movedTo = new Set(), crossed = 'the two layouts put it in different groups, so it may not be the same field. Pair them on the web page, under “Which fields go together”, and compare again', groups = (c) => c.field && c.field.item && c.field.item.groups || [], others = (src, c) => src.columns.filter((x) => x.field && x.field.top === c.field.top && x.field.base === c.field.base && x.field.item !== c.field.item);
  if (old.layout && neu.layout) same.forEach((j, i) => { if (j < 0) return; const o = old.columns[i], n = neu.columns[j], a = groups(o), b = groups(n); if (!a.length || !b.length) return; if (b.some((g) => !a.includes(g) && others(old, o).some((x) => groups(x).includes(g))) || a.some((g) => !b.includes(g) && others(neu, n).some((x) => groups(x).includes(g)))) { same[i] = -1; moved.add(i); movedTo.add(j); } });
  for (const o of old.columns) if (map[o.name]) given.add(map[o.name]); // what a person picked goes before what was worked out
  const twice = (o) => { const l = neu.columns.filter((n) => plain(o.name) && plain(n.name) === plain(o.name) && !given.has(n.name)); return l.length > 1 ? 'the new file has ' + (l.length === 2 ? 'two' : l.length) + ' fields it could be, ' + (l.length > 2 ? 'such as ' : '') + l.slice(0, 2).map((n) => '"' + n.name + '"').join(' and ') + '. Pick the right one on the web page, under “Which fields go together”, and compare again' : null; };
  old.columns.forEach((o, i) => {
    let j;
    if (map[o.name] === null) { j = -1; const k = same[i]; if (k >= 0 && !given.has(neu.columns[k].name) && alike(o.name, neu.columns[k].name)) used.add(k); }
    else if (map[o.name] !== undefined) j = neu.columns.findIndex((n) => n.name === map[o.name]);
    else { j = same[i]; if (j >= 0 && given.has(neu.columns[j].name)) { leftOut.push({ name: o.name, side: 'old', why: 'it’s in the old file, and nothing was paired with it' }); return; } }
    if (o.kind === 'left') { leftOut.push({ name: o.name, side: 'old', why: o.why }); if (j >= 0) used.add(j); return; }
    if (j < 0) { leftOut.push({ name: o.name, side: 'old', why: map[o.name] === null ? 'you left it out' : loose.has(i) ? unsure : moved.has(i) ? crossed : hidden(neu, o.name) || twice(o) || 'it isn’t in the new file' }); return; }
    if (used.has(j) && soft) return;
    if (used.has(j)) fail('The new file’s column "' + neu.columns[j].name + '" is matched to two fields.');
    used.add(j);
    const n = neu.columns[j];
    if (n.kind === 'left') { leftOut.push({ name: o.name, side: 'new', why: n.why }); return; }
    pairs.push({ name: o.name, old: o, neu: n, float: o.kind === 'float' || n.kind === 'float', number: false });
    const p = pairs[pairs.length - 1]; p.number = !p.float && (o.kind === 'number' || n.kind === 'number' || !!o.numberish || !!n.numberish);
  });
  const elsewhere = (n) => plain(n.name) && old.columns.some((x) => plain(x.name) === plain(n.name)) ? 'it’s in the new file, and nothing was paired with it' : null; // its old field was given to another column, or could be one of two
  // Whatever the new file has and nothing took is said by name. Where something else already goes by that name, it says it's the new file's.
  // A shared space nobody picked a meaning for is on the list by its own name, and a column by that name is the same thing.
  const listed = (n) => !!old.layout && old.layout.areas.some((a) => a.view === -1 && !a.root && a.name.toUpperCase() === n.name.toUpperCase());
  neu.columns.forEach((n, j) => { if (!used.has(j) && !listed(n) && !((loosed.has(j) || movedTo.has(j)) && leftOut.some((x) => x.side === 'old' && x.name === n.name))) leftOut.push({ name: leftOut.some((x) => x.name.toUpperCase() === n.name.toUpperCase()) ? n.name + ' in the new file' : n.name, side: 'new', why: loosed.has(j) ? unsure : movedTo.has(j) ? crossed : hidden(old, n.name) || elsewhere(n) || 'it isn’t in the old file' }); });
  return { pairs, leftOut };
}

// Reads both sides of a pair as whole numbers at one shared scale.
function numeric(pair, old, neu) {
  const side = (c, src) => {
    if (c.kind === 'number') return { scale: c.scale, get: c.read };
    const other = c === pair.old ? pair.neu : pair.old, powers = other.kind === 'number' && !c.field && (src.type === 'table' || !!c.numberish), like = other.field, ymd = like && /^(zoned|packed|binary)$/.test(like.kind) && like.digits === 8 && !like.scale;
    const get = (r) => {
      const t = c.text(r); if (t === NONE || (t === '' && (other.gaps || c.blankNone))) return NONE; // a blank that stands for zero is put right in compareSteps, where both sides are known
      if (c.strange && c.strange(r)) return BAD;
      if (/^ *$/.test(t) && other.field && other.field.blankIsZero) return { v: 0n, scale: 0 };
      const m = ymd && /^ *(\d{4})-(\d\d)-(\d\d)(?:[T ]00:00(:00(\.0+)?)?)? *$/.exec(t);
      if (m) { pair.dates = true; return { v: BigInt(m[1] + m[2] + m[3]), scale: 0 }; }
      return parseWritten(t, powers);
    };
    let scale = 0;
    for (let r = 0; r < src.count; r++) { if (c.places) { const q = c.places(r); if (q >= 0) { if (q > scale) scale = q; continue; } } const w = get(r); if (w !== BAD && w !== NONE && w.scale > scale) scale = w.scale; }
    if (scale > 30) fail(c.name + ' has a number with more than 30 decimal places.');
    return { scale, written: get, quick: c.quick }; // quick: a reader that knows the plain ones and leaves the rest
  };
  const a = side(pair.old, old), b = side(pair.neu, neu), S = Math.max(a.scale, b.scale);
  pair.scale = S;
  const at = (x) => x.written ? (r) => { if (x.quick) { const v = x.quick(r, S); if (v !== undefined) return v; } const w = x.written(r); return typeof w === 'symbol' ? w : w.v * TEN[S - w.scale]; }
    : x.scale === S ? x.get : (r) => { const v = x.get(r); return typeof v === 'symbol' ? v : v * TEN[S - x.scale]; };
  pair.a = at(a); pair.b = at(b);
  // BLANK WHEN ZERO: spaces in the field and an empty cell in the table are the same zero.
  // An unload can tell an empty cell from a zero, so there it doesn't count.
  if ([pair.old, pair.neu].some((c) => c.field && c.field.blankIsZero) && [pair.old, pair.neu].some((c) => c.kind === 'written' && !c.blankNone)) pair.zero = (c, r) => !!(c.field && c.field.blankIsZero) && !String(c.where(r).hex).replace(/ /g, '').replace(/40|20/g, '');
}

// Floating point is compared one by one, to the precision the field holds, and never added up.
function real(pair) {
  const side = (c, other) => c.kind === 'float' && !c.blankNone ? c.read : c.kind === 'number' ? (r) => { const v = c.read(r); return typeof v === 'symbol' ? v : Number(fixedPoint(v, c.scale)); }
    : (r) => { const t = c.text(r); return t === NONE || (t === '' && other.gaps) ? NONE : c.strange && c.strange(r) ? BAD : parseReal(t); };
  pair.a = side(pair.old, pair.neu); pair.b = side(pair.neu, pair.old);
  // The same storage on both sides has to hold the same number. Between two kinds, one side has to be what the other one turns into when it's stored
  // or written out there, worked out exactly. Half a cent is the most that's ever passed over.
  const isF = (c) => c.kind === 'float' && !c.blankNone, side2 = (c, r, v) => { // the number exactly, and how it was written
    if (isF(c)) { const len = c.len(r), h = held(c.where(r).hex, len, c.form); return { h, len, n: h.neg ? -h.m : h.m, b: h.b, digits: shortest(v, grain(len, c.form)) }; }
    if (c.kind === 'number') { const n = c.read(r); return { n, b: 0, d: c.scale, digits: digitsOf(n) }; }
    return spelled(plainReal(c.text(r)));
  }, spelled = (t) => {
    const m = /^([-+]?)(\d*)\.?(\d*)(?:E([-+]?\d+))?$/i.exec(t), n = BigInt(m[2] + m[3]), e = +(m[4] || 0) - m[3].length;
    return { n: (m[1] === '-' ? -n : n) * (e > 0 ? 10n ** BigInt(e) : 1n), b: 0, d: e < 0 ? -e : 0, digits: digitsOf(n), shown: (m[2] + m[3]).replace(/^0+/, '').length, unit: e, short: m[4] !== undefined };
  };
  // Written out, a number can also be the field's own, rounded to the digits it shows, once that's as many as the field is good for: 7 for COMP-1, 15 for COMP-2.
  const written = (f, w, least = f.len === 4 ? 7 : 15) => {
    if (w.shown === undefined) return false;
    const [a, b, unit] = together(f, w), off = gap(a - b), [x, y] = together({ n: off, b: unit[0], d: unit[1] }, w.unit < 0 ? { n: 1n, b: 0, d: -w.unit } : { n: 10n ** BigInt(w.unit), b: 0 });
    return w.shown >= least && x * 2n <= y && !tooFar(off, unit);
  };
  pair.same = (a, b, r, n) => {
    if (typeof a !== 'number' || typeof b !== 'number') return a === b;
    const o = pair.old, w = pair.neu; if (Math.abs(a - b) > 1e-30 && Math.abs(a - b) > 2e-6 * Math.max(Math.abs(a), Math.abs(b))) return false; // further apart than any rounding
    if (!isF(o) && !isF(w)) { const x = side2(o, r, a), y = side2(w, n, b), [p, q, unit] = together(x, y); return p === q || a === b && !tooFar(gap(p - q), unit); } // both written out, so one number unless they only look alike past what a field could hold
    if (a === b && Math.abs(a) < 1e13 && !(isF(o) && o.form === 'hfp' && o.len(r) === 8) && !(isF(w) && w.form === 'hfp' && w.len(n) === 8)) return true; // these fit this machine's own numbers
    const x = side2(o, r, a), y = side2(w, n, b); x.value = a; y.value = b;
    const [p, q, unit] = together(x, y); if (p === q) return true; if (isF(o) && isF(w) && o.form === w.form && x.len === y.len) return false;
    // IBM's own kind on one side and the other kind on the other: each one can be the nearest it has to 133.42, and then neither is the nearest to the other. So look for the number they both stand for.
    if (x.h && y.h && !!x.h.cuts !== !!y.h.cuts && !tooFar(gap(p - q), unit)) { const k = x.len === 4 || y.len === 4 ? 7 : 15; for (const v of [a, b]) { const d = spelled(v.toPrecision(k)); if ([x, y].every((f) => holds(f.h, f.len, d, d.digits) || written(f, d, k))) return true; } }
    return !!(x.h && holds(x.h, x.len, y, y.digits) || y.h && holds(y.h, y.len, x, x.digits) || x.h && written(x, y) || y.h && written(y, x));
  };
}

const looksMoney = (p) => p.number && p.old.scale === 2 && !/RATE|PCT|PERC|APR|FACTOR|HOURS|QTY/.test(plain(p.name));
function guessKey(pairs, old, from, to) {
  const score = (p) => (/(ACCT|ACCOUNT|LOAN|POLICY|CASE|CUST|MEMBER|EMP|CLAIM|PARCEL|CLIENT)?(NUMBER|NUM|NBR|NO|ID|KEY)$/.test(plain(p.name)) ? 4 : 0) + (/ACCT|ACCOUNT|KEY/.test(plain(p.name)) ? 2 : 0) + (p.number && p.old.scale ? -9 : 0);
  const list = pairs.map((p, i) => [p, score(p) - i / 1000]).sort((x, y) => y[1] - x[1]).slice(0, 12);
  const named = list.filter(([p]) => score(p) > 0);
  for (const [p] of named.length ? named.slice(0, 1) : list.slice(0, 1)) { // never slide over to a second choice without saying so
    if (score(p) < 0) continue;
    const seen = new Set(); let ok = true;
    for (let r = from; r < to; r++) { const v = p.number ? p.a(r) : p.old.text(r); if (v === BAD || v === NONE || v === '' || seen.has(v)) { ok = false; break; } seen.add(v); }
    if (ok) return [p.name];
    if ([...Array(to - from)].some((_, i) => (p.number ? p.a : p.old.text)(from + i) === NONE)) fail(p.name + ' isn’t in every record, so it can’t match them up. Pick “Their order in the file” below, or another field, and compare again.');
    fail(p.name + ' isn’t different on every record, so it can’t match them up alone. Pick what to match on below and compare again.');
  }
  return [];
}

// opt: map {old name: new name or null}, key [names] or 'position', money [names], skip {oldFirst, oldLast, newFirst, newLast}
function* compareSteps(old, neu, opt = {}) {
  const { pairs, leftOut } = pairColumns(old, neu, opt.map);
  if (!pairs.length) fail('None of the field names in the two files match. Tell me which ones go together.');
  // X'15' and X'25' both end a line, and outside EBCDIC they come out as the same character.
  const eb = (s) => s.type === 'fixed' && isEbcdic(s.encoding), oneEnd = eb(old) !== eb(neu) ? (get) => (r) => { const v = get(r); return typeof v === 'string' && v.includes('\u0085') ? v.replace(/\u0085/g, '\n') : v; } : (get) => get;
  for (const p of pairs) { if (p.number) numeric(p, old, neu); else if (p.float) real(p); else {
    // a table can't tell "not there" from blank
    const soft = (c, o) => o.kind === 'written' && !o.blankNone && c.gaps ? (r) => { const v = c.text(r); return v === NONE ? '' : v; } : c.text;
    p.a = oneEnd(soft(p.old, p.neu)); p.b = oneEnd(soft(p.neu, p.old));
  } yield 0; }
  const sk = Object.assign({ oldFirst: 0, oldLast: 0, newFirst: 0, newLast: 0 }, opt.skip);
  const o0 = sk.oldFirst, o1 = old.count - sk.oldLast, n0 = sk.newFirst, n1 = neu.count - sk.newLast;
  if (o1 <= o0 || n1 <= n0) fail('There are no records left after skipping the first and last ones.');
  for (const [src, from, to, word] of [[old, o0, o1, 'old'], [neu, n0, n1, 'new']]) if (src.rows && src.type === 'table') for (let r = from; r < to; r++) if (src.rows[r].length !== src.columns.length) fail('Record ' + (r + 1) + ' of the ' + word + ' file has ' + src.rows[r].length + (src.rows[r].length === 1 ? ' column' : ' columns') + ' and the first line has ' + src.columns.length + '. If it’s a heading or a total, skip it below and compare again.');
  const byPlace = opt.key === 'position';
  let key = byPlace ? [] : (opt.key && opt.key.length ? opt.key : guessKey(pairs, old, o0, o1));
  if (!byPlace && !key.length) fail('I couldn’t find a field that’s different on every record. Pick what to match on below and compare again.');
  const keyPairs = key.map((k) => pairs.find((p) => p.name === k) || fail(k + ' has to be in both files to match records on it.'));
  for (const p of keyPairs) if (p.float) fail(p.name + ' is floating point, so records can’t be matched on it.');
  const money = pairs.filter((p) => p.number && !key.includes(p.name) && (opt.money ? opt.money.includes(p.name) : looksMoney(p)));
  const stats = pairs.map((p) => ({ name: p.name, number: p.number, float: p.float, gone: 0, seen: 0, scale: p.scale || 0, key: key.includes(p.name), money: money.includes(p), changed: 0, unreadOld: 0, unreadNew: 0, totalOld: 0n, totalNew: 0n, high: 0n, highCount: 0, low: 0n, lowCount: 0, missing: 0n, extra: 0n, sameBytes: 0, none: 0 }));

  // A key that can't be read, like the spaces in a trailer, is known by its bytes when both files hold it the same way.
  const cellwise = !!old.delimited && !!neu.delimited && old.point === neu.point, oneSet = old.encoding === neu.encoding; // two unloads written out the same way, where a cell nobody can read as a number is still the same cell
  const cell = (c, src, r) => String((oneSet ? c.stored : c.raw)(r)); // the bytes in it, or the letters when the two files are in different character sets
  const charset = (s) => isEbcdic(s.encoding || '') ? s.encoding : 'pc', kin = (p) => cellwise || !!(p.old.field && p.neu.field && p.old.fieldAt && p.neu.fieldAt) && charset(old) === charset(neu) && p.old.field.kind === p.neu.field.kind && p.old.field.pic === p.neu.field.pic;
  const id = (r, side) => {
    let s = '', v0;
    for (let i = 0; i < keyPairs.length; i++) { const p = keyPairs[i], v = side ? p.b(r) : p.a(r); if (v === BAD && !kin(p)) return null; v0 = v === BAD ? '\u0003' + (cellwise ? cell(side ? p.neu : p.old, side ? neu : old, r) : (side ? p.neu : p.old).where(r).hex) : v === NONE ? '\u0002' : String(v); s += keyPairs.length > 1 ? v0.length + ':' + v0 : v0; }
    return s;
  };
  // A key on more than one record: the ones that are the same all the way through go together first, then the rest in the order they come.
  // Without that, a copy put in front of the real record took its partner, and the real one was reported as wrong (T-99).
  const whole = (r, side) => pairs.map((p) => { const c = side ? p.neu : p.old, v = (side ? p.b : p.a)(r); return v === BAD ? '\u0003' + (c.raw ? String(c.raw(r)) : c.where(r).hex) : v === NONE ? '\u0002' : v; }).join('\u0001');
  // Two values that count as the same though they aren't written the same: floating point of two kinds, and a blank that stands for zero.
  const equal = (p, a, b, r, n) => a === BAD || b === BAD ? false : a === b ? !p.float || a === NONE || p.same(a, b, r, n) : p.float && a !== NONE && b !== NONE ? p.same(a, b, r, n) : !!p.zero && (b === NONE ? a === 0n && p.zero(p.old, r) : a === NONE && b === 0n && p.zero(p.neu, n));
  const rounded = pairs.some((p) => p.float || p.zero);
  const repeats = (o, n) => {
    const same = new Map(), used = new Set(), join = (r, at) => { pick[r] = at; taken[at] = 1; used.add(at); }; let left = [];
    for (let i = n.length; i--;) { const w = whole(n[i], 1); if (same.has(w)) same.get(w).push(n[i]); else same.set(w, [n[i]]); }
    for (const r of o) { const l = same.get(whole(r, 0)), at = l && l.pop(); if (at === undefined) left.push(r); else join(r, at); }
    if (rounded && left.length * (n.length - used.size) <= 1e5) left = left.filter((r) => { const at = n.find((x) => !used.has(x) && pairs.every((p) => equal(p, p.a(r), p.b(x), r, x))); if (at === undefined) return true; join(r, at); return false; });
    const rest = n.filter((r) => !used.has(r));
    left.forEach((r, i) => { if (i < rest.length) { pick[r] = rest[i]; taken[rest[i]] = 1; } });
  };
  // Where each key lives in the new file. A repeated key keeps a list, so a record written twice shows up as extra.
  const place = new Map(), pick = new Int32Array(old.count).fill(-1), taken = new Uint8Array(neu.count);
  const add = (m, k, r) => { const h = m.get(k); if (h === undefined) m.set(k, r); else if (Array.isArray(h)) h.push(r); else m.set(k, [h, r]); return h !== undefined; };
  const seen = new Map(); // the same for the old file
  let repeatOld = 0, repeatNew = 0, badKeyOld = 0, badKeyNew = 0, work = 0;
  if (byPlace) for (let i = 0; o0 + i < o1 && n0 + i < n1; i++) { pick[o0 + i] = n0 + i; taken[n0 + i] = 1; }
  else {
    for (let r = n0; r < n1; r++) {
      const k = id(r, 1);
      if (k === null) badKeyNew++;
      else repeatNew += add(place, k, r);
      if (!(++work % 5000)) yield 0.05 + 0.25 * (r - n0) / (n1 - n0);
    }
    for (let r = o0; r < o1; r++) {
      const k = id(r, 0);
      if (k === null) badKeyOld++; else repeatOld += add(seen, k, r);
      if (!(++work % 5000)) yield 0.3 + 0.15 * (r - o0) / (o1 - o0);
    }
    for (const [k, o] of seen) {
      const n = place.get(k); if (n === undefined) continue;
      if (Array.isArray(o) || Array.isArray(n)) repeats([].concat(o), [].concat(n)); else { pick[o] = n; taken[n] = 1; }
      if (!(++work % 5000)) yield 0.47;
    }
  }
  const findings = [], K = pairs.length;
  // One too many of a record the other file does have, so nobody says that file hasn't got it.
  const again = (m, r, side) => { const k = byPlace ? null : id(r, side); return k !== null && m.has(k); };
  let paired = 0, changed = 0, missing = 0, extra = 0, missingAgain = 0, extraAgain = 0, unread = 0, prev = -1, sameOrder = true;
  for (let r = o0; r < o1; r++) {
    const n = pick[r], bad = [];
    let hurt = false;
    for (let i = 0; i < K; i++) {
      const p = pairs[i], s = stats[i], a = p.a(r); if (a !== NONE && !(a === '' && p.old.gaps && p.neu.kind === 'written')) s.seen++;
      if (a === BAD) s.unreadOld++; else if (p.number && a !== NONE) s.totalOld += a;
      if (n < 0) { if (p.number && typeof a === 'bigint') s.missing += a; continue; }
      const b = p.b(n); if (b !== NONE) s.seen += b !== '' || !p.old.gaps;
      if (b === BAD) s.unreadNew++;
      if (a === BAD || b === BAD) {
        // Not a number in either file, but the very same bytes: nothing changed, and nothing was proved either.
        if (cellwise && a === b && p.old.kind === p.neu.kind && cell(p.old, old, r) === cell(p.neu, neu, n)) s.sameBytes++;
        else if (a === b && (old.encoding === neu.encoding || (!isEbcdic(old.encoding || '') && !isEbcdic(neu.encoding || ''))) && p.old.field && p.neu.field && p.old.fieldAt(r).pic === p.neu.fieldAt(n).pic && p.old.field.kind === p.neu.field.kind && p.old.where(r).hex === p.neu.where(n).hex) s.sameBytes++;
        else { bad.push(i); hurt = true; }
        continue;
      }
      if (a === NONE && b === NONE || (a === '' && b === '' && p.old.gaps && p.neu.kind === 'written' && p.old.text(r) === NONE)) { s.none++; continue; }
      if (p.zero && (b === NONE ? a === 0n && p.zero(p.old, r) : a === NONE && b === 0n && p.zero(p.neu, n))) continue;
      if (a !== b ? !(p.float && a !== NONE && b !== NONE && p.same(a, b, r, n)) : p.float && a !== NONE && !p.same(a, b, r, n)) {
        bad.push(i); s.changed++; if (a === NONE || b === NONE) s.gone++;
        if (p.number) { const d = (b === NONE ? 0n : b) - (a === NONE ? 0n : a); if (!d) continue; if (d > 0n) { s.high += d; s.highCount++; } else { s.low -= d; s.lowCount++; } }
      }
    }
    if (n < 0) { const x = again(place, r, 0); missing++; missingAgain += x; findings.push({ kind: 'missing', o: r, n: -1, fields: [], again: x }); }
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
      if (b === NONE) continue;
      s.totalNew += b; if (!on) s.extra += b;
    }
    if (!on) { const x = again(seen, r, 1); extra++; extraAgain += x; findings.push({ kind: 'extra', o: -1, n: r, fields: [], again: x }); }
    if (!(++work % 5000)) yield 0.95 + 0.05 * (r - n0) / (n1 - n0);
  }
  if (!paired) {
    const said = (t) => typeof t === 'string' ? t : '', a = keyPairs.map((p) => said(p.old.text(o0))).join(' '), b = keyPairs.map((p) => said(p.neu.text(n0))).join(' ');
    fail('Not one record in the old file has a partner in the new one. The first ' + (key[0] || 'record') + ' is "' + a + '" in the old file and "' + b + '" in the new one.' + (b.trim() && /^0/.test(a) && a.replace(/^0+/, '') === b.trim() ? ' The new file lost the zeros at the front.' : ''));
  }
  for (const s of stats) if (s.sameBytes) leftOut.push({ name: s.name, side: 'both', why: 'in ' + s.sameBytes.toLocaleString('en-US') + (s.sameBytes === 1 ? ' record it isn’t' : ' records it isn’t') + (cellwise && !oneSet ? ' a number, and it reads the same in both files' : ' a number, and the bytes are the same in both files') });
  // A field nobody's record had was never compared, whatever the layout says.
  const root = (src) => src.layout && src.layout.areas.some((a) => isRule(a.view));
  stats.forEach((s, i) => { if (s.seen) return; s.unused = true; const f = pairs[i].old.field; if (f && f.view.length && root(old)) leftOut.push({ name: s.name, side: 'both', why: 'no record was read as having it' }); });
  if (stats.every((s) => s.unused)) fail('Nothing was compared, because every record was left out or read as something with no fields in it. Check what you picked.');
  const clean = !findings.length;
  return {
    verdict: clean ? (leftOut.length ? 'match-with-gaps' : 'match') : 'differs',
    countOld: o1 - o0, countNew: n1 - n0, skip: sk, paired, changed, missing, extra, missingAgain, extraAgain, unread, repeatOld, repeatNew, badKeyOld, badKeyNew,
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
  if (!p.number && !p.float) {
    const v = (c.raw || c.text)(r); if (v !== BAD) return v === NONE ? { text: '', none: true, read: true } : { text: v.replace(/\udfff/g, ' '), read: true };
    return { text: c.where(r).hex, read: false, hex: true };
  }
  const v = (side ? p.b : p.a)(r);
  if (v === NONE) return { text: '', none: true, read: true };
  if (p.float && v !== BAD) return { text: c.kind === 'float' && !c.blankNone ? String(+v.toPrecision(Math.min(shortest(v, grain(c.len(r), c.form)), c.len(r) === 4 ? 7 : 16))) : c.kind === 'number' ? fixedPoint(c.read(r), c.scale) : c.text(r), read: true };
  if (v === BAD) { const w = c.where(r); return { text: w.hex !== undefined ? w.hex : String(c.raw(r)).replace(/\udfff/g, ' ') + (c.strange && c.strange(r) || ''), read: false, hex: w.hex !== undefined }; }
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

// Two files written the same way hold their floating point the same way, so decide it once for both.
function oneFloat(a, b) {
  if (!a.floatGuess || !b.floatGuess || a.float === b.float || isEbcdic(a.encoding) !== isEbcdic(b.encoding)) return null;
  return Object.keys(FLOATS).map((f) => [a.floatGuess.score[f] + b.floatGuess.score[f], f]).sort((x, y) => x[0] - y[0])[0][1];
}

const needsTwoByte = (enc) => TWO[enc] && !DOUBLE[TWO[enc]] ? TWO[enc] : null; // the table to unpack before reading this character set

const api = { OUTSIDE, looksMoney, plain, isEbcdic, ProofError, parseLayout, activeFields, openFixed, openTable, pairColumns, compare, compareSteps, fixedPoint, show, textTransferHint, BAD, NONE, parseWritten, table, setTwoByte, deciders, codes, needsTwoByte, oneFloat, FLOATS };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Proof = api;
})(typeof self !== 'undefined' ? self : globalThis);
