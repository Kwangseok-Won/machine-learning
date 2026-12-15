// Check the lab copy page of the site (key labcopy, SP/site/out/labcopy/index.html) in headless Edge over http,
// with the learner's lab zip.
// usage: node check_labcopy.js <lab zip> <scratch dir> [--csp]
// Serves SP/site/out as it is (the main page inside the publish skeleton, as SP/site/check_site.js does) and the zip
// at a test-only path (/__lab.zip) that is no part of the site; the zip is read where it lies and copied nowhere.
// For desktop 1280 and phone 400, starting each time from an empty store:
//   1. the first screen renders: the site's bar, the site note, the loader's title and drop zone, its six engine
//      chips (scripts, WebAssembly, zip, browser store, acorn, three.js) all fine, no sideways scroll;
//   2. the zip goes to the loader's start function (window.__cgStart, as a dropped file would) and the lab opens:
//      862 examples in the table of contents, 676 of them in the zip, the lessons the app loaded agree;
//   3. the live MuJoCo example b15_position_kp computes the numbers of the verified run and its 3D view is drawn;
//      moving a slider recomputes the output;
//   4. the saved class run of b08_free_fall shows its output and its recorded 3D scene, and the saved run of
//      b05_workspace its figure, which the loader serves from the zip as a blob: address; an example the classroom
//      could not run (b18_detector, a time-out) shows the self-study reference panel (#ssRef, from the zip's
//      ref/self-study.json) right under its output with the English run's output loaded, and an example with a
//      revised version (b20_tf_plot_host) keeps the link to it under its summary;
//   5. the download button opens the copy window, and without the downloads capability it has no save button;
//   6. the site's bar is back on top of the lab, its page list opens over the lab, and its site name leads back to
//      the main page;
//   7. opening the page again opens the kept zip by itself;
//   8. the same in the dark scheme (first screen and the reopened lab; the lab itself stays light by design).
// --csp serves the lab copy page with the Content-Security-Policy that R/lab/check_lab_page.js uses (no eval,
// inline scripts allowed): the loader must then take its inline path.
// Console errors fail the check, except a 404 for a saved figure's first address (see KNOWN below), which is
// counted and reported (the loader of artifact version 1796184070-ec31 no longer makes that request, so the count
// should be 0). LAB_BROWSER in the environment replaces the Edge path (another Chromium browser). Writes
// screenshots and report.json to the scratch dir; the last line is ALL CHECKS PASSED, or the failures with exit
// status 1.
const { spawn } = require('child_process');
const fs = require('fs');
const http = require('http');
const path = require('path');

const [zipArg, workArg] = process.argv.slice(2).filter((a) => !a.startsWith('--'));
if (!zipArg || !workArg) { console.error('usage: node check_labcopy.js <lab zip> <scratch dir> [--csp]'); process.exit(2); }
const zipFile = path.resolve(zipArg), work = path.resolve(workArg);
const OUT = path.join(__dirname, '..', 'site', 'out');
const PAGE = 'labcopy/index.html';
// The site note shows one list item per line of pages.json's site_note.
const NOTE_LINES = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'site', 'pages.json'), 'utf8'))
  .pages.find((p) => p.key === 'labcopy').site_note.lines.length;
if (!fs.existsSync(path.join(OUT, PAGE))) { console.error(`no ${PAGE} in ${OUT}; run SP/site/build_site.py`); process.exit(2); }
const csp = process.argv.includes('--csp') ? "default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
  + "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: blob:; connect-src 'self'" : null;
fs.mkdirSync(work, { recursive: true });

