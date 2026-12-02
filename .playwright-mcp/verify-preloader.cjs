const { chromium } = require('C:/Users/SBS/AppData/Local/npm-cache/_npx/9833c18b2d85bc59/node_modules/playwright-core');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const out = path.resolve('.playwright-mcp/preloader-review');
fs.mkdirSync(out, { recursive: true });
const url = 'http://127.0.0.1:4173/' + encodeURIComponent('2프로필') + '/';

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const results = [];
  async function prepare(viewport, reducedMotion = 'no-preference') {
    const page = await browser.newPage({ viewport, reducedMotion });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.addInitScript(() => {
      window.checks = { stages: [], percentages: [], sync: true, completeAt100: true, titleLeft: [] };
      document.addEventListener('DOMContentLoaded', () => {
        const s = document.querySelector('.loading-screen');
        function sample() {
          const stage = s.dataset.stage;
          if (window.checks.stages.at(-1)?.stage !== stage) window.checks.stages.push({ stage, time: performance.now() });
          if (stage === 'intro') window.checks.titleLeft.push(s.querySelector('.preloader-title span').getBoundingClientRect().left);
          if (stage === 'loading') {
            const n = parseInt(s.querySelector('.preloader-percent').textContent);
            const bar = parseFloat(s.querySelector('.preloader-progress-fill').style.transform.match(/[\d.]+/)?.[0] || 0);
            window.checks.percentages.push(n);
            window.checks.sync &&= Math.abs(n / 100 - bar) < .001;
            if (n === 100) window.checks.completeAt100 &&= document.readyState === 'complete';
          }
          if (!s.hidden) requestAnimationFrame(sample);
        }
        requestAnimationFrame(sample);
      }, { once: true });
    });
    return { page, errors };
  }
  const stage = (page, name) => page.waitForFunction(name => document.querySelector('.loading-screen').dataset.stage === name, name);
  const complete = page => page.waitForFunction(() => document.querySelector('.loading-screen').hidden, null, { timeout: 30000 });
  async function report(page, errors, name) {
    assert.deepEqual(errors, [], name + ': browser exceptions');
    const data = await page.evaluate(() => {
      const c = window.checks;
      return {
        stages: c.stages, sync: c.sync, completeAt100: c.completeAt100,
        range: [Math.min(...c.percentages), Math.max(...c.percentages)],
        monotonic: c.percentages.every((v, i, a) => !i || v >= a[i - 1]),
        stableTitle: !c.titleLeft.length || Math.max(...c.titleLeft) - Math.min(...c.titleLeft) < .1,
        unlocked: !document.querySelector('.page').inert && !document.documentElement.classList.contains('is-preloading'),
        overflow: document.documentElement.scrollWidth > innerWidth,
        manrope: document.fonts.check('800 184px Manrope'),
        panels: [...document.querySelectorAll('.preloader-panel')].map(i => ({ n: i.dataset.panel, w: i.naturalWidth, h: i.naturalHeight, origin: getComputedStyle(i).transformOrigin })),
        failedImages: [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.getAttribute('src'))
      };
    });
    assert(data.sync && data.monotonic && data.completeAt100 && data.stableTitle && data.unlocked, name + ': lifecycle invariants');
    assert(!data.overflow, name + ': horizontal overflow');
    assert(data.panels.length === 16 && data.panels.every(p => p.w === 1040 && p.h === 602 && p.origin === '520px 301px'), name + ': ornament assets');
    results.push({ name, ...data });
  }
  try {
    for (const [name, viewport] of [['desktop', { width: 1440, height: 900 }], ['mobile', { width: 390, height: 844 }]]) {
      const { page, errors } = await prepare(viewport);
      await page.goto(url, { waitUntil: 'domcontentloaded' });
      await stage(page, 'intro');
      await page.waitForTimeout(1080);
      await page.screenshot({ path: path.join(out, name + '-intro.png') });
      await stage(page, 'loading');
      await page.waitForTimeout(650);
      await page.screenshot({ path: path.join(out, name + '-loading.png') });
      await stage(page, 'variation');
      await page.waitForTimeout(1680);
      await page.screenshot({ path: path.join(out, name + '-ornament.png') });
      await stage(page, 'cover');
      await page.waitForTimeout(725);
      await page.screenshot({ path: path.join(out, name + '-cover.png') });
      await stage(page, 'reveal');
      await page.waitForTimeout(375);
      await page.screenshot({ path: path.join(out, name + '-split-reveal.png') });
      const clipping = await page.locator('.preloader-cover').evaluate(el => getComputedStyle(el).clipPath);
      assert(clipping.startsWith('polygon(evenodd,'), 'V reveal uses a left-origin expanding hole');
      await complete(page);
      await report(page, errors, name);
      assert.deepEqual(results.at(-1).failedImages, []);
      const times = results.at(-1).stages;
      const delta = (a, b) => times.find(t => t.stage === b).time - times.find(t => t.stage === a).time;
      assert(delta('variation', 'cover') >= 1670 && delta('variation', 'cover') < 2100);
      assert(delta('cover', 'reveal') >= 850 && delta('cover', 'reveal') < 1100);
      await page.close();
    }
    {
      const { page, errors } = await prepare({ width: 320, height: 568 }, 'reduce');
      await page.goto(url);
      await complete(page);
      await report(page, errors, 'reduced-motion');
      assert(!results.at(-1).stages.some(t => ['variation', 'cover', 'reveal'].includes(t.stage)));
      await page.close();
    }
    {
      const { page, errors } = await prepare({ width: 390, height: 844 });
      await page.route('**/backimg5.png', async route => { await new Promise(r => setTimeout(r, 8000)); await route.continue(); });
      await page.goto(url, { waitUntil: 'domcontentloaded' });
      await stage(page, 'loading');
      await page.waitForTimeout(2200);
      const waiting = await page.evaluate(() => ({ stage: document.querySelector('.loading-screen').dataset.stage, percent: parseInt(document.querySelector('.preloader-percent').textContent), loaded: document.readyState }));
      assert(waiting.stage === 'loading' && waiting.percent < 100 && waiting.loaded !== 'complete');
      await complete(page);
      await report(page, errors, 'slow-image');
      results.at(-1).waiting = waiting;
      await page.close();
    }
    {
      const { page, errors } = await prepare({ width: 844, height: 390 });
      await page.route('**/backimg5.png', route => route.abort());
      await page.goto(url, { waitUntil: 'domcontentloaded' });
      await stage(page, 'variation');
      await page.emulateMedia({ reducedMotion: 'reduce' });
      await complete(page);
      await report(page, errors, 'failed-image-and-motion-change');
      await page.close();
    }
    const noJS = await browser.newPage({ javaScriptEnabled: false });
    await noJS.goto(url);
    assert(await noJS.locator('.loading-screen').isHidden());
    results.push({ name: 'no-javascript', accessible: true });
    fs.writeFileSync(path.join(out, 'results.json'), JSON.stringify(results, null, 2));
    console.log(JSON.stringify(results.map(({ panels, ...r }) => r), null, 2));
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
