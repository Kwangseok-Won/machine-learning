/* The class's trained policy run in the page: the numbers of the .pt file, a function with two hidden layers, and one
   pendulum. The first half has no page in it, so check/saving-a-policy.js can hold it against PyTorch and MuJoCo. */
(function () {
  'use strict';
  const PI = Math.PI, STEPS = 600, DT = 0.01;

  // ------------------------------------------------------------------ the numbers
  /* Base64 text to 32-bit floats, lowest byte first, as the file holds them. */
  function decode(text) {
    const bytes = Uint8Array.from(atob(text), (c) => c.charCodeAt(0));
    const view = new DataView(bytes.buffer), out = new Float64Array(bytes.length / 4);
    for (let i = 0; i < out.length; i++) out[i] = view.getFloat32(4 * i, true);
    return out;
  }
  /* Where each tensor starts in the row of numbers: {name: [start, size]}. */
  function layout(tensors) {
    const out = {};
    let at = 0;
    for (const [name, shape] of tensors) { const size = shape.reduce((a, b) => a * b, 1); out[name] = [at, size]; at += size; }
    return out;
  }
  const network = (numbers, places, net) => ['0.weight', '0.bias', '2.weight', '2.bias', '4.weight', '4.bias'].map((part) => {
    const [start, size] = places[`${net}.${part}`];
    return numbers.subarray(start, start + size);
  });
  /* Three inputs, 64 tanh, 64 tanh, one output. */
  function forward(net, a, b, c) {
    const [w1, b1, w2, b2, w3, b3] = net, n = b1.length, x = new Float64Array(n), y = new Float64Array(n);
    for (let i = 0; i < n; i++) x[i] = Math.tanh(w1[3 * i] * a + w1[3 * i + 1] * b + w1[3 * i + 2] * c + b1[i]);
    let out = b3[0];
    for (let i = 0; i < n; i++) {
      let sum = b2[i];
      for (let j = 0; j < n; j++) sum += w2[n * i + j] * x[j];
      y[i] = Math.tanh(sum);
      out += w3[i] * y[i];
    }
    return out;
  }

  // ------------------------------------------------------------------ the pendulum
  /* One step of 0.01 s, written out from MuJoCo's Euler step for a single hinge with damping. */
  function step(p, angle, speed, torque) {
    const next = speed + DT * (torque - p.damping * speed - p.gravity * Math.sin(angle)) / (p.inertia + DT * p.damping);
    return [angle + DT * next, next];
  }
  const clamp = (x, low, high) => Math.min(high, Math.max(low, x));
  function run(p, policy, critic, angle, speed) {
    const sim = { angle: new Float64Array(STEPS + 1), speed: new Float64Array(STEPS + 1), action: new Float64Array(STEPS + 1), value: new Float64Array(STEPS + 1) };
    for (let k = 0; ; k++) {
      const seen = [Math.cos(angle), Math.sin(angle), speed].map(Math.fround);        // the class's observation is float32
      sim.angle[k] = angle; sim.speed[k] = speed;
      sim.action[k] = forward(policy, ...seen);
      sim.value[k] = critic ? forward(critic, ...seen) : 0;
      if (k === STEPS) return sim;
      [angle, speed] = step(p, angle, speed, clamp(sim.action[k], -1, 1) * p.limit);
    }
  }
  /* Degrees away from upright, 0 to 180. */
  const error = (angle) => Math.abs((((angle % (2 * PI)) + 2 * PI) % (2 * PI)) - PI) * 180 / PI;
  /* The class's test: within 10 degrees during the last second. */
  function judge(sim) {
    const errors = Array.from(sim.angle.subarray(1), error), first = errors.findIndex((e) => e < 10);
    return { worst: Math.max(...errors.slice(-100)), upright: first < 0 ? null : (first + 1) * DT,
      turns: Math.abs(sim.angle[STEPS] - sim.angle[0]) / (2 * PI), success: errors.slice(-100).every((e) => e < 10) };
  }

  // ------------------------------------------------------------------ what the reader does to the numbers
  /* Numbers of a normal distribution, always the same ones for the same seed (mulberry32 and Box-Muller). */
  function normals(count, seed) {
    let s = seed >>> 0;
    const uniform = () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), s | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    return Float64Array.from({ length: count }, () => Math.sqrt(-2 * Math.log(1 - uniform())) * Math.cos(2 * PI * uniform()));
  }
  /* The numbers with noise and rounding in the tensors whose name starts with one of `nets`. */
  function change(numbers, places, nets, noise, sigma, grid) {
    const out = Float64Array.from(numbers);
    for (const [name, [start, size]] of Object.entries(places)) {
      if (!nets.some((net) => name.startsWith(net + '.'))) continue;
      for (let i = start; i < start + size; i++) {
        if (sigma) out[i] += sigma * noise[i];
        if (grid) out[i] = Math.round(out[i] / grid) * grid;
      }
    }
    return out;
  }
  const kinds = (net) => new Set(net.flatMap((part) => Array.from(part, (x) => x.toFixed(4)))).size;

  // ------------------------------------------------------------------ the two curves, as SVG text
  const L = 46, R = 10;
  const path = (points) => 'M' + points.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L');
  function curve(sim, pick, width, y, every = 2) {
    const points = [];
    for (let k = 0; k <= STEPS; k += every) points.push([L + (width - L - R) * k / STEPS, y(pick(sim, k))]);
    return path(points);
  }
  const Y1 = (e) => 26 + e / 180 * 120, Y2 = (u) => 62 - u / 2 * 38;
  const shownError = (sim, k) => error(sim.angle[k]);
  const shownTorque = (sim, k) => clamp(sim.action[k], -1, 1) * 2;
  function seconds(width, y) {
    return [0, 1, 2, 3, 4, 5, 6].map((s) => `<text class="ax" x="${(L + (width - L - R) * s / 6).toFixed(1)}" y="${y}" text-anchor="${s === 6 ? 'end' : 'middle'}">${s}${s === 6 ? '초' : ''}</text>`).join('');
  }
  function errorPlot(sim, base, width) {
    const x5 = L + (width - L - R) * 5 / 6, w = width - L - R;
    return `<rect class="goal" x="${L}" y="${Y1(0)}" width="${w}" height="${(Y1(10) - Y1(0)).toFixed(1)}"/><rect class="last" x="${x5.toFixed(1)}" y="${Y1(0)}" width="${(w / 6).toFixed(1)}" height="120"/>`
      + [0, 90, 180].map((e) => `<line class="grid" x1="${L}" x2="${width - R}" y1="${Y1(e)}" y2="${Y1(e)}"/><text class="ax" x="${L - 6}" y="${Y1(e) + 4}" text-anchor="end">${e}°</text>`).join('')
      + `<text class="cap" x="${L}" y="15">거꾸로 선 자세에서 벗어난 각도</text>${seconds(width, 164)}`
      + (base ? `<path class="base" d="${curve(base, shownError, width, Y1)}"/>` : '') + `<path class="now" d="${curve(sim, shownError, width, Y1)}"/>`;
  }
  function torquePlot(sim, base, width) {
    return [2, 0, -2].map((u) => `<line class="grid" x1="${L}" x2="${width - R}" y1="${Y2(u)}" y2="${Y2(u)}"/><text class="ax" x="${L - 6}" y="${Y2(u) + 4}" text-anchor="end">${u < 0 ? '−2' : u}</text>`).join('')
      + `<text class="cap" x="${L}" y="14">토크 (N·m)</text>`
      + (base ? `<path class="base" d="${curve(base, shownTorque, width, Y2, 1)}"/>` : '') + `<path class="now" d="${curve(sim, shownTorque, width, Y2, 1)}"/>`;
  }

  const core = { decode, layout, network, forward, step, run, error, judge, normals, change, kinds, errorPlot, torquePlot, STEPS, DT };
  if (typeof module !== 'undefined' && module.exports) { module.exports = core; return; }

  // ------------------------------------------------------------------ the page
  const $ = (name) => document.getElementById('saving-a-policy-' + name);
  const data = JSON.parse($('data').textContent);
  const numbers = decode(data.numbers), places = layout(data.tensors), p = data.pendulum;
  const POLICY = 'policy.mean_net', CRITIC = 'value_net';
  const still = window.matchMedia('(prefers-reduced-motion: reduce)');
  const state = { angle: data.start.angle, speed: data.start.speed, test: true, seed: 1, k: 0, playing: 0, sim: null, base: null };
  let noise = normals(numbers.length, state.seed);
  const fixed = (x, digits) => { const s = Math.abs(x) < 0.5 * 10 ** -digits ? (0).toFixed(digits) : x.toFixed(digits); return s.replace('-', '−'); };

  function verdict(sim) {
    const j = judge(sim);
    if (j.success) return `성공입니다. ${fixed(j.upright, 2)}초에 올라섰고, 마지막 1초 동안 ${fixed(j.worst, 1)}° 안에서 버텼습니다.`;
    const turned = j.turns >= 1 ? ` 6초 동안 ${fixed(j.turns, 1)}바퀴를 돌았습니다.` : '';
    return j.upright === null ? '실패입니다. 6초 동안 한 번도 10° 안에 들어오지 못했습니다.' + turned : `실패입니다. ${fixed(j.upright, 2)}초에 처음 올라섰지만 마지막 1초를 버티지 못했습니다.` + turned;
  }
  function compute() {
    const nets = { policy: [POLICY], critic: [CRITIC], both: [POLICY, CRITIC] }[$('which').value];
    const sigma = Number($('noise').value), grid = Number($('grid').value);
    const own = change(numbers, places, nets, noise, sigma, grid), touched = sigma > 0 || grid > 0;
    state.sim = run(p, network(own, places, POLICY), network(own, places, CRITIC), state.angle, state.speed);
    state.base = touched ? run(p, network(numbers, places, POLICY), null, state.angle, state.speed) : null;
    $('verdict').textContent = verdict(state.sim);
    const share = nets.reduce((sum, net) => sum + Object.keys(places).filter((n) => n.startsWith(net + '.')).reduce((s, n) => s + places[n][1], 0), 0);
    const seen = nets.length === 1 ? kinds(network(own, places, nets[0])) : kinds([...network(own, places, POLICY), ...network(own, places, CRITIC)]);
    $('touched').textContent = touched ? `숫자 ${share.toLocaleString('en-US')}개를 바꿨습니다. 서로 다른 값은 ${seen.toLocaleString('en-US')}가지입니다. 회색 선은 바꾸기 전입니다.` : '파일에서 읽은 숫자 그대로입니다.';
    draw();
  }
  function draw() {
    for (const [name, plot, height] of [['error', errorPlot, 172], ['torque', torquePlot, 108]]) {
      const svg = $(name), width = Math.max(280, Math.round(svg.parentElement.clientWidth));
      svg.setAttribute('viewBox', `0 0 ${width} ${height}`); svg.setAttribute('width', width); svg.setAttribute('height', height);
      svg.innerHTML = plot(state.sim, state.base, width) + `<line class="cursor" y1="${name === 'error' ? 26 : 24}" y2="${name === 'error' ? 146 : 100}"/><circle class="dot" r="4.5"/>`;
    }
    place();
  }
  function place() {
    const { sim, k } = state, angle = sim.angle[k], torque = shownTorque(sim, k);
    const x = 120 - 82 * Math.sin(angle), y = 120 + 82 * Math.cos(angle);                 // seen from the class's camera
    for (const name of ['x2', 'y2']) $('rod').setAttribute(name, name === 'x2' ? x : y);
    $('bob').setAttribute('cx', x); $('bob').setAttribute('cy', y);
    const turn = torque / p.limit * 2.2, ex = 120 + 30 * Math.sin(turn), ey = 120 - 30 * Math.cos(turn);
    $('push').setAttribute('d', Math.abs(torque) < 0.02 ? 'M120 90' : `M120 90A30 30 0 ${Math.abs(turn) > Math.PI ? 1 : 0} ${turn > 0 ? 1 : 0} ${ex.toFixed(2)} ${ey.toFixed(2)}`);
    $('tip').setAttribute('transform', `translate(${ex.toFixed(2)} ${ey.toFixed(2)}) rotate(${(turn * 180 / Math.PI + (turn > 0 ? 0 : 180)).toFixed(1)})`);
    $('tip').setAttribute('visibility', Math.abs(torque) < 0.02 ? 'hidden' : 'visible');
    for (const [name, at] of [['error', Y1(shownError(sim, k))], ['torque', Y2(torque)]]) {
      const svg = $(name), cx = L + (svg.viewBox.baseVal.width - L - R) * k / STEPS;
      const line = svg.querySelector('.cursor'), dot = svg.querySelector('.dot');
      line.setAttribute('x1', cx); line.setAttribute('x2', cx); dot.setAttribute('cx', cx); dot.setAttribute('cy', at);
    }
    $('time').value = k; $('time').setAttribute('aria-valuetext', `${(k * DT).toFixed(2)}초`);
    $('clock').textContent = `${(k * DT).toFixed(2)}초`;
    $('cos').textContent = fixed(Math.cos(angle), 2); $('sin').textContent = fixed(Math.sin(angle), 2); $('speed').textContent = fixed(sim.speed[k], 2);
    $('out').textContent = fixed(sim.action[k], 2);
    $('nm').textContent = `${fixed(torque, 2)}N·m`;
    $('value').textContent = fixed(sim.value[k], 2);
  }
  const go = (k) => { state.k = clamp(k, 0, STEPS); place(); };
  function stop() { state.playing = 0; $('play').textContent = state.k >= STEPS ? '처음부터 재생' : '재생'; }
  function play() {
    if (state.playing) { stop(); return; }
    if (state.k >= STEPS) go(0);
    const from = state.k, began = performance.now(), mine = state.playing = began || 1;
    $('play').textContent = '멈춤';
    const frame = (now) => {
      if (state.playing !== mine) return;
      go(from + Math.floor(Math.max(0, now - began) / 1000 / DT));
      if (state.k >= STEPS) stop(); else requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }
  const tell = (name, text) => { $(name + '-now').textContent = text; $(name).setAttribute('aria-valuetext', text); };
  function setStart(angle, speed, test) {
    Object.assign(state, { angle, speed, test });
    const degrees = angle * 180 / Math.PI;
    $('start').value = Math.round(degrees);
    tell('start', test ? `${fixed(degrees, 1)}° (수업의 시험 첫 판)` : `${fixed(degrees, 0)}°`);
  }
  const restart = () => { stop(); state.k = 0; stop(); compute(); };

  $('start').addEventListener('input', () => { setStart(Number($('start').value) * Math.PI / 180, 0, false); restart(); });
  $('test').addEventListener('click', () => { setStart(data.start.angle, data.start.speed, true); restart(); });
  $('noise').addEventListener('input', () => { tell('noise', fixed(Number($('noise').value), 3)); restart(); });
  $('again').addEventListener('click', () => { noise = normals(numbers.length, ++state.seed); if (Number($('noise').value) === 0) $('noise').value = 0.05; tell('noise', fixed(Number($('noise').value), 3)); restart(); });
  for (const name of ['which', 'grid']) $(name).addEventListener('change', restart);
  $('reset').addEventListener('click', () => { $('noise').value = 0; $('grid').value = '0'; $('which').value = 'policy'; tell('noise', fixed(0, 3)); setStart(data.start.angle, data.start.speed, true); restart(); });
  $('play').addEventListener('click', play);
  $('back').addEventListener('click', () => { stop(); go(state.k - 10); stop(); });
  $('ahead').addEventListener('click', () => { stop(); go(state.k + 10); stop(); });
  $('time').addEventListener('input', () => { stop(); go(Number($('time').value)); stop(); });
  const motion = () => { if (still.matches) stop(); $('play').hidden = still.matches; };
  still.addEventListener('change', motion);
  motion();
  setStart(state.angle, state.speed, true);
  tell('noise', fixed(0, 3));
  for (const name of ['drive', 'tools']) $(name).hidden = false;
  compute();
  let width = 0;
  new ResizeObserver(() => { const now = $('error').parentElement.clientWidth; if (now && now !== width) { width = now; draw(); } }).observe($('error').parentElement);
})();
