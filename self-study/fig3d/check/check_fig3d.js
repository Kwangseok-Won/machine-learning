// Headless Edge check of the fig3d views, with WebGL drawn by SwiftShader (software).
// usage: node check/check_fig3d.js <root dir to serve> <page path under root> <out dir> [--smoke]
//        [--widths=1280,400] [--themes=light,dark] [--page]
// --page is for a chapter page or its site copy: it emulates reduced motion (chapter pages scroll
// smoothly, so scrollIntoView would not land before the drag) and allows cdnjs (MathJax) and Google
// Fonts, which every chapter page loads. Without it the check is the one written for fig3d/demo.html.
// Serves <root> on 127.0.0.1, loads the page at 1280 and 400 px in light and dark, and checks: console errors
// and warnings, failed requests, one React and one three.js URL, every canvas draws, a drag turns the view,
// arrow keys turn it, the fold control changes the surface, the probe, the theme switch, horizontal overflow,
// and the plain fallback text without WebGL. Screenshots and report.json go to <out dir>. Exit code 1 on failure.
// Started from robotics/ch4/page/check_page.js; it differs in the flags (no --disable-gpu) and the checks.
'use strict';
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const argv = process.argv.slice(2);
const opts = Object.fromEntries(argv.filter((a) => a.startsWith('--')).map((a) => {
  const [k, v] = a.slice(2).split('=');
  return [k, v === undefined ? true : v];
}));
const [rootArg, pageArg, outArg] = argv.filter((a) => !a.startsWith('--'));
if (!rootArg || !pageArg || !outArg) {
  console.error('usage: node check_fig3d.js <root> <page under root> <out dir> [--smoke] [--widths=..] [--themes=..] [--page]');
  process.exit(2);
}
const root = path.resolve(rootArg);
const outDir = path.resolve(outArg);
fs.mkdirSync(outDir, { recursive: true });
const widths = String(opts.widths || '1280,400').split(',').map(Number);
const themes = String(opts.themes || 'light,dark').split(',');
const pageMode = !!opts.page;
const PAGE_ORIGINS = ['https://cdnjs.cloudflare.com/', 'https://fonts.googleapis.com/', 'https://fonts.gstatic.com/'];
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml', '.webp': 'image/webp' };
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
        resp.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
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

// In-page helpers, sent as source text.
const PAGE_HELPERS = `
window.__chk = {
  async stats(canvas) {
    const url = canvas.toDataURL('image/png');
    const img = new Image(); img.src = url; await img.decode();
    const c = document.createElement('canvas'); c.width = 96; c.height = 72;
    const x = c.getContext('2d'); x.drawImage(img, 0, 0, 96, 72);
    const d = x.getImageData(0, 0, 96, 72).data;
    const bg = [d[0], d[1], d[2]]; const set = new Set(); let diff = 0; let hash = 0;
    for (let i = 0; i < d.length; i += 4) {
      set.add(((d[i] >> 4) << 8) | ((d[i + 1] >> 4) << 4) | (d[i + 2] >> 4));
      if (Math.abs(d[i] - bg[0]) + Math.abs(d[i + 1] - bg[1]) + Math.abs(d[i + 2] - bg[2]) > 30) diff++;
      hash = (Math.imul(hash, 31) + d[i] + 3 * d[i + 1] + 7 * d[i + 2]) >>> 0;
    }
    return { colors: set.size, drawn: +(diff / (96 * 72)).toFixed(3), hash, bg };
  },
  frames(n) { return new Promise((r) => { let k = 0; const f = () => (++k >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); }); },
};`;

