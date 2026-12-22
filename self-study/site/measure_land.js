// Measure where a link from another page lands on a section of a long page, in headless Edge. Written on
// 2026-12-10 for the landing fix in nav.py: in the viewer the link from chapter 5 to hbkb#m-ch5 ended a screen
// or two past the section, because the browser's own jump after load was a smooth scroll that a correction
// during its run did not stop (site/REVIEW.md, section "판 44").
// usage (from site/out, or any folder that holds the built pages):
//   node ../measure_land.js . <out.json> --links=<from page>><page>#<anchor>,..
//        [--sizes=1276x817,400x800m] [--slow] [--rounds=2] [--wait=3000]
// "<from page>><page>#<anchor>" loads <from page>, clicks its link to <page>#<anchor> (a real mouse click at the
// link), and watches the new page; with "-" as <from page> it loads <page>#<anchor> directly. --slow throttles
// the network (150 ms, 3 Mbit/s), so web fonts arrive late, as they can in the viewer. Round 1 starts with an
// empty cache, later rounds reuse it. A landing is read when the new page has loaded (readyState complete; a
// page still arriving over a slow network has not landed yet) and scrollY has stood still for 2.5 s since (at
// most 20 s after the click), and again 3 s later; it is a MISS when the section is more than 2 px from its place
// (scroll-margin-top + scroll-padding-top), unless the page ends before the section can reach it.
// A page is a path under the root (ch5/index.html, decks/est/index.html) or a key (ch5, decks/est).
// The last line is "landings <n>, misses <m>, missing <k>" (missing: no such link, or the page did not arrive);
// the exit code is 1 when anything missed or was missing.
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
if (!rootArg || !outArg || !opts.links) {
  console.error('usage: node measure_land.js <root> <out.json> --links=<from>><page>#<anchor>,.. [--sizes=..] [--slow] [--rounds=N]');
  process.exit(2);
}
const root = path.resolve(rootArg);
// a key (ch5, decks/est) stands for its page (ch5/index.html); "-" and paths ending in .html stay as they are
const pagePath = (s) => (s === '-' || /\.html$/.test(s) ? s : s.replace(/\/+$/, '') + '/index.html');
const links = String(opts.links).split(',').map((s) => {
  const [from, to] = s.split('>');
  const [page, anchor] = to.split('#');
  return { from: pagePath(from), page: pagePath(page), anchor };
});
const sizes = String(opts.sizes || '1276x817,400x800m').split(',').map((s) => {
  const m = /^(\d+)x(\d+)(m?)$/.exec(s);
  return { tag: s, w: +m[1], h: +m[2], mobile: m[3] === 'm' };
});
const ROUNDS = +(opts.rounds || 2);
const WAIT = +(opts.wait || 3000);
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
  const port = 10400 + Math.floor(Math.random() * 100);  // apart from check_site.js, check_fig3d.js and measure_toc.js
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
    }
  });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) return { __error: r.result.exceptionDetails.text };
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await send('Runtime.enable'); await send('Page.enable'); await send('Network.enable');
  if (opts.slow) {
    await send('Network.emulateNetworkConditions', { offline: false, latency: 150,
      downloadThroughput: 3e6 / 8, uploadThroughput: 1e6 / 8 });
  }
  const OFF = (anchor) => `(() => { const el = document.getElementById(${JSON.stringify(anchor)});
    if (!el) return null;
    const cs = getComputedStyle(el), ds = getComputedStyle(document.documentElement);
    const off = el.getBoundingClientRect().top - (parseFloat(cs.scrollMarginTop) || 0) - (parseFloat(ds.scrollPaddingTop) || 0);
    const end = document.documentElement.scrollHeight - innerHeight;
    return { off: Math.round(off * 10) / 10, y: Math.round(scrollY), atEnd: off > 0 && scrollY >= end - 1,
      path: decodeURIComponent(location.pathname.slice(1)), rs: document.readyState }; })()`;
  const results = [];
  for (const size of sizes) {
    await send('Emulation.setDeviceMetricsOverride', { width: size.w, height: size.h, deviceScaleFactor: 1, mobile: size.mobile });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }, { name: 'prefers-reduced-motion', value: 'no-preference' }] });
    for (let round = 1; round <= ROUNDS; round++) {
      if (round === 1) await send('Network.clearBrowserCache');
      for (const link of links) {
        errors.length = 0;
        const href = `${link.page}#${link.anchor}`;
        await send('Page.navigate', { url: 'about:blank' });
        await sleep(200);
        let t0;
        if (link.from === '-') {
          t0 = Date.now();
          await send('Page.navigate', { url: base + href });
        } else {
          await send('Page.navigate', { url: base + link.from });
          for (let i = 0; i < 300; i++) { if ((await ev('document.readyState')) === 'complete') break; await sleep(100); }
          await sleep(WAIT);
          // the link as the source page writes it: relative to the source page, ending in <page>#<anchor>
          const box = await ev(`(() => { const a = [...document.querySelectorAll('a[href]')].find((x) => x.href.endsWith(${JSON.stringify('/' + href)}));
            if (!a) return null; document.documentElement.style.scrollBehavior = 'auto'; a.scrollIntoView({ block: 'center' });
            document.documentElement.style.scrollBehavior = ''; const b = a.getClientRects()[0]; return { x: b.left + Math.min(8, b.width / 2), y: b.top + b.height / 2 }; })()`);
          if (!box) { results.push({ size: size.tag, round, ...link, missing: true }); console.log(`  ${link.from} > ${href}: no such link`); continue; }
          await sleep(300);
          t0 = Date.now();
          await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: box.x, y: box.y });
          await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: box.x, y: box.y, button: 'left', clickCount: 1 });
          await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: box.x, y: box.y, button: 'left', clickCount: 1 });
        }
        // wait for the new page to load, then for scrollY to stand still for 2.5 s
        let last = -1; let stillSince = Date.now(); let p = null;
        while (Date.now() - t0 < 20000) {
          p = await ev(OFF(link.anchor));
          if (p && p.path === link.page && p.rs === 'complete') {
            if (Math.abs(p.y - last) >= 0.5) { last = p.y; stillSince = Date.now(); }
            if (Date.now() - stillSince >= 2500 && Date.now() - t0 >= 1500) break;
          }
          await sleep(50);
        }
        const at = p;
        await sleep(3000);
        const later = await ev(OFF(link.anchor));
        if (!at || !later || at.path !== link.page) {
          results.push({ size: size.tag, round, ...link, missing: true });
          console.log(`  ${link.from} > ${href}: the page did not arrive`);
          continue;
        }
        const r = { size: size.tag, round, ...link, y: at.y, off: at.off, offLater: later.off, atEnd: at.atEnd || later.atEnd,
          settleMs: stillSince - t0, errors: errors.slice(0, 3) };
        r.miss = !r.atEnd && (Math.abs(r.off) > 2 || Math.abs(r.offLater) > 2);
        results.push(r);
        console.log(`${size.tag} round ${round} ${link.from} > ${href}: y ${at.y} off ${at.off} (3 s later ${later.off})${r.atEnd ? ' [page end]' : ''}`
          + ` settle ${r.settleMs} ms${r.miss ? '  MISS' : ''}${errors.length ? ' ERR ' + errors[0] : ''}`);
      }
    }
  }
  const misses = results.filter((r) => r.miss).length;
  const missing = results.filter((r) => r.missing).length;
  fs.writeFileSync(path.resolve(outArg), JSON.stringify({ slow: !!opts.slow, results }, null, 1));
  console.log(`landings ${results.length - missing}, misses ${misses}, missing ${missing}`);
  ws.close(); edge.kill(); srv.close();
  setTimeout(() => process.exit(misses || missing ? 1 : 0), 300);
})().catch((e) => { console.error(e); process.exit(1); });
