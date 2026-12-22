// Load every exercise in headless Edge and check it: a demo page with the five places of places.json in page
// order, the chapter style (robotics/ch12/page/style.css without its runner blocks) and MathJax, served over
// HTTP from an empty scratch folder. Adapted from robotics/ch4/page/check_page.js: debugging ports 11600 to
// 11649, HTTP ports 11650 to 11699, an own profile folder in the scratch folder.
// For desktop 1280 and phone 400, light and dark: nothing of an exercise loads before the reader comes near,
// every exercise mounts, console errors and exceptions, formula errors, horizontal page scroll, elements wider
// than the page, inputs without a label, SVG text under 10 px; then controls are driven (a pointer press must
// move the start of the rule scene, keys move the point P and the search probe, buttons) and, with reduced
// motion, the play buttons must jump to the end. Screenshots of every exercise go to the scratch folder.
// usage: node check/check_widgets.js <empty scratch dir>
import { spawn } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const WIDGETS = resolve(HERE, '..');
const STYLE = resolve(WIDGETS, '..', '..', 'ch12', 'page', 'style.css');
const out = resolve(process.argv[2] || '');
if (!process.argv[2]) {
  console.error('usage: node check/check_widgets.js <empty scratch dir>');
  process.exit(2);
}
mkdirSync(out, { recursive: true });
if (readdirSync(out).length) {
  console.error(`${out} is not empty`);
  process.exit(2);
}

// ---------------------------------------------------------------- the demo page
const places = JSON.parse(readFileSync(join(WIDGETS, 'places.json'), 'utf8'));
const site = join(out, 'site');
mkdirSync(join(site, 'widgets', 'data'), { recursive: true });
for (const f of places.runtime_files) copyFileSync(join(WIDGETS, f), join(site, 'widgets', f));
let css = '';
let skip = false;
for (const line of readFileSync(STYLE, 'utf8').split(/\r?\n/)) {
  if (line.trim() === '/* @if runner */') skip = true;
  else if (line.trim() === '/* @end */') skip = false;
  else if (!skip && !line.trim().startsWith('/* @if')) css += `${line}\n`;
}
const order = ['rule', 'search', 'forces', 'trapezoid', 'timing'];
const filler = (n) => Array.from({ length: n }, () => '<p>본문 자리입니다. 실습은 읽는 사람이 가까이 올 때 불러옵니다.</p>').join('\n');
const body = order
  .map((key) => {
    const p = places.widgets.find((w) => w.key === key);
    return `<h2>${p.section}</h2>\n${filler(3)}\n${p.html}\n${filler(6)}`;
  })
  .join('\n');
writeFileSync(
  join(site, 'index.html'),
  `<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ch13 widgets check</title><link rel="icon" href="data:,"><style>${css}</style>
<script src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js" async></script>
</head><body><main style="max-width:880px;margin:0 auto;padding:16px">
<h1>13장 실습 검사 페이지</h1><p>\\(x^2\\) 수식 확인용 한 줄입니다.</p>
<div style="height:2600px">${filler(4)}</div>
${body}
</main><script type="module" src="widgets/loader.js"></script></body></html>`,
);

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8' };
const server = createServer((req, res) => {
  const path = join(site, decodeURIComponent(new URL(req.url, 'http://x').pathname).replace(/^\/+/, '') || 'index.html');
  const file = path.endsWith('/') || !extname(path) ? join(path, 'index.html') : path;
  if (!file.startsWith(site) || !existsSync(file)) {
    res.writeHead(404);
    res.end();
    return;
  }
  res.writeHead(200, { 'content-type': TYPES[extname(file)] || 'application/octet-stream' });
  res.end(readFileSync(file));
});
const httpPort = 11650 + Math.floor(Math.random() * 50);
await new Promise((r) => server.listen(httpPort, '127.0.0.1', r));

