// Check Codex's 3D figure and code editor in slide viewers of SP/site/out, in headless Edge with SwiftShader
// (stage codex:merge of the run codex-1214, 2026-12-15; SP/codex/MERGE.md, section 6).
// usage: node fig_editor_check.js <empty scratch dir>      (build the site first; one browser check at a time)
// Figures: the decks basics1 (page 11) and urdf (its first figure) at 1280 and 400 px: the canvas mounts, the model
// is drawn, the picture stands still without input, a slider changes the readout and the drawing, the arrow keys
// turn the view, the reset button restores. Editor: the first Python example of ros2 and the first XML example of
// urdf: it opens, typing edits, copy puts the edited code on the clipboard, reset restores.
// Console errors fail; console warnings are printed as notes (three 0.187.0 warns about THREE.Clock).
// Debugging ports 11000 to 11099. Writes screenshots and report.json into the scratch dir; exits 1 on a failure.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const OUT = path.resolve(__dirname, '../../site/out');
const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const work = path.resolve(process.argv[2] || '');
if (!process.argv[2]) { console.error('usage: node fig_editor_check.js <scratch dir>'); process.exit(2); }
fs.mkdirSync(work, { recursive: true });
const TYPES = { '.html': 'text/html; charset=utf-8', '.json': 'application/json', '.js': 'text/javascript', '.css': 'text/css',
  '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function getJson(u) {
  return new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));
}

