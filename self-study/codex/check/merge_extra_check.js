// Where Codex's features meet this branch's pages, in headless Edge with SwiftShader (ports 11000 to 11099):
//   A. the code editor on chapter pages that Codex's base did not have (snippets in div.snip),
//   B. the "to top" button against the landing code and the follower of nav.py.
// (stage codex:merge of the run codex-1214, 2026-12-15; SP/codex/MERGE.md, section 6)
// usage: node merge_extra_check.js <empty scratch dir>      (build the site first; one browser check at a time)
// Writes screenshots and report.json into the scratch dir; exits 1 on a failure.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const OUT = path.resolve(__dirname, '../../site/out');
const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const work = path.resolve(process.argv[2] || '');
if (!process.argv[2]) { console.error('usage: node merge_extra_check.js <scratch dir>'); process.exit(2); }
fs.mkdirSync(work, { recursive: true });
const TYPES = { '.html': 'text/html; charset=utf-8', '.json': 'application/json', '.js': 'text/javascript', '.css': 'text/css',
  '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.gif': 'image/gif', '.wasm': 'application/wasm' };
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
  const settle = async () => { for (let i = 0; i < 100; i++) { if ((await ev('document.readyState')) === 'complete') break; await sleep(200); } await sleep(800); };
  const go = async (url) => { await send('Page.navigate', { url: 'about:blank' }); await sleep(150); await send('Page.navigate', { url }); await settle(); };
  const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(work, name + '.png'), Buffer.from(r.result.data, 'base64')); };
  const rectOf = (sel) => ev(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })()`);
  const clickAt = async (r) => {
    const x = r.x + r.w / 2, y = r.y + r.h / 2;
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
  };
  const click = async (sel, scroll = true) => {
    if (scroll) { await ev(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); if (e) e.scrollIntoView({ block: 'center', behavior: 'instant' }); })()`); await sleep(200); }
    const r = await rectOf(sel);
    if (!r || !r.w) return false;
    await clickAt(r);
    return true;
  };
  // wait until scrollY has stood still for <still> ms (at most <max> ms); returns the last scrollY
  const waitStill = async (still, max) => {
    let last = await ev('window.scrollY'); let since = Date.now(); const t0 = Date.now();
    while (Date.now() - t0 < max) {
      await sleep(100);
      const y = await ev('window.scrollY');
      if (y !== last) { last = y; since = Date.now(); } else if (Date.now() - since >= still) break;
    }
    return last;
  };
  // offset of an element from the place where a jump to it should put it
  const offsetOf = (anchor) => ev(`(() => { const e = document.getElementById(${JSON.stringify(anchor)}); if (!e) return null;
    const want = (parseFloat(getComputedStyle(e).scrollMarginTop) || 0) + (parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0);
    const atEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2;
    return { off: Math.round((e.getBoundingClientRect().top - want) * 10) / 10, atEnd, y: window.scrollY }; })()`);
  const finish = (tag) => {
    ok(logs.length === 0, `${tag}: no console errors (${logs.join(' | ')})`);
    report.push({ tag, logs: logs.slice(), warnings: warnings.slice() });
    if (warnings.length) notes.push(`${tag}: ${warnings.length} console warning(s): ${[...new Set(warnings)].join(' | ').slice(0, 300)}`);
  };

  // ---- A. the editor on chapter pages
  const SOURCES = 'pre.src, pre[data-lang], figure.code > figcaption + pre, textarea.src-edit';
  const SKIP = '.out, [data-output-for], .snip [data-lang=text], [data-lang=output]';
  const ADDED = { python: '\nprint("edited")', xml: '\n<!-- edited -->', bash: '\necho edited' };
  for (const [key, lang, w, h] of [['ch13', 'python', 1280, 900], ['ch8', 'python', 1280, 900], ['team', 'bash', 1280, 900], ['ch13', 'python', 400, 800], ['ch4', 'xml', 400, 800]]) {
    await size(w, h);
    logs = []; warnings = [];
    const tag = `${key}-${lang}-${w}`;
    await go(base + `${key}/index.html`);
    await sleep(2000);  // the deferred bundle
    const counts = await ev(`(() => { const s = [...document.querySelectorAll(${JSON.stringify(SOURCES)})].filter((e) => !e.matches(${JSON.stringify(SKIP)}) && !e.closest('.cm-pane'));
      return { sources: s.length, tools: document.querySelectorAll('.cm-tools').length, skipped: document.querySelectorAll('.snip [data-lang=text]').length,
        skippedWithTools: [...document.querySelectorAll('.snip [data-lang=text]')].filter((e) => e.parentElement.querySelector('.cm-tools')).length }; })()`);
    ok(counts && counts.tools > 0 && counts.tools === counts.sources && counts.skippedWithTools === 0, `${tag}: every code block has its tools and no output block has (${JSON.stringify(counts)})`);
    const marked = await ev(`(() => { const s = [...document.querySelectorAll('.snip pre[data-lang="${lang}"]')].find((e) => e.offsetParent !== null) || document.querySelector('.snip pre[data-lang="${lang}"]');
      if (!s) return false; for (let d = s.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true;
      s.parentElement.setAttribute('data-xcase', '1'); s.scrollIntoView({ block: 'center', behavior: 'instant' }); return true; })()`);
    if (!ok(marked === true, `${tag}: a ${lang} snippet exists`)) { finish(tag); continue; }
    await sleep(600);
    const S = '[data-xcase]';
    const tools = await ev(`[...document.querySelectorAll(${JSON.stringify(S + ' .cm-tools button')})].map((b) => b.textContent + (b.disabled ? '(off)' : ''))`);
    ok(Array.isArray(tools) && tools.join('|') === '코드 편집|복사|원래대로(off)', `${tag}: tools ${JSON.stringify(tools)}`);
    const original = await ev(`document.querySelector(${JSON.stringify(S + ' pre')}).textContent`);
    await click(S + ' .cm-edit');
    await sleep(900);
    const opened = await ev(`(() => { const p = document.querySelector(${JSON.stringify(S + ' .cm-pane')}); return { pane: !p.hidden, editor: !!p.querySelector('.cm-editor'), doc: p.querySelector('.cm-content') ? p.querySelector('.cm-content').innerText.length : 0, toggle: document.querySelector(${JSON.stringify(S + ' .cm-edit')}).textContent, lang: document.querySelector(${JSON.stringify(S + ' .cm-tools')}).dataset.language }; })()`);
    ok(opened && opened.pane && opened.editor && opened.doc > 0 && opened.toggle === '원본 보기' && opened.lang === lang, `${tag}: editor opens (${JSON.stringify(opened)})`);
    await ev(`document.querySelector(${JSON.stringify(S + ' .cm-content')}).focus()`);
    await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'End', code: 'End', windowsVirtualKeyCode: 35, modifiers: 2 });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'End', code: 'End', windowsVirtualKeyCode: 35, modifiers: 2 });
    const added = ADDED[lang];
    await send('Input.insertText', { text: added });
    await sleep(400);
    const edited = await ev(`(() => { const b = [...document.querySelectorAll(${JSON.stringify(S + ' .cm-tools button')})]; return { labels: b.map((x) => x.textContent + (x.disabled ? '(off)' : '')), text: document.querySelector(${JSON.stringify(S + ' .cm-content')}).innerText }; })()`);
    ok(edited && edited.text.includes(added.trim()), `${tag}: typing edits the code`);
    ok(edited && edited.labels.join('|') === '원본 보기|수정본 복사|원래대로', `${tag}: labels after an edit ${JSON.stringify(edited && edited.labels)}`);
    const hx = await ev(`document.documentElement.scrollWidth - window.innerWidth`);
    ok(hx <= 0, `${tag}: no horizontal scroll with the editor open (${hx})`);
    await shot(tag + '-edited');
    await click(S + ' .cm-copy');
    await sleep(500);
    const status = await ev(`document.querySelector(${JSON.stringify(S + ' .cm-tools [role=status]')}).textContent`);
    const clip = await ev(`navigator.clipboard.readText().catch((e) => 'ERR ' + e.message)`);
    ok(status === '복사했습니다.' && typeof clip === 'string' && clip.endsWith(added.trim()) && clip.length > added.length, `${tag}: copy puts the edited code on the clipboard (status ${status}, ${clip && clip.length} chars)`);
    await click(S + ' .cm-reset');
    await sleep(500);
    const reset = await ev(`(() => { const b = [...document.querySelectorAll(${JSON.stringify(S + ' .cm-tools button')})]; return { labels: b.map((x) => x.textContent + (x.disabled ? '(off)' : '')), doc: document.querySelector(${JSON.stringify(S + ' .cm-content')}).innerText }; })()`);
    const norm = (t) => (t || '').replace(/\s+/g, '');
    ok(reset && norm(reset.doc) === norm(original) && reset.labels.join('|') === '원본 보기|복사|원래대로(off)', `${tag}: 원래대로 restores the code (${JSON.stringify(reset && reset.labels)})`);
    await click(S + ' .cm-edit');
    await sleep(300);
    const back = await ev(`({ pre: !document.querySelector(${JSON.stringify(S + ' pre')}).hidden, pane: !!document.querySelector(${JSON.stringify(S + ' .cm-pane [aria-readonly=true]')}) })`);
    ok(back && back.pre && back.pane, `${tag}: 원본 보기 shows the original again`);
    finish(tag);
  }

  // ---- B. the "to top" button against the landing code and the follower
  const TOC = '#toc-list a[href^="#"], nav.toc a[href^="#"], .toc a[href^="#"]';
  for (const [w, h] of [[1280, 900], [400, 800]]) {
    await size(w, h);
    for (const [page, anchor] of [['ch4/index.html', 's15'], ['ch13/index.html', 's18']]) {
      logs = []; warnings = [];
      const tag = `${page.split('/')[0]}-top-${w}`;
      await go(base + page + '#' + anchor);
      await waitStill(2500, 20000);
      const landed = await offsetOf(anchor);
      ok(landed && (Math.abs(landed.off) <= 2 || landed.atEnd) && landed.y > 0, `${tag}: a load with #${anchor} lands on the section (${JSON.stringify(landed)})`);
      const shown = await ev(`(() => { const b = document.querySelector('.snav-top'); return b ? !b.hidden : null; })()`);
      ok(shown === true, `${tag}: the button shows below the top (${shown})`);
      await click('.snav-top', false);
      const t0 = Date.now();
      while (Date.now() - t0 < 8000 && (await ev('window.scrollY')) !== 0) await sleep(100);
      const tookMs = Date.now() - t0;
      await sleep(3500);
      const after = await ev(`({ y: window.scrollY, hidden: document.querySelector('.snav-top').hidden, hash: location.hash })`);
      ok(after && after.y === 0 && after.hidden === true, `${tag}: the button brings the page to the top and it stays there (${JSON.stringify(after)}, ${tookMs} ms)`);
      // a contents click, then the button while the follower is at work
      const picked = await ev(`(() => { const list = [...document.querySelectorAll(${JSON.stringify(TOC)})]; const a = list[list.length - 2] || list[list.length - 1]; if (!a) return null;
        for (let d = a.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true;
        a.click(); return a.getAttribute('href'); })()`);
      ok(typeof picked === 'string', `${tag}: a contents link to click (${picked})`);
      let moving = 0;
      for (let i = 0; i < 30 && !moving; i++) { await sleep(100); moving = await ev('window.scrollY'); }
      await sleep(300);
      const mid = await ev('window.scrollY');
      await click('.snav-top', false);
      const t1 = Date.now();
      while (Date.now() - t1 < 8000 && (await ev('window.scrollY')) !== 0) await sleep(100);
      const took2 = Date.now() - t1;
      await sleep(3500);
      const end = await ev(`({ y: window.scrollY, hidden: document.querySelector('.snav-top').hidden, hash: location.hash })`);
      ok(mid > 0 && end && end.y === 0 && end.hidden === true, `${tag}: the button wins over a contents scroll in progress (at ${mid} px, then ${JSON.stringify(end)}, ${took2} ms)`);
      // and the contents link still works afterwards
      const again = await ev(`(() => { const list = [...document.querySelectorAll(${JSON.stringify(TOC)})]; const a = list[Math.floor(list.length / 2)]; a.click(); return a.getAttribute('href').slice(1); })()`);
      await waitStill(2500, 20000);
      const there = await offsetOf(again);
      ok(there && (Math.abs(there.off) <= 2 || there.atEnd), `${tag}: a contents click after that lands on #${again} (${JSON.stringify(there)})`);
      finish(tag);
    }
  }

  fs.writeFileSync(path.join(work, 'report.json'), JSON.stringify({ fails, notes, report }, null, 1));
  console.log(report.filter((r) => 'ok' in r).map((r) => (r.ok ? 'ok   ' : 'FAIL ') + r.what).join('\n'));
  for (const n of notes) console.log('note ' + n);
  console.log(fails.length ? `${fails.length} FAILED` : 'ALL CHECKS PASSED');
  browserWs.send(JSON.stringify({ id: ++id, method: 'Browser.close' })); await sleep(1000);
  ws.close(); browserWs.close(); edge.kill(); server.close();
  setTimeout(() => process.exit(fails.length ? 1 : 0), 500);
})().catch((e) => { console.error(e); process.exit(1); });
