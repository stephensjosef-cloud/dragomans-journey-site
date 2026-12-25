// The page never says more than it saw: each way a reviewer caught it out on Dec 25, 2026, played again. node claims.js [PAGE] [SHOTS]
const { chromium } = require('playwright'), assert = require('assert'), path = require('path');
const page = path.resolve(process.argv[2] || path.join(__dirname, '../../out-themed/move-the-bank.html')), dir = process.argv[3];
const FEE_AT_ZERO = 0, ROUND_DOWN = 1, LEFTOVER = 2, NO_FEE_LIMIT = 3;
(async () => {
  const b = await chromium.launch();
  const visit = async (width, all) => {
    const c = await b.newContext({ viewport: { width, height: 844 }, reducedMotion: 'reduce' }), p = await c.newPage(), errs = []; p.setDefaultTimeout(40000); p.on('pageerror', (e) => errs.push(e.message)); await p.goto('file://' + page); await p.waitForFunction(() => !document.getElementById('first').disabled);
    const v = { p, errs, say: () => p.innerText('#say'), text: (id) => p.innerText('#' + id), idle: async () => { await p.waitForFunction(() => !document.querySelector('#swaps input').disabled && document.getElementById('run').textContent !== 'Stop here', null, { timeout: 90000 }); await p.waitForTimeout(720); }, tick: async (n) => { await p.click(`#swaps input >> nth=${n}`); }, shot: (n) => dir && p.screenshot({ path: `${dir}/claims-${n}.png` }) };
    if (all) { await p.click('#open'); await p.waitForTimeout(300); } else { await p.click('#first'); await v.idle(); await p.click('#step'); await p.waitForTimeout(720); }
    return v;
  };
  const jobs = {
    async 'a second mistake is never credited with the first one’s damage'() {
      const v = await visit(390); await v.tick(FEE_AT_ZERO); assert.equal(await v.text('try'), 'Run March 2'); await v.p.click('#try'); await v.idle(); assert.match(await v.say(), /March 2: caught it/);
      assert.equal(await v.text('try'), 'Run March 3'); assert.equal(await v.p.evaluate(() => getComputedStyle(document.getElementById('try')).position), 'static', 'one main button at a time'); await v.shot('after-caught');
      await v.tick(FEE_AT_ZERO); await v.tick(LEFTOVER); assert.equal(await v.text('try'), 'Start over with this one'); await v.p.click('#try'); await v.idle(); assert.match(await v.say(), /March 1: I can’t see your mistake yet/);
      await v.p.click('#step'); await v.p.waitForFunction(() => /March 31/.test(document.getElementById('say').textContent), null, { timeout: 90000 }); await v.idle(); assert.match(await v.say(), /March 31: caught it/); assert.doesNotMatch(await v.say(), /If I only checked/); return v;
    },
    async 'with everything open, damage from before is called that'() {
      const v = await visit(1280, true); await v.tick(ROUND_DOWN); await v.p.click('#run'); await v.idle(); assert.match(await v.say(), /March 1: caught it/); await v.tick(ROUND_DOWN); await v.tick(FEE_AT_ZERO); await v.p.click('#run'); await v.idle();
      const t = await v.say(); assert.match(t, /March 2: the two don’t match/); assert.match(t, /Your last mistake is still throwing off some accounts/); assert.doesNotMatch(t, /caught it|If I only checked/); await v.shot('mixed');
      await v.p.click('#again'); await v.idle(); assert.match(await v.say(), /March 1 again/); assert.equal(await v.p.locator('#swaps input:checked').count(), 1); await v.p.click('#run'); await v.idle(); assert.match(await v.say(), /March 1: caught it/); return v;
    },
    async 'a mistake nothing ran into gets no all-clear, and Fix it takes it out'() {
      const v = await visit(1280, true); await v.p.fill('#r-feeMax', '2.5'); assert.match(await v.text('r-err'), /use a whole number from 0 to 9/); await v.p.fill('#r-feeMax', '9'); await v.tick(NO_FEE_LIMIT); await v.p.click('#run'); await v.idle(); await v.p.click('#rest'); await v.p.waitForTimeout(300); await v.idle();
      const t = await v.say(); assert.match(t, /March 31: I didn’t catch your mistake/); assert.doesNotMatch(t, /never a penny apart|go ahead/); assert.equal(await v.text('run'), 'Fix it and start over'); await v.shot('never-saw');
      await v.p.click('#run'); await v.idle(); assert.equal(await v.p.locator('#swaps input:checked').count(), 0); assert.match(await v.say(), /Your change to the rules is still in/); return v;
    },
    async 'a mistake picked after a clean month starts one with it in'() {
      const v = await visit(1280, true); await v.p.click('#run'); await v.idle(); await v.p.click('#rest'); await v.p.waitForTimeout(300); await v.idle(); assert.equal(await v.text('run'), 'Turn the old one off'); assert.match(await v.say(), /go ahead/);
      await v.tick(FEE_AT_ZERO); assert.equal(await v.text('run'), 'Start over with your mistake'); assert.doesNotMatch(await v.say(), /go ahead/); await v.tick(FEE_AT_ZERO); assert.match(await v.say(), /go ahead/); await v.tick(FEE_AT_ZERO); await v.p.click('#run'); await v.idle(); assert.equal(await v.p.locator('#swaps input:checked').count(), 1); assert.match(await v.say(), /Same bank, same customers\.$/); return v;
    },
    async 'old messages go, and a stopped month names the night it stopped on'() {
      const v = await visit(390, true); await v.p.fill('#m-amt', 'x'); await v.p.click('#m-go'); assert(await v.p.isVisible('#m-err')); await v.p.fill('#m-amt', '5'); assert(!await v.p.isVisible('#m-err')); for (let i = 0; i < 21; i++) await v.p.click('#m-go'); assert.match(await v.text('m-err'), /20 for one night/); await v.p.click('#run'); await v.idle(); assert(!await v.p.isVisible('#m-err')); assert(await v.p.isVisible('#to-code'));
      const g = await visit(390); await g.tick(LEFTOVER); await g.p.click('#try'); await g.idle(); await g.p.click('#step'); await g.p.waitForFunction(() => /^[5-9] nights/.test(document.querySelector('#say p').textContent)); await g.p.click('#run'); await g.idle(); assert.equal(await g.text('date'), (await g.say()).split(':')[0], 'the bar and the headline name the same night'); await g.shot('stopped'); v.errs.push(...g.errs); await g.p.context().close(); return v;
    },
  };
  await Promise.all(Object.entries(jobs).map(async ([name, job]) => { const v = await job().catch((e) => { throw new Error(name + ': ' + String(e.message).slice(0, 700)); }); assert.deepEqual(v.errs, [], name); await v.p.context().close(); console.log('ok:', name); }));
  await b.close(); console.log('claims ok');
})().catch((e) => { console.error(e.message); process.exit(1); });
