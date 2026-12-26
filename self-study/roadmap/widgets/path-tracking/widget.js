/* The class robot on the class's trial path: pure pursuit or Stanley, wheels that follow the command late. The first half
   is a port of tracking_tools.py, trial_path.py and motion_tools.py (robotics/en/14-navigation) and has no page in it, so
   check/path-tracking.js can hold it against the printed numbers of the class code. */
(function () {
  'use strict';
  const RADIUS = 0.05, GAP = 0.26, BODY = 0.18;                                            // m: wheel, between the wheels, robot
  const DT = 0.01, PERIOD = 10, LONGEST = 6000, TURN = 2.5;                                // s, steps between two commands, steps, rad/s

  // ------------------------------------------------------------------ the trial path: straight, corner, waves
  const PATH = (() => {
    const corners = [[0, 0], [3, 0], [3, 2]];
    for (let i = 1; i <= 80; i++) corners.push([3 + 4 * i / 80, 2 + 0.4 * Math.sin(4 * i / 80 * Math.PI)]);
    const far = [0];
    for (let i = 1; i < corners.length; i++) far.push(far[i - 1] + Math.hypot(corners[i][0] - corners[i - 1][0], corners[i][1] - corners[i - 1][1]));
    const out = [];
    for (let n = 0, i = 1; n * 0.05 < far[far.length - 1]; n++) {
      while (far[i] < n * 0.05) i++;
      const t = (n * 0.05 - far[i - 1]) / (far[i] - far[i - 1]);
      out.push([corners[i - 1][0] + t * (corners[i][0] - corners[i - 1][0]), corners[i - 1][1] + t * (corners[i][1] - corners[i - 1][1])]);
    }
    return out;
  })();
  const PX = Float64Array.from(PATH, (p) => p[0]), PY = Float64Array.from(PATH, (p) => p[1]);
  const LAST = PATH.length - 1, END = PATH[LAST], ALONG = [END[0] - PATH[LAST - 1][0], END[1] - PATH[LAST - 1][1]];

  // ------------------------------------------------------------------ the two controllers
  const wrap = (a) => a - 2 * Math.PI * Math.floor((a + Math.PI) / (2 * Math.PI));
  function nearest(x, y, from) {
    let best = from, least = Infinity;
    for (let i = from; i < Math.min(LAST + 1, from + 40); i++) {
      const d = Math.hypot(PATH[i][0] - x, PATH[i][1] - y);
      if (d < least) { least = d; best = i; }
    }
    return best;
  }
  /* Both give the turn (rad/s) and the point of the path they look at. */
  function pursue(x, y, a, i, d, v) {
    while (i < LAST && Math.hypot(PATH[i][0] - x, PATH[i][1] - y) < d) i++;
    const dx = PATH[i][0] - x, dy = PATH[i][1] - y;
    return [v * 2 * Math.sin(wrap(Math.atan2(dy, dx) - a)) / Math.max(Math.hypot(dx, dy), 1e-6), i];
  }
  function stanley(x, y, a, i, k, v) {
    i = Math.min(i, LAST - 1);
    const way = Math.atan2(PATH[i + 1][1] - PATH[i][1], PATH[i + 1][0] - PATH[i][0]);
    const e = Math.cos(way) * (y - PATH[i][1]) - Math.sin(way) * (x - PATH[i][0]);        // + when left of the path
    return [2.5 * (wrap(way - a) + Math.atan2(-k * e, v)), i];
  }

  // ------------------------------------------------------------------ one run
  /* `value`: the lookahead distance (m) or the gain k (1/s); v in m/s, lag in s. The class code goes on until it is within
     0.1 m of the end; a robot that passes farther off then drives on until 60 s are over. Here it stops when it has the end
     behind it, unless `wait` is set. */
  function run(method, value, v, lag, wait) {
    const law = method === 'stanley' ? stanley : pursue, out = { x: [0], y: [0], a: [0], sees: [], how: 'late' };
    let x = 0, y = 0, a = 0, left = 0, right = 0, i = 0, goal = [0, 0];
    for (let n = 0; n < LONGEST; n++) {
      if (n % PERIOD === 0) {
        i = nearest(x, y, i);
        if (i >= LAST - 1) {
          if (Math.hypot(END[0] - x, END[1] - y) < 0.1) { out.how = 'end'; break; }
          if (!wait && (x - END[0]) * ALONG[0] + (y - END[1]) * ALONG[1] > 0) { out.how = 'past'; break; }
        }
        const [turn, seen] = law(x, y, a, i, value, v), w = Math.min(TURN, Math.max(-TURN, turn));
        goal = [(v - w * GAP / 2) / RADIUS, (v + w * GAP / 2) / RADIUS];
        out.sees.push(seen);
      }
      const share = lag > DT ? DT / lag : 1;                                               // first-order lag of the wheels
      left += (goal[0] - left) * share;
      right += (goal[1] - right) * share;
      const speed = (left + right) * RADIUS / 2, turn = (right - left) * RADIUS / GAP, b = a + turn * DT;
      if (Math.abs(turn) < 1e-9) { x += speed * DT * Math.cos(a); y += speed * DT * Math.sin(a); } else { x += speed / turn * (Math.sin(b) - Math.sin(a)); y -= speed / turn * (Math.cos(b) - Math.cos(a)); a = wrap(b); }
      out.x.push(x); out.y.push(y); out.a.push(a);
    }
    let sum = 0, most = 0;
    for (let n = 0; n < out.x.length; n++) {
      let least = Infinity;
      const px = out.x[n], py = out.y[n];
      for (let i = 0; i <= LAST; i++) { const dx = PX[i] - px, dy = PY[i] - py, d = dx * dx + dy * dy; if (d < least) least = d; }
      least = Math.sqrt(least);
      sum += least;
      most = Math.max(most, least);
    }
    return Object.assign(out, { seconds: out.x.length * DT, mean: sum / out.x.length, most, frames: out.sees.length - 1 });
  }
  const steps = (first, last, step) => Array.from({ length: Math.round((last - first) / step) + 1 }, (_, i) => Number((first + step * i).toFixed(2)));
  const VALUES = { pursuit: steps(0.15, 1.5, 0.05), stanley: steps(0.5, 8, 0.5) };
  const short = (sim) => ({ how: sim.how, most: sim.most });

  // ------------------------------------------------------------------ the pictures, as SVG text
  const num = (x, digits) => x.toFixed(digits).replace('-', '−');
  const X0 = -0.3, X1 = 7.4, Y0 = -0.6, Y1 = 2.85;
  const scale = (width) => width / (X1 - X0), height = (width) => Math.round((Y1 - Y0) * scale(width));
  function scene(sim, k, width) {
    const s = scale(width), px = (x) => ((x - X0) * s).toFixed(1), py = (y) => ((Y1 - y) * s).toFixed(1);
    const way = [];
    for (let n = 0; n < sim.x.length; n += 5) way.push(`${px(sim.x[n])} ${py(sim.y[n])}`);
    const n = Math.min(k * PERIOD, sim.x.length - 1), [gx, gy] = PATH[sim.sees[Math.min(k, sim.frames)]], x = sim.x[n], y = sim.y[n], a = sim.a[n];
    return `<path class="road" d="M${PATH.map(([x, y]) => `${px(x)} ${py(y)}`).join('L')}"/><path class="now" d="M${way.join('L')}"/>`
      + `<text x="${px(0)}" y="${(Number(py(0)) - 0.16 * s - 6).toFixed(1)}" text-anchor="middle">출발</text><text x="${px(END[0])}" y="${(Number(py(1.6)) + 14).toFixed(1)}" text-anchor="middle">도착</text>`
      + `<line class="look" x1="${px(x)}" y1="${py(y)}" x2="${px(gx)}" y2="${py(gy)}"/><circle class="body" cx="${px(x)}" cy="${py(y)}" r="${(BODY * s).toFixed(1)}"/>`
      + `<line class="nose" x1="${px(x)}" y1="${py(y)}" x2="${px(x + BODY * Math.cos(a))}" y2="${py(y + BODY * Math.sin(a))}"/><circle class="dot" cx="${px(gx)}" cy="${py(gy)}" r="5"/>`;
  }
  const L = 36, R = 14, TOP = 30, LOW = 170, MOST = 0.6;
  const Y = (e) => (LOW - Math.min(e, MOST) / MOST * (LOW - TOP)).toFixed(1);
  /* The largest error over the values of a slider: `line` for the speed and lag of now, `base` for those of the class.
     What is over 0.6 m stands at the upper edge, the value of now as an arrow. */
  function plot(method, line, base, value, width) {
    const at = VALUES[method], first = at[0], X = (v) => (L + (width - L - R) * (v - first) / (at[at.length - 1] - first)).toFixed(1);
    const curve = (data) => data.map((p, i) => `${i ? 'L' : 'M'}${X(at[i])} ${Y(p.most)}`).join('');
    const here = line && line[at.indexOf(value)];
    return [0, 0.2, 0.4, 0.6].map((e) => `<line class="grid" x1="${L}" x2="${width - R}" y1="${Y(e)}" y2="${Y(e)}"/><text x="${L - 6}" y="${Number(Y(e)) + 4}" text-anchor="end">${e}</text>`).join('')
      + `<text class="cap" x="0" y="14">옆 오차의 최대 (m)</text>`
      + (method === 'pursuit' ? [0.3, 0.6, 0.9, 1.2, 1.5] : [2, 4, 6, 8]).map((v) => `<text x="${X(v)}" y="${LOW + 19}" text-anchor="${v === at[at.length - 1] ? 'end' : 'middle'}">${v}</text>`).join('')
      + `<text x="${width - R}" y="${LOW + 38}" text-anchor="end">${method === 'pursuit' ? '앞을 보는 거리 (m)' : '이득 k'}</text>`
      + (base ? `<path class="base" d="${curve(base)}"/>` : '') + (line ? `<path class="now" d="${curve(line)}"/>` : '')
      + (!here ? '' : here.most > MOST ? `<path class="dot" d="M${X(value)} ${TOP - 7}l7 12h-14z"/>` : `<circle class="dot" cx="${X(value)}" cy="${Y(here.most)}" r="5"/>`);
  }

  // ------------------------------------------------------------------ what it means, in a few sentences
  const best = (line) => line.reduce((b, p, i) => (p.how !== 'late' && (b < 0 || p.most < line[b].most) ? i : b), -1);
  function verdict(method, value, v, lag, sim, line) {
    const end = sim.how === 'late' ? '60초가 지나도 길의 끝에 닿지 못했습니다. ' : sim.how === 'past' ? '끝점을 비켜 지나가서 그 자리에서 멈췄습니다. ' : '';
    if (method === 'stanley') {
      if (!line) return end;
      const all = line.map((p) => p.most), low = num(Math.min(...all), 3), high = num(Math.max(...all), 3);
      return end + (low === high ? `이득을 0.5에서 8까지 바꿔도 옆 오차의 최대는 ${low}m로 같습니다.` : `이득을 0.5에서 8까지 바꾸면 옆 오차의 최대는 ${low}m에서 ${high}m 사이입니다.`);
    }
    const during = v * lag, text = `${end}바퀴가 늦는 동안 ${Number(during.toFixed(3))}m를 갑니다. 앞을 보는 거리의 ${Math.round(100 * during / value)}%입니다.`;
    if (!line) return text;
    const i = best(line);
    return i < 0 ? text : text + (VALUES.pursuit[i] === value ? ' 이 속도와 지연에서 가장 잘 붙는 거리입니다.' : ` 이 속도와 지연에서 가장 잘 붙는 거리는 ${num(VALUES.pursuit[i], 2)}m입니다. 옆 오차의 최대가 ${num(line[i].most, 3)}m입니다.`);
  }

  const START = { method: 'pursuit', pursuit: 0.3, stanley: 2, v: 0.4, lag: 0.15, k: 72 };
  const core = { PATH, VALUES, START, run, short, best, scene, plot, verdict, height, num };
  if (typeof module !== 'undefined' && module.exports) { module.exports = core; return; }

  // ------------------------------------------------------------------ the page
  const $ = (name) => document.getElementById('path-tracking-' + name);
  const quiet = window.matchMedia('(prefers-reduced-motion: reduce)');
  const state = { k: START.k, playing: 0, sim: null, turn: 0, pursuit: START.pursuit, stanley: START.stanley };
  const swept = new Map();
  const method = () => ($('by-stanley').checked ? 'stanley' : 'pursuit');
  const value = () => VALUES[method()][Number($('value').value)];
  const speed = () => Number($('speed').value) / 10, lag = () => Number($('lag').value) / 100;
  const sweep = (m, v, l) => swept.get(`${m} ${v} ${l}`);

  /* The runs of a whole curve take a tenth of a second or more, so they are made a few at a time between two pictures. */
  function fill() {
    const mine = ++state.turn, jobs = [];
    for (const [v, l] of [[speed(), lag()], [START.v, START.lag]]) {
      const m = method(), name = `${m} ${v} ${l}`;
      if (!swept.has(name)) jobs.push({ m, v, l, name, line: [] });
    }
    const work = () => {
      if (state.turn !== mine || !jobs.length) return;
      const job = jobs[0], until = performance.now() + 12;
      while (job.line.length < VALUES[job.m].length && performance.now() < until) job.line.push(short(run(job.m, VALUES[job.m][job.line.length], job.v, job.l)));
      if (job.line.length === VALUES[job.m].length) { swept.set(job.name, job.line); jobs.shift(); tell(); draw(); }
      if (jobs.length) setTimeout(work, 0);
    };
    setTimeout(work, 0);
  }
  function settings() {
    const m = method(), now = m === 'pursuit' ? `${num(value(), 2)}m` : num(value(), 1);
    $('value-name').textContent = m === 'pursuit' ? '앞을 보는 거리' : '이득 k';
    for (const [name, text] of [['value', now], ['speed', `${num(speed(), 1)}m/s`], ['lag', `${num(lag(), 2)}초`]]) { $(name + '-now').textContent = text; $(name).setAttribute('aria-valuetext', text); }
  }
  function tell() {
    const { sim } = state, late = sim.how === 'late';
    $('seconds').textContent = late ? '60초 넘게' : `${num(sim.seconds, 1)}초`;
    $('mean').textContent = `${num(sim.mean, 3)}m`;
    $('most').textContent = `${num(sim.most, 3)}m`;
    const text = verdict(method(), value(), speed(), lag(), sim, sweep(method(), speed(), lag()));
    if ($('verdict').textContent !== text) $('verdict').textContent = text;
  }
  function compute() {
    state[method()] = value();
    state.sim = run(method(), value(), speed(), lag());
    $('time').max = state.sim.frames;
    state.k = Math.min(state.k, state.sim.frames);
    settings(); tell(); draw(); fill();
  }
  function draw() {
    const now = sweep(method(), speed(), lag()), usual = speed() === START.v && lag() === START.lag ? null : sweep(method(), START.v, START.lag);
    const box = $('plot'), wide = Math.max(260, Math.round(box.parentElement.clientWidth));
    box.setAttribute('viewBox', `0 0 ${wide} 212`); box.setAttribute('width', wide);
    box.innerHTML = plot(method(), now, usual, value(), wide);
    place();
  }
  function place() {
    const box = $('scene'), wide = Math.max(260, Math.round(box.parentElement.clientWidth)), clock = `${num(state.k / 10, 1)}초`;
    box.setAttribute('viewBox', `0 0 ${wide} ${height(wide)}`); box.setAttribute('width', wide); box.setAttribute('height', height(wide));
    box.innerHTML = scene(state.sim, state.k, wide);
    $('time').value = state.k; $('time').setAttribute('aria-valuetext', clock); $('clock').textContent = clock;
  }
  const go = (k) => { state.k = Math.min(state.sim.frames, Math.max(0, k)); place(); };
  function stop() { state.playing = 0; $('play').textContent = state.k >= state.sim.frames ? '처음부터 재생' : '재생'; }
  function play() {
    if (state.playing) { stop(); return; }
    if (state.k >= state.sim.frames) go(0);
    const from = state.k, began = performance.now(), mine = state.playing = began || 1;
    $('play').textContent = '멈춤';
    const frame = (now) => {
      if (state.playing !== mine) return;
      go(from + Math.floor(Math.max(0, now - began) / 25));                                // four times as fast as it happens
      if (state.k >= state.sim.frames) stop(); else requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }
  function choose() {
    const at = VALUES[method()];
    $('value').max = at.length - 1;
    $('value').value = at.indexOf(state[method()]);
    compute();
    if (!state.playing) stop();
  }

  for (const name of ['value', 'speed', 'lag']) $(name).addEventListener('input', () => { compute(); if (!state.playing) stop(); });
  for (const name of ['by-pursuit', 'by-stanley']) $(name).addEventListener('change', choose);
  $('play').addEventListener('click', play);
  $('back').addEventListener('click', () => { stop(); go(state.k - 10); stop(); });
  $('ahead').addEventListener('click', () => { stop(); go(state.k + 10); stop(); });
  $('time').addEventListener('input', () => { stop(); go(Number($('time').value)); stop(); });
  $('reset').addEventListener('click', () => {
    stop();
    Object.assign(state, { k: START.k, pursuit: START.pursuit, stanley: START.stanley });
    $('by-pursuit').checked = true; $('speed').value = START.v * 10; $('lag').value = START.lag * 100;
    choose();
  });
  const motion = () => { if (quiet.matches) stop(); $('play').hidden = quiet.matches; };
  state.sim = run(START.method, START.pursuit, START.v, START.lag);
  quiet.addEventListener('change', motion);
  motion();
  for (const name of ['moves', 'tools']) $(name).hidden = false;
  choose();
  let width = 0;
  new ResizeObserver(() => { const now = $('scene').parentElement.clientWidth; if (now && now !== width) { width = now; draw(); } }).observe($('scene').parentElement);
})();
