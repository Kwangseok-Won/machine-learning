// The controls of the interactive figure of saving-a-policy, used the way a reader uses them. usage (from the kit's folder):
//   node check/saving-a-policy-page.js out/ch17.html <empty scratch folder>
// 1280 px with mouse and keyboard, 400 px with touch, light and dark, and once with reduced motion. What the figure shows
// is held against the same functions run in Node (check/saving-a-policy.js holds those against PyTorch and MuJoCo).
// The browser is Edge on the PC; BROWSER_EXE names another one. The browser takes a free debugging port itself.
const { spawn } = require('child_process');
const fs = require('fs');
const http = require('http');
const path = require('path');
const core = require('../widgets/saving-a-policy/widget.js');

const page = path.resolve(process.argv[2]), outDir = path.resolve(process.argv[3]);
fs.mkdirSync(outDir, { recursive: true });
const EXE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const profile = path.join(outDir, 'profile' + process.pid);
const browser = spawn(EXE, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
  '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const getJson = (u) => new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => { d += c; }); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));

// ---- what the figure has to say
const data = JSON.parse(fs.readFileSync(path.join(__dirname, '../widgets/saving-a-policy/data.json'), 'utf8'));
const numbers = core.decode(data.numbers), places = core.layout(data.tensors);
const policy = core.network(numbers, places, 'policy.mean_net'), critic = core.network(numbers, places, 'value_net');
const show = (x, digits) => (Math.abs(x) < 0.5 * 10 ** -digits ? 0 : x).toFixed(digits).replace('-', '−');
const wanted = (degrees, k) => {
  const [angle, speed] = degrees === null ? [data.start.angle, data.start.speed] : [degrees * Math.PI / 180, 0];
  const sim = core.run(data.pendulum, policy, critic, angle, speed);
  const torque = Math.min(1, Math.max(-1, sim.action[k])) * 2;
  return [show(Math.cos(sim.angle[k]), 2), show(Math.sin(sim.angle[k]), 2), show(sim.speed[k], 2), show(sim.action[k], 2), `${show(torque, 2)}N·m`, show(sim.value[k], 2)].join(' ');
};
const FIRST = '성공입니다. 3.36초에 올라섰고, 마지막 1초 동안 0.9° 안에서 버텼습니다.';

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
  const $ = (name) => `document.getElementById('saving-a-policy-${name}')`;
  const text = (name) => run(`${$(name)}.textContent`);
  const value = (name) => run(`${$(name)}.value`);
  const read = async () => (await Promise.all(['cos', 'sin', 'speed', 'out', 'nm', 'value'].map(text))).join(' ');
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
  const tap = async (name, at) => { const p = await spot(name, at); await sleep(150); await touch('touchStart', [p]); await sleep(40); await touch('touchEnd', []); await sleep(120); };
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
  const degrees = async (n) => { await focus('start'); const now = Number(await value('start')); await key(n > now ? 'ArrowRight' : 'ArrowLeft', Math.abs(n - now)); };
  const open = async (width, height, phone, dark, still) => {
    view = `${width} px ${dark ? 'dark' : 'light'}${phone ? ' touch' : ''}${still ? ' reduced motion' : ''}`;
    await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: phone });
    await send('Emulation.setTouchEmulationEnabled', { enabled: phone });
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: still ? 'reduce' : 'no-preference' }] });
    await send('Page.navigate', { url: 'file:///' + page.replace(/\\/g, '/').replace(/^\//, '') });
    await sleep(500);
    for (let i = 0; i < 40 && !(await run(`!!(${$('tools')} && !${$('tools')}.hidden)`)); i++) await sleep(200);
    for (let i = 0; i < 40 && !(await run('!!document.querySelector("mjx-container")')); i++) await sleep(250);
    check('the figure starts with the first test episode', (await text('verdict')) === FIRST, await text('verdict'));
    check('its numbers at 0 s', (await read()) === wanted(null, 0), [await read(), wanted(null, 0)]);
    const size = await run(`(() => { const f = document.getElementById('saving-a-policy-widget'), w = f.getBoundingClientRect().width; return { page: document.documentElement.scrollWidth - innerWidth, out: [...f.querySelectorAll('svg, input, select, button')].filter((e) => e.getBoundingClientRect().right > f.getBoundingClientRect().right + 0.5).length, low: [...f.querySelectorAll('button, select')].filter((e) => e.offsetParent && e.getBoundingClientRect().height < 24).map((e) => e.id), w }; })()`);
    check('nothing is wider than the page or the figure, no control lower than 24 px', size.page <= 0 && !size.out && !size.low.length, size);
  };
  for (const domain of ['Runtime', 'Page']) await send(domain + '.enable');

  // ---- mouse
  await open(1280, 900, false, false, false);
  await click('play'); await sleep(500);
  check('a click plays', (await text('play')) === '멈춤' && parseFloat(await text('clock')) > 0.2, [await text('play'), await text('clock')]);
  await click('play');
  const stopped = await text('clock'); await sleep(250);
  check('a second click stops', (await text('play')) === '재생' && (await text('clock')) === stopped, [await text('play'), stopped, await text('clock')]);
  await click('time', 336 / 600);
  const k = Number(await value('time'));
  check('a click on the time slider moves there', Math.abs(k - 336) <= 3 && (await text('clock')) === `${(k / 100).toFixed(2)}초` && (await read()) === wanted(null, k), [k, await text('clock'), await read(), wanted(null, k)]);
  await click('ahead'); await click('ahead'); await click('back');
  check('the two step buttons', Number(await value('time')) === k + 10, [k, await value('time')]);
  await drag('start', 0.5, 0.7);
  const pulled = Number(await value('start'));
  check('dragging the start angle', pulled > 55 && pulled < 90 && (await text('start-now')) === `${pulled}°` && (await read()) === wanted(pulled, 0), [pulled, await text('start-now'), await read()]);
  await click('test');
  check('back to the first test episode', (await text('verdict')) === FIRST && (await text('start-now')).includes('수업의 시험 첫 판'), await text('start-now'));
  await click('play'); await sleep(6600);
  check('playing ends at 6 s', (await text('clock')) === '6.00초' && (await text('play')) === '처음부터 재생' && (await read()) === wanted(null, 600), [await text('clock'), await text('play')]);
  await click('play'); await sleep(200);
  check('and starts again from 0 s', parseFloat(await text('clock')) < 2, await text('clock'));
  await click('play');

  // ---- keyboard
  await degrees(45);
  check('45 degrees by arrow keys', (await value('start')) === '45' && (await text('verdict')).startsWith('실패입니다.') && (await text('verdict')).includes('바퀴'), await text('verdict'));
  await degrees(-24);
  check('-24 degrees: it never comes near', (await text('verdict')).includes('한 번도'), await text('verdict'));
  await focus('start');
  const order = [];
  for (let i = 0; i < 7; i++) { await key('Tab'); order.push(await run('document.activeElement.id.replace("saving-a-policy-", "")')); }
  check('the Tab key goes through the controls in reading order', order.slice(0, 6).join() === 'test,noise,again,grid,which,reset', order);
  await focus('test'); await key('Enter');
  await focus('grid'); await key('ArrowDown', 2);
  check('rounding to 0.1 by keyboard', (await value('grid')) === '0.1' && (await text('touched')).includes('4,481개') && (await text('touched')).includes('18가지') && (await text('verdict')).startsWith('성공'), [await value('grid'), await text('touched'), await text('verdict')]);
  check('the curve before the change stays in the figure', (await run(`${$('error')}.querySelectorAll('.base').length + ${$('torque')}.querySelectorAll('.base').length`)) === 2, 'no grey curve');
  await key('ArrowDown');
  check('rounding to 0.25', (await value('grid')) === '0.25' && (await text('touched')).includes('7가지') && (await text('verdict')).startsWith('실패'), [await text('touched'), await text('verdict')]);
  await key('Home');
  await focus('noise'); await key('ArrowRight', 10);
  check('noise 0.05 by arrow keys', (await value('noise')) === '0.05' && (await text('noise-now')) === '0.050', [await value('noise'), await text('noise-now')]);
  await focus('again');
  const ends = new Set();
  for (let i = 0; i < 12; i++) { await key(' '); ends.add((await text('verdict')).slice(0, 2)); }
  check('twelve other draws of the noise: some stand, some fall', ends.size === 2, [...ends]);
  await focus('which'); await key('ArrowDown'); await focus('noise'); await key('End');
  const worth = await text('value');
  check('noise in the value network moves its value and not the pendulum', (await value('which')) === 'critic' && (await value('noise')) === '0.2' && (await text('verdict')) === FIRST && worth !== wanted(null, 0).split(' ').pop(), [await value('which'), await value('noise'), await text('verdict'), worth]);
  await focus('reset'); await key('Enter');
  check('everything back to the start', (await text('verdict')) === FIRST && (await read()) === wanted(null, 0) && (await value('which')) === 'policy' && (await value('noise')) === '0' && (await text('touched')).startsWith('파일에서 읽은'), await text('touched'));

  // ---- touch
  for (const dark of [false, true]) {
    await open(400, 860, true, dark, false);
    await tap('play'); await sleep(500);
    check('a tap plays', (await text('play')) === '멈춤' && parseFloat(await text('clock')) > 0.2, [await text('play'), await text('clock')]);
    await tap('play');
    check('a second tap stops', (await text('play')) === '재생', await text('play'));
    await swipe('start', 0.5, 0.64);
    const swiped = Number(await value('start'));
    check('a finger moves the start angle', swiped > 20 && swiped < 80 && (await read()) === wanted(swiped, 0), [swiped, await read()]);
    const top = await run('scrollY');
    await swipe('time', 0.05, 0.6);
    check('a finger moves the time, the page stays', Math.abs(Number(await value('time')) - 360) < 25 && Math.abs((await run('scrollY')) - top) < 400 && (await run('scrollX')) === 0, [await value('time'), top, await run('scrollY'), await run('scrollX')]);
    await tap('reset');
    check('a tap takes everything back', (await text('verdict')) === FIRST && (await value('time')) === '0', await text('verdict'));
  }

  // ---- dark, and reduced motion
  await open(1280, 900, false, true, false);
  await open(1280, 900, false, false, true);
  check('no play button with reduced motion', await run(`${$('play')}.hidden && !${$('play')}.offsetParent`), 'the button is there');
  await click('ahead'); await click('ahead'); await click('ahead');
  check('the steps move the pendulum without it', (await text('clock')) === '0.30초' && (await read()) === wanted(null, 30), [await text('clock'), await read()]);

  view = 'all views';
  check('no console errors or warnings', !logs.length, logs.slice(0, 5));
  await send('Browser.close').catch(() => {});
  ws.close();
  browser.kill();
  console.log(fails ? `${fails} of ${checks} checks failed` : `${checks} checks`);
  console.log(fails ? 'FAILED' : 'ALL CHECKS PASSED');
  process.exit(fails ? 1 : 0);
})().catch((error) => { console.error(error); browser.kill(); process.exit(1); });
