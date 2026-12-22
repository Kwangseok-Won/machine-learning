// The views of a page under a phone's limit of WebGL contexts. A browser keeps 16 contexts on a desktop and 8 on
// Android, and takes one away from a view that has rested when a page asks for more. This check gives Chromium the
// limit of a phone, goes past every view of the page, comes back to each and looks whether it is drawn, turns with a
// drag and still has the value its first slider was set to.
// usage: node check/check_contexts.js <folder of the site> <page> [--limit=8] [--port=11700]
//        e.g. node check/check_contexts.js ../site/out ch13/index.html
// NODE_PATH leads to Playwright, BROWSER_EXE names the Chromium. The last line is
// "OK: <views> views, <lost> lost their context on the way and came back", or the failures.
'use strict';
const fs = require('fs');
const http = require('http');
const path = require('path');
const { chromium } = require('playwright');

const [root, rel, ...rest] = process.argv.slice(2);
if (!root || !rel) {
  console.error('usage: node check_contexts.js <folder of the site> <page> [--limit=8] [--port=11700]');
  process.exit(2);
}
const opt = (name, value) => Number((rest.find((a) => a.startsWith(`--${name}=`)) || '').split('=')[1] || value);
const LIMIT = opt('limit', 8);
const PORT = opt('port', 11700);
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css',
  '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// A Chromium that draws with software now and then stops producing frames, and then a mouse move is never answered.
setTimeout(() => {
  console.log('the browser gave no answer for 6 minutes: run the check again');
  process.exit(2);
}, 360000).unref();

// What a view shows now: whether its context is gone, how many colours its canvas has, and its first slider. The canvas
// comes from the kit's registry, which names it once it has its context: getContext() on a canvas without one would
// make a context of its own, with other attributes than the kit asks for.
const look = (i) => {
  const el = document.querySelectorAll('.fig3d[data-fig]')[i];
  const view = Object.values(window.__fig3d ? window.__fig3d.views : {}).find((v) => v.el === el);
  const canvas = view && view.canvas;
  const slider = el.querySelector('input[type=range]');
  const gl = canvas && canvas.getContext('webgl2');
  const colours = new Set();
  if (gl && !gl.isContextLost()) {
    const small = document.createElement('canvas');
    small.width = 64;
    small.height = 48;
    const ctx = small.getContext('2d');
    ctx.drawImage(canvas, 0, 0, 64, 48);
    const px = ctx.getImageData(0, 0, 64, 48).data;
    for (let k = 0; k < px.length; k += 4) colours.add((px[k] >> 4) * 256 + (px[k + 1] >> 4) * 16 + (px[k + 2] >> 4));
  }
  return { fig: el.dataset.fig, lost: !gl || gl.isContextLost(), colours: colours.size, slider: slider && slider.value };
};
const toView = (i) => {
  const el = document.querySelectorAll('.fig3d[data-fig]')[i];
  (el.querySelector('canvas') || el).scrollIntoView({ block: 'center', behavior: 'instant' });
};
// The first slider goes to its middle, as a hand would set it.
const setSlider = (i) => {
  const s = document.querySelectorAll('.fig3d[data-fig]')[i].querySelector('input[type=range]');
  if (!s || s.disabled) return;
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(s, (Number(s.min) + Number(s.max)) / 2);
  s.dispatchEvent(new Event('input', { bubbles: true }));
};

(async () => {
  const server = http.createServer((req, res) => {
    const file = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname));
    fs.readFile(file, (err, body) => {
      if (err) {
        res.writeHead(req.url === '/favicon.ico' ? 204 : 404);
        res.end();
        return;
      }
      res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' });
      res.end(body);
    });
  }).listen(PORT);
  const browser = await chromium.launch({ executablePath: process.env.BROWSER_EXE,
    args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', `--max-active-webgl-contexts=${LIMIT}`] });
  const context = await browser.newContext({ viewport: { width: 400, height: 800 }, reducedMotion: 'reduce' });
  const page = await context.newPage();
  const fails = [];
  page.on('pageerror', (e) => fails.push(`page error: ${e}`));
  page.on('console', (m) => { if (m.type() === 'error') fails.push(`console error: ${m.text()}`); });
  await page.addInitScript(() => { window.__FIG3D_TEST__ = true; });  // keeps the drawing buffer: a canvas can be read
  await page.goto(`http://127.0.0.1:${PORT}/${rel}`, { waitUntil: 'load' });
  const count = await page.evaluate(() => document.querySelectorAll('.fig3d[data-fig]').length);
  // Brings a view to the middle of the screen and waits until it is drawn (at most 30 s: the first one waits for the
  // libraries of the CDN). Returns what it shows then.
  const show = async (i) => {
    let now = null;
    for (let k = 0; k < 120; k++) {
      await page.evaluate(toView, i);  // again each time: views above it grow while they are built
      await sleep(250);
      now = await page.evaluate(look, i);
      if (k > 2 && !now.lost && now.colours >= 8) break;
    }
    return now;
  };
  const wanted = [];
  for (let i = 0; i < count; i++) {
    const first = await show(i);
    if (first.lost || first.colours < 8) fails.push(`${first.fig}: not drawn on the way down ${JSON.stringify(first)}`);
    await page.evaluate(setSlider, i);
    await sleep(500);
    wanted.push((await page.evaluate(look, i)).slider);
  }
  let lost = 0;
  for (let i = 0; i < count; i++) lost += (await page.evaluate(look, i)).lost;
  if (count > LIMIT && !lost) fails.push(`no view of ${count} lost its context with a limit of ${LIMIT}: the check shows nothing`);
  for (let i = 0; i < count; i++) {
    const now = await show(i);
    if (now.lost || now.colours < 8) fails.push(`${now.fig}: blank when the reader comes back ${JSON.stringify(now)}`);
    if (now.slider !== wanted[i]) fails.push(`${now.fig}: the slider went from ${wanted[i]} to ${now.slider}`);
    const canvas = (await page.evaluateHandle((k) => document.querySelectorAll('.fig3d[data-fig]')[k].querySelector('canvas'), i)).asElement();
    const box = await canvas.boundingBox();
    const x = box.x + box.width / 2;
    const y = box.y + box.height / 2;
    const before = await canvas.evaluate((c) => c.toDataURL());
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x + 80, y, { steps: 6 });
    await page.mouse.up();
    await sleep(500);
    if ((await canvas.evaluate((c) => c.toDataURL())) === before) fails.push(`${now.fig}: a drag does not turn it`);
  }
  await Promise.race([browser.close(), sleep(5000)]);
  server.close();
  fails.forEach((f) => console.log(f));
  console.log(fails.length ? `${fails.length} failures` : `OK: ${count} views, ${lost} lost their context on the way and came back`);
  process.exit(fails.length ? 1 : 0);
})();
