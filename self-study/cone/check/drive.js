// Drive cone.html in a headless browser through the DevTools protocol: real mouse, touch and key events, screenshots of
// the window and of single elements, console messages. usage (from the cone folder):
//   node check/drive.js cone.html <empty scratch folder> check/look.js            (or controls.js, live.js)
//   NOGL=1 node check/drive.js cone.html <empty scratch folder> check/nogl.js     (a browser without WebGL)
//   CSP=1  node check/drive.js cone.html <empty scratch folder> check/live.js     (a viewer that forbids eval)
// The page is served over http by this script, as in the site: /cone/index.html is the page and /lab/ the MuJoCo engine
// files (mujoco.js, mujoco.wasm) of the lab kit, taken from LAB_DIR, or from ../robotics/lab/data/vendor when they are
// there. Without them the live bench of section 4 cannot start, and live.js says so.
// The scratch folder gets the screenshots, drive.json and the browser profile: keep it outside the repository.
// A headless browser draws WebGL only with SwiftShader and without --disable-gpu, so the 3D views are drawn here too.
// With NOGL=1 it starts with --disable-gpu --disable-3d-apis instead: no WebGL at all. With CSP=1 the page is served with
// the policy of robotics/lab/check_lab_page.js --csp: inline scripts, WebAssembly and the two script hosts, no eval.
// BROWSER_EXE names the browser (default: Edge on Windows). The debugging port is taken from 10500 to 10699 (the other
// checkers of this repository use other ranges).
// The scenario module exports async (api) => {...}; api: view, ev, shot, shotOf, center, mouse, drag, touchDrag, key,
// tap, tapOn, click, clickAt, focus, send (a raw DevTools call), logs, badLogs, knownSeen, note, check, hasLab, requests.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const htmlFile = path.resolve(process.argv[2]);
const outDir = path.resolve(process.argv[3]);
const scenario = require(path.resolve(process.argv[4]));
fs.mkdirSync(outDir, { recursive: true });
const LAB = [process.env.LAB_DIR, path.join(__dirname, '..', '..', 'robotics', 'lab', 'data', 'vendor')]
  .find((d) => d && fs.existsSync(path.join(d, 'mujoco.js')) && fs.existsSync(path.join(d, 'mujoco.wasm')));
const SITE = path.join(path.dirname(htmlFile), '..', 'site.json');  // the copy in the site asks for the list of the site's pages
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json' };
const POLICY = "default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
  + "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; connect-src 'self' https://cdn.jsdelivr.net data: blob:; img-src 'self' data: blob:; worker-src blob:";
const server = http.createServer((req, res) => {
  const name = decodeURIComponent(req.url.split('?')[0]);
  const file = name === '/cone/index.html' ? htmlFile : LAB && /^\/lab\/mujoco\.(js|wasm)$/.test(name) ? path.join(LAB, path.basename(name))
    : name === '/site.json' && fs.existsSync(SITE) ? SITE : null;
  if (!file) { res.writeHead(name === '/favicon.ico' ? 204 : 404); res.end(); return; }
  res.writeHead(200, Object.assign({ 'content-type': TYPES[path.extname(file)] }, process.env.CSP === '1' && file === htmlFile ? { 'content-security-policy': POLICY } : {}));
  fs.createReadStream(file).pipe(res);
});
const EXE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = 10500 + Math.floor(Math.random() * 200);
const prof = path.join(outDir, 'profile' + port);
const GLFLAGS = process.env.NOGL === '1' ? ['--disable-gpu', '--disable-3d-apis'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// Console messages that the test setup or a pinned library causes, not the page. They stay in drive.json; badLogs()
// leaves them out. Errors and exceptions are never on this list.
const KNOWN = [
  [/^log warning: Tracking Prevention blocked access to storage for https:\/\/cdnjs\.cloudflare\.com\/ajax\/libs\/mathjax\//,
    'Edge tracking prevention: MathJax from cdnjs asks for localStorage (its menu settings); typesetting goes on'],
  [/^log warning: \[\.WebGL-0x[0-9a-f]+\]GL Driver Message \(OpenGL, Performance, \w+, High\): GPU stall due to ReadPixels/,
    'the checks read the pixels of the 3D canvas back (drawImage of the WebGL canvas, preserveDrawingBuffer under __FIG3D_TEST__)'],
  [/^warning: using deprecated parameters for the initialization function; pass a single object instead/,
    'rapier3d-compat 0.19.2 says this about its own start-up call; the page cannot change it'],
];
const getJson = (u) => new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));

