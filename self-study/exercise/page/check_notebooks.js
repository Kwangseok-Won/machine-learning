// Check the notebook pages in a headless browser through the DevTools protocol.
//
//   node check_notebooks.js <empty scratch dir> [--no-run | --run-only]
//   node check_notebooks.js <empty scratch dir> --all [--keys=notebooks1,notebooks3]
//
// The browser is Edge, or the program that BROWSER_EXE names. Serves out/ at http://127.0.0.1:<port>/<key>/index.html
// (a free port of 11950 to 11999; the pictures beside the page in nb-img/, and /editor.js = SP/site/out/editor.js, so
// the page's ../editor.js resolves as it does in the site) and drives the browser (debugging port 11900 to 11949; the
// ports of this checker, apart from the site's).
//   1. every page at 1280 and 400 px, light and dark: no console error, no sideways scroll, no broken picture, the
//      run bars shown, nothing loaded from outside but the page's own files and Google Fonts before a click;
//      screenshots of the page tops and of a notebook with outputs;
//   2. the contents list: a click lands on the notebook's heading (desktop), and closes the list (phone);
//   3. unless --no-run, the runner with Pyodide from jsDelivr:
//      - 「처음부터 모두 실행」 on 2026-09-08 (input() cells) and on 2026-10-07 (NumPy, Matplotlib), to the end;
//      - a cell changed with 「고치기」 (the site's editor attaches), run with Shift+Enter, set back with 「원래대로」;
//      - a new state is a new interpreter: import this prints in a second notebook too, and the first one's tools go;
//      - what the page says is true: the status line after one cell; a recorded reason only under a cell whose output
//        differs from a saved one; 「원래대로」 stays on a changed cell when another notebook is prepared; a cell that
//        ends the interpreter ends the notebook's state;
//      - input() without an answer left asks under the cell; an endless print loop leaves the page usable and stops;
//      - 「멈추기」 while a new state loads and during the long notebook 2026-09-22;
//      - under a content security policy that allows what the runner needs it runs, under one that keeps Pyodide out
//        the status line says so at once; so it does when Pyodide's WebAssembly file is missing or breaks off.
// --all runs every notebook of the pages from start to end instead and writes all-<key>.json (every cell's saved and
// live output) for record_browser.py. About 15 minutes; split it with --keys to run parts side by side.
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
if (!scratch) { console.error('usage: node check_notebooks.js <empty scratch dir> [--no-run | --run-only | --all]'); process.exit(2); }
const outDir = path.resolve(scratch);
fs.mkdirSync(outDir, { recursive: true });
const noRun = args.includes('--no-run');
const runOnly = args.includes('--run-only'); // skip steps 1 and 2 (for work on the runner)
const everything = args.includes('--all');
const only = (args.find((a) => a.startsWith('--keys=')) || '').slice(7).split(',').filter(Boolean);
const failures = [];
const report = { browser: '', pages: [], toc: [], runs: {} };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function fail(what) { failures.push(what); console.log('FAIL: ' + what); }
function expect(ok, what) { if (!ok) fail(what); }