// ---------------------------------------------------------------- the browser
const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = 11600 + Math.floor(Math.random() * 50);
const prof = join(out, `profile${port}`);
const edge = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let targets;
for (let i = 0; i < 80 && !targets; i++) {
  try {
    targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  } catch {
    await sleep(250);
  }
}
const page = targets.find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let id = 0;
const pending = new Map();
const logs = [];
ws.addEventListener('message', (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    pending.get(m.id)(m);
    pending.delete(m.id);
  } else if (m.method === 'Runtime.consoleAPICalled' && (m.params.type === 'error' || m.params.type === 'warning')) {
    logs.push(`${m.params.type}: ${m.params.args.map((a) => a.value || a.description).join(' ')}`);
  } else if (m.method === 'Runtime.exceptionThrown') {
    const d = m.params.exceptionDetails;
    logs.push(`exception: ${d.exception ? d.exception.description : d.text}`);
  } else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') {
    logs.push(`log: ${m.params.entry.text} ${m.params.entry.url || ''}`);
  }
});
const send = (method, params = {}) =>
  new Promise((r) => {
    const i = ++id;
    pending.set(i, r);
    ws.send(JSON.stringify({ id: i, method, params }));
  });
const ev = async (expr) => {
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.result?.exceptionDetails) return { error: r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text };
  return r.result?.result?.value;
};
const key = async (k, code, shift = false) => {
  for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: k, code, windowsVirtualKeyCode: { ArrowRight: 39, ArrowLeft: 37, ArrowUp: 38, ArrowDown: 40 }[k], modifiers: shift ? 8 : 0 });
};
const click = async (x, y) => {
  for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 });
};
await send('Runtime.enable');
await send('Log.enable');
await send('Page.enable');

const url = `http://127.0.0.1:${httpPort}/index.html`;
const report = [];
const STATIC = `(() => {
  const de = document.documentElement;
  const loaded = performance.getEntriesByType('resource').map((e) => e.name.split('/').pop());
  const unlabelled = [...document.querySelectorAll('.widget input, .widget select, .widget button')].filter((e) => {
    if (e.tagName === 'BUTTON') return !e.textContent.trim() && !e.getAttribute('aria-label');
    if (e.closest('label') || e.getAttribute('aria-label')) return false;
    return !(e.id && document.querySelector('label[for="' + e.id + '"]'));
  }).length;
  const wide = [...document.querySelectorAll('.widget *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width && r.right > de.clientWidth + 1; }).slice(0, 5).map((e) => e.tagName + '.' + (e.getAttribute('class') || '') + ':' + Math.round(e.getBoundingClientRect().right));
  return { scrollW: de.scrollWidth, clientW: de.clientWidth, mjx: document.querySelectorAll('mjx-container').length,
    mjxErr: document.querySelectorAll('mjx-merror, [data-mjx-error]').length,
    mounted: [...document.querySelectorAll('.widget[data-widget]')].map((w) => w.dataset.widget + ':' + (w.dataset.mounted || '-')).join(' '),
    smallText: [...document.querySelectorAll('.widget svg.plot text')].filter((e) => { const h = e.getBoundingClientRect().height; return h > 0 && h < 10; }).slice(0, 5).map((e) => e.closest('.widget').dataset.widget + ':' + e.textContent + ':' + e.getBoundingClientRect().height.toFixed(1)),
    widgetScripts: loaded.filter((n) => /^(forces|search|trapezoid|timing|rule|ui|models)\\.js$|\\.json$/.test(n)), unlabelled, wide };
})()`;

