// Check the notebook pages in headless Edge through the DevTools protocol.
//
//   node check_notebooks.js <empty scratch dir> [--no-run | --run-only]
//
// Serves out/ at http://127.0.0.1:<port>/<key>/index.html (port 11950 to 11999; the pictures beside the page in
// nb-img/, and /editor.js = SP/site/out/editor.js, so the page's ../editor.js resolves as it does in the site) and
// drives Edge (debugging port 11900 to 11949; the ports of this stage, apart from the site's checkers).
//   1. every page at 1280 and 400 px, light and dark: no console error, no sideways scroll, no broken picture, the
//      run bars shown, nothing loaded from outside but the page's own files and Google Fonts before a click;
//      screenshots of the page tops and of a notebook with outputs;
//   2. the contents list: a click lands on the notebook's heading (desktop), and closes the list (phone);
//   3. unless --no-run: 「처음부터 모두 실행」 on 2026-09-08 (input() cells) and on 2026-10-07 (NumPy, Matplotlib),
//      with Pyodide from jsDelivr, to the end; a cell changed with 「고치기」, run, and set back with 「원래대로」
//      (the site's editor attaches); 「멈추기」 during the long notebook 2026-09-22.
// Writes report.json and the screenshots into the scratch dir; exits 1 on any failure. Last line: ALL CHECKS PASSED.
'use strict';
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const HERE = __dirname;
const OUT = path.join(HERE, 'out');
const EDITOR = path.join(HERE, '..', '..', 'site', 'out', 'editor.js');
const KEYS = ['notebooks', 'notebooks1', 'notebooks2', 'notebooks3', 'notebooks4', 'notebooks5'];
const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const args = process.argv.slice(2);
const scratch = args.find((a) => !a.startsWith('--'));
if (!scratch) { console.error('usage: node check_notebooks.js <empty scratch dir> [--no-run]'); process.exit(2); }
const outDir = path.resolve(scratch);
fs.mkdirSync(outDir, { recursive: true });
const noRun = args.includes('--no-run');
const runOnly = args.includes('--run-only'); // skip steps 1 and 2 (for work on the runner)
const failures = [];
const report = { pages: [], toc: [], runs: [], edit: null, stop: null };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function fail(what) { failures.push(what); console.log('FAIL: ' + what); }

const TYPES = { '.html': 'text/html; charset=utf-8', '.png': 'image/png', '.js': 'text/javascript; charset=utf-8' };
function serve(req, res) {
  const url = decodeURIComponent(req.url.split('?')[0].split('#')[0]);
  let file = null;
  let m;
  if (url === '/favicon.ico') { res.writeHead(204); res.end(); return; } // the artifact viewer serves none either
  if (url === '/editor.js') file = EDITOR;
  else if ((m = url.match(/^\/(notebooks\d?)\/(?:index\.html)?$/))) file = path.join(OUT, m[1] + '.html');
  else if ((m = url.match(/^\/notebooks\d?\/nb-img\/([\w.-]+\.png)$/))) file = path.join(OUT, 'nb-img', m[1]);
  if (!file || !fs.existsSync(file)) { res.writeHead(404); res.end('not found'); return; }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
  fs.createReadStream(file).pipe(res);
}
function listen(port) {
  return new Promise((resolve, reject) => {
    const server = http.createServer(serve);
    server.once('error', reject);
    server.listen(port, '127.0.0.1', () => resolve(server));
  });
}
function getJson(u) {
  return new Promise((res, rej) => http.get(u, (r) => {
    let d = '';
    r.on('data', (c) => (d += c));
    r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } });
  }).on('error', rej));
}

