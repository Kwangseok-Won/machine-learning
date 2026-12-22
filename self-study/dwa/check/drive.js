// Drive dwa.html in headless Edge through the DevTools protocol: real mouse, touch and key events, screenshots of
// the window and of single elements, console messages. usage (from the dwa folder):
//   node check/drive.js dwa.html <empty scratch folder> check/look.js        (or controls.js, extra.js)
//   NOGL=1 node check/drive.js dwa.html <empty scratch folder> check/nogl.js   (a browser without WebGL)
// The scratch folder gets the screenshots, drive.json and the browser profile: keep it outside the repository.
// Edge draws WebGL headless only with SwiftShader and without --disable-gpu, so the 3D view is drawn here too.
// With NOGL=1 it starts with --disable-gpu --disable-3d-apis instead: no WebGL at all.
// The debugging port is taken from 10100 to 10299 (other checkers of this repository use lower ranges).
// The scenario module exports async (api) => {...}; api: view, ev, shot, shotOf, center, mouse, drag, touchDrag, key,
// rawKey, tap, click, send (a raw DevTools call), logs, badLogs, knownSeen, note, check.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const htmlFile = path.resolve(process.argv[2]);
const outDir = path.resolve(process.argv[3]);
const scenario = require(path.resolve(process.argv[4]));
fs.mkdirSync(outDir, { recursive: true });
const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = 10100 + Math.floor(Math.random() * 200);
const prof = path.join(outDir, 'profile' + port);
const GLFLAGS = process.env.NOGL === '1' ? ['--disable-gpu', '--disable-3d-apis'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const edge = spawn(EDGE, ['--headless=new', ...GLFLAGS, '--no-first-run',
  '--no-default-browser-check', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`,
  '--allow-file-access-from-files', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// Console messages that the test setup causes, not the page. They stay in drive.json; badLogs() leaves them out.
// Errors and exceptions are never on this list.
const KNOWN = [
  [/^log warning: Tracking Prevention blocked access to storage for https:\/\/cdnjs\.cloudflare\.com\/ajax\/libs\/mathjax\//,
    'Edge tracking prevention on a file:// page: MathJax from cdnjs asks for localStorage (its menu settings); typesetting goes on'],
  [/^log warning: \[\.WebGL-0x[0-9a-f]+\]GL Driver Message \(OpenGL, Performance, \w+, High\): GPU stall due to ReadPixels/,
    'the checks read the pixels of the 3D canvas back (drawImage of the WebGL canvas, preserveDrawingBuffer under __FIG3D_TEST__)'],
  [/^log warning: Canvas2D: Multiple readback operations using getImageData are faster with the willReadFrequently attribute/,
    'check/extra.js reads those pixels several times with getImageData on a canvas of its own (px3d), not the page'],
];
const getJson = (u) => new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));

(async () => {
  let targets;
  for (let i = 0; i < 80; i++) { try { targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
  const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0; const pending = new Map(); const logs = []; const notes = []; const results = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else if (m.method === 'Runtime.consoleAPICalled' && (m.params.type === 'error' || m.params.type === 'warning')) logs.push(m.params.type + ': ' + m.params.args.map((a) => a.value || a.description).join(' '));
    else if (m.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (m.params.exceptionDetails.exception ? m.params.exceptionDetails.exception.description : m.params.exceptionDetails.text));
    else if (m.method === 'Log.entryAdded' && (m.params.entry.level === 'error' || m.params.entry.level === 'warning')) logs.push('log ' + m.params.entry.level + ': ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
  });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) throw new Error('page: ' + JSON.stringify(r.result.exceptionDetails.exception || r.result.exceptionDetails.text).slice(0, 400));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
  await send('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__FIG3D_TEST__ = true;' });   // keeps the WebGL buffer for screenshots
  const url = 'file:///' + htmlFile.replace(/\\/g, '/');
  const api = {
    logs, ev, sleep, results, send,
    badLogs: () => logs.filter((l) => !KNOWN.some(([re]) => re.test(l))),
    knownSeen: () => KNOWN.filter(([re]) => logs.some((l) => re.test(l))).map(([, why]) => why),
    note: (label, value) => { notes.push({ label, value }); console.log(label + ': ' + (typeof value === 'string' ? value : JSON.stringify(value))); },
    check: (label, ok, detail) => { results.push({ label, ok: Boolean(ok), detail }); if (!ok) console.log(`FAIL ${label}${detail === undefined ? '' : ': ' + JSON.stringify(detail)}`); },
    async view(width, height, mobile, dark, reduced = false) {
      await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
      await send('Emulation.setTouchEmulationEnabled', { enabled: !!mobile });
      await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' },
        { name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }] });
      await send('Page.navigate', { url });
      await sleep(1000);
      for (let i = 0; i < 50; i++) { if (await ev('!!(window.__dwa && window.__dwa.ready && window.MathJax && MathJax.startup && MathJax.startup.document && document.querySelectorAll("mjx-container").length)')) break; await sleep(300); }
      await sleep(900);
    },
    async shot(name) { const s = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(outDir, name + '.png'), Buffer.from(s.result.data, 'base64')); },
    // screenshot of one element (page coordinates), whatever the scroll position
    async shotOf(selector, name, pad = 6) {
      const b = await ev(`(() => { const e = document.querySelector(${JSON.stringify(selector)}); const r = e.getBoundingClientRect(); return { x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height }; })()`);
      const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: Math.max(0, b.x - pad), y: Math.max(0, b.y - pad), width: b.w + 2 * pad, height: b.h + 2 * pad, scale: 1 } });
      fs.writeFileSync(path.join(outDir, name + '.png'), Buffer.from(s.result.data, 'base64'));
    },
    // viewport coordinates of the centre of an element, after scrolling it to the middle of the window
    async center(selector) {
      return ev(`(() => { const e = document.querySelector(${JSON.stringify(selector)}); e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
    },
    async mouse(type, x, y, buttons = 0) { await send('Input.dispatchMouseEvent', { type, x, y, button: type === 'mouseMoved' ? (buttons ? 'left' : 'none') : 'left', buttons, clickCount: type === 'mouseMoved' ? 0 : 1 }); },
    async drag(from, to, steps = 6) {
      await api.mouse('mouseMoved', from[0], from[1]); await api.mouse('mousePressed', from[0], from[1], 1);
      for (let i = 1; i <= steps; i++) await api.mouse('mouseMoved', from[0] + (to[0] - from[0]) * i / steps, from[1] + (to[1] - from[1]) * i / steps, 1);
      await api.mouse('mouseReleased', to[0], to[1], 0); await sleep(150);
    },
    async touchDrag(from, to, steps = 6) {
      await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: from[0], y: from[1] }] });
      for (let i = 1; i <= steps; i++) { await send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: from[0] + (to[0] - from[0]) * i / steps, y: from[1] + (to[1] - from[1]) * i / steps }] }); await sleep(30); }
      await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await sleep(150);
    },
    async click(selector) { const [x, y] = await api.center(selector); await api.mouse('mouseMoved', x, y); await api.mouse('mousePressed', x, y, 1); await api.mouse('mouseReleased', x, y, 0); await sleep(150); },
    // a click at a point of an element given as fractions of its box (after scrolling it to the middle)
    async clickAt(selector, fx, fy) {
      const b = await ev(`(() => { const e = document.querySelector(${JSON.stringify(selector)}); e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()`);
      const x = b[0] + b[2] * fx, y = b[1] + b[3] * fy;
      await api.mouse('mouseMoved', x, y); await api.mouse('mousePressed', x, y, 1); await api.mouse('mouseReleased', x, y, 0); await sleep(150);
      return [x, y];
    },
    async rawKey(params) { await send('Input.dispatchKeyEvent', params); },
    async tap(x, y) { await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await sleep(40); await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await sleep(200); },
    async key(key, code, keyCode, times = 1, text) {
      for (let i = 0; i < times; i++) {
        // keyDown, not rawKeyDown: after a Tab walk has left the page, headless Edge drops rawKeyDown events (seen in
        // stage dwa:check, 2026-12-10); keyDown reaches the page in both cases
        await send('Input.dispatchKeyEvent', { type: 'keyDown', key, code, windowsVirtualKeyCode: keyCode, nativeVirtualKeyCode: keyCode, text });
        await send('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode: keyCode, nativeVirtualKeyCode: keyCode });
      }
      await sleep(150);
    },
    async focus(selector) { await ev(`(() => { const e = document.querySelector(${JSON.stringify(selector)}); e.scrollIntoView({ block: 'center', behavior: 'instant' }); e.focus(); return document.activeElement === e; })()`); },
  };
  let failed = false;
  try { await scenario(api); } catch (e) { failed = true; console.error('SCENARIO FAILED', e); }
  const bad = results.filter((r) => !r.ok);
  fs.writeFileSync(path.join(outDir, 'drive.json'), JSON.stringify({ notes, logs, results }, null, 1));
  console.log('console messages: ' + JSON.stringify(logs));
  console.log(`checks: ${results.length - bad.length} passed, ${bad.length} failed`);
  ws.send(JSON.stringify({ id: ++id, method: 'Browser.close' })); await sleep(800);
  ws.close(); edge.kill(); process.exit(failed || bad.length ? 1 : 0);
})().catch((e) => { console.error(e); edge.kill(); process.exit(1); });
