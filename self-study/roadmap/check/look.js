// A built page in a headless browser at 1280 and 400 px, light and dark. usage (from the kit's folder):
//   node check/look.js out/ch18.html <empty scratch folder> [--shots]
// It fails on a page wider than its window (folds closed and open), text under 12 px, text with less than 4.5 to 1 to
// its ground, a formula that is missing or in error or (at 1280 px) wider than its paragraph, a figure that scrolls sideways
// without saying so, a table that scrolls sideways or loses its headings, a figure without size, labels of a figure that overlap or leave it,
// a contents list that does not lead to its parts, and any console error or warning. --shots also saves the page
// with its folds open, in slices, for a person to look at. The browser is Edge on the PC; BROWSER_EXE names another one.
// Of a chapter page with added lessons (roadmap/more/) it measures the text of the added part only and looks for the link
// to it in the page's own contents list. Its pictures and scripts must lie beside the file, as the page's build puts them.
// The browser takes a free debugging port itself, so runs can stand side by side.
const { spawn } = require('child_process');
const fs = require('fs');
const http = require('http');
const path = require('path');

const page = path.resolve(process.argv[2]);
const outDir = path.resolve(process.argv[3]);
const withShots = process.argv.includes('--shots');
fs.mkdirSync(outDir, { recursive: true });
const source = fs.readFileSync(page, 'utf8');
const chapter = / id="more"/.test(source);                                       // a chapter page made before the kit, with lessons added
const borrowed = source.includes('var(--snav-ink') && !source.includes('--snav-ink:');   // its colours come from the site's bar (chapters 1 and 2)
const EXE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const profile = path.join(outDir, 'profile' + process.pid);
const browser = spawn(EXE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
  '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const KNOWN = [/Tracking Prevention blocked access to storage for https:\/\/cdnjs\.cloudflare\.com\/ajax\/libs\/mathjax\//];   // Edge on a file:// page
const getJson = (u) => new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => { d += c; }); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));

