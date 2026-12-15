/* The interactive widget of the chapter-12 page (book chapter 12 "PID control").
   Published next to pid.html as a supporting file: the page has an empty <div class="widget" data-widget="step">
   at the end of section 12.4, and a place with no widget here stays empty and hidden.
   The models port the class code of session 14 (R/en/12-pid): pid.PID, pendulum_scene.run and
   step_metrics.step_metrics / metrics_text. The pendulum is MuJoCo's own step written out: with the default Euler
   integrator MuJoCo takes the joint damping implicitly, so one step of the one-joint pendulum is
       v += h (u - mgl sin q - c v) / (J + h c),   q += h v
   with u the motor torque clipped to the motor limit and held for one control period. gen_widget_data.py reads
   J, mgl, c, h and the limit from the MuJoCo model and writes step_expected.json with what the Python code does;
   test_widgets.js compares the numbers of this file with it (the curves agree to about 1e-14 degrees). */
(function () {
  'use strict';
  const M = {};
  const DEG = Math.PI / 180, RAD = 180 / Math.PI;

  /* ---------- the pendulum of pendulum_scene.py as MuJoCo holds it ---------- */
  // J: mj_fullM; mgl: qfrc_bias at 90 degrees = 9.81 x (1.0 x 0.5 + 0.01 x 0.25); damping: the joint's damping;
  // timestep: <option timestep>; torqueLimit: the motor's ctrlrange; targetDeg: the target of the session-14 examples
  M.PLANT = { J: 0.25148489675324676, mgl: 4.929525000000001, damping: 0.02, timestep: 0.001, torqueLimit: 50, targetDeg: 60 };
  // what the widget offers: [min, max, step] of the three gains, the control periods of b07_period.py, log lengths
  M.GRID = { kp: [0, 100, 1], ki: [0, 100, 1], kd: [0, 12, 0.1], periods: [0.002, 0.01, 0.02, 0.04, 0.06, 0.08], durations: [2, 3, 4] };

  // Python's round(): a half goes to the even neighbour
  M.pyRound = (x) => { const lo = Math.floor(x), d = x - lo; return d > 0.5 ? lo + 1 : d < 0.5 ? lo : (lo % 2 === 0 ? lo : lo + 1); };

  /* Python's format(x, '.nf'): correctly rounded on the exact binary value like toFixed, but a tie goes to the even
     digit, and a negative zero keeps its sign. toFixed(100) writes every digit of a double of ordinary size. */
  M.pyFixed = (x, n) => {
    const a = Math.abs(x), sign = x < 0 || Object.is(x, -0) ? '-' : '';
    if (!(a < 1e21)) return String(x);
    const full = a.toFixed(100), cut = full.length - (100 - n);
    if (/^50*$/.test(full.slice(cut))) {                             // exactly half way
      const down = n ? full.slice(0, cut) : full.slice(0, cut - 1);
      if (Number(down[down.length - 1]) % 2 === 0) return sign + down;
    }
    return sign + a.toFixed(n);
  };

  /* ---------- pid.PID: this period's error enters the integral before the output is formed ---------- */
  M.pid = (kp, ki, kd, period) => {
    let integral = 0, prevError = null;
    return (target, measured) => {
      const error = target - measured;
      integral += error * period;
      const derivative = prevError === null ? 0 : (error - prevError) / period;
      prevError = error;
      return kp * error + ki * integral + kd * derivative;
    };
  };

  /* ---------- pendulum_scene.run without the sensor noise: measure, ask the controller, hold the torque ---------- */
  M.run = (controller, target, duration = 3.0, period = 0.01, torqueLimit = M.PLANT.torqueLimit) => {
    const P = M.PLANT, h = P.timestep, denom = P.J + h * P.damping;
    const stepsPerPeriod = M.pyRound(period / h), ticks = M.pyRound(duration / period);
    const log = { time: [], angle: [], request: [], torque: [] };
    let q = 0, v = 0;
    for (let k = 0; k < ticks; k++) {
      const request = controller(target, q);
      const actual = Math.min(Math.max(request, -torqueLimit), torqueLimit);
      log.time.push(k * period); log.angle.push(q); log.request.push(request); log.torque.push(actual);
      for (let i = 0; i < stepsPerPeriod; i++) {
        v += h * (actual - P.mgl * Math.sin(q) - P.damping * v) / denom;
        q += h * v;
      }
    }
    return log;
  };

  /* ---------- step_metrics.step_metrics: NaN where the Python gives nan ---------- */
  M.stepMetrics = (times, values, start, goal, band = 0.02) => {
    const change = goal - start, progress = values.map((x) => (x - start) / change);
    const first = (test) => progress.findIndex(test);
    const metrics = { rise: NaN, overshoot: Math.max(Math.max(...progress) - 1, 0) * 100, settle: NaN };
    const i90 = first((p) => p >= 0.9);
    metrics.i10 = -1; metrics.i90 = i90;
    if (i90 >= 0) { metrics.i10 = first((p) => p >= 0.1); metrics.rise = times[i90] - times[metrics.i10]; }
    let lastOutside = -1;
    progress.forEach((p, i) => { if (Math.abs(p - 1) > band) lastOutside = i; });
    if (lastOutside !== progress.length - 1) metrics.settle = lastOutside >= 0 ? times[lastOutside + 1] : times[0];
    const tail = values.slice(-Math.max(Math.floor(values.length / 10), 1));
    metrics.error = tail.reduce((s, x) => s + (goal - x), 0) / tail.length;
    return metrics;
  };
  // step_metrics.metrics_text: the line the English examples print
  M.metricsText = (metrics) => {
    const seconds = (x) => (Number.isNaN(x) ? '   -   ' : M.pyFixed(x, 2).padStart(5) + ' s');
    return `rise ${seconds(metrics.rise)}  overshoot ${M.pyFixed(metrics.overshoot, 1).padStart(5)}%  ` +
      `settling ${seconds(metrics.settle)}  steady-state error ${M.pyFixed(metrics.error * RAD + 0.0, 2).padStart(6)} deg`;
  };

  /* one run of the widget: the pendulum from 0 to the target with pid.PID, as b06_add_i.py does */
  M.simulate = ({ kp, ki, kd, period = 0.01, duration = 4, targetDeg = M.PLANT.targetDeg }) => {
    const target = targetDeg * DEG;
    const log = M.run(M.pid(kp, ki, kd, period), target, duration, period);
    const metrics = M.stepMetrics(log.time, log.angle, 0.0, target);
    const peakIndex = log.angle.reduce((best, x, i) => (x > log.angle[best] ? i : best), 0);
    return { log, metrics, text: M.metricsText(metrics), samples: log.angle.length, peakIndex,
      peakDeg: log.angle[peakIndex] * RAD, endDeg: log.angle[log.angle.length - 1] * RAD };
  };

  /* the hand formulas of sections 12.2, 12.3 and 12.5 for the same settings (small-motion estimates near the target) */
  M.derived = ({ kp, kd, period = 0.01, targetDeg = M.PLANT.targetDeg }) => {
    const P = M.PLANT, stiffness = kp + P.mgl * Math.cos(targetDeg * DEG);
    const critical = 2 * Math.sqrt(P.J * stiffness);
    return { stiffness, criticalKd: critical, zeta: (kd + P.damping) / critical,       // 12.3: damping ratio
      kdTJ: kd * period / P.J,                                                         // 12.5: kd x period / J
      delayDamping: kp * period / 2, damping: kd + P.damping };                         // 12.2: negative damping of the hold
  };

  window.Ch12Models = M;
  if (typeof document === 'undefined' || !document.createElement) return;      // loaded by test_widgets.js

  /* ---------- page helpers (from the chapter-8 and chapter-11 widgets) ---------- */
  const redraws = [];
  function colors() {
    const s = getComputedStyle(document.documentElement), g = (n) => s.getPropertyValue('--' + n).trim();
    return { ink: g('ink'), ink2: g('ink-2'), rule: g('rule'), grid: g('grid'), accent: g('accent'), a: g('sol-a'), b: g('sol-b'),
      ghost: g('ghost'), bad: g('bad'), good: g('good'), soft: g('accent-soft'), paper: g('paper'), sheet: g('sheet') };
  }
  function h(tag, attrs, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === 'class') e.className = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v);
    }
    for (const c of kids.flat()) if (c != null) e.append(c);
    return e;
  }
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const span = (cls, s) => `<span class="${cls}">${esc(s)}</span>`;
  function shell(root, title, sub) { root.append(h('div', { class: 'w-head' }, h('b', {}, title), sub ? h('span', {}, sub) : null)); }
  function slider(id, label, min, max, step, value, unit, onInput, digits) {
    const input = h('input', { type: 'range', id, min, max, step, value });
    const out = h('output', { for: id });
    const d = digits != null ? digits : (String(step).split('.')[1] || '').length;
    const text = () => { out.textContent = Number(input.value).toFixed(d) + unit; };
    input.addEventListener('input', () => { text(); onInput(); });
    text();
    return { el: h('div', { class: 'ctl' }, h('label', { for: id }, label), input, out), input,
      get: () => Number(input.value), set: (v) => { input.value = v; text(); } };
  }
  function button(label, onClick, main) { return h('button', { type: 'button', class: 'b' + (main ? ' main' : ''), onclick: onClick }, label); }
  function choice(options, value, onChange, name) {
    const row = h('div', { class: 'row', role: 'group', 'aria-label': name });
    let cur = value;
    const btns = options.map(([k, label]) => {
      const b = button(label, () => { set(k); onChange(k); });
      b.dataset.k = String(k);
      row.append(b);
      return b;
    });
    function set(k) { cur = k; btns.forEach((b) => { b.classList.toggle('main', b.dataset.k === String(k)); b.setAttribute('aria-pressed', b.dataset.k === String(k)); }); }
    set(value);
    return { el: row, set, get: () => cur };
  }
  const legend = (items) => h('div', { class: 'legend' }, items.map(([color, label, dash]) =>
    h('span', {}, h('i', { style: `background:${dash ? 'none' : color};${dash ? `border-top:2px dashed ${color};height:0` : ''}` }), label)));
  const note = (text) => h('p', { class: 'w-note' }, text);

  /* a canvas chart with pixel margins: set(x0, x1, y0, y1), then draw in data coordinates */
  function chart(box, margin) {
    const canvas = h('canvas', { role: 'img', 'aria-label': '진자 각도의 계단 응답 그래프. 숫자는 아래 읽은 값에 있습니다' });
    box.append(canvas);
    const ctx = canvas.getContext('2d'), m = Object.assign({ l: 44, r: 10, t: 10, b: 24 }, margin);
    const C = { ctx, m, draw: null, w: 0, h: 0, x0: 0, x1: 1, y0: 0, y1: 1 };
    C.set = (x0, x1, y0, y1) => Object.assign(C, { x0, x1, y0, y1 });
    C.X = (x) => m.l + (x - C.x0) / (C.x1 - C.x0) * (C.w - m.l - m.r);
    C.Y = (y) => C.h - m.b - (y - C.y0) / (C.y1 - C.y0) * (C.h - m.t - m.b);
    C.text = (s, X, Y, color, align = 'left', size = 11, bold = false, base = 'middle') => {
      ctx.save(); ctx.fillStyle = color; ctx.font = `${bold ? '600 ' : ''}${size}px "IBM Plex Sans KR", "Malgun Gothic", sans-serif`;
      ctx.textAlign = align; ctx.textBaseline = base; ctx.fillText(s, X, Y); ctx.restore();
    };
    C.path = (pts, color, width = 1.8, dash = null, alpha = 1) => {
      ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath(); pts.forEach(([x, y], i) => { if (i) ctx.lineTo(C.X(x), C.Y(y)); else ctx.moveTo(C.X(x), C.Y(y)); }); ctx.stroke(); ctx.restore();
    };
    C.dot = (x, y, r, color, alpha = 1) => { ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.beginPath(); ctx.arc(C.X(x), C.Y(y), r, 0, 2 * Math.PI); ctx.fill(); ctx.restore(); };
    C.rect = (x0, y0, x1, y1, color, alpha = 1) => { ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.fillRect(C.X(x0), C.Y(y1), C.X(x1) - C.X(x0), C.Y(y0) - C.Y(y1)); ctx.restore(); };
    C.clip = (fn) => { ctx.save(); ctx.beginPath(); ctx.rect(m.l, m.t, C.w - m.l - m.r, C.h - m.t - m.b); ctx.clip(); fn(); ctx.restore(); };
    C.grid = (c, xs, ys, fx, fy) => {
      ctx.save(); ctx.strokeStyle = c.grid; ctx.lineWidth = 1;
      for (const x of xs) { ctx.beginPath(); ctx.moveTo(C.X(x), m.t); ctx.lineTo(C.X(x), C.h - m.b); ctx.stroke(); }
      for (const y of ys) { ctx.beginPath(); ctx.moveTo(m.l, C.Y(y)); ctx.lineTo(C.w - m.r, C.Y(y)); ctx.stroke(); }
      ctx.restore();
      for (const x of xs) C.text(fx(x), Math.min(C.X(x), C.w - 8), C.h - m.b + 12, c.ink2, C.X(x) > C.w - 16 ? 'right' : 'center', 10.5);
      for (const y of ys) C.text(fy(y), m.l - 6, C.Y(y), c.ink2, 'right', 10.5);
    };
    C.render = () => {
      const dpr = window.devicePixelRatio || 1, w = box.clientWidth, hh = box.clientHeight;
      if (!w || !hh || !C.draw) return;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(hh * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      C.w = w; C.h = hh; ctx.clearRect(0, 0, w, hh);
      C.draw(colors());
    };
    new ResizeObserver(() => C.render()).observe(box);
    redraws.push(C.render);
    return C;
  }
  // a tick step for an angle axis that keeps the number of lines small
  const angleStep = (range) => [5, 10, 20, 30, 60, 90, 180, 360, 720, 1800, 3600].find((s) => range / s <= 7) || 7200;

  /* ======================= 14차시 12.4: the step response of the class pendulum with P, I and D ======================= */
  // the class runs the buttons bring back: [label, kp, ki, kd, period, log length]
  const PRESETS = [
    ['P만 (b04)', 30, 0, 0, 0.01, 4], ['PD (b05)', 30, 0, 5.7, 0.01, 3], ['PID (b06)', 30, 30, 5.7, 0.01, 4],
    ['ki 100 (b06)', 30, 100, 5.7, 0.01, 4], ['kd 3, 2초 (b02)', 30, 30, 3, 0.01, 2], ['kd 4 (과제 1)', 30, 30, 4, 0.01, 4],
    ['주기 0.06초 (b07)', 30, 30, 5.7, 0.06, 4],
  ];
  function wStep(root) {
    root.classList.add('w-step');
    shell(root, '계단 응답 실험대', '수업의 진자(0.5m 막대 끝 1kg 추)를 0도에서 60도로 보냅니다. 이득 셋을 바꿔 보세요');
    const box = h('div', { class: 'w-canvas' }), ro = h('div', { class: 'readout', 'aria-live': 'polite' });
    const S = { period: 0.01, duration: 4, ghost: null, run: null };
    const kp = slider('ch12-s-kp', 'kp (P)', ...M.GRID.kp, 30, '', upd, 0);
    const ki = slider('ch12-s-ki', 'ki (I)', ...M.GRID.ki, 30, '', upd, 0);
    const kd = slider('ch12-s-kd', 'kd (D)', ...M.GRID.kd, 5.7, '', upd, 1);
    const period = choice(M.GRID.periods.map((p) => [p, `${p}초`]), S.period, (p) => { S.period = Number(p); upd(); }, '제어 주기');
    const duration = choice(M.GRID.durations.map((d) => [d, `${d}초`]), S.duration, (d) => { S.duration = Number(d); upd(); }, '기록 길이');
    const presets = h('div', { class: 'row', role: 'group', 'aria-label': '수업 예제의 값' }, PRESETS.map(([label, p, i, d, T, len]) => button(label, () => {
      kp.set(p); ki.set(i); kd.set(d); S.period = T; S.duration = len; period.set(T); duration.set(len); upd();
    })));
    const keep = button('이 곡선 남기기', () => { S.ghost = { points: S.run.log.time.map((t, k) => [t, S.run.log.angle[k] * RAD]), label: gainsText() }; upd(); });
    const drop = button('남긴 곡선 지우기', () => { S.ghost = null; upd(); });
    const ghostLabel = h('span', { class: 'ghost-label' });
    root.append(h('div', { class: 'w-grid stack' }, box,
      legend([['var(--accent)', '진자 각도'], ['var(--ink-2)', '목표 60도', true], ['var(--good)', '±2% 띠 (58.8~61.2도)'], ['var(--ghost)', '남긴 곡선']]),
      h('div', { class: 'w-side' },
        h('div', { class: 'gains' }, kp.el, ki.el, kd.el),
        h('div', { class: 'row' }, h('span', { class: 'k' }, '제어 주기'), period.el),
        h('div', { class: 'row' }, h('span', { class: 'k' }, '기록 길이'), duration.el),
        h('div', { class: 'row' }, h('span', { class: 'k' }, '수업 예제'), presets),
        h('div', { class: 'row' }, keep, drop, ghostLabel),
        ro)),
      note('수업 코드와 같은 계산입니다. pid.py의 PID가 제어 주기마다 토크를 정하고, 진자는 MuJoCo와 같은 식으로 0.001초씩 움직이며, 모터는 50N·m에서 잘립니다. 그 식은 속도를 먼저 고치고 새 속도로 각도를 고치는 반암시적 오일러(semi-implicit Euler)에 관절 감쇠를 암시적으로 넣은 것입니다. 지표는 step_metrics.py의 정의 그대로입니다. 그래서 같은 값을 넣으면 예제의 출력과 같은 숫자가 나옵니다. 그래프와 지표는 진자를 한 걸음씩 계산한 결과이고, 감쇠비와 그 옆의 두 값은 12.2, 12.3, 12.5절의 식으로 구한 어림입니다. 남긴 곡선은 회색으로 남아서 값을 바꾼 뒤의 곡선과 견줄 수 있습니다.'));
    const C = chart(box, { l: 40, r: 12, t: 24, b: 26 });
    function gainsText() { return `kp ${kp.get()}, ki ${ki.get()}, kd ${kd.get().toFixed(1)}, 주기 ${S.period}초`; }
    C.draw = (c) => {
      const { log, metrics, peakIndex } = S.run, deg = log.angle.map((x) => x * RAD), target = M.PLANT.targetDeg;
      const all = S.ghost ? deg.concat(S.ghost.points.filter(([t]) => t <= S.duration).map(([, y]) => y)) : deg;
      let lo = Math.min(0, ...all), hi = Math.max(target * 1.25, ...all);
      const step = angleStep(hi - lo);
      lo = Math.floor(lo / step) * step; hi = Math.ceil(hi / step) * step;
      C.set(0, S.duration, lo, hi);
      const xs = [], ys = [];
      for (let x = 0; x <= S.duration + 1e-9; x += 0.5) xs.push(x);
      for (let y = lo; y <= hi + 1e-9; y += step) ys.push(y);
      C.grid(c, xs, ys, (x) => (Number.isInteger(x) ? `${x}초` : ''), (y) => `${y}`);
      C.rect(0, target * 0.98, S.duration, target * 1.02, c.good, 0.18);
      C.path([[0, target], [S.duration, target]], c.ink2, 1.2, [5, 4]);
      C.clip(() => {
        if (S.ghost) C.path(S.ghost.points, c.ghost, 1.8);
        C.path(log.time.map((t, k) => [t, deg[k]]), c.accent, 2.2);
      });
      if (!Number.isNaN(metrics.settle)) {
        C.path([[metrics.settle, lo], [metrics.settle, hi]], c.good, 1.4, [2, 4]);
        const right = C.X(metrics.settle) < C.w - 96;
        C.text(`정착 ${M.pyFixed(metrics.settle, 2)}초`, C.X(metrics.settle) + (right ? 5 : -5), C.Y(lo) - 9, c.good, right ? 'left' : 'right', 10.5, true);
      }
      if (metrics.i90 >= 0) for (const i of [metrics.i10, metrics.i90]) C.dot(log.time[i], deg[i], 3.2, c.ink);
      if (metrics.overshoot > 0) {
        C.dot(log.time[peakIndex], deg[peakIndex], 3.6, c.bad);
        const right = C.X(log.time[peakIndex]) < C.w - 130;
        // the label sits above the peak: beside it, the curve that leaves the peak would run through the letters
        C.text(`최고 ${M.pyFixed(deg[peakIndex], 1)}도`, C.X(log.time[peakIndex]) + (right ? 7 : -7), Math.max(C.Y(deg[peakIndex]) - 11, C.m.t + 7), c.bad, right ? 'left' : 'right', 10.5, true);
      }
      C.text('각도(도)', 4, 9, c.ink2, 'left', 10.5);
    };
    function upd() {
      const settings = { kp: kp.get(), ki: ki.get(), kd: kd.get(), period: S.period, duration: S.duration };
      const run = S.run = M.simulate(settings), m = run.metrics, D = M.derived(settings);
      const sec = (x, none) => (Number.isNaN(x) ? none : `${M.pyFixed(x, 2)}초`);
      const zetaWord = D.zeta < 0.995 ? '감쇠 부족' : D.zeta < 1.005 ? '임계 감쇠' : '감쇠 과다';
      const mark = (warn, text) => (warn ? span('bad', text) : esc(text));        // red only where a rule of thumb is crossed
      ro.innerHTML = esc('상승 ') + span('hl', sec(m.rise, '없음(90%에 닿지 못함)')) + esc('   오버슈트 ') + span(m.overshoot > 5 ? 'bad' : 'hl', `${M.pyFixed(m.overshoot, 1)}%`) +
        esc('   정착 ') + span(Number.isNaN(m.settle) ? 'bad' : 'hl', sec(m.settle, '못 함')) + esc('   정상 오차 ') + span('hl', `${M.pyFixed(m.error * RAD + 0.0, 2)}도`) +
        esc(`\n가장 높이 ${M.pyFixed(run.peakDeg, 1)}도 (${M.pyFixed(run.log.time[run.peakIndex], 2)}초), 기록 ${run.samples}칸 가운데 끝 ${Math.max(Math.floor(run.samples / 10), 1)}칸의 평균이 정상 오차`) +
        '\n' + span('dim', '영문판 예제가 찍는 줄: ') + esc(run.text.replace(/ +/g, ' ')) +
        esc(`\n감쇠비 ζ ${M.pyFixed(D.zeta, 2)} (${zetaWord}, 임계 kd ${M.pyFixed(D.criticalKd, 2)})   `) +
        mark(D.kdTJ > 1, `kd×주기/J ${M.pyFixed(D.kdTJ, 2)}${D.kdTJ > 1 ? ' (1을 넘음)' : ''}`) + esc('   ') +
        mark(D.delayDamping > D.damping, `늦음의 음의 감쇠 kp×주기/2 ${M.pyFixed(D.delayDamping, 3)}`) +
        esc(` (감쇠 kd+c ${M.pyFixed(D.damping, 2)}${D.delayDamping > D.damping ? '보다 큼' : ''})`);
      ghostLabel.textContent = S.ghost ? `남긴 곡선: ${S.ghost.label}` : '';
      drop.disabled = !S.ghost;
      C.render();
    }
    upd();
  }

  const REGISTRY = { step: wStep };
  const TITLES = { step: '계단 응답 실험대' };
  const style = document.createElement('style');
  style.textContent = '.legend{padding:0 2px}.legend span{display:inline-flex;align-items:center}.widget .row .b{white-space:nowrap}' +
    '.widget button.b:disabled{opacity:.45;cursor:default}.widget .w-canvas{touch-action:auto}' +
    '.w-step .w-canvas{aspect-ratio:5/2}.w-step .gains{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px 22px}' +
    '.w-step .row .k{font-size:var(--t-xs);font-weight:600;color:var(--ink-2);min-width:4.6em}.w-step .ghost-label{font-size:var(--t-xs);color:var(--ink-2)}' +
    '.w-step .readout{white-space:pre-wrap}.w-step .ctl{grid-template-columns:max-content minmax(0,1fr) 40px}' +
    '@media (max-width:720px){.w-step .w-canvas{aspect-ratio:4/3}.w-step .gains{grid-template-columns:minmax(0,1fr)}}';
  document.head.append(style);
  window.initWidgets = function () {
    const made = [];
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (make && !el.children.length) { make(el); made.push(TITLES[el.dataset.widget]); }
    });
    const n = document.getElementById('widget-note');
    if (n && made.length) {
      // the note in the page header says where the widget is and links to it
      n.replaceChildren(`위젯 ${made.length}개(${made.join(', ')})가 `, h('a', { href: '#w-step' }, '14차시 12.4절 끝'),
        '에 있습니다. 14차시의 수업 코드(진자, PID, 계단 응답 지표)를 자바스크립트로 옮긴 것입니다. 같은 설정에서 파이썬(MuJoCo) 실행과 숫자가 같은지 확인해 두었습니다.');
    }
    const again = () => redraws.forEach((fn) => fn());
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again);
    new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  };
})();
