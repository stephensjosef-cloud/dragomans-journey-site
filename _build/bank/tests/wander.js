// Someone who presses anything, anywhere, sometimes twice, sometimes mid-run: node wander.js [SEED] [VISITS] [PRESSES]
const { chromium } = require('playwright'), assert = require('assert'), path = require('path'), W = require('../world.js');
const seed = +(process.argv[2] || 1), visits = +(process.argv[3] || 8), presses = +(process.argv[4] || 45), r = W.dice(seed);
(async () => {
  const b = await chromium.launch(); let taps = 0, nights = 0;
  for (let v = 0; v < visits; v++) {
    const p = await (await b.newContext({ viewport: { width: r.pick([320, 390, 1280]), height: 844 }, reducedMotion: r() < 0.6 ? 'reduce' : 'no-preference' })).newPage(), errs = [], trail = []; p.on('pageerror', (e) => errs.push(e.message)); p.setDefaultTimeout(20000);
    await p.route(/^https?:/, (x) => x.abort()); await p.goto('file://' + path.resolve(__dirname, '../../out-themed/move-the-bank.html')); await p.waitForFunction(() => !document.getElementById('first').disabled);
    const clean = r() < 0.5; // half the visits never plant a mistake, so nothing may ever come out different
    for (let k = 0; k < presses; k++) {
      const did = await p.evaluate(([x, y, z, clean]) => { const all = [...document.querySelectorAll('button,input,select,canvas,summary')].filter((e) => e.offsetParent && !e.disabled && !(clean && e.closest('#swaps'))); if (!all.length) return 'nothing to press'; const e = all[Math.floor(x * all.length)], n = y < 0.2 ? 2 : 1;
        for (let i = 0; i < n; i++) { if (e.tagName === 'CANVAS') { const q = e.getBoundingClientRect(); e.dispatchEvent(new MouseEvent('click', { bubbles: true, clientX: q.left + z * q.width, clientY: q.top + y * q.height })); } else if (e.id && e.tagName === 'INPUT' && e.type !== 'checkbox') { e.value = ['0', '5', '-1', '1e9', 'x', '', '99999999999', 'WALT', '12.345', '<b>'][Math.floor(z * 10)]; e.dispatchEvent(new Event('input', { bubbles: true })); } else e.click(); }
        return (e.id || e.textContent.slice(0, 20)) + (n > 1 ? ' twice' : ''); }, [r(), r(), r(), clean]); trail.push(did); taps++;
      if (r() < 0.6) await p.waitForTimeout(r.int(0, 250)); else await p.waitForFunction(() => !document.getElementById('rules').querySelector('input').disabled, null, { timeout: 60000 }).catch(() => { throw new Error('stuck after ' + trail.slice(-6).join(' > ')); });
      const bad = await p.evaluate(() => (document.body.innerText.match(/.{0,30}(undefined|NaN|\[object|Infinity|The bank stopped).{0,30}/) || [])[0]); assert(!bad, bad + ' after ' + trail.slice(-6).join(' > ')); assert.deepEqual(errs, [], trail.slice(-6).join(' > '));
      if (clean) { const s = await p.innerText('#say').catch(() => ''); assert(!/caught|wrong|something’s off|don’t|can’t see/.test(s), 'false alarm: ' + s + ' after ' + trail.slice(-8).join(' > ')); }
    }
    await p.waitForFunction(() => !document.getElementById('rules').querySelector('input').disabled, null, { timeout: 60000 }); nights += await p.locator('#cal .same, #cal .diff, #cal .under').count();
    assert(await p.evaluate(() => [...document.querySelectorAll('#first,#step,#run,#try,#swaps input')].some((e) => e.offsetParent && !e.disabled)), 'dead end after ' + trail.slice(-8).join(' > ')); await p.close();
  }
  await b.close(); console.log('wander ok, seed', seed, visits, 'visits', taps, 'presses', nights, 'nights showing at the end');
})().catch((e) => { console.error(String(e.message).slice(0, 700)); process.exit(1); });
