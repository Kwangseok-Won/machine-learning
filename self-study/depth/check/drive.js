// Drive depth.html in headless Edge through the DevTools protocol: real mouse, touch and key events, and
// screenshots of single elements. usage (from the depth folder):
//   node check/drive.js depth.html <empty scratch folder> check/controls.js    (or check/look.js, check/sweep.js)
// The scratch folder gets the screenshots, drive.json and the browser profile: keep it outside the repository.
// The scenario module exports async (api) => {...}; api: view, ev, shot, shotOf, center, mouse, drag, touchDrag, key,
// rawKey, tap, click, logs, note.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const htmlFile = path.resolve(process.argv[2]);
const outDir = path.resolve(process.argv[3]);
const scenario = require(path.resolve(process.argv[4]));
fs.mkdirSync(outDir, { recursive: true });
const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = 9800 + Math.floor(Math.random() * 150);
const prof = path.join(outDir, 'profile' + port);
const edge = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars', `--remote-debugging-port=${port}`,
  `--user-data-dir=${prof}`, '--allow-file-access-from-files', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const getJson = (u) => new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));

(async () => {
  let targets;
  for (let i = 0; i < 60; i++) { try { targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
  const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0; const pending = new Map(); const logs = []; const notes = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else if (m.method === 'Runtime.consoleAPICalled' && (m.params.type === 'error' || m.params.type === 'warning')) logs.push(m.params.type + ': ' + m.params.args.map((a) => a.value || a.description).join(' '));
    else if (m.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (m.params.exceptionDetails.exception ? m.params.exceptionDetails.exception.description : m.params.exceptionDetails.text));
    else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') logs.push('log: ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
  });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) throw new Error('page: ' + JSON.stringify(r.result.exceptionDetails.exception || r.result.exceptionDetails.text).slice(0, 400));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
  const url = 'file:///' + htmlFile.replace(/\\/g, '/');
  const api = {
    logs, ev, sleep,
    note: (label, value) => { notes.push({ label, value }); console.log(label + ': ' + (typeof value === 'string' ? value : JSON.stringify(value))); },
    async view(width, height, mobile, dark) {
      await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
      await send('Emulation.setTouchEmulationEnabled', { enabled: !!mobile });
      await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }] });
      await send('Page.navigate', { url });
      await sleep(1200);
      for (let i = 0; i < 40; i++) { if (await ev('!!(window.MathJax && MathJax.startup && MathJax.startup.document && document.querySelectorAll("mjx-container").length)')) break; await sleep(400); }
      await sleep(1200);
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
      await api.mouse('mouseReleased', to[0], to[1], 0); await sleep(120);
    },
    async touchDrag(from, to, steps = 6) {
      await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: from[0], y: from[1] }] });
      for (let i = 1; i <= steps; i++) { await send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: from[0] + (to[0] - from[0]) * i / steps, y: from[1] + (to[1] - from[1]) * i / steps }] }); await sleep(30); }
      await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await sleep(150);
    },
    async click(selector) { const [x, y] = await api.center(selector); await api.mouse('mouseMoved', x, y); await api.mouse('mousePressed', x, y, 1); await api.mouse('mouseReleased', x, y, 0); await sleep(120); },
    // one key event with the parameters given as they are (sweep.js: Enter and Space need their text)
    async rawKey(params) { await send('Input.dispatchKeyEvent', params); },
    // a short touch at one point
    async tap(x, y) { await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await sleep(40); await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await sleep(200); },
    async key(key, code, keyCode, times = 1) {
      for (let i = 0; i < times; i++) {
        await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key, code, windowsVirtualKeyCode: keyCode, nativeVirtualKeyCode: keyCode });
        await send('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode: keyCode, nativeVirtualKeyCode: keyCode });
      }
      await sleep(120);
    },
  };
  let failed = false;
  try { await scenario(api); } catch (e) { failed = true; console.error('SCENARIO FAILED', e); }
  fs.writeFileSync(path.join(outDir, 'drive.json'), JSON.stringify({ notes, logs }, null, 1));
  console.log('console messages: ' + JSON.stringify(logs));
  ws.send(JSON.stringify({ id: ++id, method: 'Browser.close' })); await sleep(800);
  ws.close(); edge.kill(); process.exit(failed ? 1 : 0);
})().catch((e) => { console.error(e); edge.kill(); process.exit(1); });
