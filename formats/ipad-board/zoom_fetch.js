// Fetch a Zoom cloud recording from a share link + passcode (yt-dlp's Zoom extractor failed on these pages, Dec 2026).
// Opens the share page in headless Chromium, types the passcode, reads the <video> src (a signed ssrweb.zoom.us URL that expires),
// and writes <out>/video_url.txt + <out>/cookies.txt (Netscape format) for curl. Used by zoom_fetch.sh.
// usage: ZOOM_PASSCODE='...' NODE_PATH=$(npm root -g) node zoom_fetch.js <share-url> <out-dir>
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [url, out] = process.argv.slice(2);
  const pw = process.env.ZOOM_PASSCODE || '';
  const b = await chromium.launch();
  const ctx = await b.newContext({ userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36', viewport: { width: 1280, height: 800 } });
  const p = await ctx.newPage();
  await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
  const inp = await p.$('input[type=password], input#passcode, input[name=password]');
  if (inp) { await inp.fill(pw); await p.keyboard.press('Enter'); await p.waitForTimeout(8000); try { await p.waitForLoadState('networkidle', { timeout: 30000 }); } catch (e) {} }
  await p.waitForTimeout(5000);
  const vids = await p.$$eval('video, video source', els => els.map(e => e.src || e.currentSrc).filter(Boolean));
  console.log('title:', await p.title(), '| videos found:', vids.length);
  fs.writeFileSync(out + '/video_url.txt', vids[0] || '');
  const ck = await ctx.cookies();
  fs.writeFileSync(out + '/cookies.txt', '# Netscape HTTP Cookie File\n' + ck.map(c => [c.domain, c.domain.startsWith('.') ? 'TRUE' : 'FALSE', c.path, c.secure ? 'TRUE' : 'FALSE', Math.floor(c.expires > 0 ? c.expires : 0), c.name, c.value].join('\t')).join('\n') + '\n');
  await b.close();
  if (!vids.length) { console.error('no <video> on the page: wrong passcode, or the recording is not shared'); process.exit(1); }
})();
