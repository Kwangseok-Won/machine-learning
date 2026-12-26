// The controls of the interactive figure of impedance-control, used the way a reader uses them. usage (from the kit's folder):
//   node check/impedance-control-page.js out/ch15.html <empty scratch folder>
// 1280 px with mouse and keyboard, 400 px with touch, light and dark, and once with reduced motion. What the figure shows
// is held against the same functions run in Node (check/impedance-control.js holds those against MuJoCo).
// The browser is Edge on the PC; BROWSER_EXE names another one. The debugging port is taken from 11100 to 11199.
const { spawn } = require('child_process');
const fs = require('fs');
const http = require('http');
const path = require('path');
const core = require('../widgets/impedance-control/widget.js');

const page = path.resolve(process.argv[2]), outDir = path.resolve(process.argv[3]);
fs.mkdirSync(outDir, { recursive: true });
const EXE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = 11100 + Math.floor(Math.random() * 100);
const browser = spawn(EXE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
  `--remote-debugging-port=${port}`, `--user-data-dir=${path.join(outDir, 'profile' + port)}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const getJson = (u) => new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => { d += c; }); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));

// ---- what the figure has to say
const END = core.STEPS;
const wanted = (kp, mm, guard, k) => {
  const sim = core.run(kp, mm / 1000, guard);
  return [`${core.fixed(Math.abs(sim.hand[k] - sim.target[k]) * 1000, 1)}mm`, `${core.fixed(sim.carried[k], 2)}N${sim.carried[k] < -0.005 ? ' (누르는 힘)' : ''}`, `${core.fixed(sim.force[k], 2)}N`].join(' ');
};
const says = (kp, mm, guard) => core.verdict(kp, mm / 1000, guard, core.run(kp, mm / 1000, guard));

(async () => {
  let targets;
  for (let i = 0; i < 80; i++) { try { targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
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
  const $ = (name) => `document.getElementById('impedance-control-${name}')`;
  const text = (name) => run(`${$(name)}.textContent`);
  const value = (name) => run(`${$(name)}.value`);
  const read = async () => (await Promise.all(['gap', 'carried', 'force'].map(text))).join(' ');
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
  const shows = async (what, kp, mm, guard, k = END) => check(what, (await text('verdict')) === says(kp, mm, guard) && (await read()) === wanted(kp, mm, guard, k), [await text('verdict'), await read(), wanted(kp, mm, guard, k)]);
  const open = async (width, height, phone, dark, still) => {
    view = `${width} px ${dark ? 'dark' : 'light'}${phone ? ' touch' : ''}${still ? ' reduced motion' : ''}`;
    await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: phone });
    await send('Emulation.setTouchEmulationEnabled', { enabled: phone });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }] });
    await send('Page.navigate', { url: 'file:///' + page.replace(/\\/g, '/').replace(/^\//, '') });
    await sleep(500);
    for (let i = 0; i < 40 && !(await run(`!!(${$('tools')} && !${$('tools')}.hidden)`)); i++) await sleep(200);
    for (let i = 0; i < 40 && !(await run('!!document.querySelector("mjx-container")')); i++) await sleep(250);
    await shows('the figure starts with the class setting, at the end', 1000, 10, false);
    const size = await run(`(() => { const f = document.getElementById('impedance-control-widget'), w = f.getBoundingClientRect().width; return { page: document.documentElement.scrollWidth - innerWidth, out: [...f.querySelectorAll('svg, input, button, label')].filter((e) => e.getBoundingClientRect().right > f.getBoundingClientRect().right + 0.5).length, low: [...f.querySelectorAll('button, label[for$="guard"]')].filter((e) => e.offsetParent && e.getBoundingClientRect().height < 24).map((e) => e.id), w }; })()`);
    check('nothing is wider than the page or the figure, no control lower than 24 px', size.page <= 0 && !size.out && !size.low.length, size);
  };
  for (const domain of ['Runtime', 'Page']) await send(domain + '.enable');

  // ---- mouse
  await open(1280, 900, false, false, false);
  await click('play'); await sleep(500);
  check('a click plays from the start', (await text('play')) === '멈춤' && parseFloat(await text('clock')) > 0.1 && parseFloat(await text('clock')) < 1, [await text('play'), await text('clock')]);
  await click('play');
  const stopped = await text('clock'); await sleep(250);
  check('a second click stops', (await text('play')) === '재생' && (await text('clock')) === stopped, [await text('play'), stopped, await text('clock')]);
  await click('play'); await sleep(3400);
  check('playing ends at 1.5 s', (await text('clock')) === '1.50초' && (await text('play')) === '처음부터 재생' && (await read()) === wanted(1000, 10, false, END), [await text('clock'), await text('play')]);
  await click('time', 60 / 150);
  const k = Number(await value('time'));
  check('a click on the time slider moves there', Math.abs(k - 60) <= 2 && (await text('clock')) === `${(k / 100).toFixed(2)}초` && (await read()) === wanted(1000, 10, false, k), [k, await text('clock'), await read(), wanted(1000, 10, false, k)]);
  await click('ahead'); await click('ahead'); await click('back');
  check('the two step buttons', Number(await value('time')) === k + 5, [k, await value('time')]);
  await drag('kp', 9 / 14, 4 / 14);
  const soft = Number(await value('kp'));
  check('dragging the stiffness', soft >= 400 && soft <= 600 && (await text('kp-now')) === `${soft}N/m`, [soft, await text('kp-now')]);
  await shows('and the figure follows at the same time', soft, 10, false, k + 5);
  await click('guard');
  check('a click on the box', await run(`${$('guard')}.checked`), 'not checked');
  check('the curve without stopping stays in the figure', (await run(`${$('plot')}.querySelectorAll('.base').length`)) === 1, 'no dashed curve');
  await run(`document.querySelector('label[for="impedance-control-guard"]').click()`);
  check('a click on its label', !(await run(`${$('guard')}.checked`)), 'still checked');
  await click('reset');
  await shows('back to the first picture', 1000, 10, false);

  // ---- keyboard
  await focus('kp'); await key('ArrowLeft', 8);
  check('200 N/m by arrow keys', (await value('kp')) === '200' && (await run(`${$('kp')}.getAttribute('aria-valuetext')`)) === '200N/m', await value('kp'));
  await shows('which presses with 3.96 N', 200, 10, false);
  await focus('depth'); await key('ArrowLeft', 15);
  check('5 mm above the table by arrow keys', (await value('depth')) === '-5' && (await text('depth-now')) === '탁자보다 5mm 위', [await value('depth'), await text('depth-now')]);
  await shows('the hand keeps half of the weight', 200, -5, false);
  await focus('guard'); await key(' ');
  await shows('and stopping changes nothing there', 200, -5, true);
  await focus('kp'); await key('End');
  await shows('a stiff hand stays above the table', 1500, -5, true);
  await focus('depth'); await key('End');
  await shows('stopping with the stiffest spring and the deepest target', 1500, 15, true);
  await focus('depth'); await key('ArrowLeft', 15);
  check('the table at the right height', (await text('depth-now')) === '탁자와 같은 높이', await text('depth-now'));
  await focus('play');
  const order = [];
  for (let i = 0; i < 6; i++) { await key('Tab'); order.push(await run('document.activeElement.id.replace("impedance-control-", "")')); }
  check('the Tab key goes through the controls in reading order', order.join() === 'back,ahead,kp,depth,guard,reset', order);
  await key('Enter');
  await shows('Enter on the last button takes everything back', 1000, 10, false);

  // ---- touch
  for (const dark of [false, true]) {
    await open(400, 860, true, dark, false);
    check('the three buttons under the time stand in one row', (await run(`new Set(['play', 'back', 'ahead'].map((n) => Math.round(document.getElementById('impedance-control-' + n).getBoundingClientRect().top))).size`)) === 1, 'more than one row');
    await tap('play'); await sleep(500);
    check('a tap plays', (await text('play')) === '멈춤' && parseFloat(await text('clock')) > 0.1, [await text('play'), await text('clock')]);
    await tap('play');
    check('a second tap stops', (await text('play')) === '재생', await text('play'));
    const top = await run('scrollY');
    await swipe('time', 0.2, 0.9);
    check('a finger moves the time, the page stays', Math.abs(Number(await value('time')) - 135) < 8 && Math.abs((await run('scrollY')) - top) < 400 && (await run('scrollX')) === 0, [await value('time'), top, await run('scrollY'), await run('scrollX')]);
    await swipe('depth', 20 / 25, 6 / 25);
    const mm = Number(await value('depth')), place = Number(await value('time'));
    check('a finger moves the target', mm >= -6 && mm <= -2, mm);
    await tap('guard');
    check('a tap ticks the box', await run(`${$('guard')}.checked`), 'not checked');
    await shows('and the figure follows', 1000, mm, true, place);
    check('the box stays ticked', (await run(`${$('plot')}.querySelectorAll('.base').length`)) === 1, 'no dashed curve');
    await tap('reset');
    await shows('a tap takes everything back', 1000, 10, false);
  }

  // ---- dark, and reduced motion
  await open(1280, 900, false, true, false);
  await open(1280, 900, false, false, true);
  check('no play button with reduced motion', await run(`${$('play')}.hidden && !${$('play')}.offsetParent`), 'the button is there');
  await focus('time'); await key('Home'); await click('ahead'); await click('ahead'); await click('ahead');
  check('the steps move the box without it', (await text('clock')) === '0.15초' && (await read()) === wanted(1000, 10, false, 15), [await text('clock'), await read()]);

  view = 'all views';
  check('no console errors or warnings', !logs.length, logs.slice(0, 5));
  await send('Browser.close').catch(() => {});
  ws.close();
  browser.kill();
  console.log(fails ? `${fails} of ${checks} checks failed` : `${checks} checks`);
  console.log(fails ? 'FAILED' : 'ALL CHECKS PASSED');
  process.exit(fails ? 1 : 0);
})().catch((error) => { console.error(error); browser.kill(); process.exit(1); });
