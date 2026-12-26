/* The class's lowering bench (b12) as one mass on a spring: a gripper lowers a box onto a table while its target goes on
   into the table. The first half has no page in it, so check/impedance-control.js can hold it against the closed form and
   against the forces that MuJoCo gave for the same bench. */
(function () {
  'use strict';
  const GRIPPER = 0.14, BOX = 0.2, MASS = GRIPPER + BOX, WEIGHT = BOX * 9.81;            // kg, kg, kg, N
  const HEIGHT = 0.06, DT = 0.0005, EVERY = 20, STEPS = 150;                              // m, s, steps in a frame, frames

  // ------------------------------------------------------------------ the bench
  /* The target of the hand at t: down from 6 cm to `depth` below the table in one second, smoothly (3s^2 - 2s^3). */
  function planned(t, depth) {
    const s = Math.min(t, 1);
    return HEIGHT - (depth + HEIGHT) * (3 * s * s - 2 * s * s * s);
  }
  /* 1.5 seconds. kp in N/m, depth in m (positive: the target ends inside the table). With `guard` the hand takes the
     place where it is as its target as soon as it carries less than half of the box. The table is hard, the box does not
     slip in the fingers. Heights are those of the bottom of the box above the table. */
  function run(kp, depth, guard) {
    const kd = 2 * Math.sqrt(kp * GRIPPER);                                               // MuJoCo's dampratio 1
    const out = { hand: [], target: [], carried: [], force: [], touched: null, stopped: null };
    let x = HEIGHT - WEIGHT / kp, v = 0, held = null;
    for (let i = 0; i <= STEPS * EVERY; i++) {
      const t = i * DT;
      let u = held === null ? planned(t, depth) : held, carried = kp * (u - x) - kd * v;
      if (guard && held === null && t > 0.1 && carried < WEIGHT / 2) {
        held = u = x;
        carried = -kd * v;
        out.stopped = t;
      }
      const resting = x <= 0 && carried < WEIGHT;
      if (resting && out.touched === null) out.touched = t;
      if (i % EVERY === 0) { out.hand.push(x); out.target.push(u); out.carried.push(carried); out.force.push(resting ? WEIGHT - carried : 0); }
      v = resting ? 0 : v + DT * (carried - WEIGHT) / MASS;
      x += DT * v;
      if (x < 0) { x = 0; v = 0; }
    }
    return out;
  }
  /* The force at the end without stopping, by hand: the weight plus the spring, never less than nothing. */
  const settled = (kp, depth) => Math.max(0, WEIGHT + kp * depth);

  // ------------------------------------------------------------------ the pictures, as SVG text
  const fixed = (x, digits) => { const s = Math.abs(x) < 0.5 * 10 ** -digits ? (0).toFixed(digits) : x.toFixed(digits); return s.replace('-', '−'); };
  const L = 34, R = 12, TOP = 28, LOW = 188, MOST = 25;
  const Y = (force) => LOW - force / MOST * (LOW - TOP);
  function curve(force, width) {
    const points = force.map((f, k) => `${(L + (width - L - R) * k / STEPS).toFixed(1)} ${Y(f).toFixed(1)}`);
    return 'M' + points.filter((p, k) => k === 0 || k === STEPS || p.split(' ')[1] !== points[k - 1].split(' ')[1] || p.split(' ')[1] !== points[k + 1].split(' ')[1]).join('L');
  }
  function plot(sim, base, width) {
    const at = (t) => (L + (width - L - R) * t / 1.5).toFixed(1);
    return [0, 5, 10, 15, 20, 25].map((f) => `<line class="grid" x1="${L}" x2="${width - R}" y1="${Y(f)}" y2="${Y(f)}"/><text class="ax" x="${L - 6}" y="${Y(f) + 4}" text-anchor="end">${f}</text>`).join('')
      + `<text class="cap" x="${L}" y="15">탁자가 받는 힘 (N)</text>`
      + [0, 0.5, 1, 1.5].map((t) => `<text class="ax" x="${at(t)}" y="${LOW + 18}" text-anchor="${t === 1.5 ? 'end' : 'middle'}">${t}${t === 1.5 ? '초' : ''}</text>`).join('')
      + `<line class="weight" x1="${L}" x2="${width - R}" y1="${Y(WEIGHT).toFixed(1)}" y2="${Y(WEIGHT).toFixed(1)}"/><text class="ax" x="${L + 6}" y="${(Y(WEIGHT) - 6).toFixed(1)}">상자의 무게 1.96N</text>`
      + (base ? `<path class="base" d="${curve(base.force, width)}"/>` : '') + `<path class="now" d="${curve(sim.force, width)}"/>`;
  }
  const GROUND = 250, MM = 2000;                                                          // px of the table, px in a metre
  /* The hand, the box and the dashed target of frame k. */
  function scene(sim, k) {
    const box = GROUND - sim.hand[k] * MM - 100, goal = GROUND - sim.target[k] * MM - 100, gap = goal - box;
    const y = (part) => (box + part).toFixed(1), zig = [];
    for (let i = 0; i <= 8; i++) zig.push(`${i === 0 || i === 8 ? 206 : i % 2 ? 213 : 199} ${(box - 14 + gap * i / 8).toFixed(1)}`);
    return `<rect class="table" x="0" y="${GROUND}" width="240" height="46"/><line class="top" x1="0" x2="240" y1="${GROUND}" y2="${GROUND}"/>`
      + `<rect class="box" x="58" y="${y(0)}" width="100" height="100" rx="3"/>`
      + `<path class="hand" d="M108 0V${y(-26)}M44 ${y(-22)}H172"/><rect class="jaw" x="44" y="${y(-14)}" width="14" height="78" rx="3"/><rect class="jaw" x="158" y="${y(-14)}" width="14" height="78" rx="3"/>`
      + `<rect class="goal" x="58" y="${goal.toFixed(1)}" width="100" height="100" rx="3"/>`
      + `<path class="spring" d="M172 ${y(-14)}H206M${zig.join('L')}"/><path class="mark" d="M190 ${(goal - 14).toFixed(1)}H222"/>`;
  }

  /* What the reader has to see at the end, in one or two sentences. */
  function verdict(kp, depth, guard, sim) {
    const force = sim.force[STEPS], free = settled(kp, depth), mm = Math.round(Math.abs(depth) * 1000), share = Math.round(kp * mm) / 1000;
    if (sim.touched === null || force === 0) {
      const gap = sim.hand[STEPS] * 1000;
      return `탁자에 닿지 않았습니다. 상자가 탁자 위 ${gap < 0.1 ? '0.1mm도 안 되는 곳' : fixed(gap, 1) + 'mm'}에 떠 있습니다. 여기서 손을 떼면 떨어집니다.`;
    }
    if (sim.stopped !== null) return `닿은 자리에서 멈췄습니다. 탁자가 받는 것은 상자의 무게 ${fixed(force, 2)}N뿐입니다. 멈추지 않았다면 ${fixed(free, 2)}N입니다.`;
    const still = guard ? ' 손이 아직 무게의 절반 넘게 들고 있어서 멈추지 않았습니다.' : '';
    if (depth > 0) return `탁자를 ${fixed(force, 2)}N으로 누릅니다. 상자의 무게 1.96N에 ${kp} × ${mm / 1000} = ${share}N을 더한 값입니다.${still}`;
    if (depth === 0) return `탁자가 ${fixed(force, 2)}N을 받습니다. 높이를 맞게 알아서 상자의 무게만 걸립니다.${still}`;
    return `탁자가 ${fixed(force, 2)}N을 받습니다. 목표가 탁자보다 ${mm}mm 위라서, 무게 1.96N 가운데 ${share}N은 손이 들고 있습니다.${still}`;
  }

  const core = { run, settled, planned, plot, scene, verdict, fixed, WEIGHT, STEPS };
  if (typeof module !== 'undefined' && module.exports) { module.exports = core; return; }

  // ------------------------------------------------------------------ the page
  const $ = (name) => document.getElementById('impedance-control-' + name);
  const quiet = window.matchMedia('(prefers-reduced-motion: reduce)');
  const state = { k: STEPS, playing: 0, sim: null, base: null };
  const settings = () => [Number($('kp').value), Number($('depth').value) / 1000, $('guard').checked];
  const clamp = (k) => Math.min(STEPS, Math.max(0, k));

  function compute() {
    const [kp, depth, guard] = settings();
    state.sim = run(kp, depth, guard);
    state.base = guard ? run(kp, depth, false) : null;
    const mm = Math.round(depth * 1000), where = mm > 0 ? `탁자보다 ${mm}mm 아래` : mm < 0 ? `탁자보다 ${-mm}mm 위` : '탁자와 같은 높이';
    for (const [name, text] of [['kp', `${kp}N/m`], ['depth', where]]) { $(name + '-now').textContent = text; $(name).setAttribute('aria-valuetext', text); }
    $('verdict').textContent = verdict(kp, depth, guard, state.sim);
    draw();
  }
  function draw() {
    const svg = $('plot'), width = Math.max(280, Math.round(svg.parentElement.clientWidth));
    svg.setAttribute('viewBox', `0 0 ${width} 212`); svg.setAttribute('width', width);
    svg.innerHTML = plot(state.sim, state.base, width) + `<line class="cursor" y1="${TOP}" y2="${LOW}"/><circle class="dot" r="4.5"/>`;
    place();
  }
  function place() {
    const { sim, k } = state, svg = $('plot'), x = (L + (svg.viewBox.baseVal.width - L - R) * k / STEPS).toFixed(1);
    $('scene').innerHTML = scene(sim, k);
    const line = svg.querySelector('.cursor'), dot = svg.querySelector('.dot');
    line.setAttribute('x1', x); line.setAttribute('x2', x); dot.setAttribute('cx', x); dot.setAttribute('cy', Y(sim.force[k]).toFixed(1));
    const clock = `${(k / 100).toFixed(2)}초`;
    $('time').value = k; $('time').setAttribute('aria-valuetext', clock); $('clock').textContent = clock;
    $('gap').textContent = `${fixed(Math.abs(sim.hand[k] - sim.target[k]) * 1000, 1)}mm`;
    $('carried').textContent = `${fixed(sim.carried[k], 2)}N` + (sim.carried[k] < -0.005 ? ' (누르는 힘)' : '');
    $('force').textContent = `${fixed(sim.force[k], 2)}N`;
  }
  const go = (k) => { state.k = clamp(k); place(); };
  function stop() { state.playing = 0; $('play').textContent = state.k >= STEPS ? '처음부터 재생' : '재생'; }
  function play() {
    if (state.playing) { stop(); return; }
    if (state.k >= STEPS) go(0);
    const from = state.k, began = performance.now(), mine = state.playing = began || 1;
    $('play').textContent = '멈춤';
    const frame = (now) => {
      if (state.playing !== mine) return;
      go(from + Math.floor(Math.max(0, now - began) / 20));                               // half as fast as it happens
      if (state.k >= STEPS) stop(); else requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }

  for (const name of ['kp', 'depth']) $(name).addEventListener('input', compute);
  $('guard').addEventListener('change', compute);
  $('play').addEventListener('click', play);
  $('back').addEventListener('click', () => { stop(); go(state.k - 5); stop(); });
  $('ahead').addEventListener('click', () => { stop(); go(state.k + 5); stop(); });
  $('time').addEventListener('input', () => { stop(); go(Number($('time').value)); stop(); });
  $('reset').addEventListener('click', () => { stop(); $('kp').value = 1000; $('depth').value = 10; $('guard').checked = false; state.k = STEPS; stop(); compute(); });
  const motion = () => { if (quiet.matches) stop(); $('play').hidden = quiet.matches; };
  quiet.addEventListener('change', motion);
  motion();
  for (const name of ['drive', 'tools']) $(name).hidden = false;
  compute();
  let width = 0;
  new ResizeObserver(() => { const now = $('plot').parentElement.clientWidth; if (now && now !== width) { width = now; draw(); } }).observe($('plot').parentElement);
})();
