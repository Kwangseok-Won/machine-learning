// Measure where a click on a contents link lands, from a fresh load, in headless Edge with WebGL (SwiftShader),
// so the fig3d views really build themselves during the scroll. Written for site version 41 (2026-12-08): the
// follower in nav.py scrolls on when a smooth scroll stops short (site/REVIEW.md, section "판 41").
// usage (from site/out, or any folder that holds the built pages):
//   node ../measure_toc.js . <out.json> --pages=ch13/index.html,team/index.html
//        [--sizes=776x440,890x860,400x800m,1280x800] [--wait=3000] [--sel=<css for the links>] [--only=<href,..>]
//        [--max=N] (sample N links per page) [--from=end] (click from the page's end, so the scroll goes up)
//        [--wheel] (scroll the wheel 400 ms after the click: the page must not pull the reader back; every such
//        click then counts as MISS, which is the expected result)
// For every page and size: one warm-up load that scrolls through the whole page (fills the HTTP cache, so the
// 3D libraries load fast, as for a returning reader), then for every link: about:blank, a fresh load, <wait> ms,
// open a closed contents fold, a.click(), wait until scrollY stands still for 2.5 s (at most 20 s), read the
// target's offset from where it should land (scroll-margin-top + scroll-padding-top), and read it again 3 s later.
// The last line is "clicks <n>, misses <m>, missing links <k>"; a miss is an offset over 2 px (not at the page end).
// Results of version 41: ch13 32 clicks at the four sizes and 10 from the end, seven other pages 82, the main page
// 12 (--sel='a[href^="#deck-"], a[href^="#lab-"]'), the viewer path2 12 (--sel='a[href^="#p"]'): no miss.
'use strict';
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const argv = process.argv.slice(2);
const opts = Object.fromEntries(argv.filter((a) => a.startsWith('--')).map((a) => {
  const i = a.indexOf('=');
  return i < 0 ? [a.slice(2), true] : [a.slice(2, i), a.slice(i + 1)];
}));
const [rootArg, outArg] = argv.filter((a) => !a.startsWith('--'));
if (!rootArg || !outArg || !opts.pages) {
  console.error('usage: node measure_toc.js <root> <out.json> --pages=a/index.html,.. [--sizes=..] [--wait=ms] [--sel=css] [--only=..] [--wheel]');
  process.exit(2);
}
const root = path.resolve(rootArg);
const pages = String(opts.pages).split(',');
const sizes = String(opts.sizes || '776x440,890x860,400x800m,1280x800').split(',').map((s) => {
  const m = /^(\d+)x(\d+)(m?)$/.exec(s);
  return { tag: s, w: +m[1], h: +m[2], mobile: m[3] === 'm' };
});
const WAIT = +(opts.wait || 3000);
const SEL = opts.sel || '#toc-list a[href^="#"], nav.toc a[href^="#"], .toc a[href^="#"]';
const ONLY = opts.only ? String(opts.only).split(',') : null;
const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml', '.webp': 'image/webp', '.gif': 'image/gif', '.jpg': 'image/jpeg' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function serve(dir) {
  return new Promise((resolve) => {
    const srv = http.createServer((req, resp) => {
      const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname).replace(/^\/+/, '');
      if (rel === 'favicon.ico') { resp.writeHead(204); resp.end(); return; }
      const file = path.resolve(dir, rel);
      if (!file.startsWith(dir)) { resp.writeHead(403); resp.end(); return; }
      fs.readFile(file, (err, buf) => {
        if (err) { resp.writeHead(404); resp.end('not found'); return; }
        resp.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
        resp.end(buf);
      });
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv));
  });
}

function getJson(u) {
  return new Promise((res, rej) => http.get(u, (r) => {
    let d = '';
    r.on('data', (c) => { d += c; });
    r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } });
  }).on('error', rej));
}