(async () => {
  const srv = await serve(root);
  const base = `http://127.0.0.1:${srv.address().port}/`;
  const port = 9850 + Math.floor(Math.random() * 100);
  const prof = path.join(outDir, 'profile' + port);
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
  const logs = [];
  const failed = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; }
    const p = m.params || {};
    if (m.method === 'Runtime.consoleAPICalled' && (p.type === 'error' || p.type === 'warning')) {
      logs.push(p.type + ': ' + p.args.map((a) => a.value || a.description).join(' '));
    } else if (m.method === 'Runtime.exceptionThrown') {
      logs.push('exception: ' + (p.exceptionDetails.exception ? p.exceptionDetails.exception.description : p.exceptionDetails.text));
    } else if (m.method === 'Log.entryAdded' && p.entry.level === 'error') {
      logs.push('log: ' + p.entry.text + ' ' + (p.entry.url || ''));
    } else if (m.method === 'Network.loadingFailed' && !p.canceled) {
      failed.push(p.errorText + ' ' + (p.requestId || ''));
    } else if (m.method === 'Network.responseReceived' && p.response.status >= 400) {
      failed.push(p.response.status + ' ' + p.response.url);
    }
  });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) return { __error: r.result.exceptionDetails.exception ? r.result.exceptionDetails.exception.description : r.result.exceptionDetails.text };
    return r.result && r.result.result ? r.result.result.value : r;
  };
  await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable'); await send('Network.enable');
  const testFlag = await send('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__FIG3D_TEST__ = true;' });
  const url = base + pageArg.replace(/\\/g, '/');
  const report = { url, runs: [], failures: [] };
  const fail = (msg) => { report.failures.push(msg); };
  const shot = async (file) => {
    const s = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(outDir, file), Buffer.from(s.result.data, 'base64'));
  };
  const mouseDrag = async (x, y, dx, dy) => {
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 });
    for (let k = 1; k <= 8; k++) {
      await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: x + (dx * k) / 8, y: y + (dy * k) / 8, button: 'left', buttons: 1 });
      await sleep(30);
    }
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: x + dx, y: y + dy, button: 'left', buttons: 0, clickCount: 1 });
  };
  const key = async (k, code, vk) => {
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk });
  };

  for (const w of widths) {
    for (const theme of themes) {
      const tag = `${w}_${theme}`;
      logs.length = 0; failed.length = 0;
      const mobile = w < 600;
      await send('Emulation.setDeviceMetricsOverride', { width: w, height: mobile ? 860 : 900, deviceScaleFactor: 1, mobile });
      const media = [{ name: 'prefers-color-scheme', value: theme }];
      if (pageMode) media.push({ name: 'prefers-reduced-motion', value: 'reduce' });
      await send('Emulation.setEmulatedMedia', { features: media });
      await send('Page.navigate', { url });
      await sleep(1500);
      await ev(PAGE_HELPERS);
      const run = { tag, views: {} };
      if (opts.smoke) {
        for (let i = 0; i < 60; i++) { if (await ev('!!window.__smoke')) break; await sleep(500); }
        run.smoke = await ev('({ smoke: window.__smoke, react: window.__reactVersion })');
        run.canvas = await ev('(async () => { await __chk.frames(3); const c = document.querySelector("canvas"); return c ? __chk.stats(c) : null; })()');
        await shot(`smoke_${tag}.png`);
      } else {
        // scroll through the page so that every view starts (lazy start), then wait until all are ready
        const total = await ev('document.querySelectorAll(".fig3d[data-fig]").length');
        for (let i = 0; i < total; i++) {
          await ev(`document.querySelectorAll('.fig3d[data-fig]')[${i}].scrollIntoView({block: 'center'})`);
          await sleep(400);
        }
        for (let i = 0; i < 80; i++) {
          const ok = await ev(`(() => { const v = (window.__fig3d && window.__fig3d.views) || {}; return Object.keys(v).length >= ${total} && Object.values(v).every((x) => x.ready); })()`);
          if (ok) break;
          await sleep(500);
        }
        run.page = await ev(`(() => { const de = document.documentElement;
          const res = performance.getEntriesByType('resource').map((e) => e.name);
          return { scrollW: de.scrollWidth, clientW: de.clientWidth, views: Object.keys((window.__fig3d || {}).views || {}),
            react: window.__fig3d && window.__fig3d.react, three: window.__fig3d && window.__fig3d.three,
            reactUrls: [...new Set(res.filter((n) => /\\/npm\\/react(-dom)?@/.test(n)))],
            threeUrls: [...new Set(res.filter((n) => /\\/npm\\/three@/.test(n)))],
            foreign: res.filter((n) => !n.startsWith(location.origin + '/') && !n.startsWith('https://cdn.jsdelivr.net/npm/')
              && !(${pageMode} && ${JSON.stringify(PAGE_ORIGINS)}.some((o) => n.startsWith(o)))),
            cdn: res.filter((n) => n.startsWith('https://cdn.jsdelivr.net/npm/')).length,
            imgs: document.images.length, badImgs: [...document.images].filter((i) => i.complete && i.naturalWidth === 0).length,
            wide: [...document.querySelectorAll('body *')].filter((e) => e.getBoundingClientRect().right > de.clientWidth + 1).slice(0, 5).map((e) => e.tagName + '.' + e.className) }; })()`);
        if (run.page.scrollW > run.page.clientW + 1) fail(`${tag}: horizontal scroll ${run.page.scrollW} > ${run.page.clientW}`);
        if (run.page.badImgs) fail(`${tag}: ${run.page.badImgs} broken images`);
        if (run.page.foreign.length) fail(`${tag}: loaded from outside the page and cdn.jsdelivr.net/npm: ${run.page.foreign.join(' ')}`);
        if (run.page.views.length < total) fail(`${tag}: only ${run.page.views.length} of ${total} views ready`);
        const reactBad = run.page.reactUrls.filter((u) => !/\/npm\/react@19\.3\.1\/(\+esm|jsx-runtime\/\+esm)$|\/npm\/react-dom@19\.3\.1\/(client\/)?\+esm$/.test(u));
        if (reactBad.length) fail(`${tag}: other React URLs loaded: ${reactBad.join(' ')}`);
        const threeBad = run.page.threeUrls.filter((u) => !/\/npm\/three@0\.182\.0\//.test(u));
        if (threeBad.length) fail(`${tag}: other three URLs loaded: ${threeBad.join(' ')}`);
        const names = run.page.views;
        for (const name of names) {
          const v = {};
          const sel = `window.__fig3d.views[${JSON.stringify(name)}]`;
          await ev(`${sel}.canvas.scrollIntoView({block: 'center'})`);  // the canvas, so that screenshots show it whole
          await sleep(700);
          await ev(`(async () => { ${sel}.invalidate(); await __chk.frames(4); })()`);
          v.stats = await ev(`__chk.stats(${sel}.canvas)`);
          if (!v.stats || v.stats.__error || v.stats.drawn < 0.03 || v.stats.colors < 12) fail(`${tag} ${name}: canvas looks empty ${JSON.stringify(v.stats)}`);
          v.size = await ev(`(() => { const r = ${sel}.canvas.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), Math.round(r.left), Math.round(r.top)]; })()`);
          if (v.size[0] + v.size[2] > w + 1) fail(`${tag} ${name}: canvas wider than the screen ${v.size}`);
          await shot(`${tag}_${name}.png`);
          // drag on the canvas: the view must turn
          const [cw, ch, cl, ct] = v.size;
          await mouseDrag(cl + cw / 2, ct + ch / 2, Math.min(140, cw / 3), 25);
          await sleep(900);
          await ev(`(async () => { await __chk.frames(4); })()`);
          v.afterDrag = await ev(`__chk.stats(${sel}.canvas)`);
          if (v.afterDrag.hash === v.stats.hash) fail(`${tag} ${name}: drag did not change the view`);
          // reset button, then the arrow keys
          await ev(`(async () => { ${sel}.el.querySelector('.fig3d-reset').click(); await __chk.frames(6); })()`);
          v.afterReset = await ev(`__chk.stats(${sel}.canvas)`);
          await ev(`${sel}.el.querySelector('.fig3d-stage').focus()`);
          await key('ArrowLeft', 'ArrowLeft', 37); await key('ArrowLeft', 'ArrowLeft', 37);
          await sleep(500);
          await ev(`(async () => { await __chk.frames(4); })()`);
          v.afterKeys = await ev(`__chk.stats(${sel}.canvas)`);
          if (v.afterKeys.hash === v.afterReset.hash) fail(`${tag} ${name}: arrow keys did not change the view`);
          v.controls = await ev(`(() => { const el = ${sel}.el;
            const inputs = [...el.querySelectorAll('input, button, select')];
            const unlabeled = inputs.filter((i) => i.tagName === 'INPUT' && !i.closest('label') && !i.getAttribute('aria-label') && !(i.id && el.querySelector('label[for="' + i.id + '"]'))).length;
            return { count: inputs.length, unlabeled, notFocusable: inputs.filter((i) => i.tabIndex < 0).length,
              caption: (el.querySelector('.fig3d-caption') || {}).textContent || '', labels: el.querySelectorAll('.fig3d-label').length }; })()`);
          if (v.controls.unlabeled) fail(`${tag} ${name}: ${v.controls.unlabeled} inputs without a label`);
          if (v.controls.notFocusable) fail(`${tag} ${name}: controls out of the tab order`);
          if (!v.controls.caption) fail(`${tag} ${name}: empty caption`);
          if (name === 'cspace') {
            v.fold = {};
            for (const f of [0, 100, 200]) {
              await ev(`(async () => { ${sel}.api.setFold(${f}); await __chk.frames(6); })()`);
              v.fold[f] = await ev(`__chk.stats(${sel}.canvas)`);
              await shot(`${tag}_${name}_fold${f}.png`);
            }
            if (new Set(Object.values(v.fold).map((s) => s.hash)).size < 3) fail(`${tag} cspace: the fold control did not change the surface`);
            v.probe = {};
            for (const [a, b] of [[-20, 40], [40, 0]]) {
              v.probe[`${a},${b}`] = await ev(`(async () => { ${sel}.api.setProbe(${a}, ${b}); await __chk.frames(3);
                return ${sel}.el.querySelector('.fig3d-probe-text').textContent; })()`);
            }
            if (!/안전/.test(v.probe['-20,40']) || !/부딪힘/.test(v.probe['40,0'])) fail(`${tag} cspace: probe text wrong ${JSON.stringify(v.probe)}`);
            // pointer on the surface: hover the canvas centre and see that the probe follows
            await ev(`(async () => { ${sel}.el.querySelector('.fig3d-reset').click(); await __chk.frames(4); })()`);
            const before = await ev(`${sel}.el.querySelector('.fig3d-probe-text').textContent`);
            await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: cl + cw * 0.45, y: ct + ch * 0.4 });
            await sleep(400);
            await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: cl + cw * 0.45, y: ct + ch * 0.4, button: 'left', buttons: 1, clickCount: 1 });
            await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: cl + cw * 0.45, y: ct + ch * 0.4, button: 'left', buttons: 0, clickCount: 1 });
            await sleep(400);
            v.pointerProbe = [before, await ev(`${sel}.el.querySelector('.fig3d-probe-text').textContent`)];
            if (v.pointerProbe[0] === v.pointerProbe[1]) fail(`${tag} cspace: pointer on the surface did not move the probe`);
            await shot(`${tag}_${name}_probe.png`);
          }
          if (name === 'arm3') {
            v.time = {};
            for (const t of [0, 4, 9.6]) {
              v.time[t] = await ev(`(async () => { ${sel}.api.setTime(${t}); await __chk.frames(4); return { s: await __chk.stats(${sel}.canvas), text: ${sel}.el.querySelector('.fig3d-readout').textContent }; })()`);
            }
            if (v.time[0].s.hash === v.time[4].s.hash) fail(`${tag} arm3: the time control did not move the arm`);
            v.direct = await ev(`(async () => { ${sel}.api.setRun('direct'); ${sel}.api.setTime(0.066); await __chk.frames(4); return ${sel}.el.querySelector('.fig3d-readout').textContent; })()`);
            if (!/닿음/.test(v.direct)) fail(`${tag} arm3: contact not shown at 0.066 s: ${v.direct}`);
            await shot(`${tag}_${name}_direct.png`);
          }
          run.views[name] = v;
        }
        // theme attribute of the site: data-theme overrides prefers-color-scheme
        const other = theme === 'dark' ? 'light' : 'dark';
        const first = names[0];
        if (first) {
          const sel = `window.__fig3d.views[${JSON.stringify(first)}]`;
          await ev(`${sel}.el.scrollIntoView({block: 'center'})`);
          const b0 = await ev(`(async () => { ${sel}.invalidate(); await __chk.frames(4); return (await __chk.stats(${sel}.canvas)).bg; })()`);
          const b1 = await ev(`(async () => { document.documentElement.setAttribute('data-theme', '${other}'); await __chk.frames(8); return (await __chk.stats(${sel}.canvas)).bg; })()`);
          await ev(`document.documentElement.removeAttribute('data-theme')`);
          run.themeSwitch = { from: b0, to: b1 };
          if (JSON.stringify(b0) === JSON.stringify(b1)) fail(`${tag}: data-theme="${other}" did not change the view background`);
        }
        await ev('window.scrollTo(0, 0)');
        await sleep(300);
        await shot(`${tag}_top.png`);
      }
      run.logs = [...logs];
      run.failed = [...failed];
      if (logs.length) fail(`${tag}: console ${logs.slice(0, 4).join(' | ')}`);
      if (failed.length) fail(`${tag}: requests failed ${failed.slice(0, 4).join(' | ')}`);
      report.runs.push(run);
      console.log(tag, opts.smoke ? JSON.stringify(run.smoke) + ' ' + JSON.stringify(run.canvas)
        : `views ${Object.keys(run.views).length}, cdn files ${run.page.cdn}, other origins ${run.page.foreign.length}, react ${JSON.stringify(run.page.reactUrls)}, logs ${logs.length}, failed ${failed.length}`);
    }
  }
  if (!opts.smoke) {
    // without WebGL the plain fallback text shows (canvas getContext for webgl returns null)
    await send('Page.removeScriptToEvaluateOnNewDocument', { identifier: testFlag.result.identifier });
    const noGl = await send('Page.addScriptToEvaluateOnNewDocument', { source: `(() => { const g = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (t, ...r) { return /webgl/.test(t) ? null : g.call(this, t, ...r); }; })();` });
    logs.length = 0;
    await send('Emulation.setDeviceMetricsOverride', { width: 400, height: 860, deviceScaleFactor: 1, mobile: true });
    await send('Page.navigate', { url });
    await sleep(2500);
    const n = await ev('document.querySelectorAll(".fig3d[data-fig]").length');
    for (let i = 0; i < n; i++) { await ev(`document.querySelectorAll('.fig3d[data-fig]')[${i}].scrollIntoView({block: 'center'})`); await sleep(300); }
    await sleep(800);
    report.noWebGL = await ev(`[...document.querySelectorAll('.fig3d[data-fig]')].map((el) => { const f = el.querySelector('.fig3d-fallback');
      return { fig: el.dataset.fig, canvas: !!el.querySelector('canvas'), fallback: f && !f.hidden && getComputedStyle(f).display !== 'none' ? f.textContent.trim().slice(0, 60) : '' }; })`);
    for (const r of report.noWebGL) if (r.canvas || !r.fallback) fail(`no WebGL: ${r.fig} shows no fallback text`);
    report.noWebGLLogs = [...logs];
    await shot('nowebgl_400.png');
    await send('Page.removeScriptToEvaluateOnNewDocument', { identifier: noGl.result.identifier });
  }
  fs.writeFileSync(path.join(outDir, 'report.json'), JSON.stringify(report, null, 1));
  console.log(report.failures.length ? 'FAILURES:\n' + report.failures.join('\n') : 'ALL CHECKS PASSED');
  ws.close();
  edge.kill();
  srv.close();
  await sleep(300);
  try { fs.rmSync(prof, { recursive: true, force: true }); } catch { /* the profile may still be locked */ }
  process.exit(report.failures.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
