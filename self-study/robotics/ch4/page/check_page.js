// Load a page in headless Edge through the DevTools protocol and check it.
// usage: node cdp_check.js <html file> <out dir> [y1,y2,...] [widgetTest]
// For desktop 1280 and phone 400, light and dark: console errors, exceptions, formula errors,
// horizontal page scroll, broken images, then screenshots at the given scroll offsets.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const outDir = path.resolve(process.argv[3]);
fs.mkdirSync(outDir, { recursive: true });
// wrap the page in the same kind of skeleton the artifact publisher adds (charset, viewport, small reset)
const file = path.join(outDir, 'test.html');
fs.writeFileSync(file, '<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">' +
  '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style></head><body>' +
  fs.readFileSync(path.resolve(process.argv[2]), 'utf8') + '</body></html>');
const ys = (process.argv[4] || '0').split(',').map(Number);
const evalExtra = process.argv[5] ? fs.readFileSync(process.argv[5], 'utf8') : '';
fs.mkdirSync(outDir, { recursive: true });
const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = 9300 + Math.floor(Math.random() * 500);
const prof = path.join(outDir, 'profile' + port);
const edge = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars', `--remote-debugging-port=${port}`,
  `--user-data-dir=${prof}`, '--allow-file-access-from-files', 'about:blank'], { stdio: 'ignore' });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function getJson(u) {
  return new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));
}

(async () => {
  let targets;
  for (let i = 0; i < 60; i++) { try { targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
  const page = targets.find((t) => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0; const pending = new Map(); const logs = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else if (m.method === 'Runtime.consoleAPICalled' && (m.params.type === 'error' || m.params.type === 'warning')) logs.push(m.params.type + ': ' + m.params.args.map((a) => a.value || a.description).join(' '));
    else if (m.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (m.params.exceptionDetails.exception ? m.params.exceptionDetails.exception.description : m.params.exceptionDetails.text));
    else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') logs.push('log: ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
  });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); return r.result && r.result.result ? r.result.result.value : r; };
  await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
  const url = 'file:///' + file.replace(/\\/g, '/');
  const report = [];
  for (const [name, w, mobile] of [['desktop', 1280, false], ['phone', 400, true]]) {
    for (const dark of [false, true]) {
      logs.length = 0;
      await send('Emulation.setDeviceMetricsOverride', { width: w, height: mobile ? 860 : 900, deviceScaleFactor: 1, mobile });
      await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }] });
      await send('Page.navigate', { url });
      await sleep(1500);
      for (let i = 0; i < 40; i++) { const ok = await ev('!!(window.MathJax && MathJax.startup && MathJax.startup.document && document.querySelectorAll("mjx-container").length)'); if (ok) break; await sleep(500); }
      await sleep(1500);
      const res = await ev(`(async () => {
        const de = document.documentElement;
        const wide = [...document.querySelectorAll('main *')].filter(e => { const r = e.getBoundingClientRect(); return r.right > de.clientWidth + 1 && !e.closest('.tbl,pre,.mjx-wide,mjx-container,.w-canvas,.snip,.code'); }).slice(0, 5).map(e => e.tagName + '.' + e.className + ':' + Math.round(e.getBoundingClientRect().right));
        const r = { scrollW: de.scrollWidth, clientW: de.clientWidth, mjx: document.querySelectorAll('mjx-container').length,
          mjxErr: document.querySelectorAll('mjx-merror, [data-mjx-error]').length, leftTex: (document.querySelector('main').innerText.match(/\\\\\\(|\\\\\\[/g) || []).length,
          codes: document.querySelectorAll('.code details').length, codeMissing: [...document.querySelectorAll('.code')].filter(e => !e.querySelector('details')).length,
          imgs: document.images.length, badImgs: [...document.images].filter(i => i.complete && i.naturalWidth === 0).length,
          widgets: document.querySelectorAll('.widget').length, widgetsEmpty: [...document.querySelectorAll('.widget')].filter(e => !e.children.length).length,
          bodyBg: getComputedStyle(document.body).backgroundColor, wide };
        ${evalExtra}
        return r; })()`);
      report.push({ name, dark, res, logs: [...logs] });
      const wcount = ys.includes(-1) ? await ev('document.querySelectorAll(".widget").length') : 0;
      for (let wi = 0; wi < wcount; wi++) {
        for (let k = 0; k < 3; k++) { await ev(`document.querySelectorAll('.widget')[${wi}].scrollIntoView({block:'start'})`); await sleep(700); }
        const shot = await send('Page.captureScreenshot', { format: 'png' });
        fs.writeFileSync(path.join(outDir, `${name}${dark ? '_dark' : ''}_w${wi}.png`), Buffer.from(shot.result.data, 'base64'));
      }
      for (const y of ys.filter((v) => v >= 0)) {
        await ev(`window.scrollTo(0, ${y})`); await sleep(400);
        const shot = await send('Page.captureScreenshot', { format: 'png' });
        fs.writeFileSync(path.join(outDir, `${name}${dark ? '_dark' : ''}_y${y}.png`), Buffer.from(shot.result.data, 'base64'));
      }
    }
  }
  fs.writeFileSync(path.join(outDir, 'report.json'), JSON.stringify(report, null, 1));
  console.log(JSON.stringify(report.map((r) => ({ c: r.name + (r.dark ? '-dark' : ''), ...r.res, logs: r.logs.slice(0, 6) }))));
  // killing the launcher alone leaves the headless browser running with its profile locked: ask it to close first
  ws.send(JSON.stringify({ id: ++id, method: 'Browser.close' })); await sleep(1000);
  ws.close(); edge.kill(); process.exit(0);
})().catch((e) => { console.error(e); edge.kill(); process.exit(1); });