let browser = null;
(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const url = `http://127.0.0.1:${server.address().port}/cone/index.html`;
  browser = spawn(EXE, ['--headless=new', ...GLFLAGS, '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
    `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
  let targets;
  for (let i = 0; i < 80; i++) { try { targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
  const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0; const pending = new Map(), logs = [], notes = [], results = [], requests = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else if (m.method === 'Runtime.consoleAPICalled' && (m.params.type === 'error' || m.params.type === 'warning')) logs.push(m.params.type + ': ' + m.params.args.map((a) => a.value || a.description).join(' '));
    else if (m.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (m.params.exceptionDetails.exception ? m.params.exceptionDetails.exception.description : m.params.exceptionDetails.text));
    else if (m.method === 'Log.entryAdded' && (m.params.entry.level === 'error' || m.params.entry.level === 'warning')) logs.push('log ' + m.params.entry.level + ': ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
    else if (m.method === 'Network.requestWillBeSent') requests.push(m.params.request.url);
  });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) throw new Error('page: ' + JSON.stringify(r.result.exceptionDetails.exception || r.result.exceptionDetails.text).slice(0, 400));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable'); await send('Network.enable');
  await send('Page.addScriptToEvaluateOnNewDocument', { source: 'window.__FIG3D_TEST__ = true;' });   // keeps the WebGL buffer for screenshots
  const api = {
    logs, ev, sleep, results, send, requests, hasLab: Boolean(LAB),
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
      for (let i = 0; i < 50; i++) { if (await ev('!!(window.__cone && window.__cone.ready && window.MathJax && MathJax.startup && MathJax.startup.document && document.querySelectorAll("mjx-container").length)')) break; await sleep(300); }
      await sleep(900);
    },
    async shot(name) { const s = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(outDir, name + '.png'), Buffer.from(s.result.data, 'base64')); },
    // screenshot of one element (page coordinates), whatever the scroll position
    async shotOf(selector, name, pad = 6) {
      await ev("document.querySelector('.toc').style.position = 'static'");      // the sticky bar of a phone would lie over a tall element
      const b = await ev(`(() => { const e = document.querySelector(${JSON.stringify(selector)}); const r = e.getBoundingClientRect(); return { x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height }; })()`);
      const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: Math.max(0, b.x - pad), y: Math.max(0, b.y - pad), width: b.w + 2 * pad, height: b.h + 2 * pad, scale: 1 } });
      fs.writeFileSync(path.join(outDir, name + '.png'), Buffer.from(s.result.data, 'base64'));
      await ev("document.querySelector('.toc').style.position = ''");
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
    async clickAt(selector, px, py) {
      const b = await ev(`(() => { const e = document.querySelector(${JSON.stringify(selector)}); e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()`);
      const x = b[0] + b[2] * px, y = b[1] + b[3] * py;
      await api.mouse('mouseMoved', x, y); await api.mouse('mousePressed', x, y, 1); await api.mouse('mouseReleased', x, y, 0); await sleep(150);
      return [x, y];
    },
    async tap(x, y) { await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await sleep(40); await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await sleep(200); },
    async tapOn(selector) { const [x, y] = await api.center(selector); await sleep(60); await api.tap(x, y); },
    async key(key, code, keyCode, times = 1, text) {
      for (let i = 0; i < times; i++) {
        // keyDown, not rawKeyDown: after a Tab walk has left the page, a headless browser drops rawKeyDown events
        await send('Input.dispatchKeyEvent', { type: 'keyDown', key, code, windowsVirtualKeyCode: keyCode, nativeVirtualKeyCode: keyCode, text });
        await send('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode: keyCode, nativeVirtualKeyCode: keyCode });
      }
      await sleep(150);
    },
    async focus(selector) { return ev(`(() => { const e = document.querySelector(${JSON.stringify(selector)}); e.scrollIntoView({ block: 'center', behavior: 'instant' }); e.focus({ preventScroll: true }); return document.activeElement === e; })()`); },
  };
  let failed = false;
  try { await scenario(api); } catch (e) { failed = true; console.error('SCENARIO FAILED', e); }
  const bad = results.filter((r) => !r.ok);
  fs.writeFileSync(path.join(outDir, 'drive.json'), JSON.stringify({ notes, logs, results, requests: [...new Set(requests)] }, null, 1));
  console.log('console messages: ' + JSON.stringify([...new Set(logs)]).slice(0, 1500));
  console.log(`checks: ${results.length - bad.length} passed, ${bad.length} failed`);
  ws.send(JSON.stringify({ id: ++id, method: 'Browser.close' })); await sleep(800);
  ws.close(); browser.kill(); server.close(); process.exit(failed || bad.length ? 1 : 0);
})().catch((e) => { console.error(e); if (browser) browser.kill(); process.exit(1); });