// What the runner needs from a viewer: scripts and requests to Pyodide's folder, WebAssembly, a worker from a blob.
const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/';
const POLICY = {
  allows: `default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' ${PYODIDE}; connect-src 'self' ${PYODIDE}; `
    + "worker-src blob:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:",
  blocks: "default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://cdn.jsdelivr.net/npm/; connect-src 'self'; "
    + "worker-src blob:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:"
};
const TYPES = { '.html': 'text/html; charset=utf-8', '.png': 'image/png', '.js': 'text/javascript; charset=utf-8' };
const FULL = (fs.readFileSync(path.join(OUT, 'notebooks1.html'), 'utf8').match(/https:\/\/cdn\.jsdelivr\.net\/pyodide\/v[\d.]+\/full\//) || [])[0];
// ?wasm=missing or ?wasm=cut: the page takes Pyodide from /pyodide/<how>/ of this server, which sends every file on to
// jsDelivr but the WebAssembly file.
function servePyodide(how, name, res) {
  if (name !== 'pyodide.asm.wasm') { res.writeHead(302, { Location: FULL + name }); res.end(); return; }
  if (how === 'missing') { res.writeHead(404); res.end('not found'); return; }
  res.writeHead(200, { 'Content-Type': 'application/wasm', 'Content-Length': 9000000 });
  res.write(Buffer.from([0, 97, 115, 109, 1, 0, 0, 0])); // the first eight bytes of any module
  setTimeout(() => res.destroy(), 200);
}
function serve(req, res) {
  const url = decodeURIComponent(req.url.split('?')[0].split('#')[0]);
  const policy = POLICY[(req.url.match(/\?policy=(\w+)/) || [])[1]];
  const wasm = (req.url.match(/\?wasm=(\w+)/) || [])[1];
  let file = null;
  let m;
  if ((m = url.match(/^\/pyodide\/(\w+)\/([\w.-]+)$/))) { servePyodide(m[1], m[2], res); return; }
  if (url === '/favicon.ico') { res.writeHead(204); res.end(); return; } // the artifact viewer serves none either
  if (url === '/editor.js') file = EDITOR;
  else if ((m = url.match(/^\/(notebooks\d?)\/(?:index\.html)?$/))) file = path.join(OUT, m[1] + '.html');
  else if ((m = url.match(/^\/notebooks\d?\/nb-img\/([\w.-]+\.png)$/))) file = path.join(OUT, 'nb-img', m[1]);
  if (!file || !fs.existsSync(file)) { res.writeHead(404); res.end('not found'); return; }
  const headers = { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' };
  if (policy) headers['Content-Security-Policy'] = policy;
  res.writeHead(200, headers);
  if (wasm) { res.end(fs.readFileSync(file, 'utf8').split(FULL).join(`http://${req.headers.host}/pyodide/${wasm}/`)); return; }
  fs.createReadStream(file).pipe(res);
}
function listen(port, handler) {
  return new Promise((resolve, reject) => {
    const server = http.createServer(handler);
    server.once('error', reject);
    server.listen(port, '127.0.0.1', () => resolve(server));
  });
}
async function freePort(first, last, handler) {
  const from = first + Math.floor(Math.random() * (last - first + 1));
  for (let i = 0; i <= last - first; i++) {
    const port = first + ((from - first + i) % (last - first + 1));
    try {
      const server = await listen(port, handler || (() => {}));
      if (handler) return { port, server };
      await new Promise((r) => server.close(r));
      return { port };
    } catch (e) { /* taken */ }
  }
  console.error(`no free port in ${first}..${last}`);
  process.exit(2);
}
function getJson(u) {
  return new Promise((res, rej) => http.get(u, (r) => {
    let d = '';
    r.on('data', (c) => (d += c));
    r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } });
  }).on('error', rej));
}