// ---- functions that run inside the page
const inPage = {
  /* Wider than the window: the page itself, or an element that no scrolling box holds. */
  wide() {
    const W = document.documentElement.clientWidth, found = [];
    for (const e of document.querySelectorAll('body *')) {
      const r = e.getBoundingClientRect();
      if (!(r.width > 0 && r.right > W + 0.5)) continue;
      let a = e.parentElement, held = false;
      while (a && a !== document.body) { if (getComputedStyle(a).overflowX !== 'visible') { held = true; break; } a = a.parentElement; }
      if (!held) found.push(`${e.tagName}.${e.getAttribute('class') || ''} to ${Math.round(r.right)}`);
    }
    if (document.documentElement.scrollWidth > W) found.unshift(`page ${document.documentElement.scrollWidth} in ${W}`);
    return found.slice(0, 8);
  },
  /* A figure that goes on to the side says so below it, and only then; the keyboard reaches it. */
  hints() {
    const out = { wide: 0, found: [] };
    for (const box of document.querySelectorAll('figure.lf .lf-scroll')) {
      if (!box.clientWidth) continue;
      const wide = box.scrollWidth > box.clientWidth + 1, next = box.nextElementSibling;
      const said = Boolean(next && /hint/.test(next.className) && next.getBoundingClientRect().height);
      out.wide += wide;
      if (wide !== said || (wide && box.tabIndex !== 0)) out.found.push(`${box.textContent.trim().slice(0, 40)}: ${box.scrollWidth} in ${box.clientWidth}, ${said ? 'hint' : 'no hint'}`);
    }
    return out;
  },
  tables() {
    const found = [];
    for (const box of document.querySelectorAll('.rm .tbl')) {
      const table = box.querySelector('table');
      const name = table.tHead.textContent.trim().slice(0, 40);
      if (box.scrollWidth > box.clientWidth + 1) found.push(`${name}: ${box.scrollWidth} in ${box.clientWidth}`);
      if (box.classList.contains('stacked')) {
        for (const cell of table.querySelectorAll('td')) {
          const label = cell.querySelector('.tbl-label');
          const head = table.tHead.rows[0].cells[cell.cellIndex];
          if (!label?.clientWidth || label.getAttribute('aria-hidden') !== 'true' || label.textContent !== head.textContent) {
            found.push(`${name}: missing or incorrect heading in column ${cell.cellIndex + 1}`);
            break;
          }
        }
      }
    }
    return found.slice(0, 8);
  },
  /* Text under 12 px or with too little contrast. Figures are measured at the size they are drawn. */
  text() {
    const small = [], faint = [];
    const rgb = (s) => (s.match(/[\d.]+/g) || []).map(Number);
    const light = ([r, g, b]) => { const f = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
    for (const e of document.querySelectorAll(document.getElementById('more') ? '.rm *' : 'main *, nav.toc *')) {
      if (![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) || e.closest('mjx-container, script, style')) continue;
      const r = e.getBoundingClientRect(), st = getComputedStyle(e);
      if (!r.width || st.visibility === 'hidden') continue;
      const svg = e.ownerSVGElement;
      const size = parseFloat(st.fontSize) * (svg ? svg.getBoundingClientRect().width / svg.viewBox.baseVal.width : 1);
      const words = e.textContent.trim().slice(0, 24);
      if (size < 11.95) small.push(`${size.toFixed(1)} ${words}`);
      if (svg) continue;                                       // figures.py measures the labels on what lies under them
      let a = e, ground = null;
      while (a && !ground) { const c = rgb(getComputedStyle(a).backgroundColor); if (c.length === 3 || c[3] === 1) ground = c; a = a.parentElement; }
      const [hi, lo] = [light(rgb(st.color)), light(ground || [255, 255, 255])].sort((p, q) => q - p);
      if ((hi + 0.05) / (lo + 0.05) < 4.5) faint.push(`${((hi + 0.05) / (lo + 0.05)).toFixed(1)} ${words}`);
    }
    return { small: [...new Set(small)].slice(0, 10), faint: [...new Set(faint)].slice(0, 10) };
  },
  formulas() {
    const walker = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT);
    const raw = [];
    while (walker.nextNode()) if (/\\[()[\]]/.test(walker.currentNode.data) && !walker.currentNode.parentElement.closest('script, style, code')) raw.push(walker.currentNode.data.slice(0, 40));
    return { set: document.querySelectorAll('mjx-container').length, errors: [...document.querySelectorAll('mjx-merror, [data-mjx-error]')].map((e) => e.textContent.slice(0, 60)), raw: raw.slice(0, 5) };
  },
  /* Labels that leave the drawing or lie on one another (2 px of both directions). */
  figures() {
    const found = [];
    const all = [...document.querySelectorAll('figure.lf svg')];
    for (const svg of all) {
      const name = svg.closest('figure').id, box = svg.getBoundingClientRect();
      if (box.width < 100 || box.height < 60) { found.push(`${name}: ${box.width}x${box.height}`); continue; }
      const labels = [...svg.querySelectorAll('text')].map((t) => ({ t: t.textContent.trim(), r: t.getBoundingClientRect() })).filter((l) => l.t);
      for (const { t, r } of labels) if (r.left < box.left - 1 || r.right > box.right + 1 || r.top < box.top - 1 || r.bottom > box.bottom + 1) found.push(`${name}: "${t}" leaves the figure`);
      labels.forEach((p, i) => labels.slice(i + 1).forEach((q) => {
        const x = Math.min(p.r.right, q.r.right) - Math.max(p.r.left, q.r.left), y = Math.min(p.r.bottom, q.r.bottom) - Math.max(p.r.top, q.r.top);
        if (x > 2 && y > 5) found.push(`${name}: "${p.t}" on "${q.t}" by ${x.toFixed(0)}x${y.toFixed(0)}`);
      }));
    }
    return { count: all.length, found };
  },
  openFolds() { document.querySelectorAll('main details').forEach((d) => { d.open = true; }); return document.querySelectorAll('main details').length; },
};

