// Runs in a worker, so the page never freezes. Holds both banks: the mainframe's file, and the new system.
// The page's build puts world.js, proof.js, cobol.js and bank.js in front of this, and hands over cobol.wasm.
'use strict';
let customers, file, layout, views, wasm;
const Bank = self.BankJava, reply = (id, body) => self.postMessage(Object.assign({ id }, body));

function start() {
  customers = World.customers(); file = World.master(customers);
  Bank.open(new Int8Array(file));
}
function book(copybook) {
  layout = Proof.parseLayout(copybook.replace(/:PFX:/g, 'ACCT'));
  const area = layout.areas.find((a) => a.name === 'ACCT-DETAIL');
  views = { [area.id]: { on: 'ACCT-TYPE-CODE', map: { D: area.views.indexOf('ACCT-DEPOSIT-DETAIL'), L: area.views.indexOf('ACCT-LOAN-DETAIL') } } };
}
const latin = (bytes) => { let s = ''; for (let i = 0; i < bytes.length; i += 8192) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192)); return s; };

async function cobolNight(tran, card) { // a fresh machine every night, with only its files carried over
  const errors = [], m = await CobolNight({ instantiateWasm: (imports, done) => { WebAssembly.instantiate(wasm, imports).then((i) => done(i, wasm)); return {}; }, print: () => {}, printErr: (t) => errors.push(t) });
  m.FS.writeFile('OLDMAST.DAT', file); m.FS.writeFile('TRANIN.DAT', tran); m.FS.writeFile('CARD.DAT', card);
  const t = performance.now(), code = m.callMain([]), ms = performance.now() - t;
  if (code !== 0) throw new Error('The COBOL stopped with code ' + code + '. ' + errors.join(' '));
  return { ms, master: m.FS.readFile('NEWMAST.DAT'), report: latin(m.FS.readFile('REPORT.DAT')) };
}

async function night({ day, rules, extras, swaps }) {
  const items = World.day(customers, day).concat(extras), own = items.length - extras.length, tran = World.trans(items), card = World.card(day, rules);
  const old = await cobolNight(tran, card);
  for (const [name, on] of Object.entries(swaps)) Bank.swap(name, on);
  const t = performance.now(); Bank.night(card, new Int8Array(tran)); const javaMs = performance.now() - t;
  file = old.master;
  const table = new TextEncoder().encode(Bank.table()), neu = Proof.openTable(table);
  const res = Proof.compare(Proof.openFixed(file, layout, { encoding: 'ascii', views }), neu, { key: ['ACCT-NUMBER'] });
  const bal = res.stats.findIndex((s) => s.name === 'ACCT-CURR-BAL'), mark = new Uint8Array(World.COUNT), at = new Map(customers.map((c) => [c.number, c.i]));
  if (day === 31) mark.fill(1); else for (const x of items) if (at.has(x.account)) mark[at.get(x.account)] = 1;
  let balances = 0; for (const f of res.findings) { if (f.o < 0) continue; const b = f.kind === 'missing' || f.fields.includes(bal); mark[f.o] |= b ? 2 : 4; balances += b; }
  const javaReport = Bank.report(), turned = (report) => { const m = new Map(); for (const l of (report.split('TURNED AWAY\n')[1] || '').split('\n')) if (l) m.set(+l.slice(11, 17), l.slice(38)); return extras.map((x, k) => m.get(own + k + 1) || ''); };
  const accrued = res.stats.findIndex((s) => s.name === 'ACCT-INT-ACCRUED'), interest = res.findings.every((f) => f.fields.includes(bal) || f.fields.includes(accrued));
  return { day, mark, count: res.paired, balances, changed: res.changed + res.missing + res.extra, high: Number(res.stats[bal].high), low: Number(res.stats[bal].low), highs: res.stats[bal].highCount, lows: res.stats[bal].lowCount,
    cobolMs: old.ms, javaMs, report: old.report, interest, sameReport: javaReport === old.report, moved: items.length, own: turned(old.report), ownNew: turned(javaReport) };
}
function newer(i) { // what the new system says about one account
  const [balance, accrued, fees, ytd, days] = Bank.standing(customers[i].number).split('\t').map(Number); return { balance, accrued, fees, ytd, days };
}
function account({ i }) {
  const old = World.readAccount(file, i * World.MASTER);
  return { i, old, neu: newer(i), history: Bank.why(old.number).split('\n').filter(Boolean).map((l) => { const [date, what, amount, balance] = l.split('\t'); return { date, what, amount: +amount, balance: +balance }; }) };
}
function now({ i, code, amount, memo }) {
  const no = Bank.now('20270401', customers[i].number, code, String(amount), memo);
  return Object.assign(account({ i }), { no });
}
self.onmessage = async ({ data: { id, ask, body } }) => {
  try {
    if (ask === 'start') { if (body.wasm) { wasm = await WebAssembly.compile(body.wasm); book(body.copybook); } start(); reply(id, { people: customers.map((c) => [c.number, c.name, c.type, c.status]), parts: customers.filter((c) => c.part === 'busy').map((c) => [c.night, c.i]) }); }
    else reply(id, await { night, account, now }[ask](body));
  } catch (e) { reply(id, { error: String(e && e.message || e) }); }
};
