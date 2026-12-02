/* Interactive widgets for the chapter-8 page (book chapter 8 "Sensors and the Kalman filter").
   Published next to kalman.html as a supporting file: the page has an empty <div class="widget" data-widget="..."> at
   each place, and a place with no widget here stays empty and hidden. Each widget is a function(el) in REGISTRY.
   The models port the calculations of the English code in R/en/08-kalman (b05, b07, b09, cv_data, b15 with
   wheel_robot.move, b17 with wheel_robot) and the widget section of R/ch8/notes.md. test_widgets.js checks them against
   the verified outputs. The Q widget replays b09_q_effect.py with the 200 numbers of numpy default_rng(0)
   (R/lab/data/rng.json, put into the page as #widget-data by build.py), so its five rows equal the example's output. */
(function () {
  'use strict';
  const M = {};
  const DEG = Math.PI / 180;

  /* ---------- Python arithmetic the examples rely on ---------- */
  M.mod = (a, n) => ((a % n) + n) % n;                              // Python's % for a positive n
  M.wrap = (a) => M.mod(a + Math.PI, 2 * Math.PI) - Math.PI;         // wheel_robot.wrap_angle: -π <= angle < π
  M.std = (xs) => { const m = xs.reduce((s, v) => s + v, 0) / xs.length; return Math.sqrt(xs.reduce((s, v) => s + (v - m) ** 2, 0) / xs.length); };
  /* Number formats of the readouts. f drops the sign of a value that rounds to zero. sgn prints like Python's
     f"{x:+.1f}": always a sign, so a small negative value shows as -0.0, as in b17's "(-0.00, +0.01)". */
  M.f = (x, n = 2) => { const t = Number(x).toFixed(n); return /^-0\.?0*$/.test(t) ? t.slice(1) : t; };
  M.sgn = (x, n = 1) => (x < 0 || Object.is(x, -0) ? '-' : '+') + Math.abs(Number(x)).toFixed(n);

  /* (가) b05: multiply two normal distributions */
  M.pdf = (x, m, s) => Math.exp(-0.5 * ((x - m) / s) ** 2) / (s * Math.sqrt(2 * Math.PI));
  M.gauss = (m1, s1, m2, s2) => {
    const K = s1 ** 2 / (s1 ** 2 + s2 ** 2);
    return { K, mean: m1 + K * (m2 - m1), std: Math.sqrt((1 - K) * s1 ** 2) };
  };

  /* (다) b07 and slide 18: the time constant of the complementary filter and the two shares */
  M.comp = (alpha, dt, bias) => {
    const tau = alpha * dt / (1 - alpha), fc = 1 / (2 * Math.PI * tau);
    return { tau, fc, drift: bias * tau, driftDeg: bias * tau / DEG };
  };
  M.lowShare = (f, fc) => 1 / Math.sqrt(1 + (f / fc) ** 2);             // the accelerometer's share (woofer)
  M.highShare = (f, fc) => (f / fc) / Math.sqrt(1 + (f / fc) ** 2);    // the gyro's share (tweeter)

  /* (라) b09: the steady gain and a replay of the example */
  M.steady = (Q, R) => {
    const Pm = (Q + Math.sqrt(Q * Q + 4 * Q * R)) / 2, K = Pm / (Pm + R);
    return { Pm, K, catchUp: K > 0 ? Math.log(0.05) / Math.log(1 - K) : Infinity, jitterFactor: Math.sqrt(K / (2 - K)) };
  };
  M.qRun = (z, Q, R, noise) => {
    const truth = z.map((_, i) => (i < 100 ? 1.0 : 0.8));
    const meas = truth.map((t, i) => t + noise * z[i]);
    let x = 0.0, P = 100.0, K = 0;
    const est = [];
    for (const m of meas) {
      P = P + Q;
      K = P / (P + R);
      x = x + K * (m - x);
      P = (1 - K) * P;
      est.push(x);
    }
    const after = est.slice(100).map((v) => Math.abs(v - 0.8));
    const hit = after.findIndex((e) => e < 0.01);
    return { truth, meas, est, K, catchUp: hit < 0 ? null : hit + 1, jitterMm: hit < 0 ? null : M.std(est.slice(160)) * 1000 };
  };

  /* (바) cv_data and b10: carry the covariance of [position, velocity] one step, then measure the position */
  M.cov = (dt, sp, sv, R) => {
    const P = [[sp * sp, 0], [0, sv * sv]];
    const Pm = [[P[0][0] + dt * dt * P[1][1], dt * P[1][1]], [dt * P[1][1], P[1][1]]];   // F P F^T with F = [[1, dt], [0, 1]]
    const S = Pm[0][0] + R, K = [Pm[0][0] / S, Pm[1][0] / S];                            // H = [1, 0]
    const Pp = [[(1 - K[0]) * Pm[0][0], (1 - K[0]) * Pm[0][1]], [Pm[1][0] - K[1] * Pm[0][0], Pm[1][1] - K[1] * Pm[0][1]]];
    return { P, Pm, S, K, Pp, corr: Pm[0][1] / Math.sqrt(Pm[0][0] * Pm[1][1]) };
  };
  M.cvQ = (q, dt) => [[q * dt ** 4 / 4, q * dt ** 3 / 2], [q * dt ** 3 / 2, q * dt ** 2]];
  // the 2-sigma ellipse of a 2x2 covariance: half axes and the angle of the first axis
  M.ellipse = (C, k = 2) => {
    const a = C[0][0], b = C[0][1], d = C[1][1], tr = (a + d) / 2, disc = Math.sqrt(((a - d) / 2) ** 2 + b * b);
    const l1 = tr + disc, l2 = Math.max(tr - disc, 0), ang = Math.abs(b) < 1e-15 ? (a >= d ? 0 : Math.PI / 2) : Math.atan2(l1 - a, b);
    return { r1: k * Math.sqrt(l1), r2: k * Math.sqrt(l2), ang };
  };

  /* (아) b15: a robot that knows its heading with std sigma moves 1 m; position std 0.02 m */
  M.move = (s, dist, turn) => { const mid = s[2] + turn / 2; return [s[0] + dist * Math.cos(mid), s[1] + dist * Math.sin(mid), M.wrap(s[2] + turn)]; };
  const meanCov = (pts) => {
    const n = pts.length, mx = pts.reduce((s, p) => s + p[0], 0) / n, my = pts.reduce((s, p) => s + p[1], 0) / n;
    let xx = 0, xy = 0, yy = 0;
    for (const [x, y] of pts) { xx += (x - mx) ** 2; xy += (x - mx) * (y - my); yy += (y - my) ** 2; }
    return { m: [mx, my], C: [[xx / n, xy / n], [xy / n, yy / n]] };              // np.cov(..., bias=True)
  };
  M.banana = (sigma, pos = 0.02) => {
    const s2 = sigma * sigma, v = pos * pos;
    const exact = { m: [Math.exp(-s2 / 2), 0], C: [[(1 + Math.exp(-2 * s2)) / 2 - Math.exp(-s2) + v, 0], [0, (1 - Math.exp(-2 * s2)) / 2 + v]] };
    const ekf = { m: [1, 0], C: [[v, 0], [0, v + s2]] };            // F P F^T with F = [[1, 0, 0], [0, 1, 1], [0, 0, 1]] at heading 0
    const L = [Math.sqrt(3) * pos, Math.sqrt(3) * pos, Math.sqrt(3) * sigma];   // cholesky(3P) of a diagonal P
    const pts = [];
    for (const sign of [1, -1]) for (let i = 0; i < 3; i++) { const s = [0, 0, 0]; s[i] = sign * L[i]; pts.push(M.move(s, 1.0, 0.0)); }
    return { exact, ekf, sigma: { ...meanCov(pts), pts } };
  };

  /* (자) b17: a landmark almost straight behind the robot, with and without folding the bearing difference */
  const LANDMARK_R = [[0.05 ** 2, 0], [0, (2.0 * DEG) ** 2]];
  M.observe = (s, lm) => { const dx = lm[0] - s[0], dy = lm[1] - s[1]; return [Math.hypot(dx, dy), M.wrap(Math.atan2(dy, dx) - s[2])]; };
  M.landmarkJacobian = (s, lm) => {
    const dx = lm[0] - s[0], dy = lm[1] - s[1], q = dx * dx + dy * dy, r = Math.sqrt(q);
    return [[-dx / r, -dy / r, 0], [dy / q, -dx / q, -1]];
  };
  M.wrapDemo = (measDeg, lmY = 0.03, range = 2.0) => {
    const x = [0, 0, 0], P = [0.05 ** 2, 0.05 ** 2, (3.0 * DEG) ** 2], lm = [-2.0, lmY];    // P is diagonal
    const expected = M.observe(x, lm), z = [range, measDeg * DEG];
    const H = M.landmarkJacobian(x, lm);
    const PHt = [0, 1, 2].map((i) => [P[i] * H[0][i], P[i] * H[1][i]]);                     // P H^T (3x2)
    const S = [0, 1].map((a) => [0, 1].map((b) => H[a].reduce((s, h, i) => s + h * PHt[i][b], 0) + LANDMARK_R[a][b]));
    const det = S[0][0] * S[1][1] - S[0][1] * S[1][0];
    const Si = [[S[1][1] / det, -S[0][1] / det], [-S[1][0] / det, S[0][0] / det]];
    const K = PHt.map((row) => [row[0] * Si[0][0] + row[1] * Si[1][0], row[0] * Si[0][1] + row[1] * Si[1][1]]);
    const run = (wrapOn) => {
      const nu = [z[0] - expected[0], z[1] - expected[1]];
      if (wrapOn) nu[1] = M.wrap(nu[1]);
      const nx = x.map((xi, i) => xi + K[i][0] * nu[0] + K[i][1] * nu[1]);
      return { nu, x: nx, headingDeg: M.wrap(nx[2]) / DEG };
    };
    return { expectedDeg: expected[1] / DEG, measDeg, off: run(false), on: run(true), K, lm };
  };

  window.Ch8Models = M;
  if (typeof document === 'undefined' || !document.createElement) return;      // loaded by test_widgets.js

  /* ---------- page helpers (from the chapter-7 widgets) ---------- */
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
  const f = M.f, sgn = M.sgn;
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const span = (cls, s) => `<span class="${cls}">${esc(s)}</span>`;
  function shell(root, title, sub) { root.append(h('div', { class: 'w-head' }, h('b', {}, title), sub ? h('span', {}, sub) : null)); }
  function slider(id, label, min, max, step, value, unit, onInput, digits, show) {
    const input = h('input', { type: 'range', id, min, max, step, value });
    const out = h('output', { for: id });
    const d = digits != null ? digits : (String(step).split('.')[1] || '').length;
    const text = () => { out.textContent = show ? show(Number(input.value)) : Number(input.value).toFixed(d) + unit; };
    input.addEventListener('input', () => { text(); onInput(); });
    text();
    return { el: h('div', { class: 'ctl' }, h('label', { for: id }, label), input, out), input,
      get: () => Number(input.value), set: (v) => { input.value = v; text(); } };
  }
  function check(id, label, checked, onChange) {
    const input = h('input', { type: 'checkbox', id });
    input.checked = !!checked;
    input.addEventListener('change', onChange);
    return { el: h('label', { for: id }, input, label), input, get: () => input.checked };
  }
  function button(label, onClick, main) { return h('button', { type: 'button', class: 'b' + (main ? ' main' : ''), onclick: onClick }, label); }
  function choice(options, value, onChange) {
    const row = h('div', { class: 'row' });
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
  const canvasBox = (cls = '') => h('div', { class: 'w-canvas ' + cls });
  const readout = () => h('div', { class: 'readout', 'aria-live': 'polite' });
  const legend = (items) => h('div', { class: 'legend' }, items.map(([color, label, dash]) =>
    h('span', {}, h('i', { style: `background:${dash ? 'none' : color};${dash ? `border-top:2px dashed ${color};height:0` : ''}` }), label)));
  const note = (text) => h('p', { class: 'w-note' }, text);

  /* a canvas chart with pixel margins: set(x0, x1, y0, y1), then draw in data coordinates */
  function chart(box, margin) {
    const canvas = h('canvas', {});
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
    C.cross = (x, y, r, color) => { const X = C.X(x), Y = C.Y(y); ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.beginPath();
      ctx.moveTo(X - r, Y - r); ctx.lineTo(X + r, Y + r); ctx.moveTo(X - r, Y + r); ctx.lineTo(X + r, Y - r); ctx.stroke(); ctx.restore(); };
    C.ellipse = (cx, cy, e, color, width = 1.8, dash = null) => {
      const pts = [];
      for (let i = 0; i <= 96; i++) {
        const t = i / 96 * 2 * Math.PI, u = e.r1 * Math.cos(t), v = e.r2 * Math.sin(t);
        pts.push([cx + u * Math.cos(e.ang) - v * Math.sin(e.ang), cy + u * Math.sin(e.ang) + v * Math.cos(e.ang)]);
      }
      C.path(pts, color, width, dash);
    };
    C.grid = (c, xs, ys, fx, fy) => {
      ctx.save(); ctx.strokeStyle = c.grid; ctx.lineWidth = 1;
      for (const x of xs) { ctx.beginPath(); ctx.moveTo(C.X(x), m.t); ctx.lineTo(C.X(x), C.h - m.b); ctx.stroke(); }
      for (const y of ys) { ctx.beginPath(); ctx.moveTo(m.l, C.Y(y)); ctx.lineTo(C.w - m.r, C.Y(y)); ctx.stroke(); }
      ctx.restore();
      if (fx) {
        // keep the outermost labels inside the canvas: align them to the edge they would cross
        ctx.save(); ctx.font = '10.5px "IBM Plex Sans KR", "Malgun Gothic", sans-serif';
        const half = xs.map((x) => ctx.measureText(fx(x)).width / 2); ctx.restore();
        xs.forEach((x, i) => {
          const X = C.X(x), Y = C.h - m.b + 12;
          if (X + half[i] > C.w - 1) C.text(fx(x), C.w - 1, Y, c.ink2, 'right', 10.5);
          else if (X - half[i] < 1) C.text(fx(x), 1, Y, c.ink2, 'left', 10.5);
          else C.text(fx(x), X, Y, c.ink2, 'center', 10.5);
        });
      }
      if (fy) for (const y of ys) C.text(fy(y), m.l - 6, C.Y(y), c.ink2, 'right', 10.5);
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
  const ticks = (a, b, step) => { const out = []; for (let v = Math.ceil(a / step - 1e-9) * step; v <= b + 1e-9; v += step) out.push(+v.toFixed(6)); return out; };
  const niceStep = (span) => { const p = 10 ** Math.floor(Math.log10(span / 5)), r = span / 5 / p; return (r < 1.5 ? 1 : r < 3.5 ? 2 : r < 7.5 ? 5 : 10) * p; };

  /* ======================= 1차시 8.1: multiply two testimonies ======================= */
  function wGauss(root) {
    shell(root, '두 증언 곱하기', '두 정규분포를 곱하면 더 믿을 만한 쪽에 가깝고 둘보다 좁은 정규분포가 됩니다');
    const box = canvasBox('short'), ro = readout();
    const m1 = slider('ch8-g-m1', '짐작 평균', -10, 40, 0.5, 10, '°', upd, 1);
    const s1 = slider('ch8-g-s1', '짐작 σ', 0.5, 10, 0.1, 4, '°', upd, 1);
    const m2 = slider('ch8-g-m2', '측정 평균', -10, 40, 0.5, 16, '°', upd, 1);
    const s2 = slider('ch8-g-s2', '측정 σ', 0.5, 10, 0.1, 3, '°', upd, 1);
    const presets = [[10, 4, 16, 3], [20, 2, 26, 2], [10, 4, 16, 1]];
    const pick = h('div', { class: 'row' }, presets.map((p) => button(`${p[0]}±${p[1]}와 ${p[2]}±${p[3]}`, () => {
      m1.set(p[0]); s1.set(p[1]); m2.set(p[2]); s2.set(p[3]); upd(); })));
    root.append(h('div', { class: 'w-grid stack' }, box,
      legend([['var(--sol-a)', '짐작(자이로를 쌓은 값)'], ['var(--sol-b)', '측정(가속도계)'], ['var(--ink)', '곱한 분포']]),
      h('div', { class: 'w-side' }, m1.el, s1.el, m2.el, s2.el, pick, ro)),
      note('b05_gauss_product.py의 공식과 같은 계산입니다. 곱한 분포는 넓이를 1로 맞춰 그렸습니다. K는 측정 쪽으로 옮기는 몫이고, 2차시에서 σ₁²을 P, σ₂²을 R로 바꾸면 칼만 이득 K = P/(P + R)이 됩니다.'));
    const C = chart(box, { l: 10, r: 10, t: 12, b: 24 });
    let G;
    C.draw = (c) => {
      const a = [m1.get(), s1.get()], b = [m2.get(), s2.get()];
      const lo = Math.min(a[0] - 3.5 * a[1], b[0] - 3.5 * b[1]), hi = Math.max(a[0] + 3.5 * a[1], b[0] + 3.5 * b[1]);
      const top = Math.max(M.pdf(0, 0, a[1]), M.pdf(0, 0, b[1]), M.pdf(0, 0, G.std)) * 1.1;
      C.set(lo, hi, 0, top);
      const step = niceStep(hi - lo);
      C.grid(c, ticks(lo, hi, step), [], (x) => f(x, step < 1 ? 1 : 0) + '°');
      const curve = (m, s) => Array.from({ length: 241 }, (_, i) => { const x = lo + (hi - lo) * i / 240; return [x, M.pdf(x, m, s)]; });
      C.path(curve(...a), c.a, 1.8);
      C.path(curve(...b), c.b, 1.8);
      C.path(curve(G.mean, G.std), c.ink, 2.6);
      C.path([[G.mean, 0], [G.mean, M.pdf(0, 0, G.std)]], c.ink, 1, [4, 4]);
    };
    function upd() {
      G = M.gauss(m1.get(), s1.get(), m2.get(), s2.get());
      ro.innerHTML = esc(`K = σ₁² / (σ₁² + σ₂²) = ${f(s1.get() ** 2, 2)} / ${f(s1.get() ** 2 + s2.get() ** 2, 2)} = `) + span('hl', f(G.K, 3)) +
        esc(`\n평균 = ${f(m1.get(), 1)} + ${f(G.K, 3)} × (${f(m2.get(), 1)} - ${f(m1.get(), 1)}) = `) + span('hl', f(G.mean, 2) + '°') +
        esc(`\nσ = √((1 - K) × σ₁²) = `) + span('hl', f(G.std, 2) + '°') +
        esc(`\n믿음 1/σ²: ${f(1 / s1.get() ** 2, 4)} + ${f(1 / s2.get() ** 2, 4)} = ${f(1 / G.std ** 2, 4)}`);
      C.render();
    }
    upd();
  }

  /* ======================= 2차시 8.2: the two shares of the complementary filter ======================= */
  function wComp(root) {
    shell(root, '상보 필터의 두 몫', 'α와 Δt가 시간 상수 τ를 정하고, τ보다 느린 변화는 가속도계가, 빠른 변화는 자이로가 맡습니다');
    const box = canvasBox('short'), ro = readout();
    const al = slider('ch8-c-alpha', 'α', 0.5, 0.999, 0.001, 0.98, '', upd, 3);
    const bias = slider('ch8-c-bias', '치우침 b(rad/s)', 0, 0.05, 0.005, 0.02, '', upd, 3);
    let dt = 0.01;
    const dtPick = choice([[0.01, 'Δt 0.01초 (100Hz)'], [0.001, 'Δt 0.001초 (1000Hz)']], dt, (k) => { dt = Number(k); upd(); });
    root.append(h('div', { class: 'w-grid stack' }, box,
      legend([['var(--sol-b)', '가속도계 몫(저역 통과)'], ['var(--sol-a)', '자이로 몫(고역 통과)'], ['var(--ink-2)', '경계 f_c', true]]),
      h('div', { class: 'w-side' }, al.el, bias.el, dtPick.el, ro)),
      note('가로는 변화의 빠르기(Hz, 로그 눈금), 세로는 각 센서가 맡는 몫입니다(교안 18쪽 그림과 같은 곡선). 저역 통과는 1/√(1 + (f/f_c)²), 고역 통과는 (f/f_c)/√(1 + (f/f_c)²)입니다. 표시한 두 빠르기는 흔들판의 큰 기울기(0.08Hz)와 12~16초의 떨림(1.6Hz)입니다. 치우침이 만드는 밀림 bτ는 3차시 b12에서 확인합니다.'));
    const C = chart(box, { l: 36, r: 12, t: 14, b: 26 });
    let S;
    const lg = Math.log10;
    C.draw = (c) => {
      C.set(lg(0.01), lg(10), 0, 1.08);
      C.grid(c, [-2, -1, 0, 1], [0, 0.5, 1], (x) => ({ '-2': '0.01Hz', '-1': '0.1Hz', 0: '1Hz', 1: '10Hz' })[x], (y) => f(y, 1));
      const xs = Array.from({ length: 201 }, (_, i) => -2 + 3 * i / 200);
      C.path(xs.map((x) => [x, M.lowShare(10 ** x, S.fc)]), c.b, 2.2);
      C.path(xs.map((x) => [x, M.highShare(10 ** x, S.fc)]), c.a, 2.2);
      if (S.fc >= 0.01 && S.fc <= 10) {
        C.path([[lg(S.fc), 0], [lg(S.fc), 1.04]], c.ink2, 1, [4, 4]);
        C.text(`f_c ${f(S.fc, S.fc < 0.1 ? 3 : 2)}Hz`, C.X(lg(S.fc)) + 4, C.Y(1.04), c.ink2, 'left', 10.5);
      }
      for (const [fq, label] of [[0.08, '기울기'], [1.6, '떨림']]) {
        C.dot(lg(fq), M.lowShare(fq, S.fc), 3.5, c.b);
        C.dot(lg(fq), M.highShare(fq, S.fc), 3.5, c.a);
        C.text(label, C.X(lg(fq)), C.h - C.m.b - 8, c.ink2, 'center', 10.5);
      }
    };
    function upd() {
      S = M.comp(al.get(), dt, bias.get());
      ro.innerHTML = esc(`τ = αΔt / (1 - α) = ${f(al.get(), 3)} × ${dt} / ${f(1 - al.get(), 3)} = `) + span('hl', `${f(S.tau, S.tau < 0.1 ? 3 : 2)}초`) +
        esc(`\nf_c = 1 / (2πτ) = `) + span('hl', `${f(S.fc, S.fc < 0.1 ? 3 : 2)}Hz`) +
        esc(`\n0.08Hz에서 가속도계 몫 ${f(M.lowShare(0.08, S.fc), 2)}, 1.6Hz에서 자이로 몫 ${f(M.highShare(1.6, S.fc), 2)}`) +
        esc(`\n치우침이 만드는 밀림 bτ = ${f(bias.get(), 3)} × ${f(S.tau, 2)} = ${f(S.drift, 4)} rad = `) + span('b2', `${f(S.driftDeg, 2)}°`);
      C.render();
    }
    upd();
  }

  /* ======================= 2차시 8.3: Q, R and the Kalman gain (a replay of b09) ======================= */
  function wKgain(root) {
    shell(root, 'Q와 칼만 이득', '벽이 100번째 측정부터 0.2m 다가옵니다. Q를 키우면 빨리 따라가지만 더 흔들립니다');
    const data = JSON.parse((document.getElementById('widget-data') || { textContent: '{}' }).textContent || '{}');
    const z = data.seed0 || [];
    if (z.length !== 200) { root.append(note('난수 자료가 없어 이 위젯을 그리지 못했습니다.')); return; }
    const box = canvasBox('short'), ro = readout();
    const q = slider('ch8-k-q', 'Q', -7, -2, 0.5, -4, '', upd, 1, (v) => (10 ** v).toExponential(1));
    const q0 = check('ch8-k-q0', 'Q = 0 (세상이 변하지 않는다고 믿음)', false, upd);
    let rs = 0.02, ns = 0.02;
    const rPick = choice([[0.02, 'R = 0.02²'], [0.01, 'R = 0.01²']], rs, (k) => { rs = Number(k); upd(); });
    const nPick = choice([[0.02, '측정 잡음 σ 0.02m'], [0.01, '측정 잡음 σ 0.01m']], ns, (k) => { ns = Number(k); upd(); });
    root.append(h('div', { class: 'w-grid stack' }, box,
      legend([['var(--ghost)', '측정'], ['var(--ink)', '참 거리'], ['var(--accent)', '칼만 추정']]),
      h('div', { class: 'w-side' }, q.el, h('div', { class: 'row' }, q0.el), rPick.el, nPick.el, ro)),
      note('b09_q_effect.py와 같은 계산을 NumPy의 default_rng(0)이 내는 같은 난수 200개로 다시 돌립니다. 그래서 R = 0.02², 측정 잡음 0.02m에서 Q를 0, 1e-6, 1e-5, 1e-4, 1e-3으로 두면 예제 출력의 다섯 줄과 같은 숫자가 나옵니다. 따라잡기와 흔들림의 어림은 안정된 K로 계산한 값입니다(2차시 본문).'));
    const C = chart(box, { l: 40, r: 10, t: 10, b: 24 });
    let run;
    C.draw = (c) => {
      C.set(0, 200, 0.72, 1.08);
      C.grid(c, [0, 50, 100, 150, 200], [0.8, 0.9, 1.0], (x) => `${x}번`, (y) => f(y, 1) + 'm');
      run.meas.forEach((m, i) => C.dot(i + 1, Math.min(Math.max(m, 0.72), 1.08), 1.6, c.ghost, 0.8));
      C.path([[1, 1.0], [100, 1.0], [100.5, 0.8], [200, 0.8]], c.ink, 1.4);
      C.path(run.est.map((v, i) => [i + 1, Math.min(Math.max(v, 0.72), 1.08)]), c.accent, 2.2);
    };
    function upd() {
      const Q = q0.get() ? 0 : 10 ** q.get(), R = rs * rs;
      q.input.disabled = q0.get();
      run = M.qRun(z, Q, R, ns);
      const st = M.steady(Q, R);
      const qText = Q === 0 ? '0' : Q.toExponential(1);
      ro.innerHTML = esc(`Q = ${qText}, R = ${rs}² = ${f(R * 1e4, 0)}e-4, Q/R = ${Q === 0 ? 0 : (Q / R).toPrecision(3)}\n`) +
        esc('실행: 1cm 안으로 ') + span('hl', run.catchUp ? `${run.catchUp}번 만에` : '못 들어옴') +
        esc(', 마지막 40번의 흔들림 ') + span('hl', run.jitterMm == null ? '-' : `${f(run.jitterMm, 1)}mm`) +
        esc(', 마지막 K ') + span('hl', f(run.K, 3)) +
        (Q === 0
          ? esc('\n어림: Q = 0이면 P가 계속 줄어 K = 1/n입니다. 200번째에 1/200 = 0.005이고, 끝의 추정은 두 거리의 평균 0.9m 근처에 머뭅니다.')
          : esc(`\n어림: P⁻ = (Q + √(Q² + 4QR)) / 2 = ${st.Pm.toExponential(2)}, 안정된 K = ${f(st.K, 3)}`) +
            esc(`\n따라잡기 ln 0.05 / ln(1 - K) = ${f(st.catchUp, 1)}번, 흔들림 σ√(K/(2 - K)) = ${f(ns * st.jitterFactor * 1000, 1)}mm`));
      C.render();
    }
    upd();
  }

  /* ======================= 3차시 8.4: how the covariance couples position and velocity ======================= */
  function wCov(root) {
    shell(root, '공분산이 엮이는 모습', '예측 한 걸음이 위치와 속도의 불확실성을 엮고, 그래서 위치만 재도 속도가 고쳐집니다');
    const box = canvasBox(), ro = readout();
    const dt = slider('ch8-v-dt', 'Δt', 0, 1, 0.05, 0.5, '초', upd, 2);
    const sp = slider('ch8-v-sp', '위치 σ', 0.2, 2, 0.1, 1, 'm', upd, 1);
    const sv = slider('ch8-v-sv', '속도 σ', 0.2, 3, 0.1, 2, 'm/s', upd, 1);
    const r = slider('ch8-v-r', '측정 R', 0.1, 5, 0.1, 2, 'm²', upd, 1);
    root.append(h('div', { class: 'w-grid' }, box,
      h('div', { class: 'w-side' }, dt.el, sp.el, sv.el, r.el,
        legend([['var(--ghost)', '예측 전 P'], ['var(--accent)', '예측 뒤 FPFᵀ'], ['var(--sol-b)', '위치를 잰 뒤']]), ro)),
      note('상태는 [위치, 속도]이고 F = [[1, Δt], [0, 1]], H = [1, 0]입니다(cv_data.py의 등속 모델, b10). 타원은 2σ이고 예측의 Q는 0으로 두었습니다. 처음 값(Δt 0.5, P = diag(1, 4), R = 2)에서 FPFᵀ = [[2, 2], [2, 4]], K = [0.5, 0.5]입니다. 속도는 재지 않았는데도 K의 둘째 칸만큼 고쳐집니다.'));
    const C = chart(box, { l: 36, r: 10, t: 10, b: 24 });
    let V;
    C.draw = (c) => {
      const e0 = M.ellipse(V.P), e1 = M.ellipse(V.Pm), e2 = M.ellipse(V.Pp);
      const lim = Math.max(2 * Math.sqrt(V.Pm[0][0]), 2 * Math.sqrt(V.Pm[1][1]), 2 * Math.sqrt(V.P[0][0]), 2 * Math.sqrt(V.P[1][1])) * 1.15;
      const ar = (C.w - C.m.l - C.m.r) / (C.h - C.m.t - C.m.b);
      C.set(-lim * Math.max(ar, 1), lim * Math.max(ar, 1), -lim / Math.min(ar, 1), lim / Math.min(ar, 1));
      const step = niceStep(2 * lim);
      C.grid(c, ticks(C.x0, C.x1, step), ticks(C.y0, C.y1, step), (x) => f(x, step < 1 ? 1 : 0), (y) => f(y, step < 1 ? 1 : 0));
      C.path([[C.x0, 0], [C.x1, 0]], c.rule, 1);
      C.path([[0, C.y0], [0, C.y1]], c.rule, 1);
      C.ellipse(0, 0, e0, c.ghost, 1.6, [5, 4]);
      C.ellipse(0, 0, e1, c.accent, 2.2);
      C.ellipse(0, 0, e2, c.b, 2.2);
      C.text('위치 (m) →', C.w - C.m.r - 2, C.Y(0) - 9, c.ink2, 'right', 10.5);
      C.text('↑ 속도 (m/s)', C.X(0) + 5, C.m.t + 8, c.ink2, 'left', 10.5);
    };
    function upd() {
      V = M.cov(dt.get(), sp.get(), sv.get(), r.get());
      const m = (A) => `[[${f(A[0][0], 2)}, ${f(A[0][1], 2)}], [${f(A[1][0], 2)}, ${f(A[1][1], 2)}]]`;
      ro.innerHTML = esc(`P = ${m(V.P)}\nFPFᵀ = `) + span('hl', m(V.Pm)) + esc(`  (상관 ${f(V.corr, 2)})\nS = HPHᵀ + R = ${f(V.S, 2)}\nK = `) +
        span('b2', `[${f(V.K[0], 3)}, ${f(V.K[1], 3)}]`) + esc(`\n잰 뒤 P = ${m(V.Pp)}\n위치를 1m 더 멀리 읽으면 속도 추정이 ${f(V.K[1], 3)}m/s 바뀝니다.`);
      C.render();
    }
    upd();
  }

  /* ======================= 4차시 8.6: the banana and the sigma points ======================= */
  function wBanana(root) {
    shell(root, '바나나와 시그마 점', '방향을 모르는 정도가 커질수록 EKF의 타원은 바나나에서 벗어나고, 시그마 점은 가운데를 따라갑니다');
    const box = canvasBox(), ro = readout();
    const sg = slider('ch8-b-sigma', '방향 σ', 1, 60, 1, 30, '°', upd, 0);
    root.append(h('div', { class: 'w-grid' }, box,
      h('div', { class: 'w-side' }, sg.el,
        legend([['var(--ghost)', '점 1500개(실제 분포)'], ['var(--sol-a)', 'EKF 2σ'], ['var(--sol-b)', '시그마 점과 2σ']]), ro)),
      note('b15_banana.py와 같은 장면입니다. 로봇은 원점에서 동쪽을 보고, 위치 표준편차 0.02m에 방향 표준편차 σ를 가진 채 1m 갑니다. 점 구름은 이 위젯이 고정한 씨앗으로 뽑은 점이라 b15의 5000개와 같은 점은 아닙니다. 읽은 값의 "실제 분포" 줄은 공식(평균 x = e^(-σ²/2))으로 계산했습니다. EKF와 시그마 점 6개의 줄은 b15의 계산 그대로입니다.'));
    const C = chart(box, { l: 36, r: 10, t: 10, b: 24 });
    // fixed-seed normal numbers (mulberry32 + Box-Muller): the cloud looks the same on every visit
    const cloud = (() => {
      let a = 20261126;
      const rnd = () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
      const nrm = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd());
      return Array.from({ length: 1500 }, () => [nrm(), nrm(), nrm()]);
    })();
    let B, sigma;
    C.draw = (c) => {
      const ar = (C.w - C.m.l - C.m.r) / (C.h - C.m.t - C.m.b), half = 1.2;
      const cx = 0.55, wHalf = Math.max(half * ar, 0.75);
      C.set(cx - wHalf, cx + wHalf, -wHalf / ar, wHalf / ar);
      C.grid(c, ticks(C.x0, C.x1, 0.5), ticks(C.y0, C.y1, 0.5), (x) => f(x, 1), (y) => f(y, 1));
      for (const [u, v, t] of cloud) { const p = M.move([0.02 * u, 0.02 * v, sigma * t], 1.0, 0.0); C.dot(p[0], p[1], 1.3, c.ghost, 0.55); }
      C.dot(0, 0, 4, c.ink);
      C.ellipse(B.ekf.m[0], B.ekf.m[1], M.ellipse(B.ekf.C), c.a, 2.2);
      C.dot(B.ekf.m[0], B.ekf.m[1], 4, c.a);
      C.ellipse(B.sigma.m[0], B.sigma.m[1], M.ellipse(B.sigma.C), c.b, 2.2);
      C.dot(B.sigma.m[0], B.sigma.m[1], 4, c.b);
      B.sigma.pts.forEach((p) => C.cross(p[0], p[1], 5, c.b));
      C.dot(B.exact.m[0], B.exact.m[1], 3, c.ink);
    };
    function upd() {
      sigma = sg.get() * DEG;
      B = M.banana(sigma);
      const row = (label, d, cls) => `<tr><th>${span(cls, label)}</th><td>${f(d.m[0], 3)}</td><td>${f(Math.sqrt(d.C[0][0]), 3)}</td>` +
        `<td>${f(Math.sqrt(d.C[1][1]), 3)}</td></tr>`;
      ro.innerHTML = '<table class="w8-tab"><thead><tr><th></th><th>평균 x</th><th>x 표준편차</th><th>y 표준편차</th></tr></thead><tbody>' +
        row('실제 분포(공식)', B.exact, 'hl') + row('EKF', B.ekf, 'a') + row('시그마 점 6개', B.sigma, 'b2') + '</tbody></table>' +
        esc(`단위는 m입니다. 시그마 점의 평균 x = (4 + 2cos(√3σ)) / 6 = ${f(B.sigma.m[0], 3)}, 실제 평균 x = e^(-σ²/2) = ${f(B.exact.m[0], 3)}`);
      C.render();
    }
    upd();
  }

  /* ======================= 5차시 8.7: forgetting to wrap the bearing ======================= */
  function wWrap(root) {
    shell(root, '각도 감싸기', '예상 방향과 잰 방향이 ±180° 경계 양쪽에 있으면, 감싸지 않은 차이가 거의 360°가 됩니다');
    const box = canvasBox(), ro = readout();
    const meas = slider('ch8-w-meas', '잰 방향', -180, 180, 0.1, -179.5, '°', upd, 1);
    const ly = slider('ch8-w-ly', '표지의 y', -0.5, 0.5, 0.01, 0.03, 'm', upd, 2);
    root.append(h('div', { class: 'w-grid' }, box,
      h('div', { class: 'w-side' }, meas.el, ly.el,
        legend([['var(--ink)', '로봇과 표지'], ['var(--bad)', '감싸지 않고 고친 자리'], ['var(--good)', '감싸서 고친 자리']]), ro)),
      note('b17_angle_wrap.py와 같은 계산입니다. 로봇은 원점에서 동쪽(0°)을 보고, 위치 σ 0.05m, 방향 σ 3°입니다. 표지는 (-2, y)에 있고 거리는 2.0m로 잽니다. 처음 값(표지 y 0.03m, 잰 방향 -179.5°)에서 감싸지 않으면 고친 위치가 (-0.03, -1.71)로 튀고, 감싸면 (-0.00, +0.01)에 머뭅니다.'));
    const C = chart(box, { l: 36, r: 10, t: 10, b: 24 });
    let W;
    C.draw = (c) => {
      const ar = (C.w - C.m.l - C.m.r) / (C.h - C.m.t - C.m.b);
      // the unfolded correction jumps about 1.7 m down (innovation near -360°) or up (near +360°): keep it in view
      const cx = -0.9, cy = W.off.x[1] > 0.4 ? 0.6 : -0.6, half = 1.6;
      const wH = Math.max(half * ar, half), hH = wH / ar;
      C.set(cx - wH, cx + wH, cy - hH, cy + hH);
      C.grid(c, ticks(C.x0, C.x1, 0.5), ticks(C.y0, C.y1, 0.5), (x) => f(x, 1), (y) => f(y, 1));
      const ray = (ang, len, color, dash) => C.path([[0, 0], [len * Math.cos(ang), len * Math.sin(ang)]], color, 1.4, dash);
      ray(W.expectedDeg * DEG, 2.3, c.ink2, [5, 4]);
      ray(W.measDeg * DEG, 2.3, c.accent);
      C.dot(W.lm[0], W.lm[1], 5, c.ink);
      C.text('표지', C.X(W.lm[0]), C.Y(W.lm[1]) - 12, c.ink, 'center', 11, true);
      const robot = (p, hd, color) => { C.dot(p[0], p[1], 5, color); C.path([[p[0], p[1]], [p[0] + 0.35 * Math.cos(hd * DEG), p[1] + 0.35 * Math.sin(hd * DEG)]], color, 2.4); };
      robot(W.off.x, W.off.headingDeg, c.bad);
      robot(W.on.x, W.on.headingDeg, c.good);
      C.dot(0, 0, 3, c.ink);                        // the robot before the update, drawn last so it stays visible
    };
    function upd() {
      W = M.wrapDemo(meas.get(), ly.get());
      const line = (name, r, cls) => span(cls, name) + esc(`: 혁신 ${sgn(r.nu[1] / DEG, 1).padStart(7)}° → 방향 ${sgn(r.headingDeg, 1)}°, 위치 (${sgn(r.x[0], 2)}, ${sgn(r.x[1], 2)}) m`);
      ro.innerHTML = esc(`예상 방향 ${sgn(W.expectedDeg, 1)}°, 잰 방향 ${sgn(W.measDeg, 1)}°\n잰 - 예상 = ${f(W.measDeg - W.expectedDeg, 1)}°, 감싸면 ${f(M.wrap((W.measDeg - W.expectedDeg) * DEG) / DEG, 1)}°\n`) +
        line('감싸지 않음', W.off, 'bad') + '\n' + line('감쌈', W.on, 'ok');
      C.render();
    }
    upd();
  }

  const REGISTRY = { gauss: wGauss, comp: wComp, kgain: wKgain, cov: wCov, banana: wBanana, wrap: wWrap };
  const style = document.createElement('style');
  style.textContent = '.legend{padding:0 2px}.legend span{display:inline-flex;align-items:center}.ctl input:disabled{opacity:.45}' +
    '.widget .row .b{white-space:nowrap}' +
    '.w8-tab{border-collapse:collapse;margin:0 0 6px;font-size:12.5px}.w8-tab th,.w8-tab td{padding:2px 8px 2px 0;text-align:right;border:none;white-space:nowrap;background:none}' +
    '.w8-tab th:first-child{text-align:left}.w8-tab thead th{color:var(--ink-2);font-weight:400}';
  document.head.append(style);
  window.initWidgets = function () {
    let made = 0;
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (make && !el.children.length) { make(el); made++; }
    });
    const n = document.getElementById('widget-note');
    if (n && made) {
      n.textContent = `위젯 ${made}개(두 증언 곱하기, 상보 필터의 두 몫, Q와 칼만 이득, 공분산이 엮이는 모습, 바나나와 시그마 점, 각도 감싸기)는 영문판 코드의 계산을 자바스크립트로 옮긴 것입니다. 처음 값에서 위젯이 내는 숫자는 검증한 출력과 같은지 확인해 두었습니다. Q 위젯은 b09_q_effect.py와 같은 난수 200개를 써서 예제의 표를 그대로 다시 냅니다.`;
    }
    const again = () => redraws.forEach((fn) => fn());
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again);
    new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  };
})();