// ---- functions that run in the page
const IN_PAGE = `(() => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const section = (stem) => document.getElementById('nb-' + stem).closest('section.nb');
  const cells = (stem) => [...section(stem).querySelectorAll('.cell.code')];
  const cell = (stem, i) => document.getElementById('nb-' + stem + '-c' + i);
  const state = (stem) => section(stem).getAttribute('data-state');
  const status = (stem) => section(stem).querySelector('.nbrun .st').textContent;
  const press = (stem, act) => section(stem).querySelector('.nbrun [data-act="' + act + '"]').click();
  const until = async (test, ms) => { const t0 = Date.now(); while (!test()) { if (Date.now() - t0 > ms) return false; await wait(50); } return true; };
  const ended = (c) => ['ok', 'error', 'stopped', 'skipped'].includes(c.getAttribute('data-run'));
  const live = (c) => c.querySelector('.live-body').textContent;
  const shown = (e) => !!e && e.getClientRects().length > 0; // also when an element around it is hidden
  const write = (c, code) => {
    if (!c.querySelector('textarea.src-edit')) c.querySelector('[data-act="edit"]').click();
    const box = c.querySelector('textarea.src-edit');
    box.value = code;
    box.dispatchEvent(new Event('input', { bubbles: true }));
    return box;
  };
  const run = async (c, ms) => { c.removeAttribute('data-run'); c.querySelector('.ctools .run').click(); return until(() => ended(c), ms || 60000); };
  const prepare = async (stem, ms) => { press(stem, 'prepare'); return until(() => ['ready', 'failed'].includes(state(stem)), ms || 120000); };
  // The outputs of a cell as a list of parts, folded text joined to the text before the fold.
  const parts = (root) => {
    const out = [];
    const walk = (e) => {
      if (e.matches('details.fold')) { out[out.length - 1].text += '\\n' + e.querySelector('pre').textContent; return; }
      if (e.matches('pre')) { out.push({ kind: e.classList.contains('err') ? 'error' : e.classList.contains('stderr') ? 'stderr' : 'text', text: e.textContent }); return; }
      if (e.matches('.orow')) {
        const n = out.length;
        [...e.querySelector('.ob').children].forEach(walk);
        if (out.length > n) out[n].out = true;
        return;
      }
      if (e.matches('.tbl')) { out.push({ kind: 'table', text: [...e.querySelectorAll('tr')].map((r) => [...r.children].map((c) => c.textContent).join('|')).join('\\n') }); return; }
      if (e.matches('img')) { out.push({ kind: 'picture', text: '' }); return; }
      if (e.matches('p.note')) { out.push({ kind: 'note', text: e.textContent }); return; }
      [...e.children].forEach(walk);
    };
    if (root) [...root.children].forEach(walk);
    return out;
  };
  window.NB = { wait, section, cells, cell, state, status, press, until, ended, live, shown, write, run, prepare, parts };
})()`;