// drive the controls of every exercise; each returns a list of failed expectations
const DRIVE = `(async () => {
  const bad = [];
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const W = (k) => document.querySelector('.widget[data-widget="' + k + '"]');
  const txt = (el) => el.textContent;
  const setRange = (input, v) => { input.value = String(v); input.dispatchEvent(new Event('input', { bubbles: true })); };
  const btn = (w, t) => [...w.querySelectorAll('button')].find((b) => b.textContent.trim() === t);
  // rule: defaults show the b01 numbers; rule 2 off reaches the goal through the wall; start (0, 2.3) reaches the goal
  { const w = W('rule'); const r = w.querySelectorAll('.readout')[0];
    if (!/목표까지 1\\.300m/.test(txt(r)) || !/0\\.200m/.test(txt(r)) || !/y 0\\.050m/.test(txt(r))) bad.push('rule: b01 numbers ' + txt(r));
    const boxes = w.querySelectorAll('input[type=checkbox]'); boxes[0].click(); await wait(50);
    if (!/벽 안에/.test(txt(w.querySelector('.status')))) bad.push('rule: rule 2 off status ' + txt(w.querySelector('.status')));
    boxes[0].click(); btn(w, '(0, 2.3)').click(); await wait(50);
    if (!/목표에 닿았습니다/.test(txt(w.querySelector('.status')))) bad.push('rule: start (0, 2.3) ' + txt(w.querySelector('.status')));
    btn(w, '교안 그림으로 (b01)').click(); boxes[2].click(); await wait(50);
    if (!/마지막 10초/.test(txt(w.querySelector('svg.plot')))) bad.push('rule: zoom label ' + boxes[2].checked + ' ' + txt(w.querySelector('svg.plot')).slice(0, 60));
    boxes[2].click(); }
  // forces: to the stop, pull 1.298 and sum 0; roll from the start ends at 1.702
  { const w = W('forces'); btn(w, '수업 값으로').click(); btn(w, '멈춘 자리로').click(); await wait(50);
    const r = txt(w.querySelector('.readout'));
    if (!/P \\(1\\.702, 1\\.000\\)/.test(r) || !/크기 1\\.298/.test(r) || !/0\\.90745/.test(r)) bad.push('forces: stop readout ' + r);
    btn(w, '수업 값으로').click(); btn(w, '여기서 공 굴리기').click(); await wait(50);
    if (!/60초 뒤 \\(1\\.702, 1\\.000\\), 목표까지 1\\.298m/.test(txt(w.querySelector('p.w-small')))) bad.push('forces: roll ' + txt(w.querySelector('p.w-small'))); }
  // trapezoid: lab19a (2, 2) gives 2.000 s; 0.3 rad is a triangle with 0.774 measured
  { const w = W('trapezoid'); btn(w, '(2, 2)').click(); await wait(30);
    if (!/수업 함수 2\\.000초/.test(txt(w))) bad.push('trapezoid: (2, 2)');
    btn(w, '0.3rad').click(); await wait(30);
    if (!/삼각형/.test(txt(w)) || !/0\\.774rad\\/s/.test(txt(w)) || !/0\\.775초/.test(txt(w))) bad.push('trapezoid: 0.3 rad'); }
  // timing: 0 attempts of the deck's run take 21.086 s; this computer's run 24.086 s; bend r 0.1 gives 0.45
  { const w = W('timing'); const radios = w.querySelectorAll('input[type=radio]');
    [...radios].find((x) => x.value === '0').click(); await wait(30);
    if (!/걸리는 시간 21\\.086초/.test(txt(w))) bad.push('timing: 0 attempts');
    [...radios].find((x) => x.value === 'class').click(); await wait(30);
    if (!/걸리는 시간 24\\.086초/.test(txt(w))) bad.push('timing: class run');
    [...radios].find((x) => x.value === 'patched').click(); [...radios].find((x) => x.value === '50').click();
    btn(w, 'r = 0.1').click(); await wait(30);
    if (!/0\\.45rad\\/s/.test(txt(w))) bad.push('timing: bend'); }
  // search: thumbnails show the class figure's counts; b07 A* Manhattan gives 12.338 m and 231 cells; overestimates 21243
  { const w = W('search'); const t = txt(w.querySelector('.w-thumbs'));
    if (!/20993/.test(t) || !/3786/.test(t) || !/1446/.test(t)) bad.push('search: thumbnails ' + t);
    const pick = (v) => [...w.querySelectorAll('input[type=radio]')].find((x) => x.value === v).click();
    pick('b07'); pick('A*'); pick('manhattan'); btn(w, '끝까지').click(); await wait(50);
    if (!/12\\.338m, 219걸음/.test(txt(w)) || !/펼친 칸 231,/.test(txt(w))) bad.push('search: b07 Manhattan ' + txt(w.querySelector('.readout')));
    w.querySelector('input[type=checkbox]').click(); await wait(100);
    if (!/22176칸 중 진짜 남은 거리보다 크게 어림한 칸 21243개 \\(가장 크게 넘친 것 2\\.900m\\)/.test(txt(w))) bad.push('search: overestimates');
    w.querySelector('input[type=checkbox]').click(); pick('b05'); pick('octile'); pick('Dijkstra'); await wait(30); }
  return bad;
})()`;

