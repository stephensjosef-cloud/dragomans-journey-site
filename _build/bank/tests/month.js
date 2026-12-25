// Writes the page's own month to a folder: node month.js FOLDER [NIGHTS]
const W = require('../world.js'), fs = require('fs'), f = process.argv[2], n = +(process.argv[3] || 31);
fs.mkdirSync(f, { recursive: true }); const c = W.customers(); fs.writeFileSync(f + '/master.dat', W.master(c)); let total = 0;
for (let d = 1; d <= n; d++) { const t = W.day(c, d); total += t.length; fs.writeFileSync(`${f}/tran-${d}.dat`, W.trans(t)); fs.writeFileSync(`${f}/card-${d}.dat`, W.card(d, W.RULES)); }
console.log(total, 'transactions');
