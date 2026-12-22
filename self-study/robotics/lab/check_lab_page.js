// Check a page that carries lab blocks, in headless Edge over http (fetch and WebAssembly need http).
// usage: node check_lab_page.js <page.html> <publish_files.json> <out dir> [--replays N] [--csp]
//        node check_lab_page.js --serve <site dir> <page path in it> <out dir> [--replays N] [--csp]
// --csp serves the page with a Content-Security-Policy that blocks eval but allows inline scripts, WebAssembly,
// cdn.jsdelivr.net and same-origin fetches, to try the kit's no-eval path (what the artifact viewer may enforce).
// The page body is wrapped in the artifact skeleton and served with its supporting files from <out dir>/site.
// With --serve, a copy of a whole site folder (for example SP/site/out, whose sub-pages are full documents that read
// the lab files from ../lab/) is served from <out dir>/site as it is, and the page at <page path> is checked.
// For desktop 1280 and phone 400, light and dark: console errors, horizontal page scroll, then it opens up to N
// replays (default 3) and every live scene, reads the canvases' pixels, plays the timelines, moves a slider and
// checks that the printed output changes. Then, with room for one 3D view, it opens the views in turn and checks
// that each closed one comes back as its start button with a note. Writes report.json and screenshots of every lab
// block into <out dir>. The last line is OK, or PROBLEMS: ... with exit status 1.
const { spawn } = require('child_process');
const fs = require('fs');
const http = require('http');
const path = require('path');

const serveMode = process.argv[2] === '--serve';
const [pageFile, filesFile, outArg] = process.argv.slice(serveMode ? 3 : 2);
if (!pageFile || !filesFile || !outArg) {
  console.error('usage: node check_lab_page.js <page.html> <publish_files.json> <out dir> [--replays N] [--csp]\n'
    + '       node check_lab_page.js --serve <site dir> <page path in it> <out dir> [--replays N] [--csp]');
  process.exit(2);
}
// cdnjs is in the policy because the artifact viewer allows it and the study pages load MathJax from it
const csp = process.argv.includes('--csp') ? "default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
  + "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: blob:; connect-src 'self'" : null;
const maxReplays = process.argv.includes('--replays') ? Number(process.argv[process.argv.indexOf('--replays') + 1]) : 3;
const outDir = path.resolve(outArg), site = path.join(outDir, 'site');
fs.rmSync(site, { recursive: true, force: true });
fs.mkdirSync(site, { recursive: true });
// the page that is checked, relative to the served folder
const pageRel = serveMode ? filesFile.replace(/\\/g, '/').replace(/^\/+/, '') : 'index.html';
if (serveMode) {
  fs.cpSync(path.resolve(pageFile), site, { recursive: true });
  if (!fs.existsSync(path.join(site, ...pageRel.split('/')))) { console.error(`no ${pageRel} in ${pageFile}`); process.exit(2); }
} else {
  fs.writeFileSync(path.join(site, 'index.html'), '<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
    + '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
    + fs.readFileSync(path.resolve(pageFile), 'utf8') + '</body></html>');
  const files = JSON.parse(fs.readFileSync(path.resolve(filesFile), 'utf8'));
  const pageDir = path.dirname(path.resolve(filesFile));
  for (const [published, src] of Object.entries(files)) {
    const from = typeof src === 'string' ? src : src.from;
    const dest = path.join(site, ...published.split('/'));
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.copyFileSync(path.isAbsolute(from) ? from : path.join(pageDir, from), dest);
  }
}
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.wasm': 'application/wasm', '.png': 'image/png', '.gif': 'image/gif', '.svg': 'image/svg+xml' };
const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname).replace(/^\/+/, '') || 'index.html';
  const file = path.join(site, ...rel.split('/'));
  if (rel === 'favicon.ico') { res.writeHead(204); res.end(); return; }
  if (!file.startsWith(site) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end('not found'); return; }
  const headers = { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' };
  if (csp && rel === pageRel) headers['Content-Security-Policy'] = csp;
  res.writeHead(200, headers);
  fs.createReadStream(file).pipe(res);
});

const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function getJson(u) {
  return new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));
}