(async () => {
  const srv = await serve(root);
  const base = `http://127.0.0.1:${srv.address().port}/`;
  const port = 9750 + Math.floor(Math.random() * 100);
  const prof = path.join(path.dirname(path.resolve(outArg)), 'profile-' + port);
  const edge = spawn(EDGE, ['--headless=new', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-first-run',
    '--hide-scrollbars', '--mute-audio', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, 'about:blank'],
  { stdio: 'ignore' });
  let targets;
  for (let i = 0; i < 80; i++) { try { targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
  const target = targets.find((t) => t.type === 'page');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0;
  const pending = new Map();
  const errors = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; }
    const p = m.params || {};
    if (m.method === 'Runtime.exceptionThrown') {
      errors.push('exception: ' + (p.exceptionDetails.exception ? p.exceptionDetails.exception.description : p.exceptionDetails.text));
    } else if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') {
      errors.push('console: ' + p.args.map((a) => a.value || a.description).join(' '));
    }
  });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) return { __error: r.result.exceptionDetails.text };
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await send('Runtime.enable'); await send('Page.enable');
  const load = async (url) => {
    await send('Page.navigate', { url: 'about:blank' });
    await sleep(150);
    await send('Page.navigate', { url });
    for (let i = 0; i < 200; i++) { if ((await ev('document.readyState')) === 'complete') break; await sleep(100); }
  };
  const OFF = `(function (el) {
    var cs = getComputedStyle(el), ds = getComputedStyle(document.documentElement);
    var off = el.getBoundingClientRect().top - (parseFloat(cs.scrollMarginTop) || 0) - (parseFloat(ds.scrollPaddingTop) || 0);
    var end = document.documentElement.scrollHeight - innerHeight;
    return { off: Math.round(off * 10) / 10, y: Math.round(scrollY), atEnd: off > 0 && scrollY >= end - 1,
      mounted: document.querySelectorAll('.fig3d .fig3d-fallback[hidden]').length,
      fig3d: document.querySelectorAll('.fig3d').length };
  })`;
  const results = [];
  for (const size of sizes) {
    await send('Emulation.setDeviceMetricsOverride', { width: size.w, height: size.h, deviceScaleFactor: 1, mobile: size.mobile });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }, { name: 'prefers-reduced-motion', value: 'no-preference' }] });
    for (const page of pages) {
      const url = base + page;
      // warm-up: scroll through the page so every 3D view and picture loads once
      await load(url);
      await sleep(1500);
      const hrefs = await ev(`(async () => {
        const H = document.documentElement.scrollHeight;
        for (let y = 0; y < H; y += Math.round(innerHeight * 0.8)) { scrollTo({ top: y, behavior: 'instant' }); await new Promise((r) => setTimeout(r, 120)); }
        await new Promise((r) => setTimeout(r, 1500));
        return [...new Set([...document.querySelectorAll(${JSON.stringify(SEL)})].map((a) => a.getAttribute('href')))];
      })()`);
      let list = (hrefs || []).filter((h) => h && h.length > 1 && (!ONLY || ONLY.includes(h)));
      const MAX = +(opts.max || 0);  // sample MAX links evenly, first and last included
      if (MAX && list.length > MAX) list = [...new Set(Array.from({ length: MAX }, (_, i) => list[Math.round(i * (list.length - 1) / (MAX - 1))]))];
      console.log(`${size.tag} ${page}: ${list.length} links`);
      for (const href of list) {
        errors.length = 0;
        await load(url);
        await sleep(WAIT);
        if (opts.from === 'end') {  // click from the page's end, so the scroll goes up past views that mount on the way
          await ev("scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' })");
          await sleep(1500);
        }
        const before = await ev(`(() => { const a = [...document.querySelectorAll(${JSON.stringify(SEL)})].find((x) => x.getAttribute('href') === ${JSON.stringify(href)});
          if (!a) return null; const d = a.closest('details'); if (d && !d.open) d.open = true; return ${OFF}(document.getElementById(decodeURIComponent(${JSON.stringify(href.slice(1))}))); })()`);
        if (!before) { results.push({ size: size.tag, page, href, missing: true }); continue; }
        await sleep(150);
        const t0 = Date.now();
        await ev(`[...document.querySelectorAll(${JSON.stringify(SEL)})].find((x) => x.getAttribute('href') === ${JSON.stringify(href)}).click()`);
        if (opts.wheel) {
          await sleep(400);
          await send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: Math.round(size.w / 2), y: Math.round(size.h / 2), deltaX: 0, deltaY: -300 });
        }
        let last = -1; let stillSince = Date.now(); let y = 0;
        while (Date.now() - t0 < 20000) {
          y = await ev('scrollY');
          if (Math.abs(y - last) >= 0.5) { last = y; stillSince = Date.now(); }
          if (Date.now() - stillSince >= 2500 && Date.now() - t0 >= 1500) break;
          await sleep(50);
        }
        const settleMs = stillSince - t0;
        const el = `document.getElementById(decodeURIComponent(${JSON.stringify(href.slice(1))}))`;
        const at = await ev(`${OFF}(${el})`);
        await sleep(3000);
        const later = await ev(`${OFF}(${el})`);
        const r = { size: size.tag, page, href, startOff: before.off, startY: before.y, y: at.y, off: at.off, offLater: later.off, atEnd: at.atEnd || later.atEnd,
          settleMs, mounted: at.mounted, fig3d: at.fig3d, errors: errors.slice(0, 3) };
        r.miss = !r.atEnd && (Math.abs(r.off) > 2 || Math.abs(r.offLater) > 2);
        results.push(r);
        console.log(`  ${href}: y0 ${before.y} start ${before.off} -> y ${at.y} off ${at.off} (3 s later ${later.off})${r.atEnd ? ' [page end]' : ''} settle ${settleMs} ms, mounted ${at.mounted}/${at.fig3d}${r.miss ? '  MISS' : ''}${errors.length ? ' ERR ' + errors[0] : ''}`);
      }
    }
  }
  const misses = results.filter((r) => r.miss).length;
  fs.writeFileSync(path.resolve(outArg), JSON.stringify({ wait: WAIT, wheel: !!opts.wheel, results }, null, 1));
  console.log(`clicks ${results.length}, misses ${misses}, missing links ${results.filter((r) => r.missing).length}`);
  ws.close(); edge.kill(); srv.close();
  setTimeout(() => process.exit(0), 300);
})().catch((e) => { console.error(e); process.exit(1); });