(async () => {
  const { port: webPort, server } = await freePort(11950, 11999, serve);
  const { port: cdpPort } = await freePort(11900, 11949);
  const profile = path.join(outDir, 'profile' + cdpPort);
  const edge = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--hide-scrollbars', `--remote-debugging-port=${cdpPort}`, `--user-data-dir=${profile}`, 'about:blank'],
  { stdio: 'ignore' });
  process.on('exit', () => edge.kill()); // also when a check throws
  let targets;
  for (let i = 0; i < 80 && !targets; i++) {
    try { targets = await getJson(`http://127.0.0.1:${cdpPort}/json`); } catch (e) { await sleep(250); }
  }
  report.browser = (await getJson(`http://127.0.0.1:${cdpPort}/json/version`)).Browser.replace('Headless', '');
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
  const inPage = (body) => ev(`(async () => { ${body} })()`);
  const shot = async (name) => {
    const s = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(outDir, name + '.png'), Buffer.from(s.result.data, 'base64'));
  };
  const key = async (name, modifiers) => {
    const text = name === 'Enter' ? '\r' : name;
    for (const type of ['keyDown', 'keyUp']) {
      await send('Input.dispatchKeyEvent', { type, key: name, code: name, windowsVirtualKeyCode: name === 'Enter' ? 13 : 0, modifiers: modifiers || 0, text: type === 'keyDown' ? text : undefined });
    }
  };
  const base = `http://127.0.0.1:${webPort}/`;
  async function open(page, width, dark, query) {
    await send('Emulation.setDeviceMetricsOverride', { width, height: width > 600 ? 900 : 860, deviceScaleFactor: 1, mobile: width <= 600 });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
    logs.length = 0;
    requests.length = 0;
    await send('Page.navigate', { url: base + page + '/index.html' + (query ? '?' + query : '') });
    for (let i = 0; i < 60; i++) {
      if (await ev('document.readyState === "complete"')) break;
      await sleep(250);
    }
    await ev(IN_PAGE);
    await sleep(900);
  }
  const quiet = (where) => { if (logs.length) fail(`${where}: console: ${logs.slice(0, 3).join(' | ')}`); };
  await send('Runtime.enable');
  await send('Log.enable');
  await send('Page.enable');
  await send('Network.enable');

  // From the start to the end: 「처음부터 모두 실행」, then every cell's outputs.
  const RUN = (stem) => `
    NB.section('${stem}').scrollIntoView({ block: 'start' });
    const t0 = Date.now();
    NB.press('${stem}', 'all');
    await NB.until(() => ['done', 'failed', 'stopped'].includes(NB.state('${stem}')), 3600000);
    return { state: NB.state('${stem}'), status: NB.status('${stem}'), seconds: (Date.now() - t0) / 1000,
      cells: NB.cells('${stem}').map((c) => ({ cell: +c.id.split('-c').pop(), run: c.getAttribute('data-run'),
        first: c.querySelector('.cin .pr').textContent.trim() === 'In [ ]:', code: c.querySelector('pre.nbcode').textContent,
        saved: NB.parts(c.querySelector('.couts')), live: NB.parts(c.querySelector('.live-body')) })) };`;

  if (everything) {
    for (const page of only.length ? only : KEYS.slice(1)) {
      await open(page, 1280, false);
      const result = { browser: report.browser, notebooks: {} };
      for (const stem of await ev('[...document.querySelectorAll("section.nb")].map((s) => s.getAttribute("data-nb"))')) {
        logs.length = 0;
        const r = await inPage(RUN(stem));
        result.notebooks[stem] = { ...r, logs: [...logs] };
        const count = {};
        r.cells.forEach((c) => { count[c.run] = (count[c.run] || 0) + 1; });
        console.log(`${stem}: ${r.state}, ${r.seconds.toFixed(1)} s, ${JSON.stringify(count)}`);
        expect(r.state === 'done', `${stem}: ${r.state}: ${r.status}`);
        const skipped = r.cells.filter((c) => c.run === 'skipped').length;
        expect(r.status.includes(`코드 셀 ${r.cells.length - skipped}개,`) && r.status.includes(`건너뛴 셀 ${skipped}개`) === skipped > 0,
          `${stem}: the sum in the status line: ${r.status}`);
        quiet(stem);
        fs.writeFileSync(path.join(outDir, `all-${page}.json`), JSON.stringify(result, null, 1));
      }
    }
  }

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
  const layout = !runOnly && !everything;
  for (const [mode, width] of layout ? [['desktop', 1280], ['phone', 400]] : []) {
    for (const dark of [false, true]) {
      for (const page of KEYS) {
        await open(page, width, dark);
        const r = await ev(LAYOUT);
        const outside = requests.filter((u) => !u.startsWith(base) && !/^https:\/\/fonts\.(googleapis|gstatic)\.com\//.test(u) && !u.startsWith('data:'));
        const tag = `${page} ${mode}${dark ? ' dark' : ''}`;
        report.pages.push({ tag, ...r, outside, logs: [...logs] });
        if (r.scrollW > r.clientW) fail(`${tag}: sideways scroll ${r.scrollW} > ${r.clientW}`);
        if (r.wide.length) fail(`${tag}: wide elements ${r.wide.join(', ')}`);
        if (r.badImgs) fail(`${tag}: ${r.badImgs} broken pictures`);
        if (r.bars !== r.barsAll) fail(`${tag}: run bars still hidden`);
        if (r.tools) fail(`${tag}: cell tools made before a click`);
        if (outside.length) fail(`${tag}: loaded before a click: ${outside.slice(0, 3).join(', ')}`);
        quiet(tag);
        if (page !== 'notebooks' && !r.sections) fail(`${tag}: no notebook`);
        const sfx = `${mode}${dark ? '_dark' : ''}`;
        if (page === 'notebooks' || page === 'notebooks1') await shot(`${page}_${sfx}_top`);
        if (page === 'notebooks2') {
          await ev('document.getElementById("nb-2026-09-23-c28").scrollIntoView({block:"start"})');
          await sleep(500);
          await shot(`notebooks2_${sfx}_figure`);
        }
        if (page === 'notebooks1') {
          await ev('document.getElementById("nb-2026-09-08").scrollIntoView({block:"start"})');
          await sleep(400);
          await shot(`notebooks1_${sfx}_0908`);
        }
        if (page === 'notebooks5') {
          await ev('document.querySelector(".mdb details") && (document.querySelector(".mdb details").open = true, document.querySelector(".mdb details").scrollIntoView({block:"center"}))');
          await sleep(400);
          await shot(`notebooks5_${sfx}_details`);
        }
      }
    }
  }
  if (layout) console.log(`layout: ${report.pages.length} page loads`);

  // 2. the contents list
  for (const [mode, width] of layout ? [['desktop', 1280], ['phone', 400]] : []) {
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

  // 3. the runner
  if (!noRun && !everything) {
    const note = (name, r) => { report.runs[name] = r; console.log(`${name}: ${JSON.stringify(r).slice(0, 420)}`); };
    const summary = (r) => ({ state: r.state, status: r.status, seconds: r.seconds, cells: r.cells.length,
      errors: r.cells.filter((c) => c.run === 'error').map((c) => c.cell), figures: r.cells.filter((c) => c.live.some((p) => p.kind === 'picture')).length });

    await open('notebooks1', 1280, false);
    let r = summary(await inPage(RUN('2026-09-08')));
    r.input = await inPage("const c = NB.cell('2026-09-08', 57); return { run: c.getAttribute('data-run'), boxes: document.querySelectorAll('textarea.answers').length, live: NB.live(c) };");
    note('2026-09-08', r);
    expect(r.state === 'done' && !r.errors.length, `2026-09-08: ${r.state}, errors in cells ${r.errors}`);
    expect(r.input.run === 'ok' && r.input.boxes > 0, '2026-09-08: the input() cell did not get its answer');
    await ev("NB.cell('2026-09-08', 57).scrollIntoView({block:'center'})");
    await sleep(400);
    await shot('run_input');
    quiet('2026-09-08');

    await open('notebooks2', 1280, false);
    r = summary(await inPage(RUN('2026-10-07')));
    note('2026-10-07', r);
    expect(r.state === 'done' && !r.errors.length && r.figures > 0, `2026-10-07: ${r.state}, errors ${r.errors}, pictures ${r.figures}`);
    await ev('document.querySelector(".live img.fig").scrollIntoView({block:"center"})');
    await sleep(400);
    await shot('run_figure');

    // a cell changed, run with Shift+Enter, set back
    r = await inPage(`
      const c = NB.cells('2026-10-07')[0];
      const box = NB.write(c, 'print(6 * 7)');
      const editor = await NB.until(() => c.querySelector('.cm-tools'), 15000);
      c.querySelector('.cm-pane .cm-content').focus();
      c.removeAttribute('data-run');
      return { editor };`);
    await key('Enter', 8);
    Object.assign(r, await inPage(`
      const c = NB.cells('2026-10-07')[0];
      await NB.until(() => NB.ended(c), 60000);
      const box = c.querySelector('textarea.src-edit');
      const out = { run: c.getAttribute('data-run'), live: NB.live(c), lines: box.value.split('\\n').length };
      // Switching to the original and back must retain the draft.
      c.querySelector('.cm-tools .cm-edit').click();
      c.querySelector('.cm-tools .cm-edit').click();
      await NB.wait(300);
      out.focus = !!document.activeElement.closest('.cm-pane');
      c.removeAttribute('data-run');
      return out;`));
    await key('Enter', 2);
    Object.assign(r, await inPage(`
      const c = NB.cells('2026-10-07')[0];
      out = { inEditor: await NB.until(() => NB.ended(c), 60000) && NB.live(c) };
      c.querySelector('.reset-btn').click();
      await NB.wait(300);
      out.back = { box: !!c.querySelector('textarea.src-edit'), editor: !!c.querySelector('.cm-tools, .cm-pane'),
        code: NB.shown(c.querySelector('.cm-reading, pre.nbcode')), live: NB.shown(c.querySelector('.live')) };
      return out;`.replace('out = {', 'const out = {')));
    note('edit', r);
    expect(r.editor, 'edit: the site editor did not attach');
    expect(r.run === 'ok' && /^42/.test(r.live) && r.lines === 1, 'edit: Shift+Enter did not run the changed cell');
    expect(r.focus && /^42/.test(r.inEditor || ''), 'edit: Ctrl+Enter in the editor did not run the cell');
    expect(!r.back.box && !r.back.editor && r.back.code && !r.back.live, 'edit: 원래대로 did not bring the cell back');
    await shot('edit_after');

    // a new state is a new interpreter
    r = await inPage(`
      const a = NB.cell('2026-09-29', 14);
      const b = NB.cell('2026-10-08', 0);
      const out = {};
      await NB.prepare('2026-09-29');
      out.toolsGone = !NB.cells('2026-10-07').some((c) => NB.shown(c.querySelector('.ctools')));
      await NB.run(a);
      out.first = NB.live(a).slice(0, 30);
      await NB.prepare('2026-10-08');
      await NB.run(b);
      out.second = NB.live(b).slice(0, 30);
      out.status = NB.status('2026-09-29');
      return out;`);
    note('fresh', r);
    expect(r.toolsGone, 'fresh: the tools of the notebook before are still shown');
    expect(/^The Zen of Python/.test(r.first) && /^The Zen of Python/.test(r.second), 'fresh: import this did not print in the second notebook');

    // what the page says is true
    r = await inPage(`
      const never = NB.cell('2026-09-29', 12); // help(): another text than the kernel's, and the learner never ran it
      const sizes = NB.cell('2026-09-29', 16); // getsizeof(): other values than the saved ones
      const notes = (c) => [...c.querySelectorAll('.live-body .note')].map((e) => e.textContent.slice(0, 40));
      await NB.prepare('2026-09-29');
      const out = { prepared: NB.status('2026-09-29') };
      await NB.run(never);
      out.ran = NB.status('2026-09-29');
      out.never = notes(never);
      await NB.run(sizes);
      out.sizes = notes(sizes);
      NB.write(never, 'print(1)');
      await NB.prepare('2026-10-08');
      out.reset = NB.shown(never.querySelector('.reset-btn'));
      never.querySelector('.reset-btn').click();
      await NB.wait(200);
      out.after = NB.shown(never.querySelector('.ctools')) || !NB.shown(never.querySelector('.cm-reading, pre.nbcode'));
      return out;`);
    note('true', r);
    expect(/새 상태/.test(r.prepared) && !/새 상태/.test(r.ran), 'true: after a cell the status line still speaks of a new state');
    expect(!r.never.length && r.sizes.length === 1, 'true: a reason where nothing was saved, or none where the values differ');
    expect(r.reset && !r.after, 'true: 원래대로 of a changed cell went with the state of its notebook');

    r = await inPage(`
      const c = NB.cells('2026-10-08')[1];
      NB.write(c, 'import os\\nos._exit(3)');
      await NB.run(c, 20000);
      const out = { state: NB.state('2026-10-08'), status: NB.status('2026-10-08') };
      await NB.prepare('2026-10-08');
      out.again = NB.state('2026-10-08');
      return out;`);
    note('ended', r);
    expect(r.state === 'failed' && /실행 준비/.test(r.status) && r.again === 'ready', 'ended: the page does not say that the interpreter ended');

    // input() without an answer left
    r = await inPage(`
      const c = NB.cells('2026-10-08')[1];
      NB.write(c, 'name = input("name? ")\\nprint(name * 2)');
      c.removeAttribute('data-run');
      c.querySelector('.ctools .run').click();
      const asked = await NB.until(() => c.querySelector('.ask input') || NB.ended(c), 20000) && !!c.querySelector('.ask input');
      return { canWait: 'Suspending' in WebAssembly, asked, focus: !!document.activeElement.closest('.ask'), status: NB.status('2026-10-08') };`);
    if (r.asked) {
      await send('Input.insertText', { text: 'ab' });
      await shot('run_ask');
      await key('Enter');
    }
    Object.assign(r, await inPage("const c = NB.cells('2026-10-08')[1]; await NB.until(() => NB.ended(c), 20000); return { run: c.getAttribute('data-run'), live: NB.live(c), box: !!c.querySelector('textarea.answers') };"));
    note('input', r);
    expect(r.canWait ? r.asked && r.focus && r.live === 'name? ab\nabab\n' : r.run === 'error' && r.box, 'input: the cell did not ask for its answer');

    // an endless loop of prints: the page stays usable, the cell's own button stops it
    r = await inPage(`
      const c = NB.cells('2026-10-08')[1];
      NB.write(c, 'i = 0\\nwhile True:\\n    print(i)\\n    i += 1');
      c.removeAttribute('data-run');
      c.querySelector('.ctools .run').click();
      let worst = 0;
      let last = performance.now();
      for (const t0 = last; last - t0 < 2500;) { await NB.wait(0); const now = performance.now(); worst = Math.max(worst, now - last); last = now; }
      const b = c.querySelector('.ctools .run');
      const out = { worst: Math.round(worst), button: b.textContent, shown: NB.live(c).length, note: !!c.querySelector('.live-body .note') };
      b.click();
      await NB.wait(200);
      out.state = NB.state('2026-10-08');
      return out;`);
    note('flood', r);
    // 0.05 to 0.25 s on an idle machine, 1.1 s on one with three other browsers at work (2026-12-22)
    expect(r.worst < 2500 && r.note && r.shown < 210000, `flood: the page stood still for ${r.worst} ms, ${r.shown} characters`);
    expect(r.button === '멈추기' && r.state === 'stopped', 'flood: the cell could not be stopped');

    // stop while a new state loads, and during a long notebook
    r = await inPage(`
      const out = {};
      NB.press('2026-10-08', 'prepare');
      await NB.wait(400);
      out.loading = NB.state('2026-10-08');
      NB.press('2026-10-08', 'stop');
      await NB.wait(300);
      out.stopped = NB.state('2026-10-08');
      NB.press('2026-09-22', 'all');
      await NB.until(() => NB.state('2026-09-22') === 'running', 120000);
      await NB.wait(3000);
      NB.press('2026-09-22', 'stop');
      await NB.wait(300);
      out.long = NB.state('2026-09-22');
      out.again = !NB.section('2026-09-22').querySelector('[data-act="all"]').disabled;
      return out;`);
    note('stop', r);
    expect(r.loading === 'loading' && r.stopped === 'stopped', 'stop: loading could not be stopped');
    expect(r.long === 'stopped' && r.again, 'stop: the long notebook did not stop');
    quiet('runs on notebooks2');

    // under a viewer's policy
    await open('notebooks1', 1280, false, 'policy=allows');
    r = summary(await inPage(RUN('2026-09-07')));
    note('policy allows', r);
    expect(r.state === 'done', `policy: the runner needs more than the allowed policy: ${r.status}`);
    quiet('policy allows');
    const START = `
      const t0 = Date.now();
      await NB.prepare('2026-09-07', 30000);
      return { state: NB.state('2026-09-07'), ms: Date.now() - t0, status: NB.status('2026-09-07'), cells: NB.cells('2026-09-07').length,
        again: !NB.section('2026-09-07').querySelector('[data-act="prepare"]').disabled };`;
    await open('notebooks1', 400, false, 'policy=blocks');
    r = await inPage(START);
    note('policy blocks', r);
    expect(r.state === 'failed' && r.ms < 10000 && r.again, 'policy: a blocked Pyodide is not reported');
    await shot('policy_blocks');
    for (const how of ['missing', 'cut']) {
      await open('notebooks1', 1280, false, 'wasm=' + how);
      r = await inPage(START);
      note('wasm ' + how, r);
      expect(r.state === 'failed' && r.ms < 10000 && r.again, `wasm ${how}: the page waits for a file that does not come`);
    }
  }

  fs.writeFileSync(path.join(outDir, 'report.json'), JSON.stringify({ failures, ...report }, null, 1));
  ws.close();
  edge.kill();
  server.close();
  await sleep(500);
  if (failures.length) { console.log(`${failures.length} FAILURES`); process.exit(1); }
  console.log('ALL CHECKS PASSED');
})().catch((e) => { console.error(e); process.exit(1); });