(async () => {
  let server = null;
  let webPort = 0;
  for (let p = 11950; p <= 11999 && !server; p++) {
    try { server = await listen(p); webPort = p; } catch (e) { /* taken */ }
  }
  if (!server) { console.error('no free port in 11950..11999'); process.exit(2); }
  const cdpPort = 11900 + Math.floor(Math.random() * 50);
  const profile = path.join(outDir, 'profile' + cdpPort);
  const edge = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--hide-scrollbars', `--remote-debugging-port=${cdpPort}`, `--user-data-dir=${profile}`, 'about:blank'],
  { stdio: 'ignore' });
  let targets;
  for (let i = 0; i < 80 && !targets; i++) {
    try { targets = await getJson(`http://127.0.0.1:${cdpPort}/json`); } catch (e) { await sleep(250); }
  }
  const target = targets.find((t) => t.type === 'page');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0;
  const pending = new Map();
  const logs = [];
  const requests = [];
  ws.addEventListener('message', (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; }
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') {
      logs.push('console: ' + m.params.args.map((a) => a.value || a.description).join(' '));
    } else if (m.method === 'Runtime.exceptionThrown') {
      const d = m.params.exceptionDetails;
      logs.push('exception: ' + (d.exception ? d.exception.description : d.text));
    } else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') {
      logs.push('log: ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
    } else if (m.method === 'Network.requestWillBeSent') {
      requests.push(m.params.request.url);
    }
  });
  const send = (method, params = {}) => new Promise((r) => {
    const i = ++id;
    pending.set(i, r);
    ws.send(JSON.stringify({ id: i, method, params }));
  });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) throw new Error('evaluate: ' + JSON.stringify(r.result.exceptionDetails).slice(0, 400));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  const shot = async (name) => {
    const s = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(outDir, name + '.png'), Buffer.from(s.result.data, 'base64'));
  };
  const base = `http://127.0.0.1:${webPort}/`;
  async function open(key, width, dark) {
    await send('Emulation.setDeviceMetricsOverride', { width, height: width > 600 ? 900 : 860, deviceScaleFactor: 1, mobile: width <= 600 });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
    logs.length = 0;
    requests.length = 0;
    await send('Page.navigate', { url: base + key + '/index.html' });
    for (let i = 0; i < 60; i++) {
      if (await ev('document.readyState === "complete"')) break;
      await sleep(250);
    }
    await sleep(900);
  }
  await send('Runtime.enable');
  await send('Log.enable');
  await send('Page.enable');
  await send('Network.enable');

  // 1. layout, outside requests, console errors
  const LAYOUT = `(async () => {
    const de = document.documentElement;
    document.querySelectorAll('img[loading="lazy"]').forEach((i) => { i.loading = 'eager'; });
    await Promise.all([...document.images].map((i) => i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; })));
    const wide = [...document.querySelectorAll('main *')].filter((e) => {
      const r = e.getBoundingClientRect();
      return r.width && r.right > de.clientWidth + 1 && !e.closest('pre,.tbl,textarea,.cm-pane');
    }).slice(0, 5).map((e) => e.tagName + '.' + e.className + ':' + Math.round(e.getBoundingClientRect().right));
    return { scrollW: de.scrollWidth, clientW: de.clientWidth, wide,
      sections: document.querySelectorAll('section.nb').length,
      code: document.querySelectorAll('.cell.code').length, md: document.querySelectorAll('.cell.md').length,
      bars: document.querySelectorAll('.nbrun:not([hidden])').length, barsAll: document.querySelectorAll('.nbrun').length,
      imgs: document.images.length, badImgs: [...document.images].filter((i) => i.naturalWidth === 0).length,
      tools: document.querySelectorAll('.ctools').length,
      bg: getComputedStyle(document.body).backgroundColor, ink: getComputedStyle(document.body).color };
  })()`;
  for (const [mode, width] of runOnly ? [] : [['desktop', 1280], ['phone', 400]]) {
    for (const dark of [false, true]) {
      for (const key of KEYS) {
        await open(key, width, dark);
        const r = await ev(LAYOUT);
        const outside = requests.filter((u) => !u.startsWith(base) && !/^https:\/\/fonts\.(googleapis|gstatic)\.com\//.test(u) && !u.startsWith('data:'));
        const tag = `${key} ${mode}${dark ? ' dark' : ''}`;
        report.pages.push({ tag, ...r, outside, logs: [...logs] });
        if (r.scrollW > r.clientW) fail(`${tag}: sideways scroll ${r.scrollW} > ${r.clientW}`);
        if (r.wide.length) fail(`${tag}: wide elements ${r.wide.join(', ')}`);
        if (r.badImgs) fail(`${tag}: ${r.badImgs} broken pictures`);
        if (r.bars !== r.barsAll) fail(`${tag}: run bars still hidden`);
        if (r.tools) fail(`${tag}: cell tools made before a click`);
        if (outside.length) fail(`${tag}: loaded before a click: ${outside.slice(0, 3).join(', ')}`);
        if (logs.length) fail(`${tag}: console: ${logs.slice(0, 3).join(' | ')}`);
        if (key !== 'notebooks' && !r.sections) fail(`${tag}: no notebook`);
        const sfx = `${mode}${dark ? '_dark' : ''}`;
        if (key === 'notebooks' || key === 'notebooks1') await shot(`${key}_${sfx}_top`);
        if (key === 'notebooks2') {
          await ev('document.getElementById("nb-2026-09-23-c28").scrollIntoView({block:"start"})');
          await sleep(500);
          await shot(`notebooks2_${sfx}_figure`);
        }
        if (key === 'notebooks1') {
          await ev('document.getElementById("nb-2026-09-08").scrollIntoView({block:"start"})');
          await sleep(400);
          await shot(`notebooks1_${sfx}_0908`);
        }
        if (key === 'notebooks5') {
          await ev('document.querySelector(".mdb details") && (document.querySelector(".mdb details").open = true, document.querySelector(".mdb details").scrollIntoView({block:"center"}))');
          await sleep(400);
          await shot(`notebooks5_${sfx}_details`);
        }
      }
    }
  }
  console.log(`layout: ${report.pages.length} page loads`);

  // 2. the contents list
  for (const [mode, width] of runOnly ? [] : [['desktop', 1280], ['phone', 400]]) {
    await open('notebooks1', width, false);
    const r = await ev(`(async () => {
      const det = document.getElementById('toc-details');
      if (det && !det.open) det.open = true;
      const a = document.querySelector('.toc a[href="#nb-2026-09-14"]');
      if (!a) return { missing: true };
      a.click();
      await new Promise((res) => setTimeout(res, 1500));
      const h = document.getElementById('nb-2026-09-14');
      return { top: Math.round(h.getBoundingClientRect().top), hash: location.hash, open: det ? det.open : null };
    })()`);
    report.toc.push({ mode, ...r });
    if (r.missing) fail(`toc ${mode}: no link to nb-2026-09-14`);
    else if (r.top < -2 || r.top > 160) fail(`toc ${mode}: heading lands at ${r.top}`);
    if (mode === 'phone' && r.open) fail('toc phone: the list stays open after a click');
    await shot(`toc_${mode}`);
  }

  if (!noRun) {
    // 3. run two notebooks from the start to the end
    const RUN = (stem) => `(async () => {
      const sec = document.getElementById('nb-${stem}').closest('section.nb');
      sec.scrollIntoView({block:'start'});
      sec.querySelector('[data-act="all"]').click();
      const t0 = Date.now();
      while (Date.now() - t0 < 600000) {
        const st = sec.getAttribute('data-state');
        if (st === 'done' || st === 'failed' || st === 'stopped') break;
        await new Promise((r) => setTimeout(r, 1000));
      }
      const cells = [...sec.querySelectorAll('.cell.code')];
      const norm = (s) => (s || '').replace(/\\s+/g, ' ').trim();
      const same = cells.filter((c) => {
        const live = c.querySelector('.live-body');
        const saved = c.querySelector('.couts');
        return live && norm(live.innerText) === norm(saved ? saved.innerText : '');
      }).length;
      const runs = {};
      cells.forEach((c) => { const k = c.getAttribute('data-run') || 'none'; runs[k] = (runs[k] || 0) + 1; });
      const errors = cells.filter((c) => c.getAttribute('data-run') === 'error').map((c) => c.id + ': ' + norm((c.querySelector('.live-body .err') || {}).innerText || '').slice(-160));
      return { state: sec.getAttribute('data-state'), status: sec.querySelector('.nbrun .st').textContent, seconds: Math.round((Date.now() - t0) / 1000),
        cells: cells.length, runs, same, errors, figs: sec.querySelectorAll('.live img.fig').length,
        tables: sec.querySelectorAll('.live .tbl.df').length, answers: sec.querySelectorAll('textarea.answers').length };
    })()`;
    await open('notebooks1', 1280, false);
    const r1 = await ev(RUN('2026-09-08'));
    report.runs.push({ stem: '2026-09-08', ...r1, logs: [...logs] });
    console.log('run 2026-09-08: ' + JSON.stringify(r1).slice(0, 600));
    if (r1.state !== 'done') fail(`run 2026-09-08: state ${r1.state}: ${r1.status}`);
    if (!r1.answers) fail('run 2026-09-08: no answer boxes for input()');
    await ev('(() => { const b = document.querySelector("textarea.answers"); if (b) b.closest(".cell").scrollIntoView({block:"start"}); })()');
    await sleep(500);
    await shot('run_0908_input');
    if (logs.length) fail('run 2026-09-08: console: ' + logs.slice(0, 3).join(' | '));

    await open('notebooks2', 1280, false);
    const r2 = await ev(RUN('2026-10-07'));
    report.runs.push({ stem: '2026-10-07', ...r2, logs: [...logs] });
    console.log('run 2026-10-07: ' + JSON.stringify(r2).slice(0, 600));
    if (r2.state !== 'done') fail(`run 2026-10-07: state ${r2.state}: ${r2.status}`);
    if (!r2.figs) fail('run 2026-10-07: no Matplotlib picture');
    await ev('(() => { const f = document.querySelector(".live img.fig"); if (f) f.scrollIntoView({block:"center"}); })()');
    await sleep(500);
    await shot('run_1007_figure');

    // 4. edit a cell, run it, set it back (the site's editor attaches to the box)
    const r3 = await ev(`(async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const sec = document.getElementById('nb-2026-10-07').closest('section.nb');
      const cell = sec.querySelector('.cell.code');
      cell.querySelector('[data-act="edit"]').click();
      const box = cell.querySelector('textarea.src-edit');
      let editor = false;
      for (let i = 0; i < 40 && !editor; i++) { await wait(250); editor = !!cell.querySelector('.cm-tools'); }
      box.value = 'print(6 * 7)';
      box.dispatchEvent(new Event('input', { bubbles: true }));
      cell.querySelector('[data-act="run"]').click();
      for (let i = 0; i < 120; i++) { await wait(250); const s = cell.getAttribute('data-run'); if (s === 'ok' || s === 'error') break; }
      const live = cell.querySelector('.live-body').innerText;
      const run = cell.getAttribute('data-run');
      cell.querySelector('.reset-btn').click();
      await wait(300);
      return { editor, run, live, restored: box.value === box.defaultValue, liveHidden: cell.querySelector('.live').hidden,
        openButton: !!cell.querySelector('.cm-tools .cm-edit') };
    })()`);
    report.edit = r3;
    console.log('edit: ' + JSON.stringify(r3));
    if (!r3.editor) fail('edit: the site editor did not attach');
    if (r3.run !== 'ok' || !/42/.test(r3.live)) fail('edit: the changed cell did not print 42');
    if (!r3.restored || !r3.liveHidden) fail('edit: 원래대로 did not restore the cell');
    await shot('edit_after');

    // 5. stop during a long notebook
    const r4 = await ev(`(async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const sec = document.getElementById('nb-2026-09-22').closest('section.nb');
      sec.querySelector('[data-act="all"]').click();
      for (let i = 0; i < 240; i++) { await wait(250); if (sec.getAttribute('data-state') === 'running') break; }
      await wait(3000);
      sec.querySelector('[data-act="stop"]').click();
      await wait(500);
      const other = document.getElementById('nb-2026-10-07').closest('section.nb');
      return { state: sec.getAttribute('data-state'), status: sec.querySelector('.nbrun .st').textContent,
        allEnabled: !sec.querySelector('[data-act="all"]').disabled, otherTools: [...other.querySelectorAll('.ctools')].filter((t) => !t.hidden).length };
    })()`);
    report.stop = r4;
    console.log('stop: ' + JSON.stringify(r4));
    if (r4.state !== 'stopped' || !r4.allEnabled) fail('stop: the notebook did not stop');
    if (logs.length) fail('runs on notebooks2: console: ' + logs.slice(0, 3).join(' | '));
  }

  fs.writeFileSync(path.join(outDir, 'report.json'), JSON.stringify({ failures, ...report }, null, 1));
  ws.close();
  edge.kill();
  server.close();
  await sleep(500);
  if (failures.length) { console.log(`${failures.length} FAILURES`); process.exit(1); }
  console.log('ALL CHECKS PASSED');
})().catch((e) => { console.error(e); process.exit(1); });
