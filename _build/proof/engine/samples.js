// The three sample nights. Same made-up bank, accounts and balances as "Would you sign it?".
// night.b64 holds the balances the real COBOL program produced; tests/samples.js checks them.
(function (root) {
'use strict';
const LAYOUT = `       01  NIGHT-BALANCE.
           05  ACCT-NUMBER       PIC X(10).
           05  HOLDER-NAME       PIC X(30).
           05  ACCT-TYPE         PIC X(01).
           05  BALANCE           PIC S9(9)V99   COMP-3.
           05  DAYS-OVERDRAWN    PIC S9(4)      COMP.
           05  BALANCE-DATE      PIC 9(08).
`;
// [record, cents]: a deposit that belongs to this record and landed on the next one instead
const SLIPPED = [[411, 125000], [2098, 8450], [5023, 360000], [7733, 41275]];
function unpackNight(text) {
  const [names, types, start, paid, days] = text.split('\u0001');
  const N = (s) => s.split(' ').map(Number), s = N(start), p = N(paid), d = N(days);
  return names.split('\n').map((name, i) => ({ id: String(40010000 + i * 7).padStart(10, '0'), name, type: types[i], start: s[i], after: s[i] + p[i], days: d[i] }));
}
function oldFile(rows, table037) {
  const code = {}; table037.forEach((c, i) => { if (code[c] === undefined) code[c] = i; });
  const L = 57, out = new Uint8Array(rows.length * L).fill(0x40);
  rows.forEach((r, i) => {
    const at = i * L, put = (s, o) => { for (let k = 0; k < s.length; k++) out[at + o + k] = code[s[k]]; };
    put(r.id, 0); put(r.name, 10); put(r.type, 40);
    const h = String(Math.abs(r.after)).padStart(11, '0') + (r.after < 0 ? 'd' : 'c');
    for (let k = 0; k < 6; k++) out[at + 41 + k] = parseInt(h.substr(k * 2, 2), 16);
    out[at + 47] = r.days >> 8; out[at + 48] = r.days & 255;
    put('20260831', 49);
  });
  return out;
}
const money = (c) => (c < 0 ? '-' : '') + Math.floor(Math.abs(c) / 100) + '.' + String(Math.abs(c) % 100).padStart(2, '0');
function newFile(rows, which) {
  const bal = rows.map((r) => (which === 'unpaid' ? r.start : r.after));
  if (which === 'slipped') for (const [i, c] of SLIPPED) { bal[i] -= c; bal[i + 1] += c; }
  return new TextEncoder().encode('Acct_Number,Holder_Name,Acct_Type,Balance,Days_Overdrawn,Balance_Date\n' +
    rows.map((r, i) => [r.id, r.name, r.type, money(bal[i]), r.days, '2026-08-31'].join(',')).join('\n') + '\n');
}
const api = { LAYOUT, SLIPPED, unpackNight, oldFile, newFile };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Samples = api;
})(typeof self !== 'undefined' ? self : globalThis);
