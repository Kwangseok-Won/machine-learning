// view.js <outfile prefix> <page#anchor> [width] [light|dark] [height] [folds]: a screenshot of a place of the built site, served over http
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const [prefix, place, width = '1280', scheme = 'light', height = '900', folds] = process.argv.slice(2);
const root = process.env.ROOT || '/home/user/machine-learning/self-study/site/out';
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
(async () => {
  const s = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(e ? '' : b); }); }).listen(0);
  const b = await chromium.launch({ args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: +width, height: +height }, colorScheme: scheme, reducedMotion: 'reduce' });
  const [key, id] = place.split('#');
  await p.goto(`http://127.0.0.1:${s.address().port}/${key}/index.html`); await p.waitForTimeout(3000);
  if (folds) await p.evaluate(() => document.querySelectorAll('details').forEach((d) => { d.open = true; }));
  await p.evaluate((i) => { const e = document.getElementById(i); if (e) e.scrollIntoView({ behavior: 'instant' }); }, id); await p.waitForTimeout(2500); console.log(await p.evaluate((i) => { const e = document.getElementById(i); return JSON.stringify({ top: e && e.getBoundingClientRect().top, y: scrollY, h: document.documentElement.scrollHeight }); }, id));
  await p.screenshot({ path: prefix + '.png' }); await b.close(); s.close();
})();