for (const [name, width, mobile] of [['desktop', 1280, false], ['phone', 400, true]]) {
  for (const dark of [false, true]) {
    logs.length = 0;
    await send('Emulation.setDeviceMetricsOverride', { width, height: mobile ? 860 : 900, deviceScaleFactor: 1, mobile });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: 'no-preference' }] });
    await send('Page.navigate', { url });
    await sleep(1500);
    for (let i = 0; i < 40; i++) {
      if (await ev('!!(window.MathJax && MathJax.startup && document.querySelectorAll("mjx-container").length)')) break;
      await sleep(400);
    }
    const before = await ev(STATIC);
    const shots = [];
    for (const k of order) {
      await ev(`document.querySelector('.widget[data-widget="${k}"]').scrollIntoView({block:'start', behavior:'instant'})`);
      for (let i = 0; i < 30; i++) {
        if ((await ev(`document.querySelector('.widget[data-widget="${k}"]').dataset.mounted`)) === 'true') break;
        await sleep(200);
      }
      await sleep(400);
      const rect = await ev(`(() => { const r = document.querySelector('.widget[data-widget="${k}"]').getBoundingClientRect(); return { x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height }; })()`);
      const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: rect.x, y: rect.y, width: rect.w, height: Math.min(rect.h, 3000), scale: 1 } });
      const file = `${name}${dark ? '_dark' : ''}_${k}.png`;
      writeFileSync(join(out, file), Buffer.from(shot.result.data, 'base64'));
      shots.push(file);
    }
    const after = await ev(STATIC);
    // keyboard: move the point P of forces with the arrow key, and the probe of search
    await ev(`document.querySelector('.widget[data-widget="forces"]').scrollIntoView({block:'start', behavior:'instant'})`);
    await sleep(300);
    await ev(`document.querySelector('.widget[data-widget="forces"] .handle').focus()`);
    const p0 = await ev(`document.querySelector('.widget[data-widget="forces"] .readout').textContent.slice(0, 20)`);
    await key('ArrowRight', 'ArrowRight', true);
    await sleep(100);
    const p1 = await ev(`document.querySelector('.widget[data-widget="forces"] .readout').textContent.slice(0, 20)`);
    await ev(`document.querySelector('.widget[data-widget="search"]').scrollIntoView({block:'start', behavior:'instant'})`);
    await sleep(300);
    await ev(`document.querySelector('.widget[data-widget="search"] .w-map').focus()`);
    await key('ArrowUp', 'ArrowUp');
    await sleep(100);
    const probe = await ev(`[...document.querySelectorAll('.widget[data-widget="search"] .readout')][1].textContent.slice(0, 40)`);
    // a pointer click on the rule scene moves the start
    await ev(`document.querySelector('.widget[data-widget="rule"]').scrollIntoView({block:'start', behavior:'instant'})`);
    await sleep(300);
    const at = await ev(`(() => { const s = document.querySelector('.widget[data-widget="rule"] svg.plot'); window.__pd = 0; s.addEventListener('pointerdown', () => window.__pd++); const r = s.getBoundingClientRect(); return [r.left + r.width * 0.06, r.top + r.height * 0.2]; })()`);
    await click(at[0], at[1]);
    await sleep(100);
    const moved = await ev(`window.__pd + ' ' + document.elementFromPoint(${at[0]}, ${at[1]})?.tagName + ' ' + [...document.querySelectorAll('.widget[data-widget="rule"] output')].map((o) => o.textContent).join(' ')`);
    await ev(`[...document.querySelectorAll('.widget[data-widget="rule"] button')].find((b) => b.textContent === '교안 그림으로 (b01)').click()`);
    const driven = await ev(DRIVE);
    report.push({ name, dark, before, after, keyboard: { forcesBefore: p0, forcesAfter: p1, searchProbe: probe, ruleOutputs: moved }, driven, shots, logs: [...logs] });
  }
}