// The facts the lab must show, from the zip 강의코드실험실-사본-전체-2026-12-02.zip (api/lessons.json: 862 examples
// listed, 676 with code; the saved runs of b08 and b05; ref/self-study.json for b18) and the verified English run of
// b15 (R/en/04-mujoco-basics/outputs/b15_position_kp.txt). The 2026-11-25 zip had 259 and 184.
const EXAMPLES = 862, PRESENT = 676;
const SSREF = { path: '09-robot-vision/b18_detector.py' };
const REVISED = { path: '06-urdf/b20_tf_plot_host.py', to: '06-urdf/개정/b20_tf_plot_host.py' };
const LIVE = { path: '04-mujoco-basics/b15_position_kp.py', numbers: ['63.5', '30.9', '100.9', '49.3', '116.0', '57.6'] };
const SAVED = { path: '04-mujoco-basics/b08_free_fall.py', line: '간격 0.002초: 높이 차이 -9.810mm (예측 -9.810mm)' };
const SAVED_STATUS = '저장된 실행 결과 · 강사 PC 에서 받아 둔 것';
const FIGURE = { path: '03-kinematics/b05_workspace.py', line: '제한 없음: 손끝 거리 0.100 ~ 0.700m' };

const SKELETON = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>';
const mainHtml = Buffer.from(SKELETON + '\n' + fs.readFileSync(path.join(OUT, 'index.html'), 'utf8') + '\n</body></html>');
const TYPES = { '.html': 'text/html; charset=utf-8', '.json': 'application/json', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.gif': 'image/gif', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.wasm': 'application/wasm' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (p === '/favicon.ico') { res.writeHead(204); res.end(); return; }
  if (p === '/__lab.zip') { res.writeHead(200, { 'Content-Type': 'application/zip', 'Cache-Control': 'no-store' }); fs.createReadStream(zipFile).pipe(res); return; }
  if (p.endsWith('/')) p += 'index.html';
  if (p === '/index.html') { res.writeHead(200, { 'Content-Type': TYPES['.html'], 'Cache-Control': 'no-store' }); res.end(mainHtml); return; }
  const f = path.join(OUT, p);
  if (!f.startsWith(OUT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end('not found'); return; }
  const headers = { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' };
  if (csp && p === '/' + PAGE) headers['Content-Security-Policy'] = csp;
  res.writeHead(200, headers);
  res.end(fs.readFileSync(f));
});

const EDGE = process.env.LAB_BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function getJson(u) {
  return new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));
}

