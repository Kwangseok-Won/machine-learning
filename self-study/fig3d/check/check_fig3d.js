// Headless Edge check of the fig3d views, with WebGL drawn by SwiftShader (software).
// usage: node check/check_fig3d.js <root dir to serve> <page path under root> <out dir> [--smoke]
//        [--widths=1280,400] [--themes=light,dark] [--page] [--views=potcut,...]
// --page is for a chapter page or its site copy: it emulates reduced motion (chapter pages scroll
// smoothly, so scrollIntoView would not land before the drag) and allows cdnjs (MathJax) and Google
// Fonts, which every chapter page loads. Without it the check is the one written for fig3d/demo.html.
// --views starts and checks only the named views (the fallback check without WebGL still covers all).
// Serves <root> on 127.0.0.1, loads the page at 1280 and 400 px in light and dark, and checks: console errors
// and warnings, failed requests, one React and one three.js URL, every canvas draws, a drag turns the view,
// arrow keys turn it, the fold control changes the surface, the probe, the theme switch, horizontal overflow,
// the potcut controls (face-on view and its labels clear of the curve, line slider with the dip labels of y = 0.50
// clear of their curve, cross cut with the line on the profile, inside an arm and above the window, no label over
// the cross profile, the ball's run) and the plain fallback text without WebGL.
// Screenshots and report.json go to <out dir>. Exit code 1 on failure.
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
  console.error('usage: node check_fig3d.js <root> <page under root> <out dir> [--smoke] [--widths=..] [--themes=..] [--page] [--views=..]');
  process.exit(2);
}
const root = path.resolve(rootArg);
const outDir = path.resolve(outArg);
fs.mkdirSync(outDir, { recursive: true });
const widths = String(opts.widths || '1280,400').split(',').map(Number);
const themes = String(opts.themes || 'light,dark').split(',');
const pageMode = !!opts.page;
const only = opts.views ? String(opts.views).split(',') : null;
const PAGE_ORIGINS = ['https://cdnjs.cloudflare.com/', 'https://fonts.googleapis.com/', 'https://fonts.gstatic.com/'];
const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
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
      if (pageMode || opts.reduced) media.push({ name: 'prefers-reduced-motion', value: 'reduce' });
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
        // formulas first: while MathJax still sets them, the page grows and a view scrolled to slides out of sight before it starts
        await ev('(async () => { for (let i = 0; i < 60 && document.querySelector("script[src*=mathjax]") && !(window.MathJax && MathJax.startup && MathJax.startup.promise); i++) await new Promise((r) => setTimeout(r, 250)); if (window.MathJax && MathJax.startup) await MathJax.startup.promise; return true; })()');
        // scroll through the page so that every view starts (lazy start), then wait until all are ready
        const figs = await ev('[...document.querySelectorAll(".fig3d[data-fig]")].map((e) => e.dataset.fig)');
        const wanted = figs.map((f, i) => [f, i]).filter(([f]) => !only || only.includes(f));
        const total = wanted.length;
        for (const [, i] of wanted) {
          await ev(`document.querySelectorAll('.fig3d[data-fig]')[${i}].scrollIntoView({block: 'center'})`);
          await sleep(400);
        }
        // a view starts only while it is in sight: on the first load the modules may arrive after the scroll has passed it, so go back to it
        for (let i = 0; i < 80; i++) {
          const left = await ev(`(() => { const v = (window.__fig3d && window.__fig3d.views) || {};
            return ${JSON.stringify(wanted.map(([f]) => f))}.filter((f) => !(v[f] && v[f].ready)); })()`);
          if (!left.length) break;
          await ev(`document.querySelector('.fig3d[data-fig="${left[i % left.length]}"]').scrollIntoView({block: 'center'})`);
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
        const names = run.page.views.filter((n) => !only || only.includes(n));
        if (names.length < total) fail(`${tag}: only ${names.length} of ${total} views ready`);
        const reactBad = run.page.reactUrls.filter((u) => !/\/npm\/react@19\.3\.1\/(\+esm|jsx-runtime\/\+esm)$|\/npm\/react-dom@19\.3\.1\/(client\/)?\+esm$/.test(u));
        if (reactBad.length) fail(`${tag}: other React URLs loaded: ${reactBad.join(' ')}`);
        const threeBad = run.page.threeUrls.filter((u) => !/\/npm\/three@0\.182\.0\//.test(u));
        if (threeBad.length) fail(`${tag}: other three URLs loaded: ${threeBad.join(' ')}`);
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
          if (name === 'potcut') {
            // the controls are clicked and keyed as a reader would; the api only reads the state and sets the time
            const P = {};
            const settle = async () => { await sleep(pageMode ? 300 : 1300); await ev(`(async () => { ${sel}.invalidate(); await __chk.frames(4); })()`); };
            const look = async (file) => {
              const r = await ev(`(async () => ({ state: ${sel}.api.state(), s: await __chk.stats(${sel}.canvas),
                text: [...${sel}.el.querySelectorAll('.fig3d-readout')].map((p) => p.textContent).join(' | '),
                pressed: [...${sel}.el.querySelectorAll('.fig3d-controls button')].map((b) => b.textContent + '=' + b.getAttribute('aria-pressed')) }))()`);
              if (file) await shot(`${tag}_${name}_${file}.png`);
              return r;
            };
            const click = (label) => ev(`(() => { const b = [...${sel}.el.querySelectorAll('.fig3d-controls button')].find((x) => x.textContent.startsWith(${JSON.stringify(label)}));
              if (!b) return false; b.click(); return true; })()`);
            const near = (a, b, tol) => Math.abs(a - b) <= tol;
            await ev(`(async () => { ${sel}.el.querySelector('.fig3d-reset').click(); await __chk.frames(4); })()`);
            await settle();
            P.free = await look(null);
            if (P.free.state.mode !== 'free' || P.free.state.c !== 1) fail(`${tag} potcut: reset did not give the free view at c = 1 ${JSON.stringify(P.free.state)}`);
            if (!/양쪽 모두 0\.00005 높아집니다/.test(P.free.text) || !/0\.90750/.test(P.free.text)) fail(`${tag} potcut: line readout at c = 1 wrong: ${P.free.text}`);
            const help = await ev(`${sel}.el.querySelector('.fig3d-help').textContent`);
            if (!/평면 그림처럼 보기/.test(help)) fail(`${tag} potcut: the help line does not name the face-on button`);
            // face-on: the camera looks straight along -z at the curtain y = 1, which is then nearly opaque
            if (!await click('평면 그림처럼 보기')) fail(`${tag} potcut: no face-on button`);
            await settle();
            P.line = await look('line');
            const L = P.line.state;
            const straight = L.camera && near(L.camera[0], L.target[0], 1e-3) && near(L.camera[1], L.target[1], 1e-3) && L.camera[2] > L.target[2];
            if (L.mode !== 'line' || !straight || L.face.main < 0.99) fail(`${tag} potcut: face-on view not reached ${JSON.stringify(L)}`);
            if (JSON.stringify(L.clip.slice(0, 3)) !== JSON.stringify([0, 0, -1])) fail(`${tag} potcut: line mode clip plane ${L.clip}`);
            if (!P.line.pressed.some((p) => p.startsWith('평면 그림처럼 보기=true'))) fail(`${tag} potcut: face-on button not pressed ${P.line.pressed}`);
            if (P.line.s.hash === P.free.s.hash) fail(`${tag} potcut: face-on view looks like the free view`);
            // face-on, no scene label may cover the drawn profile: kind 'line' is the curve y = 1 of the slide (mode line,
            // c = 1), 'lines' the curve of the line y = c (mode line, c not 1), 'cross' the cross profile at x = 1.702
            // (mode cross). The profile (the polyline through the data points, U <= 4) is put on the screen through two
            // tick labels per axis, and every visible label box except the ticks is tested against it
            const coverOf = (kind) => ev(`(async () => { const v = ${sel};
              const d = await (await fetch(v.el.dataset.src)).json(); const Ls = d.lines;
              const jc = Math.round((v.api.state().c - Ls.c0) / Ls.dc);
              const M = { t: ['mx-0.5', 'mx3.5', 'mu0', 'mu4'], span: d.window.x, skip: /^m[xu]-?[\\d.]/ };
              const P = { line: { ...M, b64: d.line.u16, off: 0, n: d.line.n, a0: d.line.x0, step: d.line.dx, cap: d.line.cap },
                lines: { ...M, b64: Ls.u16, off: jc * Ls.nx, n: Ls.nx, a0: Ls.x0, step: Ls.dx, cap: Ls.cap },
                cross: { t: ['cy-0.5', 'cy2.5', 'cu0', 'cu4'], span: [d.cross.y0, d.cross.y0 + (d.cross.n - 1) * d.cross.dy],
                  skip: /^c[yu]-?[\\d.]/, b64: d.cross.u16, off: 0, n: d.cross.n, a0: d.cross.y0, step: d.cross.dy, cap: d.cross.cap } }['${kind}'];
              const by = Uint8Array.from(atob(P.b64), (c) => c.charCodeAt(0)); const dv = new DataView(by.buffer);
              const U = (i) => (dv.getUint16(2 * (P.off + i), true) / 65535) * P.cap;
              const at = (id) => { const el = v.el.querySelector('.fig3d-label[data-id="' + id + '"]');
                const m = el && /translate\\(([-\\d.]+)px, ([-\\d.]+)px\\)/.exec(el.style.transform); return m ? [Number(m[1]), Number(m[2])] : null; };
              const aL = at(P.t[0]); const aR = at(P.t[1]); const u0 = at(P.t[2]); const u4 = at(P.t[3]);
              if (!aL || !aR || !u0 || !u4) return ['tick labels missing'];
              const sx = (aR[0] - aL[0]) / (P.span[1] - P.span[0]); const su = (u0[1] - u4[1]) / d.window.U[1];
              const lay = v.el.querySelector('.fig3d-labels').getBoundingClientRect(); const out = [];
              for (const el of v.el.querySelectorAll('.fig3d-label')) {
                if (el.style.visibility !== 'visible' || P.skip.test(el.dataset.id)) continue;
                const r = el.getBoundingClientRect(); let n = 0;
                for (let i = 1; i < P.n; i++) {
                  const q0 = U(i - 1); const q1 = U(i);
                  if (q0 > d.window.U[1] || q1 > d.window.U[1]) continue;  // the drawn runs stop where U > 4
                  for (let s = 0; s < 4; s++) {
                    const a = P.a0 + (i - 1 + s / 4) * P.step; const u = q0 + ((q1 - q0) * s) / 4;
                    const px = lay.left + aL[0] + (a - P.span[0]) * sx; const py = lay.top + u0[1] - u * su;
                    if (px >= r.left && px <= r.right && py >= r.top && py <= r.bottom) n++;
                  }
                }
                if (n) out.push(el.dataset.id + ' ' + n);
              }
              return out; })()`);
            P.cover = await coverOf('line');
            if (!Array.isArray(P.cover) || P.cover.length) fail(`${tag} potcut: face-on labels cover the curve ${JSON.stringify(P.cover)}`);
            // the line slider by keyboard: four steps down to y = 0.80, where the dip is only a dip of the line
            await ev(`${sel}.el.querySelector('.fig3d-range input').focus()`);
            for (let k = 0; k < 4; k++) await key('ArrowLeft', 'ArrowLeft', 37);
            await settle();
            P.c080 = await look('c080');
            if (P.c080.state.c !== 0.8) fail(`${tag} potcut: slider keys gave c = ${P.c080.state.c}`);
            if (!near(P.c080.state.target[2], 0.2, 1e-6) || !near(P.c080.state.camera[0], P.c080.state.target[0], 1e-3)) fail(`${tag} potcut: the camera did not follow the curtain ${JSON.stringify(P.c080.state)}`);
            if (!/y가 커지는 쪽으로 0\.00195 낮아집니다/.test(P.c080.text)) fail(`${tag} potcut: readout at c = 0.8 wrong: ${P.c080.text}`);
            if (P.c080.s.hash === P.line.s.hash) fail(`${tag} potcut: moving the line did not change the view`);
            // six more steps down to y = 0.50, which has two dips (x 0.87 and 1.80, beside the wall): their labels may
            // not cover the curve of that line; then back up to y = 0.80
            for (let k = 0; k < 6; k++) await key('ArrowLeft', 'ArrowLeft', 37);
            await settle();
            P.c050 = { c: (await ev(`${sel}.api.state()`)).c, dips: await ev(`[...${sel}.el.querySelectorAll('.fig3d-label[data-id^="md"]')].filter((el) => el.style.visibility === 'visible').length`),
              cover: await coverOf('lines') };
            if (P.c050.c !== 0.5 || P.c050.dips !== 2 || !Array.isArray(P.c050.cover) || P.c050.cover.length) fail(`${tag} potcut: dip labels at y = 0.50 ${JSON.stringify(P.c050)}`);
            for (let k = 0; k < 6; k++) await key('ArrowRight', 'ArrowRight', 39);
            await settle();
            if ((await ev(`${sel}.api.state()`)).c !== 0.8) fail(`${tag} potcut: slider keys did not return to y = 0.80`);
            // the cross cut at the stop: its own curtain, faced from +x; the lowest point between the arms is y = 1
            if (!await click('가로 단면 보기')) fail(`${tag} potcut: no cross-cut button`);
            await settle();
            P.cross = await look('cross');
            const C = P.cross.state;
            if (C.mode !== 'cross' || C.face.cross < 0.99 || !(C.camera[0] > C.target[0]) || !near(C.camera[2], C.target[2], 1e-3)) fail(`${tag} potcut: cross view not reached ${JSON.stringify(C)}`);
            if (JSON.stringify(C.clip.slice(0, 3)) !== JSON.stringify([-1, 0, 0])) fail(`${tag} potcut: cross mode clip plane ${C.clip}`);
            if (!/가장 낮은 곳은 y = 1\.000m, U = 0\.907/.test(P.cross.text)
              || !/줄 y = 0\.80m는 이 단면의 y = 0\.80m\(빈 동그라미\)를 지나고, 그곳의 높이는 U = 0\.927입니다/.test(P.cross.text)) fail(`${tag} potcut: cross readout wrong: ${P.cross.text}`);
            // the ring where the line y = c meets the cut has no scene label (one covered the profile); no label may
            // cover the cross profile at y = 0.80 or at y = 0.00, where the profile is flattest beside the ring
            P.crossRing = { c080: P.cross.state.ring };
            P.crossCover = { c080: await coverOf('cross') };
            // the line inside the lower arm (y = 0.35) and above the window (y = 0.25): no ring, a sentence instead
            await ev(`${sel}.el.querySelector('.fig3d-range input').focus()`);
            for (let k = 0; k < 9; k++) await key('ArrowLeft', 'ArrowLeft', 37);
            await settle();
            P.c035 = await look('cross_c035');
            P.crossRing.c035 = P.c035.state.ring;
            if (P.c035.state.c !== 0.35 || !/줄 y = 0\.35m는 이 단면에서 아래 팔\(y 0\.300~0\.400m\) 안을 지납니다/.test(P.c035.text) || P.crossRing.c035) fail(`${tag} potcut: cross cut with the line inside the arm: ${P.c035.text}`);
            for (let k = 0; k < 2; k++) await key('ArrowLeft', 'ArrowLeft', 37);
            await settle();
            P.c025 = await look(null);
            P.crossRing.c025 = P.c025.state.ring;
            if (P.c025.state.c !== 0.25 || !/U = 4\.186입니다\. 창 위 끝 4보다 높아서/.test(P.c025.text) || /빈 동그라미/.test(P.c025.text) || P.crossRing.c025 || !P.crossRing.c080) fail(`${tag} potcut: cross ring ${JSON.stringify(P.crossRing)}: ${P.c025.text}`);
            for (let k = 0; k < 5; k++) await key('ArrowLeft', 'ArrowLeft', 37);
            await settle();
            P.c000 = await look(null);
            P.crossRing.c000 = P.c000.state.ring;
            P.crossCover.c000 = await coverOf('cross');
            if (P.c000.state.c !== 0 || !P.crossRing.c000 || !/줄 y = 0\.00m는 이 단면의 y = 0\.00m\(빈 동그라미\)를 지나고/.test(P.c000.text)) fail(`${tag} potcut: cross ring at y = 0: ${P.c000.text}`);
            if (Object.values(P.crossCover).some((c) => !Array.isArray(c) || c.length)) fail(`${tag} potcut: labels cover the cross profile ${JSON.stringify(P.crossCover)}`);
            // the ball: play from the cross view goes back to the line y = 1 face-on, then pause and set times
            if (!await click('공 굴리기')) fail(`${tag} potcut: no play button`);
            await sleep(1600);
            P.play = await look('roll');
            if (P.play.state.mode !== 'line' || P.play.state.c !== 1 || !(P.play.state.t > 0.3)) fail(`${tag} potcut: play did not run the ball on y = 1 ${JSON.stringify(P.play.state)}`);
            await click('멈춤');
            const t1 = (await ev(`${sel}.api.state()`)).t;
            await sleep(400);
            const t2 = (await ev(`${sel}.api.state()`)).t;
            if (t1 !== t2) fail(`${tag} potcut: pause did not stop the ball (${t1} then ${t2})`);
            P.times = {};
            for (const tt of [0, 2, 6]) {
              P.times[tt] = await ev(`(async () => { ${sel}.api.setTime(${tt}); await __chk.frames(4);
                return [...${sel}.el.querySelectorAll('.fig3d-readout')][1].textContent; })()`);
            }
            if (!/x = 0\.000m, y = 1\.000m, U = 4\.500/.test(P.times[0]) || !/x = 1\.702m, y = 1\.000m, U = 0\.907/.test(P.times[6])
              || !/3\.62초부터/.test(P.times[6]) || !/\[1\.702 1\.\]/.test(P.times[6])) fail(`${tag} potcut: ball readout wrong ${JSON.stringify(P.times)}`);
            // back: the face-on button again returns to the free view, and 처음 시점 keeps it there
            await click('평면 그림처럼 보기');
            await settle();
            P.back = await look(null);
            const B = P.back.state;
            if (B.mode !== 'free' || ![0, 1, 2].every((k) => near(B.camera[k], B.home[k], 1e-3))) fail(`${tag} potcut: the face-on button did not return to the free view ${JSON.stringify(B)}`);
            v.potcut = { free: P.free.state, line: P.line.state, cover: P.cover, c080: P.c080.state, cross: P.cross.state,
              c050: P.c050, crossRing: P.crossRing, crossCover: P.crossCover, play: P.play.state, times: P.times, back: B,
              texts: { free: P.free.text, c080: P.c080.text, cross: P.cross.text, c035: P.c035.text, c025: P.c025.text, c000: P.c000.text } };
          }
          if (name === 'sampling' || name === 'smooth' || name === 'fkpath') {
            // the controls are used as a reader would (radios, buttons, keys); the api reads the state and sets a few values
            const settle = async () => { await sleep(pageMode ? 300 : 1300); await ev(`(async () => { ${sel}.invalidate(); await __chk.frames(4); })()`); };
            const look = async (file) => {
              const r = await ev(`(async () => ({ state: ${sel}.api.state(), s: await __chk.stats(${sel}.canvas),
                text: [...${sel}.el.querySelectorAll('.fig3d-readout')].map((p) => p.textContent).join(' | ') }))()`);
              if (file) await shot(`${tag}_${name}_${file}.png`);
              return r;
            };
            const radio = (legend, label) => ev(`(() => { const fs = [...${sel}.el.querySelectorAll('fieldset')].find((f) => f.querySelector('legend').textContent === ${JSON.stringify(legend)});
              const l = fs && [...fs.querySelectorAll('label')].find((x) => x.textContent.trim().startsWith(${JSON.stringify(label)}));
              if (!l) return false; l.querySelector('input').click(); return true; })()`);
            const click = (label) => ev(`(() => { const b = [...${sel}.el.querySelectorAll('.fig3d-controls button')].find((x) => x.textContent.startsWith(${JSON.stringify(label)}));
              if (!b) return false; b.click(); return true; })()`);
            const rangeKeys = async (label, k, n) => {
              await ev(`(() => { const l = [...${sel}.el.querySelectorAll('.fig3d-range')].find((x) => x.querySelector('span').textContent === ${JSON.stringify(label)}); l.querySelector('input').focus(); })()`);
              for (let i = 0; i < n; i++) await key(k, k, k === 'ArrowLeft' ? 37 : 39);
            };
            const X = {};
            if (pageMode || opts.reduced) {  // reduced motion: the fold and the camera jump at once
              if (name === 'sampling') {
                await click('원기둥');
                const f = await ev(`(async () => { await __chk.frames(2); return ${sel}.api.state().fold; })()`);
                if (f !== 100) fail(`${tag} sampling: with reduced motion the fold did not jump to the cylinder (${f})`);
                await click('고리');
              }
              if (name === 'smooth') {
                await click('평면 그림처럼 보기');
                const c2 = await ev(`(async () => { await __chk.frames(2); const s = ${sel}.api.state(); return [s.camera, s.target]; })()`);
                if (!(c2[0][1] > 5.5 && Math.abs(c2[0][0] - c2[1][0]) < 1e-3)) fail(`${tag} smooth: with reduced motion the camera did not jump to the top view ${JSON.stringify(c2)}`);
                await click('평면 그림처럼 보기');
              }
            }
            if (name === 'sampling') {
              await settle();
              X.rrt = await look(null);
              if (X.rrt.state.method !== 'rrt' || X.rrt.state.kEnd !== 599 || X.rrt.state.points !== 201 || !/6\.623rad/.test(X.rrt.text)) fail(`${tag} sampling: first state ${JSON.stringify(X.rrt.state)} ${X.rrt.text}`);
              await rangeKeys('반복', 'ArrowLeft', 3);
              await settle();
              X.keys = await look(null);
              if (X.keys.state.k !== 596 || !/이 반복: 표본/.test(X.keys.text) || X.keys.s.hash === X.rrt.s.hash) fail(`${tag} sampling: iteration keys ${JSON.stringify(X.keys.state)}`);
              await ev(`${sel}.api.setIteration(120)`);
              await settle();
              X.k120 = await look('k120');
              if (X.k120.state.k !== 120 || X.k120.state.path !== 0) fail(`${tag} sampling: iteration 120 ${JSON.stringify(X.k120.state)}`);
              if (!await radio('방법', 'PRM')) fail(`${tag} sampling: no PRM radio`);
              await settle();
              X.prm = await look('prm');
              if (X.prm.state.method !== 'prm' || !/점 302개, 간선 1,491개, 경로 3\.684rad/.test(X.prm.text)) fail(`${tag} sampling: PRM ${X.prm.text}`);
              if (!await radio('방법', 'RRT*')) fail(`${tag} sampling: no RRT* radio`);
              await settle();
              X.star = await look(null);
              if (X.star.state.kEnd !== 3000 || !/3\.528/.test(X.star.text)) fail(`${tag} sampling: RRT* ${X.star.text}`);
              await ev(`${sel}.api.setIteration(1000)`);
              await settle();
              X.star1000 = await look('star1000');
              if (!/지금까지 가장 좋은 경로 4\.873rad/.test(X.star1000.text) || !(X.star1000.state.path > 0)) fail(`${tag} sampling: RRT* at 1000 ${X.star1000.text}`);
              if (!await radio('실행', '수업 코드 그대로')) fail(`${tag} sampling: no run radio`);
              if (!await radio('방법', 'RRT')) fail(`${tag} sampling: no RRT radio`);
              await settle();
              X.cls = await look(null);
              if (X.cls.state.run !== 'class' || X.cls.state.kEnd !== 617 || !/7\.601rad/.test(X.cls.text)) fail(`${tag} sampling: class run ${X.cls.text}`);
              await radio('실행', '교안과 같은 실행');
              if (!await radio('방법', '씨앗 20개')) fail(`${tag} sampling: no seed radio`);
              await settle();
              await ev(`(() => { const g = ${sel}.el.querySelectorAll('.fig3d-seeds svg g')[7]; g.dispatchEvent(new MouseEvent('click', { bubbles: true })); })()`);
              await settle();
              X.seed = await look('seed7');
              if (!/RRT 씨앗 7:/.test(X.seed.text) || !/평균 5\.72rad/.test(X.seed.text)) fail(`${tag} sampling: seed 7 ${X.seed.text}`);
              if (!await click('경로 따라가기')) fail(`${tag} sampling: no play button`);
              await sleep(1200);
              X.play = await look(null);
              await click('멈춤');
              if (!/경로 위 \d+%의 자세/.test(X.play.text)) fail(`${tag} sampling: play ${X.play.text}`);
              if (!await click('평면')) fail(`${tag} sampling: no flat button`);
              await settle();
              X.flat = await look('flat');
              if (X.flat.s.hash === X.seed.s.hash) fail(`${tag} sampling: the fold buttons did not change the surface`);
              await ev(`${sel}.api.setMethod('rrt')`);
              await ev(`${sel}.api.setFold(200)`);
            }
            if (name === 'smooth') {
              await settle();
              X.first = await look(null);
              if (X.first.state.surf !== 'height' || !/여유 −36\.6mm/.test(X.first.text) || !/들어갑니다/.test(X.first.text)) fail(`${tag} smooth: first state ${X.first.text}`);
              if (!await click('평면 그림처럼 보기')) fail(`${tag} smooth: no face-on button`);
              await settle();
              X.top = await look('top');
              if (!X.top.state.top || X.top.s.hash === X.first.s.hash) fail(`${tag} smooth: face-on ${JSON.stringify(X.top.state)}`);
              await click('평면 그림처럼 보기');
              await rangeKeys('가운데 점 넣기', 'ArrowRight', 3);
              await settle();
              X.r3 = await look('round3');
              if (X.r3.state.round !== 3 || !/경유점 25개/.test(X.r3.text) || !/가장 좁은 여유 4\.7mm/.test(X.r3.text)) fail(`${tag} smooth: round 3 ${X.r3.text}`);
              if (!await radio('면', '관절 공간 접기')) fail(`${tag} smooth: no surface radio`);
              await click('고리');
              await settle();
              X.torus = await look('torus');
              if (X.torus.state.surf !== 'fold' || X.torus.s.hash === X.r3.s.hash) fail(`${tag} smooth: fold mode ${JSON.stringify(X.torus.state)}`);
              await ev(`${sel}.api.setSurface('height')`);
              await ev(`${sel}.api.setRound(0)`);
            }
            if (name === 'fkpath') {
              await settle();
              X.first = await look(null);
              if (X.first.state.mode !== 'tip' || !/모두 1\.348m/.test(X.first.text) || !/1\.029m/.test(X.first.text) || !/0\.371m/.test(X.first.text)
                || !/가장 작을 때 0\.0600\(팔꿈치 30\.0°\)/.test(X.first.text)) fail(`${tag} fkpath: first state ${X.first.text}`);
              await ev(`${sel}.api.setPos(0.6)`);
              await settle();
              X.mid = await look('mid');
              if (X.mid.s.hash === X.first.s.hash || !/손끝이 지나간 길 [01]\.\d{3}m/.test(X.mid.text)) fail(`${tag} fkpath: position ${X.mid.text}`);
              const box = await ev(`(() => { const l = [...${sel}.el.querySelectorAll('label.fig3d-check')].find((x) => /특이점 띠/.test(x.textContent)); if (!l) return null; l.querySelector('input').click(); return true; })()`);
              await settle();
              X.nob = await look('nobands');
              if (!box || X.nob.s.hash === X.mid.s.hash) fail(`${tag} fkpath: singular band box did not change the view`);
              await ev(`(() => { const l = [...${sel}.el.querySelectorAll('label.fig3d-check')].find((x) => /특이점 띠/.test(x.textContent)); l.querySelector('input').click(); })()`);
            }
            await ev(`${sel}.el.querySelector('.fig3d-work').scrollIntoView({block: 'start'})`);
            await sleep(500);
            await shot(`${tag}_${name}_below.png`);
            v.paths = Object.fromEntries(Object.entries(X).map(([k2, r2]) => [k2, { state: r2.state, text: r2.text }]));
          }
          if (['cspace', 'bfs', 'potential', 'navfn', 'armpot', 'arm3', 'cspace3'].includes(name)) {
            // the controls added by codex-1214 (deck pages 20, 36, 44 and 55, 45), used as a reader would
            const settle = async () => { await ev(`${sel}.canvas.scrollIntoView({block: 'center'})`); await sleep(pageMode ? 300 : 900); await ev(`(async () => { ${sel}.invalidate(); await __chk.frames(4); })()`); };
            const look = async (file) => {
              const r = await ev(`(async () => ({ state: ${sel}.api.state(), s: await __chk.stats(${sel}.canvas),
                text: [...${sel}.el.querySelectorAll('.fig3d-readout')].map((p) => p.textContent).join(' | ') }))()`);
              if (file) await shot(`${tag}_${name}_${file}.png`);
              return r;
            };
            const setBtn = (legend, label) => ev(`(() => { const fs = [...${sel}.el.querySelectorAll('fieldset')].find((f) => f.querySelector('legend').textContent === ${JSON.stringify(legend)});
              const b = fs && [...fs.querySelectorAll('button, label')].find((x) => x.textContent.trim().startsWith(${JSON.stringify(label)}));
              if (!b) return false; (b.querySelector('input') || b).click(); return true; })()`);
            const click = (label) => ev(`(() => { const b = [...${sel}.el.querySelectorAll('.fig3d-controls button')].find((x) => x.textContent.startsWith(${JSON.stringify(label)}));
              if (!b) return false; b.click(); return true; })()`);
            const rangeKeys = async (label, k, n) => {
              await ev(`(() => { const l = [...${sel}.el.querySelectorAll('.fig3d-range')].find((x) => x.querySelector('span').textContent === ${JSON.stringify(label)}); l.querySelector('input').focus(); })()`);
              for (let i = 0; i < n; i++) await key(k, k, k === 'ArrowLeft' ? 37 : 39);
            };
            const canvasClick = async (fx, fy) => {
              const r = await ev(`(() => { const b = ${sel}.canvas.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; })()`);
              const x = r[0] + r[2] * fx;
              const y = r[1] + r[3] * fy;
              await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
              await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', buttons: 1, clickCount: 1 });
              await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', buttons: 0, clickCount: 1 });
            };
            const X = {};
            await ev(`(async () => { ${sel}.el.querySelector('.fig3d-reset').click(); await __chk.frames(4); })()`);
            await ev(`${sel}.canvas.scrollIntoView({block: 'center'})`);
            if (name === 'cspace3') {
              // plan item cspace3: the blob criterion, the slice, the cut, the paths, the point on a path and the probe
              const reducedRun = pageMode || opts.reduced;
              await settle();
              X.first = await look();
              const s0 = X.first.state;
              if (s0.crit !== 'blocked' || s0.slice !== 35 || s0.path !== 'short' || Math.abs(s0.dist_mm - 178.8) > 0.2 || !(s0.cells > 1000))
                fail(`${tag} cspace3: first state ${JSON.stringify(s0)}`);
              if (!await setBtn('덩어리 기준', '닿음')) fail(`${tag} cspace3: no radio for touching`);
              await settle();
              X.touch = await look('touch');
              if (X.touch.state.crit !== 'touch' || X.touch.s.hash === X.first.s.hash || !(X.touch.state.surface < s0.surface + 1e9)) fail(`${tag} cspace3: touch ${JSON.stringify(X.touch.state)}`);
              if (!await setBtn('덩어리 기준', '여유 30mm')) fail(`${tag} cspace3: no radio for the margin`);
              await rangeKeys('자르는 면 손목 q₃', 'ArrowRight', 2); await settle();
              X.slice = await look();
              if (X.slice.state.slice !== 45 || X.slice.s.hash === X.first.s.hash) fail(`${tag} cspace3: slice keys ${JSON.stringify(X.slice.state)}`);
              await ev(`(() => { const l = [...${sel}.el.querySelectorAll('label.fig3d-check')].find((x) => x.textContent.includes('면 위쪽 덩어리 감추기')); l.querySelector('input').click(); })()`);
              await settle();
              X.cut = await look('cut');
              if (!X.cut.state.cut || !(X.cut.state.sliceCells > X.slice.state.sliceCells) || X.cut.s.hash === X.slice.s.hash) fail(`${tag} cspace3: cut ${JSON.stringify(X.cut.state)}`);
              if (!await setBtn('점이 따라갈 경로', '곧은 선')) fail(`${tag} cspace3: no radio for the straight line`);
              await ev(`${sel}.api.setS(0.665)`); await settle();
              X.line = await look('line');
              if (X.line.state.path !== 'line' || Math.abs(X.line.state.dist_mm + 62.73) > 0.05 || !/파고들었습니다/.test(X.line.text) || !X.line.state.inBlob)
                fail(`${tag} cspace3: straight line ${JSON.stringify(X.line.state)} ${X.line.text}`);
              if (!await setBtn('점이 따라갈 경로', 'RRT 경로')) fail(`${tag} cspace3: no radio for the RRT path`);
              await ev(`${sel}.api.setS(0)`);
              await click('따라가기'); await sleep(700);
              X.play = await look();
              if (reducedRun ? X.play.state.s !== 1 : !(X.play.state.s > 0)) fail(`${tag} cspace3: play ${JSON.stringify(X.play.state)}`);
              if (!reducedRun) await click('멈춤');
              if (!(X.play.state.trackMin >= 30 - 0.01)) fail(`${tag} cspace3: the RRT path keeps 30 mm ${X.play.state.trackMin}`);
              await rangeKeys('탐침 어깨 q₁', 'ArrowRight', 3); await settle();
              X.probe = await look('probe');
              if (X.probe.state.mode !== 'probe' || !/탐침 자세/.test(X.probe.text)) fail(`${tag} cspace3: probe ${JSON.stringify(X.probe.state)} ${X.probe.text}`);
              v.c3 = { first: s0.dist_mm, line: X.line.state.dist_mm, cells: [s0.cells, X.touch.state.cells, X.cut.state.cells], probe: X.probe.state.q };
            }
            if (name === 'arm3') {
              // the six runs chosen by their radio buttons, the time by keys and the play button
              const J = await ev(`(async () => (await (await fetch(${sel}.el.dataset.src)).json()).runs.margin0.min_dist_t)()`);
              await settle();
              X.planned = await look();
              if (!await setBtn('실행 기록', '곧게 잇기')) fail(`${tag} arm3: no radio for the straight line`);
              await ev(`${sel}.api.setTime(0.665)`); await settle();
              X.line = await look('line');
              if (X.line.state.kind !== 'line' || Math.abs(X.line.state.dist_mm + 62.7) > 0.05 || !/닿음/.test(X.line.text)
                || !/66\.5%/.test(X.line.text) || X.line.s.hash === X.planned.s.hash) fail(`${tag} arm3: straight line ${JSON.stringify(X.line.state)} ${X.line.text}`);
              await rangeKeys('진행', 'ArrowRight', 4); await settle();
              X.lineKey = await look();
              if (!(X.lineKey.state.t > 0.665 + 0.015)) fail(`${tag} arm3: the arrow keys did not move along the line ${X.lineKey.state.t}`);
              if (!await setBtn('실행 기록', '여유 60mm')) fail(`${tag} arm3: no radio for margin 60`);
              await settle();
              X.tree = await look('tree');
              if (X.tree.state.kind !== 'tree' || X.tree.state.tree_n !== 2749 || !/2749개/.test(X.tree.text) || X.tree.s.hash === X.line.s.hash)
                fail(`${tag} arm3: margin 60 tree ${JSON.stringify(X.tree.state)} ${X.tree.text}`);
              if (!await setBtn('실행 기록', '여유 0mm')) fail(`${tag} arm3: no radio for margin 0`);
              await ev(`${sel}.api.setTime(${J})`); await settle();
              X.m0 = await look('margin0');
              if (X.m0.state.run !== 'margin0' || !X.m0.state.contact || !/닿음/.test(X.m0.text) || !/1063/.test(X.m0.text))
                fail(`${tag} arm3: margin 0 at ${J} s ${JSON.stringify(X.m0.state)} ${X.m0.text}`);
              if (!await setBtn('실행 기록', '계획한 궤적')) fail(`${tag} arm3: no radio for the planned run`);
              await ev(`${sel}.api.setTime(5.018)`); await settle();
              X.p5 = await look();
              if (!await setBtn('실행 기록', 'kp 200')) fail(`${tag} arm3: no radio for kp 200`);
              await ev(`${sel}.api.setTime(5.018)`); await settle();
              X.k5 = await look('kp200');
              if (Math.abs(X.p5.state.lag_deg[0] - 1.85) > 0.02 || !(Math.abs(X.k5.state.lag_deg[0]) < 0.6 * Math.abs(X.p5.state.lag_deg[0]))
                || !/어림 kv·q̇\/kp/.test(X.k5.text) || !/3\.464/.test(X.k5.text)) fail(`${tag} arm3: lag ${JSON.stringify(X.p5.state.lag_deg)} vs ${JSON.stringify(X.k5.state.lag_deg)} ${X.k5.text}`);
              await ev(`${sel}.api.setTime(0)`);
              await click('재생'); await sleep(700);
              X.play = await look();
              const reducedRun = pageMode || opts.reduced;
              if (reducedRun ? Math.abs(X.play.state.t - X.play.state.end) > 1e-9 : !(X.play.state.t > 0)) fail(`${tag} arm3: play ${JSON.stringify(X.play.state)}`);
              if (!reducedRun) await click('멈춤');
              v.labs = { line: X.line.state.dist_mm, tree: X.tree.state.tree_n, m0: X.m0.state.dist_mm, lag: [X.p5.state.lag_deg[0], X.k5.state.lag_deg[0]] };
            }
            if (name === 'cspace') {
              if (!await setBtn('4일차 교안 20쪽 자세', '(0°, 90°)')) fail(`${tag} cspace: no button for (0°, 90°)`);
              await settle();
              X.p0 = await look('deck0');
              if (JSON.stringify(X.p0.state.probe) !== '[0,90]' || !/여유\(clearance\) −0\.070m/.test(X.p0.text) || !/부딪힘/.test(X.p0.text)) fail(`${tag} cspace: deck pose (0, 90) ${JSON.stringify(X.p0.state)} ${X.p0.text}`);
              await setBtn('4일차 교안 20쪽 자세', '(45°, 45°)');
              await settle();
              X.p1 = await look(null);
              if (!/여유\(clearance\) 0\.047m/.test(X.p1.text) || !/안전/.test(X.p1.text) || X.p1.s.hash === X.p0.s.hash) fail(`${tag} cspace: deck pose (45, 45) ${X.p1.text}`);
              const pressed = await ev(`[...${sel}.el.querySelectorAll('fieldset button')].filter((b) => b.getAttribute('aria-pressed') === 'true').map((b) => b.textContent)`);
              if (JSON.stringify(pressed) !== '["(45°, 45°)"]') fail(`${tag} cspace: pressed deck pose buttons ${pressed}`);
            }
            if (name === 'bfs') {
              X.before = await look(null);
              const box = await ev(`(() => { const l = [...${sel}.el.querySelectorAll('label.fig3d-check')].find((x) => /벽에 구멍/.test(x.textContent)); if (!l) return false; l.querySelector('input').click(); return true; })()`);
              await settle();
              X.hole = await look('hole');
              const st = X.hole.state;
              if (!box || !st.hole || st.goalSteps !== 6 || st.top !== 11 || st.wave !== 11 || !/G는 6걸음/.test(X.hole.text) || !/10걸음이 6걸음으로/.test(X.hole.text)
                || X.hole.s.hash === X.before.s.hash) fail(`${tag} bfs: hole ${JSON.stringify(st)} ${X.hole.text}`);
              const lab = await ev(`(() => { const el = ${sel}.el.querySelector('.fig3d-label[data-id="labG"]'); return el ? el.textContent : null; })()`);
              if (!/\(6\)/.test(lab || '')) fail(`${tag} bfs: goal label with the hole ${lab}`);
              await rangeKeys('물결 걸음', 'ArrowLeft', 5);
              await settle();
              X.wave6 = await look(null);
              if (X.wave6.state.wave !== 6 || !/6걸음 안에 닿는 칸/.test(X.wave6.text)) fail(`${tag} bfs: wave keys with the hole ${JSON.stringify(X.wave6.state)}`);
              await ev(`${sel}.api.setHole(false)`);
              await settle();
              X.back = await look(null);
              if (X.back.state.goalSteps !== 10 || X.back.state.top !== 13) fail(`${tag} bfs: hole off ${JSON.stringify(X.back.state)}`);
            }
            if (name === 'potential') {
              await settle();
              X.first = await look(null);
              const s0 = X.first.state;
              if (s0.end.kind !== 'stuck' || Math.abs(s0.end.x - 1.7019) > 1e-3 || s0.t !== 60 || !s0.isClass || !/0\.90745/.test(X.first.text) || !/1\.298m/.test(X.first.text)) fail(`${tag} potential: first state ${JSON.stringify(s0)} ${X.first.text}`);
              if (!await setBtn('출발점', '(0, 2.3)')) fail(`${tag} potential: no start button (0, 2.3)`);
              await settle();
              X.s23 = await look('start23');
              if (X.s23.state.end.kind !== 'goal' || X.s23.s.hash === X.first.s.hash || !/목표에 닿았습니다/.test(X.s23.text)) fail(`${tag} potential: start (0, 2.3) ${JSON.stringify(X.s23.state)}`);
              await canvasClick(0.5, 0.55);
              await settle();
              X.clicked = await look(null);
              if (JSON.stringify(X.clicked.state.start) === JSON.stringify(X.s23.state.start)) fail(`${tag} potential: a click on the surface did not move the start`);
              await setBtn('출발점', '(0, 1)');
              await setBtn('주기', '0.1초');
              await settle();
              X.p01 = await look('period01');
              if (X.p01.state.period !== 0.1 || X.p01.state.end.kind !== 'moving' || !/두 점 사이를 오갑니다/.test(X.p01.text)) fail(`${tag} potential: period 0.1 ${JSON.stringify(X.p01.state)}`);
              await setBtn('주기', '0.01초');
              await rangeKeys('굴린 시간', 'ArrowLeft', 3);
              await settle();
              X.keys = await look(null);
              if (Math.abs(X.keys.state.t - 59.7) > 1e-6 || !/59\.7초/.test(X.keys.text)) fail(`${tag} potential: time keys ${JSON.stringify(X.keys.state.t)}`);
              await ev(`${sel}.api.setTime(1.5)`);  // the ball from (0, 1) stands still from 3.62 s on
              await settle();
              X.t4 = await look(`t15`);
              if (X.t4.s.hash === X.keys.s.hash) fail(`${tag} potential: the time did not move the ball ${X.keys.state.t} ${X.t4.state.t} ${JSON.stringify(X.t4.s)}`);
              await rangeKeys('끌기 세기 k', 'ArrowLeft', 10);
              await settle();
              X.k05 = await look('k05');
              if (X.k05.state.isClass || Math.abs(X.k05.state.gains.k - 0.5) > 1e-9 || X.k05.s.hash === X.t4.s.hash) fail(`${tag} potential: k keys ${JSON.stringify(X.k05.state.gains)}`);
              await click('수업 값으로');
              await settle();
              X.cls = await look(null);
              if (!X.cls.state.isClass) fail(`${tag} potential: the class values button ${JSON.stringify(X.cls.state.gains)}`);
              await ev(`${sel}.api.setTime(0)`);
              await click('굴리기');
              await sleep(pageMode || opts.reduced ? 200 : 1500);
              X.play = await look(null);
              if (pageMode || opts.reduced ? X.play.state.t !== 60 : !(X.play.state.t > 2 && X.play.state.t < 60)) fail(`${tag} potential: play ${X.play.state.t}`);
              await ev(`${sel}.api.setTime(60)`);
            }
            if (name === 'navfn') {
              await settle();
              X.first = await look(null);
              const s0 = X.first.state;
              if (s0.steps !== 60 || !s0.valid || Math.abs(s0.length - 3.704163) > 1e-5 || s0.potential.kind !== 'stuck' || !/60걸음 내려가/.test(X.first.text)) fail(`${tag} navfn: first state ${JSON.stringify(s0)} ${X.first.text}`);
              if (!await setBtn('출발점', '(1.5, 2.2)')) fail(`${tag} navfn: no start button (1.5, 2.2)`);
              await settle();
              X.b = await look('start1522');
              if (X.b.state.steps !== 30 || X.b.state.potential.kind !== 'goal' || X.b.s.hash === X.first.s.hash) fail(`${tag} navfn: start (1.5, 2.2) ${JSON.stringify(X.b.state)}`);
              await ev(`${sel}.api.setStart(1.95, 1.0)`);
              await settle();
              X.wall = await look(null);
              if (X.wall.state.valid || !/막은 칸입니다/.test(X.wall.text)) fail(`${tag} navfn: a blocked cell ${JSON.stringify(X.wall.state)}`);
              await canvasClick(0.35, 0.6);
              await settle();
              X.clicked = await look('clicked');
              if (JSON.stringify(X.clicked.state.start) === '[1.95,1]') fail(`${tag} navfn: a click on the surface did not move the start`);
              await setBtn('출발점', '(0, 1)');
              await rangeKeys('내려간 걸음', 'ArrowLeft', 20);
              await settle();
              X.k40 = await look('k40');
              if (X.k40.state.k !== 40 || !/40걸음째/.test(X.k40.text)) fail(`${tag} navfn: step keys ${JSON.stringify(X.k40.state)}`);
              await rangeKeys('내려간 걸음', 'ArrowRight', 20);
            }
            if (name === 'armpot') {
              await settle();
              X.first = await look(null);
              const s0 = X.first.state;
              if (s0.kind !== 'stuck' || Math.abs(s0.end[0] + 2.4743) > 1e-3 || Math.abs(s0.toGoal - 1.563817) > 1e-5 || !/1\.564rad 남습니다/.test(X.first.text)) fail(`${tag} armpot: first state ${JSON.stringify(s0)} ${X.first.text}`);
              if (!await setBtn('출발 자세', '나에서 출발')) fail(`${tag} armpot: no start button at na`);
              await settle();
              X.na = await look('na');
              if (X.na.state.kind !== 'rest' || !/0\.299rad 비켜/.test(X.na.text) || X.na.s.hash === X.first.s.hash) fail(`${tag} armpot: start at na ${JSON.stringify(X.na.state)} ${X.na.text}`);
              const box = await ev(`(() => { const l = [...${sel}.el.querySelectorAll('label.fig3d-check')].find((x) => /출발점이 서는 곳/.test(x.textContent)); if (!l) return false; l.querySelector('input').click(); return true; })()`);
              await settle();
              X.basin = await look('basin');
              if (!box || !X.basin.state.basin || !/935곳 가운데 90곳/.test(X.basin.text) || X.basin.s.hash === X.na.s.hash) fail(`${tag} armpot: basin ${JSON.stringify(X.basin.state)} ${X.basin.text}`);
              await setBtn('출발 자세', '가 (시작)');
              await rangeKeys('밀기 범위 d₀', 'ArrowLeft', 6);
              await settle();
              X.d01 = await look('d01');
              const s1 = X.d01.state;
              if (s1.isClass || Math.abs(s1.gains.d0 - 0.1) > 1e-9 || s1.kind !== 'stuck' || Math.abs(s1.toGoal - 1.377007) > 1e-4 || !s1.basin || !/92곳/.test(X.d01.text)) fail(`${tag} armpot: d0 0.1 ${JSON.stringify(s1)} ${X.d01.text}`);
              await click('수업 값으로');
              await rangeKeys('끌기 세기 k', 'ArrowRight', 2);
              await settle();
              X.k11 = await look(null);
              if (X.k11.state.basin || X.k11.state.isClass) fail(`${tag} armpot: the basin should hide for other gains ${JSON.stringify(X.k11.state)}`);
              await click('수업 값으로');
              await ev(`${sel}.api.setFold(200)`);
              await settle();
              X.torus = await look('torus');
              if (X.torus.state.fold !== 200 || X.torus.s.hash === X.first.s.hash) fail(`${tag} armpot: fold to the ring ${JSON.stringify(X.torus.state.fold)}`);
              await ev(`${sel}.api.setFold(0)`);
              await ev(`${sel}.api.setTime(1)`);
              await settle();
              X.t1 = await look('t1');
              if (Math.abs(X.t1.state.t - 1) > 1e-9 || !/1\.0초: 자세/.test(X.t1.text)) fail(`${tag} armpot: time 1 s ${X.t1.text}`);
              await ev(`${sel}.api.setTime(60)`);
              await canvasClick(0.5, 0.5);
              await settle();
              X.clicked = await look(null);
              if (JSON.stringify(X.clicked.state.start) === JSON.stringify(s0.start)) fail(`${tag} armpot: a click on the surface did not move the start`);
              await setBtn('출발 자세', '가 (시작)');
              await ev(`(() => { const l = [...${sel}.el.querySelectorAll('label.fig3d-check')].find((x) => /출발점이 서는 곳/.test(x.textContent)); const i = l.querySelector('input'); if (i.checked) i.click(); })()`);
            }
            v.ext = Object.fromEntries(Object.entries(X).map(([k2, r2]) => [k2, { state: r2.state, text: r2.text }]));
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