// reduced motion: the play buttons jump to the end instead of animating
await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
logs.length = 0;
await send('Page.navigate', { url });
await sleep(1500);
for (const k of order) {
  await ev(`document.querySelector('.widget[data-widget="${k}"]').scrollIntoView({block:'start', behavior:'instant'})`);
  for (let i = 0; i < 30; i++) {
    if ((await ev(`document.querySelector('.widget[data-widget="${k}"]').dataset.mounted`)) === 'true') break;
    await sleep(200);
  }
}
const reduced = await ev(`(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const W = (k) => document.querySelector('.widget[data-widget="' + k + '"]');
  const btn = (w, t) => [...w.querySelectorAll('button')].find((b) => b.textContent.trim() === t);
  const res = {};
  const rule = W('rule'); const time = rule.querySelector('input[type=range]');
  time.value = '0'; time.dispatchEvent(new Event('input', { bubbles: true }));
  btn(rule, '재생').click(); await wait(60); res.rule = time.value;
  const search = W('search'); btn(search, '처음으로').click(); btn(search, '재생').click(); await wait(60);
  res.search = /찾은 길/.test(search.querySelector('.readout').textContent);
  const timing = W('timing'); const t = timing.querySelector('input[type=range]');
  t.value = '0'; t.dispatchEvent(new Event('input', { bubbles: true })); btn(timing, '재생').click(); await wait(60); res.timing = t.value;
  return res;
})()`);
report.push({ name: 'reduced-motion', reduced, logs: [...logs] });

writeFileSync(join(out, 'report.json'), JSON.stringify(report, null, 1));
let failed = 0;
for (const r of report) {
  if (r.name === 'reduced-motion') {
    const ok = r.reduced.rule === '600' && r.reduced.search === true && r.reduced.timing === '1000' && !r.logs.length;
    if (!ok) failed++;
    console.log(`reduced motion: rule ${r.reduced.rule}, search done ${r.reduced.search}, timing ${r.reduced.timing}, logs ${r.logs.length} ${ok ? 'OK' : 'FAIL'}`);
    continue;
  }
  const b = r.before;
  const a = r.after;
  const problems = [];
  if (b.widgetScripts.length) problems.push(`loaded before scrolling: ${b.widgetScripts.join(' ')}`);
  if (/:(true|loading)/.test(b.mounted)) problems.push(`mounted before scrolling: ${b.mounted}`);
  if (/:(?!true)/.test(a.mounted)) problems.push(`not mounted: ${a.mounted}`);
  if (a.scrollW > a.clientW) problems.push(`horizontal scroll ${a.scrollW} > ${a.clientW}`);
  if (a.wide.length) problems.push(`wide: ${a.wide.join(' ')}`);
  if (a.unlabelled) problems.push(`unlabelled inputs ${a.unlabelled}`);
  if (a.smallText.length) problems.push(`svg text under 10 px: ${a.smallText.join(' ')}`);
  if (!/-0\.15 1\.95/.test(r.keyboard.ruleOutputs)) problems.push(`pointer: rule start did not move (${r.keyboard.ruleOutputs})`);
  if (a.mjxErr || !a.mjx) problems.push(`MathJax ${a.mjx} errors ${a.mjxErr}`);
  if (r.keyboard.forcesBefore === r.keyboard.forcesAfter) problems.push('keyboard: P did not move');
  if (!/^칸 \(/.test(r.keyboard.searchProbe || '')) problems.push(`keyboard: search probe ${r.keyboard.searchProbe}`);
  if (Array.isArray(r.driven) ? r.driven.length : true) problems.push(`controls: ${JSON.stringify(r.driven)}`);
  if (r.logs.length) problems.push(`logs: ${r.logs.slice(0, 5).join(' | ')}`);
  if (problems.length) failed++;
  console.log(`${r.name}${r.dark ? '-dark' : ''}: ${problems.length ? problems.join('; ') : 'OK'} (mjx ${a.mjx}, rule start outputs ${r.keyboard.ruleOutputs.slice(0, 40)})`);
}
ws.send(JSON.stringify({ id: ++id, method: 'Browser.close' }));
await sleep(1000);
ws.close();
edge.kill();
server.close();
console.log(failed ? `${failed} configurations with problems` : 'ALL CHECKS PASSED');
process.exit(failed ? 1 : 0);