(async () => {
  const server = http.createServer((req, res) => {
    let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (p === '/favicon.ico') { res.writeHead(204); res.end(); return; }
    if (p.endsWith('/')) p += 'index.html';
    const f = path.join(OUT, p);
    if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end('not found'); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    res.end(fs.readFileSync(f));
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}/`;
  const port = 11000 + Math.floor(Math.random() * 100);
  const prof = path.join(work, 'profile' + port);
  const edge = spawn(EDGE, ['--headless=new', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-first-run',
    '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
  let targets;
  for (let i = 0; i < 80; i++) { try { targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
  const version = await getJson(`http://127.0.0.1:${port}/json/version`);
  const target = targets.find((t) => t.type === 'page');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  const browserWs = new WebSocket(version.webSocketDebuggerUrl);
  await new Promise((r) => browserWs.addEventListener('open', r));
  let id = 0; const pending = new Map(); let logs = []; let warnings = [];
  const onMessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error')
      logs.push('error: ' + m.params.args.map((a) => a.value || a.description).join(' ').slice(0, 300));
    else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'warning')
      warnings.push(m.params.args.map((a) => a.value || a.description).join(' ').slice(0, 300));
    else if (m.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (m.params.exceptionDetails.exception ? m.params.exceptionDetails.exception.description : m.params.exceptionDetails.text));
    else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') logs.push('log: ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
  };
  ws.addEventListener('message', onMessage);
  browserWs.addEventListener('message', onMessage);
  const sendOn = (sock) => (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); sock.send(JSON.stringify({ id: i, method, params })); });
  const send = sendOn(ws);
  const sendBrowser = sendOn(browserWs);
  const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result && r.result.exceptionDetails) return { error: r.result.exceptionDetails.text + ' ' + JSON.stringify(r.result.exceptionDetails.exception && r.result.exceptionDetails.exception.description) }; return r.result && r.result.result ? r.result.result.value : undefined; };
  await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
  await send('Emulation.setFocusEmulationEnabled', { enabled: true });  // the clipboard wants a focused document
  await sendBrowser('Browser.grantPermissions', { origin: base.slice(0, -1), permissions: ['clipboardReadWrite', 'clipboardSanitizedWrite'] });
  const fails = []; const report = []; const notes = [];
  const ok = (cond, what) => { report.push({ ok: !!cond, what }); if (!cond) fails.push(what); return cond; };
  const size = async (w, h) => send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  const settle = async () => { for (let i = 0; i < 60; i++) { if ((await ev('document.readyState')) === 'complete') break; await sleep(200); } await sleep(800); };
  const go = async (url) => { await send('Page.navigate', { url }); await settle(); };
  const shotClip = async (name, rect) => {
    // The clip of Page.captureScreenshot is in document coordinates; rect comes from getBoundingClientRect.
    const off = await ev('({ x: window.scrollX, y: window.scrollY })');
    const r = await send('Page.captureScreenshot', { format: 'png', clip: { x: rect.x + off.x, y: rect.y + off.y, width: Math.max(1, rect.w), height: Math.max(1, rect.h), scale: 1 }, captureBeyondViewport: false });
    const data = r.result.data;
    fs.writeFileSync(path.join(work, name + '.png'), Buffer.from(data, 'base64'));
    return data;
  };
  const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(work, name + '.png'), Buffer.from(r.result.data, 'base64')); };
  // In-page decode of a PNG: share of pixels that differ from the stage background, and distinct colours.
  const pixels = async (b64) => ev(`(async () => {
    const img = new Image(); img.src = 'data:image/png;base64,${'${B64}'}'; await img.decode();
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const g = c.getContext('2d'); g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, c.width, c.height).data; let differ = 0; const colours = new Set();
    for (let i = 0; i < d.length; i += 4) { if (Math.abs(d[i] - 241) + Math.abs(d[i + 1] - 246) + Math.abs(d[i + 2] - 250) > 30) differ++; if (i % 16 === 0) colours.add(d[i] >> 3 << 10 | d[i + 1] >> 3 << 5 | d[i + 2] >> 3); }
    return { w: c.width, h: c.height, differ: differ / (d.length / 4), colours: colours.size };
  })()`.replace('${B64}', b64));
  // Share of pixels whose colour differs between two screenshots of the same box.
  const compare = async (a, b) => ev(`(async () => {
    const load = async (src) => { const img = new Image(); img.src = 'data:image/png;base64,' + src; await img.decode();
      const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
      const g = c.getContext('2d'); g.drawImage(img, 0, 0); return g.getImageData(0, 0, c.width, c.height); };
    const x = await load(${'${A}'}), y = await load(${'${B}'});
    if (x.width !== y.width || x.height !== y.height) return { same: false, size: [x.width, x.height, y.width, y.height] };
    let n = 0; for (let i = 0; i < x.data.length; i += 4) if (Math.abs(x.data[i] - y.data[i]) + Math.abs(x.data[i + 1] - y.data[i + 1]) + Math.abs(x.data[i + 2] - y.data[i + 2]) > 24) n++;
    return { same: true, share: n / (x.data.length / 4) };
  })()`.replace('${A}', JSON.stringify(a)).replace('${B}', JSON.stringify(b)));
  const rectOf = (sel) => ev(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })()`);
  const setRange = (sel, value) => ev(`(() => { const i = document.querySelector(${JSON.stringify(sel)}); const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; set.call(i, ${JSON.stringify(String(value))}); i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); return i.value; })()`);
  const click = async (sel) => {
    await ev(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); if (e) e.scrollIntoView({ block: 'center', behavior: 'instant' }); })()`);
    await sleep(150);
    const r = await rectOf(sel);
    if (!r) return false;
    const x = r.x + r.w / 2, y = r.y + r.h / 2;
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
    return true;
  };

  // ---- 1. 3D figures: basics1 p11 (feedback) and urdf p? (first figure of urdf), at 1280 and 400 px
  const figs = [['basics1', 11], ['urdf', null]];
  for (const [w, h] of [[1280, 900], [400, 860]]) {
    await size(w, h);
    for (const [deck, pageIn] of figs) {
      logs = []; warnings = [];
      await go(base + `decks/${deck}/index.html`);
      const page = pageIn || await ev(`parseInt(document.querySelector('.fig-interactive').closest('.dk-slide').id.slice(1), 10)`);
      const tag = `${deck}-p${page}-${w}`;
      await ev(`document.getElementById('p${page}').querySelector('figure').scrollIntoView({block: 'center'})`);
      let drawn = false;
      for (let i = 0; i < 40 && !drawn; i++) { await sleep(250); drawn = !!(await ev(`!!document.querySelector('#p${page} .fig-stage canvas')`)); }
      ok(drawn, `${tag}: canvas mounted`);
      await sleep(1500);
      const sel = `#p${page} .fig-stage`;
      const r1 = await rectOf(sel);
      const shotA = await shotClip(tag + '-a', r1);
      const before = await pixels(shotA);
      ok(before && before.differ > 0.02 && before.colours > 20, `${tag}: the model is drawn (${JSON.stringify(before)})`);
      // The canvas draws on demand, so two shots without input must be the same picture.
      await sleep(700);
      const shotA2 = await shotClip(tag + '-a2', await rectOf(sel));
      const still = await compare(shotA, shotA2);
      ok(still.same && still.share === 0, `${tag}: the picture stands still without input (${JSON.stringify(still)})`);
      const readout0 = await ev(`document.querySelector('#p${page} .fig-readout').textContent`);
      const range = `#p${page} .fig-field input`;
      const meta = await ev(`(() => { const i = document.querySelector(${JSON.stringify(range)}); return { min: +i.min, max: +i.max, value: +i.value, label: i.getAttribute('aria-label') }; })()`);
      const target = meta.value === meta.max ? meta.min : meta.max;
      await setRange(range, target);
      await sleep(900);
      const readout1 = await ev(`document.querySelector('#p${page} .fig-readout').textContent`);
      ok(readout1 !== readout0, `${tag}: slider ${meta.label} ${meta.value} -> ${target} changes the readout`);
      const shotB = await shotClip(tag + '-b', await rectOf(sel));
      const moved = await compare(shotA2, shotB);
      ok(moved.same && moved.share > 0.001, `${tag}: the drawing changes with the slider (${JSON.stringify(moved)})`);
      // rotate with the keyboard
      await ev(`document.querySelector(${JSON.stringify(sel)}).focus()`);
      for (let k = 0; k < 3; k++) {
        await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'ArrowLeft', code: 'ArrowLeft', windowsVirtualKeyCode: 37 });
        await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'ArrowLeft', code: 'ArrowLeft', windowsVirtualKeyCode: 37 });
      }
      await sleep(600);
      const shotC = await shotClip(tag + '-c', await rectOf(sel));
      const turned = await compare(shotB, shotC);
      ok(turned.same && turned.share > 0.001, `${tag}: arrow keys turn the view (${JSON.stringify(turned)})`);
      // reset
      const resetSel = `#p${page} .fig-actions button`;
      await click(resetSel);
      await sleep(700);
      const readout2 = await ev(`document.querySelector('#p${page} .fig-readout').textContent`);
      const value2 = await ev(`+document.querySelector(${JSON.stringify(range)}).value`);
      ok(readout2 === readout0 && value2 === meta.value, `${tag}: 초기화 restores the values and the readout`);
      // zoom button (side by side <-> expanded), desktop only
      if (w === 1280) {
        await click(`#p${page} .dk-zoom`);
        await sleep(400);
        const expanded = await ev(`document.querySelector('#p${page} .dk-compare').classList.contains('is-expanded') && document.querySelector('#p${page} .dk-zoom').getAttribute('aria-expanded')`);
        ok(expanded === 'true', `${tag}: 교안 확대 expands`);
        await click(`#p${page} .dk-zoom`);
        await sleep(300);
      }
      await shot(tag + '-page');
      const hx = await ev(`document.documentElement.scrollWidth - window.innerWidth`);
      ok(hx <= 0, `${tag}: no horizontal scroll (${hx})`);
      ok(logs.length === 0, `${tag}: no console errors (${logs.join(' | ')})`);
      report.push({ tag, logs: logs.slice(), warnings: warnings.slice() });
      if (warnings.length) notes.push(`${tag}: ${warnings.length} console warning(s): ${[...new Set(warnings)].join(' | ')}`);
    }
  }

  // ---- 2. Code editor: ros2 (first python example) and urdf (first xml example), 1280 px
  await size(1280, 900);
  for (const [deck, lang] of [['ros2', 'python'], ['urdf', 'xml']]) {
    logs = []; warnings = [];
    await go(base + `decks/${deck}/index.html`);
    const page = await ev(`parseInt(document.querySelector('pre[data-lang="${lang}"]').closest('.dk-slide').id.slice(1), 10)`);
    const tag = `${deck}-p${page}-editor`;
    const S = `#p${page} details.dk-code`;
    await ev(`(() => { const d = document.querySelector(${JSON.stringify(S)}); d.open = true; d.scrollIntoView({block: 'start'}); })()`);
    await sleep(500);
    const tools = await ev(`[...document.querySelectorAll(${JSON.stringify(S + ' .cm-tools button')})].map((b) => b.textContent + (b.disabled ? '(off)' : ''))`);
    ok(Array.isArray(tools) && tools.join('|') === '코드 편집|복사|원래대로(off)', `${tag}: tools ${JSON.stringify(tools)}`);
    const original = await ev(`document.querySelector(${JSON.stringify(S + ' pre')}).textContent`);
    await click(S + ' .cm-edit');
    await sleep(600);
    const opened = await ev(`(() => { const p = document.querySelector(${JSON.stringify(S + ' .cm-pane')}); return { pane: !p.hidden, editor: !!p.querySelector('.cm-editor'), pre: !document.querySelector(${JSON.stringify(S + ' pre')}).hidden || false, doc: p.querySelector('.cm-content') ? p.querySelector('.cm-content').innerText.length : 0, toggle: document.querySelector(${JSON.stringify(S + ' .cm-edit')}).textContent, lang: document.querySelector(${JSON.stringify(S + ' .cm-tools')}).dataset.language }; })()`);
    ok(opened && opened.pane && opened.editor && opened.doc > 0 && opened.toggle === '원본 보기', `${tag}: editor opens (${JSON.stringify(opened)})`);
    // type at the end of the document
    await ev(`document.querySelector(${JSON.stringify(S + ' .cm-content')}).focus()`);
    await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'End', code: 'End', windowsVirtualKeyCode: 35, modifiers: 2 });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'End', code: 'End', windowsVirtualKeyCode: 35, modifiers: 2 });
    const added = lang === 'python' ? '\nprint("edited")' : '\n<!-- edited -->';
    await send('Input.insertText', { text: added });
    await sleep(400);
    const edited = await ev(`(() => { const b = [...document.querySelectorAll(${JSON.stringify(S + ' .cm-tools button')})]; return { labels: b.map((x) => x.textContent + (x.disabled ? '(off)' : '')), text: document.querySelector(${JSON.stringify(S + ' .cm-content')}).innerText }; })()`);
    ok(edited && edited.text.includes(lang === 'python' ? 'print("edited")' : '<!-- edited -->'), `${tag}: typing edits the code`);
    ok(edited && edited.labels.join('|') === '원본 보기|수정본 복사|원래대로', `${tag}: labels after an edit ${JSON.stringify(edited && edited.labels)}`);
    await shot(tag + '-edited');
    // copy the edited code
    await click(S + ' .cm-copy');
    await sleep(500);
    const status = await ev(`document.querySelector(${JSON.stringify(S + ' .cm-tools [role=status]')}).textContent`);
    const clip = await ev(`navigator.clipboard.readText().catch((e) => 'ERR ' + e.message)`);
    ok(status === '복사했습니다.' && typeof clip === 'string' && clip.endsWith(added.trim()) && clip.length > added.length, `${tag}: copy puts the edited code on the clipboard (status ${status}, ${clip && clip.length} chars)`);
    // reset
    await click(S + ' .cm-reset');
    await sleep(500);
    const reset = await ev(`(() => { const b = [...document.querySelectorAll(${JSON.stringify(S + ' .cm-tools button')})]; return { labels: b.map((x) => x.textContent + (x.disabled ? '(off)' : '')), doc: document.querySelector(${JSON.stringify(S + ' .cm-content')}).innerText }; })()`);
    const norm = (t) => (t || '').replace(/\s+/g, '');
    ok(reset && norm(reset.doc) === norm(original) && reset.labels.join('|') === '원본 보기|복사|원래대로(off)', `${tag}: 원래대로 restores the code (${JSON.stringify(reset && reset.labels)})`);
    // back to the original view
    await click(S + ' .cm-edit');
    await sleep(300);
    const back = await ev(`({ pre: !document.querySelector(${JSON.stringify(S + ' pre')}).hidden, pane: !!document.querySelector(${JSON.stringify(S + ' .cm-pane [aria-readonly=true]')}) })`);
    ok(back && back.pre && back.pane, `${tag}: 원본 보기 shows the original again`);
    // dark theme: the editor follows the page
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] });
    await click(S + ' .cm-edit');
    await sleep(500);
    await shot(tag + '-dark');
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });
    ok(logs.length === 0, `${tag}: no console errors (${logs.join(' | ')})`);
    report.push({ tag, logs: logs.slice(), warnings: warnings.slice() });
    if (warnings.length) notes.push(`${tag}: ${warnings.length} console warning(s): ${[...new Set(warnings)].join(' | ')}`);
  }

  fs.writeFileSync(path.join(work, 'report.json'), JSON.stringify({ fails, notes, report }, null, 1));
  console.log(report.filter((r) => 'ok' in r).map((r) => (r.ok ? 'ok   ' : 'FAIL ') + r.what).join('\n'));
  for (const n of notes) console.log('note ' + n);
  console.log(fails.length ? `${fails.length} FAILED` : 'ALL CHECKS PASSED');
  browserWs.send(JSON.stringify({ id: ++id, method: 'Browser.close' })); await sleep(1000);
  ws.close(); browserWs.close(); edge.kill(); server.close();
  setTimeout(() => process.exit(fails.length ? 1 : 0), 500);
})().catch((e) => { console.error(e); process.exit(1); });
