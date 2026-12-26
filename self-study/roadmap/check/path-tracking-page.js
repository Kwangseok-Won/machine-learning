// The controls of the interactive figure of path-tracking, used the way a reader uses them. usage (from the kit's folder):
//   node check/path-tracking-page.js out/ch14.html <empty scratch folder>
// 1280 px with mouse and keyboard, 400 px with touch, light and dark, and once with reduced motion. What the figure shows
// is held against the same functions run in Node (check/path-tracking.js holds those against the class code).
// The browser is Edge on the PC; BROWSER_EXE names another one. It takes a free debugging port itself.
const { spawn } = require('child_process');
const fs = require('fs');
const http = require('http');
const path = require('path');
const core = require('../widgets/path-tracking/widget.js');

const page = path.resolve(process.argv[2]), outDir = path.resolve(process.argv[3]);
fs.mkdirSync(outDir, { recursive: true });
const EXE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const profile = path.join(outDir, 'profile' + process.pid);
const browser = spawn(EXE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
  '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const getJson = (u) => new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => { d += c; }); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));

// ---- what the figure has to say
const { run: drive, short, num, VALUES } = core;
const kept = new Map();
const line = (m, v, l) => { const name = [m, v, l].join(); if (!kept.has(name)) kept.set(name, VALUES[m].map((x) => short(drive(m, x, v, l)))); return kept.get(name); };
const wanted = (m, x, v, l) => {
  const sim = drive(m, x, v, l);
  return [`${num(sim.seconds, 1)}초`, `${num(sim.mean, 3)}m`, `${num(sim.most, 3)}m`, core.verdict(m, x, v, l, sim, line(m, v, l))].join(' ');
};

(async () => {
  let targets;
  for (let i = 0; i < 80; i++) { try { const port = fs.readFileSync(path.join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
  const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0, fails = 0, checks = 0, view = '';
  const pending = new Map(), logs = [];
  ws.addEventListener('message', (event) => {
    const m = JSON.parse(event.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type)) logs.push(m.params.args.map((a) => a.value || a.description).join(' '));
    else if (m.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  });
  const send = (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
  const run = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.result?.exceptionDetails) throw new Error('page: ' + JSON.stringify(r.result.exceptionDetails.exception || r.result.exceptionDetails.text).slice(0, 400));
    return r.result?.result?.value;
  };
  const check = (what, good, detail) => { checks++; if (!good) { fails++; console.log(`FAIL ${view}, ${what}: ${JSON.stringify(detail)}`); } };
  const $ = (name) => `document.getElementById('path-tracking-${name}')`;
  const text = (name) => run(`${$(name)}.textContent`);
  const value = (name) => run(`${$(name)}.value`);
  const read = async () => (await Promise.all(['seconds', 'mean', 'most', 'verdict'].map(text))).join(' ');
  /* The place of a control, brought into the window first; at = 0 to 1 along its width, for a slider along the way of its thumb. */
  const spot = (name, at = 0.5) => run(`(() => { const e = ${$(name)}; e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(), t = e.type === 'range' ? 16 : 0; return [r.left + t / 2 + (r.width - t) * ${at}, r.top + r.height / 2]; })()`);
  const mouse = (type, [x, y], buttons = 0) => send('Input.dispatchMouseEvent', { type, x, y, button: type === 'mouseMoved' && !buttons ? 'none' : 'left', buttons, clickCount: type === 'mouseMoved' ? 0 : 1 });
  const click = async (name, at) => { const p = await spot(name, at); await mouse('mouseMoved', p); await mouse('mousePressed', p, 1); await mouse('mouseReleased', p); await sleep(60); };
  const drag = async (name, from, to) => {
    const a = await spot(name, from), b = await spot(name, to);
    await mouse('mouseMoved', a); await mouse('mousePressed', a, 1);
    for (let i = 1; i <= 8; i++) await mouse('mouseMoved', [a[0] + (b[0] - a[0]) * i / 8, a[1]], 1);
    await mouse('mouseReleased', b); await sleep(60);
  };
  const touch = (type, points) => send('Input.dispatchTouchEvent', { type, touchPoints: points.map(([x, y]) => ({ x, y })) });
  /* The browser takes a tap within a moment after a swipe as the end of the swipe, so a tap waits half a second. */
  const tap = async (name, at) => { const p = await spot(name, at); await sleep(500); await touch('touchStart', [p]); await sleep(40); await touch('touchEnd', []); await sleep(120); };
  const swipe = async (name, from, to) => {
    const a = await spot(name, from), b = await spot(name, to);
    await touch('touchStart', [a]);
    for (let i = 1; i <= 8; i++) { await touch('touchMove', [[a[0] + (b[0] - a[0]) * i / 8, a[1] + i % 2]]); await sleep(16); }
    await touch('touchEnd', []); await sleep(120);
  };
  const KEYS = { ArrowRight: 39, ArrowLeft: 37, ArrowDown: 40, Home: 36, End: 35, Tab: 9, Enter: 13, ' ': 32 };
  const key = async (name, times = 1) => {
    for (let i = 0; i < times; i++) {
      const code = { key: name, code: name === ' ' ? 'Space' : name, windowsVirtualKeyCode: KEYS[name] };
      await send('Input.dispatchKeyEvent', { type: 'keyDown', ...code, ...(name === 'Enter' ? { text: '\r' } : name === ' ' ? { text: ' ' } : {}) });
      await send('Input.dispatchKeyEvent', { type: 'keyUp', ...code });
    }
    await sleep(60);
  };
  const focus = (name) => run(`${$(name)}.focus()`);
  /* The curve of a new speed or lag is made in pieces, so the sentence may come a moment later. */
  const shows = async (what, m, x, v, l) => {
    for (let i = 0; i < 40 && (await read()) !== wanted(m, x, v, l); i++) await sleep(50);
    check(what, (await read()) === wanted(m, x, v, l), [await read(), wanted(m, x, v, l)]);
  };
  const open = async (width, height, phone, dark, still) => {
    view = `${width} px ${dark ? 'dark' : 'light'}${phone ? ' touch' : ''}${still ? ' reduced motion' : ''}`;
    await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: phone });
    await send('Emulation.setTouchEmulationEnabled', { enabled: phone });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }] });
    await send('Page.navigate', { url: 'file:///' + page.replace(/\\/g, '/').replace(/^\//, '') });
    await sleep(500);
    for (let i = 0; i < 40 && !(await run(`!!(${$('tools')} && !${$('tools')}.hidden)`)); i++) await sleep(200);
    for (let i = 0; i < 40 && !(await run('!!document.querySelector("mjx-container")')); i++) await sleep(250);
    await shows('the figure starts with the class setting', 'pursuit', 0.3, 0.4, 0.15);
    check('just before the corner', (await text('clock')) === '7.2초', await text('clock'));
    const size = await run(`(() => { const f = document.getElementById('path-tracking-widget'), w = f.getBoundingClientRect().width; return { page: document.documentElement.scrollWidth - innerWidth, out: [...f.querySelectorAll('svg, input, button, label')].filter((e) => e.getBoundingClientRect().right > f.getBoundingClientRect().right + 0.5).length, low: [...f.querySelectorAll('button, label[for$="guard"]')].filter((e) => e.offsetParent && e.getBoundingClientRect().height < 24).map((e) => e.id), w }; })()`);
    check('nothing is wider than the page or the figure, no control lower than 24 px', size.page <= 0 && !size.out && !size.low.length, size);
  };
  for (const domain of ['Runtime', 'Page']) await send(domain + '.enable');

  // ---- mouse
  await open(1280, 900, false, false, false);
  await click('play'); await sleep(500);
  check('a click plays on from there', (await text('play')) === '멈춤' && parseFloat(await text('clock')) > 7.5 && parseFloat(await text('clock')) < 12, [await text('play'), await text('clock')]);
  await click('play');
  const stopped = await text('clock'); await sleep(250);
  check('a second click stops', (await text('play')) === '재생' && (await text('clock')) === stopped, [await text('play'), stopped, await text('clock')]);
  await click('time', 0.95); await click('play'); await sleep(900);
  check('playing ends with the run', (await text('play')) === '처음부터 재생' && (await value('time')) === (await run(`${$('time')}.max`)), [await text('play'), await text('clock')]);
  await click('time', 0.5);
  const k = Number(await value('time'));
  check('a click on the time slider moves there', Math.abs(k - 126) <= 3 && (await text('clock')) === `${num(k / 10, 1)}초`, [k, await text('clock')]);
  await click('ahead'); await click('ahead'); await click('back');
  check('the two step buttons', Number(await value('time')) === k + 10, [k, await value('time')]);
  await drag('value', 3 / 27, 21 / 27);
  const far = VALUES.pursuit[Number(await value('value'))];
  check('dragging the lookahead distance', far > 1.05 && far < 1.35 && (await text('value-now')) === `${num(far, 2)}m`, [far, await text('value-now')]);
  await shows('and the figure follows', 'pursuit', far, 0.4, 0.15);
  await drag('speed', 1 / 7, 5 / 7);
  const v = Number(await value('speed')) / 10;
  await shows('dragging the speed', 'pursuit', far, v, 0.15);
  check('the curve of the class stays as a dashed line', (await run(`${$('plot')}.querySelectorAll('.base').length`)) === 1, 'no dashed curve');
  await click('by-stanley');
  await shows('a click on the other method', 'stanley', 2, v, 0.15);
  check('with its own slider', (await text('value-name')) === '이득 k' && (await text('value-now')) === '2.0', [await text('value-name'), await text('value-now')]);
  await click('by-pursuit');
  await shows('and back: the distance is still there', 'pursuit', far, v, 0.15);
  await click('reset');
  await shows('back to the first picture', 'pursuit', 0.3, 0.4, 0.15);
  check('at its time', (await text('clock')) === '7.2초' && (await run(`${$('plot')}.querySelectorAll('.base').length`)) === 0, await text('clock'));

  // ---- keyboard
  await focus('value'); await key('ArrowLeft', 3);
  check('0.15 m by arrow keys', (await text('value-now')) === '0.15m' && (await run(`${$('value')}.getAttribute('aria-valuetext')`)) === '0.15m', await text('value-now'));
  await shows('which swings', 'pursuit', 0.15, 0.4, 0.15);
  await focus('speed'); await key('End');
  await shows('at the highest speed', 'pursuit', 0.15, 1, 0.15);
  await focus('lag'); await key('Home');
  await shows('without lag', 'pursuit', 0.15, 1, 0);
  await key('End');
  await shows('with the longest lag it leaves the path far behind', 'pursuit', 0.15, 1, 0.3);
  check('a value over the scale is an arrow at the upper edge', (await run(`${$('plot')}.querySelectorAll('path.dot').length`)) === 1, 'no arrow');
  await focus('by-pursuit'); await key('ArrowRight');
  await shows('an arrow key changes the method', 'stanley', 2, 1, 0.3);
  await focus('play');
  const order = [];
  for (let i = 0; i < 7; i++) { await key('Tab'); order.push(await run('document.activeElement.id.replace("path-tracking-", "")')); }
  check('the Tab key goes through the controls in reading order', order.join() === 'back,ahead,by-stanley,value,speed,lag,reset', order);
  await key('Enter');
  await shows('Enter on the last button takes everything back', 'pursuit', 0.3, 0.4, 0.15);

  // ---- touch
  for (const dark of [false, true]) {
    await open(400, 860, true, dark, false);
    check('the three buttons under the time stand in one row', (await run(`new Set(['play', 'back', 'ahead'].map((n) => Math.round(document.getElementById('path-tracking-' + n).getBoundingClientRect().top))).size`)) === 1, 'more than one row');
    await tap('play'); await sleep(500);
    check('a tap plays', (await text('play')) === '멈춤' && parseFloat(await text('clock')) > 7.5, [await text('play'), await text('clock')]);
    await tap('play');
    check('a second tap stops', (await text('play')) === '재생', await text('play'));
    const top = await run('scrollY');
    await swipe('time', 0.3, 0.9);
    check('a finger moves the time, the page stays', Math.abs(Number(await value('time')) - 227) < 14 && Math.abs((await run('scrollY')) - top) < 400 && (await run('scrollX')) === 0, [await value('time'), top, await run('scrollY'), await run('scrollX')]);
    await swipe('speed', 1 / 7, 5 / 7);
    const fast = Number(await value('speed')) / 10;
    check('a finger moves the speed', fast >= 0.7 && fast <= 0.9, fast);
    await shows('and the figure follows', 'pursuit', 0.3, fast, 0.15);
    const before = await run(`${$('value')}.getBoundingClientRect().top + scrollY`);
    await tap('by-stanley');
    await shows('a tap changes the method', 'stanley', 2, fast, 0.15);
    check('the sliders stay where they are', Math.abs((await run(`${$('value')}.getBoundingClientRect().top + scrollY`)) - before) < 1, before);
    await tap('reset');
    await shows('a tap takes everything back', 'pursuit', 0.3, 0.4, 0.15);
  }

  // ---- dark, and reduced motion
  await open(1280, 900, false, true, false);
  await open(1280, 900, false, false, true);
  check('no play button with reduced motion', await run(`${$('play')}.hidden && !${$('play')}.offsetParent`), 'the button is there');
  await focus('time'); await key('Home'); await click('ahead'); await click('ahead'); await click('ahead');
  check('the steps move the robot without it', (await text('clock')) === '3.0초', await text('clock'));

  view = 'all views';
  check('no console errors or warnings', !logs.length, logs.slice(0, 5));
  await send('Browser.close').catch(() => {});
  ws.close();
  browser.kill();
  console.log(fails ? `${fails} of ${checks} checks failed` : `${checks} checks`);
  console.log(fails ? 'FAILED' : 'ALL CHECKS PASSED');
  process.exit(fails ? 1 : 0);
})().catch((error) => { console.error(error); browser.kill(); process.exit(1); });