// Clicks go through setTimeout so that they run as page tasks: code started inside a DevTools evaluation is
// exempt from the page's Content-Security-Policy, which would hide a blocked eval.
// Runs in the page: pixel statistics of a canvas (WebGL canvases keep their drawing buffer).
const PIXELS = `async (c) => {
  const img = new Image(); img.src = c.toDataURL('image/png'); await img.decode();
  const w = Math.min(160, img.width || 1), h = Math.max(1, Math.round((img.height || 1) * w / (img.width || 1)));
  const k = document.createElement('canvas'); k.width = w; k.height = h;
  const g = k.getContext('2d'); g.drawImage(img, 0, 0, w, h);
  const d = g.getImageData(0, 0, w, h).data; const colors = new Set(); let hash = 0;
  for (let i = 0; i < d.length; i += 4) { colors.add(((d[i] >> 3) << 10) | ((d[i + 1] >> 3) << 5) | (d[i + 2] >> 3)); hash = (hash * 31 + d[i] + 7 * d[i + 1] + 13 * d[i + 2]) % 1000000007; }
  return { w: c.width, h: c.height, colors: colors.size, hash, corner: [d[0], d[1], d[2]] };
}`;

server.listen(0, '127.0.0.1', async () => {
  const url = `http://127.0.0.1:${server.address().port}/${pageRel}`;
  const port = 9300 + Math.floor(Math.random() * 500);
  const edge = spawn(EDGE, ['--headless=new', '--no-first-run', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${path.join(outDir, 'profile' + port)}`,
    '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', 'about:blank'], { stdio: 'ignore' });
  let pageWs = null;
  // Killing the launcher alone leaves the headless browser running with its profile locked: ask it to close first.
  const done = async (code) => {
    try { if (pageWs && pageWs.readyState === 1) { pageWs.send(JSON.stringify({ id: 1e9, method: 'Browser.close' })); await sleep(1000); } } catch (e) { /* gone */ }
    try { edge.kill(); } catch (e) { /* gone */ }
    server.close(); process.exit(code);
  };
  try {
    let targets;
    for (let i = 0; i < 60 && !targets; i++) { try { targets = await getJson(`http://127.0.0.1:${port}/json`); } catch { await sleep(250); } }
    const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
    pageWs = ws;
    await new Promise((r) => ws.addEventListener('open', r));
    let id = 0; const pending = new Map(), logs = [];
    ws.addEventListener('message', (ev) => {
      const m = JSON.parse(ev.data);
      if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
      else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') logs.push('console.error: ' + m.params.args.map((a) => a.value || a.description).join(' '));
      else if (m.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (m.params.exceptionDetails.exception ? m.params.exceptionDetails.exception.description : m.params.exceptionDetails.text));
      else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') logs.push('log: ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
    });
    const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
    const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); return r.result && r.result.result ? r.result.result.value : r; };
    const waitFor = async (expr, ms) => { for (let t = 0; t < ms; t += 250) { if (await ev(expr)) return true; await sleep(250); } return false; };
    await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
    const report = [];
    for (const [name, w, mobile] of [['desktop', 1280, false], ['phone', 400, true]]) {
      for (const dark of [false, true]) {
        logs.length = 0;
        await send('Emulation.setDeviceMetricsOverride', { width: w, height: mobile ? 860 : 900, deviceScaleFactor: 1, mobile });
        await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }] });
        await send('Page.navigate', { url });
        await waitFor('document.readyState === "complete" && !!window.LabKit', 15000);
        await sleep(500);
        const r = { blocks: await ev('document.querySelectorAll(".lab-block").length'), items: await ev('document.querySelectorAll(".lab-item").length'), csp: !!csp };
        r.exec = await ev('(() => { try { return { eval: Function("return 7")() === 7 }; } catch (e) { return { eval: false }; } })()');
        // open replays and start scenes
        r.replaysOpened = await ev(`(() => { const b = [...document.querySelectorAll('.lab-replay .lab-primary')].slice(0, ${maxReplays}); setTimeout(() => b.forEach((x) => x.click()), 0); return b.length; })()`);
        r.scenesStarted = await ev(`(() => { const b = [...document.querySelectorAll('.lab-scene .lab-primary')]; setTimeout(() => b.forEach((x) => x.click()), 0); return document.querySelectorAll('.lab-scene').length; })()`);
        r.replaysReady = await waitFor(`[...document.querySelectorAll('.lab-replay')].slice(0, ${maxReplays}).every((e) => e.querySelector('.lab-time') || e.querySelector('.lab-error'))`, 30000);
        r.scenesReady = await waitFor(`[...document.querySelectorAll('.lab-scene')].every((e) => (e.querySelector('.lab-out') && e.querySelector('.lab-out').textContent.length) || e.querySelector('.lab-table td') || e.querySelector('.lab-error'))`, 90000);
        await sleep(800);
        r.kitExec = await ev('window.LabKit && LabKit.exec');
        r.errorsShown = await ev(`[...document.querySelectorAll('.lab-error')].map((e) => e.textContent)`);
        r.canvases = await ev(`(async () => { const px = ${PIXELS}; const out = []; for (const c of document.querySelectorAll('.lab-block canvas')) { if (!c.width || !c.clientWidth) continue; out.push({ cls: c.className, ...(await px(c)) }); } return out; })()`);
        // live scenes: play steps the time, the picture changes, a slider changes the output
        r.sceneSteps = await ev(`(async () => { const px = ${PIXELS}; const out = [];
          for (const s of document.querySelectorAll('.lab-scene')) {
            const time = s.querySelector('.lab-time'), canvas = s.querySelector('canvas.lab-canvas, canvas.lab-canvas2d');
            const before = { time: time && time.textContent, pic: canvas ? (await px(canvas)).hash : null };
            const play = s.querySelector('.lab-play'); if (play) { if (time) { const range = s.querySelector('.lab-timeline input'); range.value = 0; range.dispatchEvent(new Event('input')); } play.click(); }
            await new Promise((r) => setTimeout(r, 900));
            const after = { time: time && time.textContent, pic: canvas ? (await px(canvas)).hash : null };
            const outEl = s.querySelector('.lab-out') || s.querySelector('.lab-table');
            const text0 = outEl ? outEl.textContent : '';
            const slider = s.querySelector('.lab-controls input[type=range]');
            if (slider) { slider.value = Number(slider.value) === Number(slider.max) ? slider.min : slider.max; slider.dispatchEvent(new Event('input')); }
            await new Promise((r) => setTimeout(r, 700));
            out.push({ scene: s.dataset.labScene, timeBefore: before.time, timeAfter: after.time, stepped: before.time !== after.time, picChanged: before.pic !== after.pic,
              outputChanged: !!outEl && outEl.textContent !== text0, outputSample: outEl ? outEl.textContent.slice(0, 160) : '' });
          } return out; })()`);
        r.replaySteps = await ev(`(async () => { const out = [];
          for (const s of [...document.querySelectorAll('.lab-replay')]) { const time = s.querySelector('.lab-time'); if (!time) continue;
            const t0 = time.textContent; s.querySelector('.lab-play').click(); await new Promise((r) => setTimeout(r, 700)); out.push({ before: t0, after: time.textContent, stepped: t0 !== time.textContent }); }
          return out; })()`);
        if (!dark && !mobile) {
          r.themeSwitch = await ev(`(async () => { const px = ${PIXELS}; const c = document.querySelector('.lab-block canvas.lab-canvas'); if (!c) return null;
            const a = (await px(c)).corner; document.documentElement.dataset.theme = 'dark'; await new Promise((r) => setTimeout(r, 500));
            const b = (await px(c)).corner; delete document.documentElement.dataset.theme; await new Promise((r) => setTimeout(r, 300)); return { light: a, dark: b, changed: a.join() !== b.join() }; })()`);
        }
        r.layout = await ev(`(() => { const de = document.documentElement; const wide = [...document.querySelectorAll('.lab-block *')].filter((e) => e.getBoundingClientRect().right > de.clientWidth + 1 && !e.closest('.lab-out, .lab-table-wrap')).slice(0, 5).map((e) => e.tagName + '.' + e.className);
          return { scrollW: de.scrollWidth, clientW: de.clientWidth, wide, bodyBg: getComputedStyle(document.body).backgroundColor }; })()`);
        for (const [sel, tag] of [['.lab-block', 'block'], ['.lab-scene', 'scene']]) {
          const shots = await ev(`document.querySelectorAll('${sel}').length`);
          for (let i = 0; i < shots; i++) {
            // instant: a page with smooth scrolling would still be moving when the screenshot is taken
            await ev(`document.querySelectorAll('${sel}')[${i}].scrollIntoView({ block: 'start', behavior: 'instant' })`); await sleep(500);
            const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
            fs.writeFileSync(path.join(outDir, `${name}${dark ? '_dark' : ''}_${tag}${i}.png`), Buffer.from(shot.result.data, 'base64'));
          }
        }
        report.push({ name, dark, ...r, logs: [...logs] });
      }
    }
    // Eviction: with room for one 3D view, opening a second view closes the first. A closed replay or live scene
    // must come back as its start button with the evicted note (desktop, light, no console errors).
    {
      logs.length = 0;
      await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
      await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });
      await send('Page.navigate', { url });
      await waitFor('document.readyState === "complete" && !!window.LabKit', 15000);
      await sleep(500);
      await ev('LabKit.config.maxViewers = 1');
      const order = await ev(`(() => { const s = [...document.querySelectorAll('.lab-scene')].filter((e) => e.querySelector('.lab-primary')).slice(0, 2);
        const r = [...document.querySelectorAll('.lab-replay')].slice(0, 2); const all = [...s, ...r]; all.forEach((e, i) => { e.dataset.evictOrder = i; }); return all.length; })()`);
      // open every view in turn, then the first one again: so the first view is closed once and reopened, and every
      // other view ends closed (scenes and replays both get closed when the page has both)
      const sequence = order > 1 ? [...Array(order).keys(), 0] : [];
      for (const i of sequence) {
        await ev(`(() => { const e = document.querySelector('[data-evict-order="${i}"]'); setTimeout(() => e.querySelector('.lab-primary').click(), 0); return true; })()`);
        await waitFor(`(() => { const e = document.querySelector('[data-evict-order="${i}"]'); return !!(e.querySelector('canvas.lab-canvas') || e.querySelector('.lab-error')); })()`, 90000);
        await sleep(400);
      }
      const evict = await ev(`(() => { const out = []; for (const e of [...document.querySelectorAll('[data-evict-order]')].sort((a, b) => a.dataset.evictOrder - b.dataset.evictOrder)) {
        out.push({ kind: e.classList.contains('lab-scene') ? 'scene' : 'replay', canvas: !!e.querySelector('canvas.lab-canvas'), button: !!e.querySelector('.lab-primary'),
          note: [...e.querySelectorAll('.lab-note')].some((n) => n.textContent === LabKit.T.evicted) }); } return out; })()`);
      const ok = evict.length > 1 && evict.every((x, i) => (i === 0 ? x.canvas && !x.note : !x.canvas && x.button && x.note)) && !logs.length;
      report.push({ name: 'eviction', views: evict, ok, logs: [...logs] });
      console.log(`eviction (room for one 3D view, ${evict.length} opened in turn, then the first again): ${evict.length > 1 ? (ok ? 'ok' : 'FAILED') : 'not tried (fewer than two 3D views)'} ${JSON.stringify(evict)} console ${JSON.stringify(logs.slice(0, 3))}`);
    }
    fs.writeFileSync(path.join(outDir, 'report.json'), JSON.stringify(report, null, 1));
    for (const r of report.filter((x) => x.name !== 'eviction')) {
      const blank = r.canvases.filter((c) => c.colors < 4).map((c) => c.cls);
      console.log(`${r.name}${r.dark ? '-dark' : ''}: blocks ${r.blocks}, items ${r.items}, replays ${r.replaysOpened} ready ${r.replaysReady}, scenes ${r.scenesStarted} ready ${r.scenesReady}, `
        + `canvases ${r.canvases.length} (blank ${blank.length}), scene steps ${JSON.stringify(r.sceneSteps.map((s) => [s.scene, s.stepped, s.picChanged, s.outputChanged]))}, `
        + `replay steps ${JSON.stringify(r.replaySteps.map((s) => s.stepped))}, scroll ${r.layout.scrollW}/${r.layout.clientW}, wide ${JSON.stringify(r.layout.wide)}, `
        + `kit exec ${JSON.stringify(r.kitExec)}, errors shown ${JSON.stringify(r.errorsShown)}, console ${JSON.stringify(r.logs.slice(0, 5))}${r.themeSwitch ? ', theme switch ' + JSON.stringify(r.themeSwitch) : ''}`);
    }
    // Exit status: 1 when a view shows console errors, error messages, blank canvases, horizontal scroll, a replay or
    // scene that never got ready or never stepped, or when the eviction check failed.
    const problems = [];
    for (const r of report) {
      const tag = r.name === 'eviction' ? 'eviction' : `${r.name}${r.dark ? '-dark' : ''}`;
      if (r.logs.length) problems.push(`${tag}: console`);
      if (r.name === 'eviction') { if (r.views.length > 1 && !r.ok) problems.push('eviction'); continue; }
      if (r.errorsShown.length) problems.push(`${tag}: errors shown`);
      if (r.canvases.some((c) => c.colors < 4)) problems.push(`${tag}: blank canvas`);
      if (r.layout.scrollW > r.layout.clientW) problems.push(`${tag}: horizontal scroll`);
      if (!r.replaysReady || !r.scenesReady) problems.push(`${tag}: not ready`);
      if (r.sceneSteps.some((s) => !s.stepped || !s.outputChanged) || r.replaySteps.some((s) => !s.stepped)) problems.push(`${tag}: no step`);
    }
    console.log(problems.length ? `PROBLEMS: ${problems.join('; ')}` : 'OK');
    await done(problems.length ? 1 : 0);
  } catch (e) { console.error(e); await done(1); }
});