server.listen(0, '127.0.0.1', async () => {
  const origin = `http://127.0.0.1:${server.address().port}`;
  const port = 9300 + Math.floor(Math.random() * 500);
  const edge = spawn(EDGE, ['--headless=new', '--no-first-run', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${path.join(work, 'profile' + port)}`,
    '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', 'about:blank'], { stdio: 'ignore' });
  let ws = null;
  const fails = [], report = [];
  const ok = (cond, what) => { if (!cond) fails.push(what); return cond; };
  // Killing the launcher alone leaves the headless browser running with its profile locked: ask it to close first.
  const done = async (code) => {
    try { if (ws && ws.readyState === 1) { ws.send(JSON.stringify({ id: 1e9, method: 'Browser.close' })); await sleep(1000); } } catch (e) { /* gone */ }
    try { edge.kill(); } catch (e) { /* gone */ }
    server.close(); process.exit(code);
  };
  try {
    let targets;
    for (let i = 0; i < 80 && !targets; i++) { try { targets = await getJson(`http://127.0.0.1:${port}/json`); } catch { await sleep(250); } }
    ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
    await new Promise((r) => ws.addEventListener('open', r));
    let id = 0; const pending = new Map(), logs = [], known = [];
    // The lab writes a saved figure as <img src="api/out/...">; the loader then swaps the address for the zip's
    // image (blob:). When the browser has already asked the server for the first address, that request ends in a
    // 404, depending on timing (seen with --csp). The figure still shows. Such 404s under labcopy/api/ were the
    // loader's own behaviour up to artifact version 1795603939-3bf1: counted, not failed. Version 1796184070-ec31
    // catches the lab's innerHTML and hands the figure its blob: address first, so none should be counted now.
    const KNOWN = /^log: Failed to load resource: the server responded with a status of 404 \(Not Found\) http:\/\/127\.0\.0\.1:\d+\/labcopy\/api\/out\//;
    const note = (line) => (KNOWN.test(line) ? known : logs).push(line);
    ws.addEventListener('message', (e) => {
      const m = JSON.parse(e.data);
      if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
      else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') note('console: ' + m.params.args.map((a) => a.value || a.description).join(' '));
      else if (m.method === 'Runtime.exceptionThrown') note('exception: ' + (m.params.exceptionDetails.exception ? m.params.exceptionDetails.exception.description : m.params.exceptionDetails.text));
      else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') note('log: ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
    });
    const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
    const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); return r.result && r.result.result ? r.result.result.value : undefined; };
    const waitFor = async (expr, ms) => { for (let t = 0; t < ms; t += 250) { if (await ev(expr)) return true; await sleep(250); } return false; };
    const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(work, name + '.png'), Buffer.from(r.result.data, 'base64')); };
    const go = async (url) => { await send('Page.navigate', { url }); await waitFor('document.readyState === "complete"', 20000); await sleep(400); };
    const media = (dark) => send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }] });
    // Colors and contrast of a box on screen: a screenshot of its rectangle, read back in the page. The clip of a
    // screenshot is in page coordinates, so the scroll offset is added to the box's place in the window.
    const region = async (sel) => {
      const r = await ev(`(async () => { const e = document.querySelector(${JSON.stringify(sel)}); if (!e) return null; e.scrollIntoView({ block: 'center', behavior: 'instant' });
        await new Promise((res) => requestAnimationFrame(() => requestAnimationFrame(res)));
        const b = e.getBoundingClientRect(), vv = window.visualViewport, x = Math.max(0, b.left), y = Math.max(0, b.top);
        return { x: x + (vv ? vv.pageLeft : scrollX), y: y + (vv ? vv.pageTop : scrollY), w: Math.min(b.right, innerWidth) - x, h: Math.min(b.bottom, innerHeight) - y }; })()`);
      if (!r || r.w < 8 || r.h < 8) return { error: 'not on screen', r };
      await sleep(400);
      const png = (await send('Page.captureScreenshot', { format: 'png', clip: { x: r.x, y: r.y, width: r.w, height: r.h, scale: 1 } })).result.data;
      return ev(`(async () => { const img = new Image(); img.src = 'data:image/png;base64,${png}'; await img.decode();
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'); g.drawImage(img, 0, 0);
        const d = g.getImageData(0, 0, c.width, c.height).data; const colors = new Set(); let m = 0, q = 0, n = 0;
        for (let i = 0; i < d.length; i += 16) { const l = 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]; m += l; q += l * l; n++; colors.add(((d[i] >> 3) << 10) | ((d[i + 1] >> 3) << 5) | (d[i + 2] >> 3)); }
        m /= n; return { w: c.width, h: c.height, colors: colors.size, mean: +m.toFixed(1), sd: +Math.sqrt(Math.max(0, q / n - m * m)).toFixed(1) }; })()`);
    };
    const drawn = (px) => px && !px.error && px.colors >= 12 && px.sd >= 4;
    const lum = `(c) => { const m = (c || '').match(/\\d+(\\.\\d+)?/g) || [255, 255, 255]; return (0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]) / 255; }`;
    // inView: the bar is in the window as the page stands (no scrolling first); over: how far the page is taller
    // than the window (the lab's full-window layout must fit under the bar on a desktop).
    const barState = `(() => { const n = document.getElementById('site-nav'), de = document.documentElement; const r = n && n.getBoundingClientRect();
      return { nav: !!n, connected: !!n && n.isConnected, first: !!n && document.body.firstElementChild === n, top: r ? Math.round(r.top + scrollY) : null, h: r ? Math.round(r.height) : 0,
        inView: !!r && r.top >= 0 && r.bottom <= innerHeight, over: de.scrollHeight - innerHeight, barVar: de.style.getPropertyValue('--site-bar-h'),
        spans: !!r && Math.abs(r.left) < 1 && Math.abs(r.right - de.clientWidth) < 1, home: n && n.querySelector('.snav-home').getAttribute('href'),
        navLum: n ? (${lum})(getComputedStyle(n).backgroundColor) : null, scrollX: de.scrollWidth - innerWidth }; })()`;
    const gateState = `(() => { const chips = [...document.querySelectorAll('#cg-checks li')].map((li) => ({ k: li.dataset.k, s: li.dataset.s, t: li.textContent }));
      const de = document.documentElement, drop = document.getElementById('cg-drop'), note = document.querySelector('aside.snote');
      return { title: document.title, h1: (document.querySelector('.cg-gate h1') || {}).textContent, msg: (document.getElementById('cg-msg') || {}).textContent, chips,
        note: note ? note.querySelectorAll('li').length : 0, noteRight: note ? Math.round(note.getBoundingClientRect().right) : 0,
        drop: drop ? Math.round(drop.getBoundingClientRect().height) : 0, bodyClass: document.body.className, bodyLum: (${lum})(getComputedStyle(document.body).backgroundColor),
        vw: innerWidth, scrollX: de.scrollWidth - innerWidth }; })()`;
    const labState = `(() => { const a = window.__app; const toc = [...document.querySelectorAll('.toc a')];
      let listed = 0, present = 0; if (a && a.lessons) for (const L of a.lessons) for (const S of L.차시) for (const it of S.예제) { listed++; if (it.있음) present++; }
      const de = document.documentElement;
      return { app: !!a, item: a && a.item ? a.item.경로 : null, toc: toc.length, tocPresent: toc.filter((x) => !x.classList.contains('missing')).length, listed, present,
        status: (document.getElementById('status') || {}).textContent, out: (document.getElementById('out') || {}).textContent, pill: !!document.getElementById('cg-pill'),
        gate: !!document.getElementById('cg-gate'), note: !!document.querySelector('aside.snote'), htmlClass: de.className, scrollX: de.scrollWidth - innerWidth,
        header: (document.querySelector('.top') || {}).offsetHeight || 0,
        wide: [...document.querySelectorAll('body *')].filter((e) => e.getBoundingClientRect().right > de.clientWidth + 1 && !e.closest('pre, .toc, .lightbox')).slice(0, 4).map((e) => e.tagName + '.' + e.className) }; })()`;
    const startZip = `(() => { setTimeout(() => { fetch('/__lab.zip').then((r) => r.blob()).then((b) => window.__cgStart([new File([b], ${JSON.stringify(path.basename(zipFile))}, { type: 'application/zip' })])); }, 0); return typeof window.__cgStart; })()`;
    const liveReady = `(() => { const a = window.__app, s = document.getElementById('status'); return !!(a && a.result && a.item && a.item.경로 === ${JSON.stringify(LIVE.path)} && s && /MuJoCo WebAssembly/.test(s.textContent)); })()`;
    await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');

    for (const [name, w, mobile] of [['desktop', 1280, false], ['phone', 400, true]]) {
      const tag = name + (csp ? '-csp' : '');
      const row = { tag };
      await send('Emulation.setDeviceMetricsOverride', { width: w, height: mobile ? 860 : 900, deviceScaleFactor: 1, mobile });
      await media(false);
      await go(origin + '/index.html');
      await send('Storage.clearDataForOrigin', { origin, storageTypes: 'indexeddb,local_storage' });
      // 1. First screen
      logs.length = 0;
      await go(`${origin}/${PAGE}`);
      await waitFor(`document.querySelectorAll('#cg-checks li').length >= 6 && !!document.getElementById('cg-msg').textContent`, 30000);
      await sleep(500);
      const g = await ev(gateState), b0 = await ev(barState);
      row.gate = { ...g, bar: b0 };
      ok(g.title === '강의 코드 실험실 (사본)' && g.h1 === '강의 코드 실험실', `${tag}: first screen title ${g.title} / ${g.h1}`);
      ok(g.chips.length === 6 && g.chips.every((c) => c.s === 'ok'), `${tag}: engine chips ${JSON.stringify(g.chips)}`);
      ok(g.msg === 'zip 을 고르면 바로 열림', `${tag}: first screen message "${g.msg}"`);
      ok(g.bodyClass === 'cg-on' && g.drop > 200, `${tag}: body class ${g.bodyClass}, drop zone ${g.drop}px`);
      ok(g.note === NOTE_LINES && g.noteRight <= g.vw, `${tag}: site note ${g.note} lines (expected ${NOTE_LINES}), right edge ${g.noteRight}`);
      ok(b0.nav && b0.first && b0.top === 0 && b0.spans && b0.home === '../index.html', `${tag}: bar on the first screen ${JSON.stringify(b0)}`);
      ok(g.scrollX <= 0, `${tag}: first screen scrolls sideways by ${g.scrollX}px`);
      await shot(`${tag}-1-first-screen`);
      ok(logs.length === 0, `${tag}: console errors on the first screen: ${logs.join(' | ')}`);
      // 2. The zip goes in; the lab opens on its default example, the live b15.
      logs.length = 0;
      ok((await ev(startZip)) === 'function', `${tag}: the loader exposes no start function`);
      const opened = await waitFor(liveReady, 180000);
      ok(opened, `${tag}: the lab did not open on ${LIVE.path} (${JSON.stringify(await ev(labState))})`);
      await sleep(800);
      const l1 = await ev(labState), b1 = await ev(barState);
      row.lab = { ...l1, out: l1.out.slice(0, 400), bar: b1 };
      ok(l1.toc === EXAMPLES && l1.tocPresent === PRESENT && l1.listed === EXAMPLES && l1.present === PRESENT,
        `${tag}: examples: contents ${l1.toc} (${l1.tocPresent} present), lessons ${l1.listed} (${l1.present} present), wanted ${EXAMPLES} (${PRESENT})`);
      ok(!l1.gate && !l1.note && l1.pill && /\bcg-app\b/.test(l1.htmlClass), `${tag}: the lab did not replace the first screen (${JSON.stringify(l1)})`);
      ok(LIVE.numbers.every((n) => l1.out.includes(n)), `${tag}: b15 output lacks the verified numbers: ${l1.out.slice(0, 300)}`);
      ok(b1.connected && b1.first && b1.top === 0 && b1.h > 20 && b1.spans && b1.home === '../index.html', `${tag}: the bar is not back on top of the lab ${JSON.stringify(b1)}`);
      // On a desktop the lab fills the window under the bar (site.css): the bar stays in sight and the page itself
      // does not scroll (1px is the lab's own: its 45px header against the 44px it plans for). On a phone the lab is
      // one long page and the bar is at its top.
      if (!mobile) ok(b1.inView && b1.over <= 1 && b1.barVar === b1.h + 'px', `${tag}: the lab does not fit under the bar ${JSON.stringify(b1)}`);
      // The lab's header row wraps on a narrow screen (site.css) instead of stacking its breadcrumb letter by letter.
      ok(l1.header > 0 && l1.header < 160, `${tag}: the lab's header is ${l1.header}px tall`);
      const v1 = await region('#viewer');
      row.lab.viewer = v1;
      ok(drawn(v1), `${tag}: b15 3D view not drawn ${JSON.stringify(v1)}`);
      await ev(`(() => { document.querySelector('.main') && document.querySelector('.main').scrollTo(0, 0); window.scrollTo(0, 0); })()`); await sleep(300);
      await shot(`${tag}-2-lab-b15`);
      // 3. A slider recomputes the live example.
      const moved = await ev(`(async () => { const r = document.querySelector('#sliders input[type=range]'); if (!r) return { found: false };
        const before = document.getElementById('out').textContent; r.value = Number(r.value) === Number(r.max) ? r.min : r.max; r.dispatchEvent(new Event('input', { bubbles: true })); r.dispatchEvent(new Event('change', { bubbles: true }));
        for (let i = 0; i < 60; i++) { await new Promise((res) => setTimeout(res, 250)); if (document.getElementById('out').textContent !== before) break; }
        return { found: true, changed: document.getElementById('out').textContent !== before, status: document.getElementById('status').textContent }; })()`);
      row.slider = moved;
      ok(moved.found && moved.changed, `${tag}: moving a b15 slider did not recompute ${JSON.stringify(moved)}`);
      // 4. A saved class run: b08 shows the recorded output and 3D scene.
      await ev(`location.hash = ${JSON.stringify('#' + SAVED.path)}`);
      const savedReady = await waitFor(`(() => { const a = window.__app, s = document.getElementById('status'); return !!(a && a.result && a.item && a.item.경로 === ${JSON.stringify(SAVED.path)} && s && s.textContent === ${JSON.stringify(SAVED_STATUS)}); })()`, 60000);
      await sleep(800);
      const l2 = await ev(labState);
      row.saved = { item: l2.item, status: l2.status, out: l2.out.slice(0, 300) };
      ok(savedReady && l2.out.includes(SAVED.line), `${tag}: the saved run of ${SAVED.path} did not show (${l2.status}: ${l2.out.slice(0, 200)})`);
      const v2 = await region('#viewer');
      row.saved.viewer = v2;
      ok(drawn(v2), `${tag}: b08 recorded 3D scene not drawn ${JSON.stringify(v2)}`);
      await shot(`${tag}-3-lab-b08-saved-run`);
      // A saved run with a figure: the loader hands the zip's image to the page as a blob: address.
      await ev(`location.hash = ${JSON.stringify('#' + FIGURE.path)}`);
      const figReady = await waitFor(`(() => { const a = window.__app, s = document.getElementById('status'), i = document.querySelector('#gallery img');
        return !!(a && a.item && a.item.경로 === ${JSON.stringify(FIGURE.path)} && s && s.textContent === ${JSON.stringify(SAVED_STATUS)} && i && i.complete && i.naturalWidth > 0); })()`, 60000);
      const fig = await ev(`(() => { const i = document.querySelector('#gallery img'); const o = document.getElementById('out').textContent;
        return { img: !!i, src: i ? i.getAttribute('src').slice(0, 5) : null, w: i ? i.naturalWidth : 0, h: i ? i.naturalHeight : 0, out: o.slice(0, 120) }; })()`);
      row.figure = fig;
      ok(figReady && fig.src === 'blob:' && fig.w > 100 && fig.out.includes(FIGURE.line), `${tag}: the saved figure of ${FIGURE.path} did not show ${JSON.stringify(fig)}`);
      await ev(`document.querySelector('#gallery img').scrollIntoView({ block: 'center', behavior: 'instant' })`); await sleep(300);
      await shot(`${tag}-3b-lab-b05-figure`);
      // A run the classroom could not finish: the self-study reference panel sits right under the output card, and
      // its first entry (open) has the English run's output read from the zip.
      await ev(`location.hash = ${JSON.stringify('#' + SSREF.path)}`);
      const ssReady = await waitFor(`(() => { const a = window.__app, p = document.getElementById('ssRef'), pre = p && p.querySelector('details[open] pre');
        return !!(a && a.item && a.item.경로 === ${JSON.stringify(SSREF.path)} && pre && pre.textContent.length > 20 && !/^(불러오는 중|읽지 못함)/.test(pre.textContent)); })()`, 60000);
      const ss = await ev(`(() => { const p = document.getElementById('ssRef'); if (!p) return { panel: false };
        const out = document.querySelector('.card[data-card="out"]'), pre = p.querySelector('details[open] pre');
        return { panel: true, afterOut: !!out && out.nextElementSibling === p, tag: (p.querySelector('.ss-tag') || {}).textContent, text: pre ? pre.textContent.slice(0, 80) : '' }; })()`);
      row.selfStudy = ss;
      ok(ssReady && ss.afterOut, `${tag}: the self-study panel of ${SSREF.path} ${JSON.stringify(ss)}`);
      await ev(`document.getElementById('ssRef') && document.getElementById('ssRef').scrollIntoView({ block: 'center', behavior: 'instant' })`); await sleep(300);
      await shot(`${tag}-3c-lab-self-study-panel`);
      // An example with a revised version keeps the link to it under its summary (the loader rewrites the summary's
      // text only). b20_tf_plot_host failed in the classroom, so it has its own self-study panel too.
      await ev(`location.hash = ${JSON.stringify('#' + REVISED.path)}`);
      const revReady = await waitFor(`(() => { const a = window.__app, s = document.getElementById('status'), l = document.querySelector('#summary .revnote a');
        return !!(a && a.result && a.item && a.item.경로 === ${JSON.stringify(REVISED.path)} && s && s.textContent === ${JSON.stringify(SAVED_STATUS)} && l); })()`, 60000);
      const rev = await ev(`(() => { const l = document.querySelector('#summary .revnote a'); return { link: !!l, href: l ? l.getAttribute('href') : null, panel: !!document.getElementById('ssRef') }; })()`);
      row.revised = rev;
      ok(revReady && rev.href === '#' + REVISED.to, `${tag}: the revised-version link of ${REVISED.path} ${JSON.stringify(rev)}`);
      await ev(`location.hash = ${JSON.stringify('#' + SAVED.path)}`);
      await waitFor(`(() => { const a = window.__app; return !!(a && a.result && a.item && a.item.경로 === ${JSON.stringify(SAVED.path)}); })()`, 60000);
      await sleep(500);
      // b08 ran in the classroom: no self-study panel there.
      ok(await waitFor(`!document.getElementById('ssRef')`, 3000), `${tag}: the self-study panel stayed on ${SAVED.path}, which ran in the classroom`);
      // 5. Download: the copy window, without the save button (no downloads capability here).
      const dl = await ev(`(async () => { document.getElementById('btnDownload').click();
        for (let i = 0; i < 40 && !document.getElementById('cg-modal'); i++) await new Promise((r) => setTimeout(r, 100));
        const m = document.getElementById('cg-modal'); if (!m) return { modal: false };
        const vis = (e) => !!e && !e.hidden && e.getBoundingClientRect().width > 0;
        return { modal: true, title: m.querySelector('h2').textContent, file: m.querySelector('.cg-fname').textContent, copy: vis(m.querySelector('[data-a=copy]')),
          save: vis(m.querySelector('[data-a=save]')), code: m.querySelector('textarea').value.length }; })()`);
      row.download = dl;
      ok(dl.modal && dl.title === '코드 저장' && dl.copy && !dl.save && dl.code > 100 && /^b08_free_fall/.test(dl.file), `${tag}: download window ${JSON.stringify(dl)}`);
      await shot(`${tag}-4-copy-window`);
      await ev(`(() => { const b = document.querySelector('#cg-modal [data-a=close]'); if (b) b.click(); return !document.getElementById('cg-modal'); })()`);
      // 6. The bar over the lab: the page list opens and closes, the site name leads back.
      // The bar is at the top of the page (it does not stick), so the reader scrolls up to it first.
      const list = await ev(`(async () => { window.scrollTo(0, 0); await new Promise((r) => setTimeout(r, 200));
        const s = document.querySelector('#site-nav summary'); s.click(); await new Promise((r) => setTimeout(r, 300));
        const p = document.querySelector('#site-nav .snav-panel'), r = p.getBoundingClientRect(), at = document.elementFromPoint(Math.min(r.left + 30, innerWidth - 5), r.top + 20);
        return { open: document.querySelector('#site-nav details').open, h: Math.round(r.height), links: p.querySelectorAll('a').length, onTop: !!at && !!at.closest('#site-nav') }; })()`);
      row.pageList = list;
      ok(list.open && list.h > 50 && list.links >= 14 && list.onTop, `${tag}: the page list over the lab ${JSON.stringify(list)}`);
      await shot(`${tag}-5-page-list-over-lab`);
      await ev(`document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))`);
      ok(!(await ev(`document.querySelector('#site-nav details').open`)), `${tag}: Escape does not close the page list over the lab`);
      ok(logs.length === 0, `${tag}: console errors in the lab: ${logs.join(' | ')}`);
      await ev(`document.querySelector('#site-nav .snav-home').click()`);
      const back = await waitFor(`location.pathname === '/index.html' && document.readyState === 'complete' && !!document.getElementById('site-pages')`, 20000);
      ok(back, `${tag}: the site name did not lead back to the main page (${await ev('location.pathname')})`);
      // 7. Opening the page again opens the kept zip by itself.
      logs.length = 0;
      await go(`${origin}/${PAGE}`);
      const again = await waitFor(liveReady, 180000);
      await sleep(600);
      const l3 = await ev(labState), b3 = await ev(barState);
      row.reopened = { item: l3.item, toc: l3.toc, tocPresent: l3.tocPresent, status: l3.status, bar: b3, scrollX: l3.scrollX, wide: l3.wide };
      ok(again && l3.toc === EXAMPLES && l3.tocPresent === PRESENT, `${tag}: opening the page again did not open the kept zip (${JSON.stringify(row.reopened)})`);
      ok(b3.first && b3.top === 0 && (mobile || (b3.inView && b3.over <= 1)), `${tag}: the bar after reopening ${JSON.stringify(b3)}`);
      ok(logs.length === 0, `${tag}: console errors when reopening: ${logs.join(' | ')}`);
      await shot(`${tag}-6-reopened`);
      // 8. Dark scheme: the reopened lab (it stays light; the bar follows the scheme), then the first screen.
      await media(true);
      logs.length = 0;
      await go(`${origin}/${PAGE}`);
      await waitFor(liveReady, 180000);
      await sleep(600);
      const b4 = await ev(barState), l4 = await ev(`(${lum})(getComputedStyle(document.body).backgroundColor)`);
      row.dark = { navLum: b4.navLum, labBodyLum: l4 };
      ok(b4.first && b4.navLum < 0.3 && (mobile || b4.inView), `${tag}: dark: the bar over the lab ${JSON.stringify(b4)}`);
      await shot(`${tag}-7-dark-lab`);
      await send('Storage.clearDataForOrigin', { origin, storageTypes: 'indexeddb' });
      await go(`${origin}/${PAGE}`);
      await waitFor(`document.querySelectorAll('#cg-checks li').length >= 6 && !!document.getElementById('cg-msg').textContent`, 30000);
      await sleep(500);
      const g5 = await ev(gateState), b5 = await ev(barState);
      row.dark.gate = { bodyLum: g5.bodyLum, navLum: b5.navLum, chips: g5.chips.map((c) => c.s), scrollX: g5.scrollX };
      ok(g5.bodyLum < 0.3 && b5.navLum < 0.3 && g5.scrollX <= 0 && g5.chips.every((c) => c.s === 'ok'), `${tag}: dark first screen ${JSON.stringify(row.dark.gate)}`);
      ok(logs.length === 0, `${tag}: console errors in the dark scheme: ${logs.join(' | ')}`);
      await shot(`${tag}-8-dark-first-screen`);
      await media(false);
      report.push(row);
      console.log(`${tag}: lab ${l1.tocPresent}/${l1.toc} examples, b15 ${v1.colors} colors, b08 ${v2.colors} colors, reopened ${again}, failures so far ${fails.length}`);
    }
    if (known.length) console.log(`known loader 404s for figure addresses (not failures): ${known.length}`);
    fs.writeFileSync(path.join(work, 'report.json'), JSON.stringify({ csp: !!csp, fails, known, report }, null, 1));
    if (fails.length) { console.log(fails.join('\n')); console.log(`${fails.length} failures`); await done(1); return; }
    console.log('ALL CHECKS PASSED');
    await done(0);
  } catch (e) { console.error(e); await done(1); }
});
