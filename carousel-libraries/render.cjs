// node render.cjs <dir with slide-NN.html>   -> slide-NN.png (1080x1350) + an overflow report. Needs Playwright (NODE_PATH=$(npm root -g)).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = path.resolve(process.argv[2]);
  const files = fs.readdirSync(dir).filter(f => /^slide-\d+\.html$/.test(f)).sort();
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  let problems = 0;
  for (const f of files) {
    await pg.goto('file://' + path.join(dir, f));
    await pg.evaluate(() => document.fonts.ready); await pg.waitForFunction('window.__fitDone===true'); await pg.waitForTimeout(150);
    const bad = await pg.evaluate(() => {
      const out = [], sl = document.querySelector('.sl'), M = 36;
      for (const e of sl.querySelectorAll('*')) {
        if (e.closest('[data-bleed]')) continue;
        if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
        const r = e.getBoundingClientRect(), t = e.textContent.trim().slice(0, 30);
        if (!r.width) continue;
        if (r.left < M - 1 || r.right > 1080 - M + 1 || r.top < M - 1 || r.bottom > 1350 - M + 1) out.push('outside safe area: ' + t);
        if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflow !== 'visible') out.push('clipped: ' + t);
      }
      return out;
    });
    await pg.screenshot({ path: path.join(dir, f.replace('.html', '.png')) });
    if (bad.length) { problems += bad.length; console.log(f, JSON.stringify(bad)); }
  }
  console.log(`rendered ${files.length} slides in ${dir}; ${problems} problem(s)`);
  await b.close();
})();