(async () => {
  let targets;
  for (let i = 0; i < 80; i++) { try { const port = fs.readFileSync(path.join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
  const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0, fails = 0;
  const pending = new Map(), logs = [];
  ws.addEventListener('message', (event) => {
    const m = JSON.parse(event.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type)) logs.push(m.params.args.map((a) => a.value || a.description).join(' '));
    else if (m.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
    else if (m.method === 'Log.entryAdded' && ['error', 'warning'].includes(m.params.entry.level)) logs.push(`${m.params.entry.text} ${m.params.entry.url || ''}`);
  });
  const send = (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
  const run = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.result?.exceptionDetails) throw new Error('page: ' + JSON.stringify(r.result.exceptionDetails.exception || r.result.exceptionDetails.text).slice(0, 400));
    return r.result?.result?.value;
  };
  const call = (name) => run(`(${inPage[name].toString().replace(/^\w+/, 'function')})()`);
  const check = (what, ok, detail) => { if (!ok) { fails++; console.log(`FAIL ${what}: ${JSON.stringify(detail)}`); } };
  const save = async (name, clip) => {
    const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { ...clip, scale: 1 } });
    fs.writeFileSync(path.join(outDir, name + '.png'), Buffer.from(s.result.data, 'base64'));
  };
  for (const domain of ['Runtime', 'Log', 'Page']) await send(domain + '.enable');

  for (const [name, width, height, phone, dark] of [['desk-light', 1280, 900, false, false], ['desk-dark', 1280, 900, false, true], ['phone-light', 400, 860, true, false], ['phone-dark', 400, 860, true, true]]) {
    await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: phone && !chapter });   // a chapter page gets its viewport line from the site
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
    await send('Page.navigate', { url: 'file:///' + page.replace(/\\/g, '/').replace(/^\//, '') });
    await sleep(600);
    for (let i = 0; i < 60 && !(await run('!!(window.MathJax && MathJax.startup && MathJax.startup.document && document.querySelector("mjx-container"))')); i++) await sleep(250);
    await run('Promise.all([MathJax.startup.promise, document.fonts.ready]).then(() => 1)');
    await sleep(400);

    const formulas = await call('formulas');
    check(`${name}: formulas`, formulas.set > 0 && !formulas.errors.length && !formulas.raw.length, formulas);
    let wide = await call('wide');
    check(`${name}: no sideways scroll`, !wide.length, wide);
    await save(`${name}-top`, { x: 0, y: 0, width, height });

    // the contents list: closed on a phone, the parts of the first lesson, and a click that leads to its part
    if (chapter) {
      const links = await run(`(() => { const a = [...document.querySelectorAll('nav a')].filter((x) => x.hash === '#more'); if (a.length) a[0].click(); return a.length; })()`);
      await sleep(900);
      const top = await run(`document.getElementById('more').getBoundingClientRect().top`);
      check(`${name}: the page's own list has the added part and leads to it`, links > 0 && top > -5 && top < 160, { links, top });
    } else {
      const toc = await run(`(() => { const d = document.getElementById('toc-details'); return { open: d.open, marked: document.querySelectorAll('#toc-list a.on').length, lessons: document.querySelectorAll('#toc-list > li').length, parts: [...document.querySelectorAll('#toc-list ol a')].map((a) => a.hash) }; })()`);
      check(`${name}: contents list ${phone ? 'closed' : 'open'}, with parts, one place marked`, toc.open !== phone && toc.lessons >= 2 && toc.parts.length >= 3 && toc.marked >= 1 && toc.marked <= 2, toc);
      const target = toc.parts[Math.floor(toc.parts.length / 2)];
      if (phone) await run(`document.getElementById('toc-details').open = true`);
      await run(`document.querySelector('#toc-list ol a[href="${target}"]').click()`);
      await sleep(500);
      const landed = await run(`(() => { const h = document.querySelector('${target}'); return { top: h.getBoundingClientRect().top, on: [...document.querySelectorAll('#toc-list a[aria-current]')].map((a) => a.hash), marked: document.querySelectorAll('#toc-list a.on').length, open: document.getElementById('toc-details').open }; })()`);
      check(`${name}: a click in the contents list leads to its part`, landed.top >= 0 && landed.top < 140 && landed.on[0] === target && landed.marked === 2 && landed.open !== phone, { target, ...landed });
    }

    const folds = await call('openFolds');
    await sleep(500);
    wide = await call('wide');
    check(`${name}: no sideways scroll with ${folds} folds open`, !wide.length, wide);
    const hints = await call('hints');
    check(`${name}: what goes on to the side says so (${hints.wide} figures)`, !hints.found.length, hints.found.slice(0, 8));
    const tables = await call('tables');
    check(`${name}: tables fit with their headings`, !tables.length, tables);
    if (!phone) check(`${name}: no inline formula wider than its paragraph`, !(await run(`[...document.querySelectorAll('mjx-container.mjx-wide')].filter((m) => !m.closest('dt')).length`)), 'write it as a display formula');
    const text = await call('text');
    check(`${name}: no text under 12 px`, !text.small.length, text.small);
    if (borrowed && dark) console.log(`${name}: the page takes its dark colours from the site's bar; look at the site's copy`);
    else check(`${name}: contrast of the text`, !text.faint.length, text.faint);
    const figures = await call('figures');
    check(`${name}: labels of the figures`, figures.count > 0 && !figures.found.length, figures.found);

    const total = await run('document.documentElement.scrollHeight');
    console.log(`${name}: ${formulas.set} formulas, ${figures.count} figures, ${folds} folds, ${total} px high`);
    if (withShots) {
      await run('window.scrollTo(0, 0)');
      await run(`document.querySelector('nav.toc')?.style.setProperty('position', 'static')`);
      const slice = phone ? 1700 : 1500;
      for (let y = 0, n = 1; y < total; y += slice, n++) await save(`${name}-${String(n).padStart(2, '0')}`, { x: 0, y, width, height: Math.min(slice, total - y) });
    }
  }
  const unknown = logs.filter((l) => !KNOWN.some((k) => k.test(l)));
  check('no console errors or warnings', !unknown.length, unknown.slice(0, 6));
  await send('Browser.close').catch(() => {});
  ws.close();
  browser.kill();
  console.log(fails ? `${fails} checks failed` : 'ALL CHECKS PASSED');
  process.exit(fails ? 1 : 0);
})().catch((error) => { console.error(error); browser.kill(); process.exit(1); });
