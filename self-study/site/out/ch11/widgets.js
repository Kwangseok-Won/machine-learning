/* Interactive widgets for the chapter-11 page (book chapter 11 "SLAM").
   Published next to slam.html as a supporting file: the page has an empty <div class="widget" data-widget="..."> at
   each place, and a place with no widget here stays empty and hidden. Each widget is a function(el) in REGISTRY.
   The models port the calculations of the English code in R/en/11-slam: pose_tools (pose matrices, chaining),
   drive_data (the lap around the island and the wheel formulas), icp_tools (best_fit_transform and icp),
   grid_tools and b12_logodds (log-odds of one cell), particle_tools.resample. test_widgets.js checks them against
   the verified outputs and against icp_expected.json, which gen_widget_data.py writes with the Python functions.
   The data (#widget-data, put into the page by build.py from widget_data.json): the two scans of the second
   experiment of b10_icp_init.py and the wheel noise of drive_log(seed=0). */
(function () {
  'use strict';
  const M = {};
  const DEG = Math.PI / 180, RAD = 180 / Math.PI;

  /* ---------- pose_tools ---------- */
  M.mod = (a, n) => ((a % n) + n) % n;                              // Python's % for a positive n
  M.wrap = (a) => M.mod(a + Math.PI, 2 * Math.PI) - Math.PI;         // wrap_angle: -π <= angle < π
  M.poseMatrix = (p) => { const c = Math.cos(p[2]), s = Math.sin(p[2]); return [[c, -s, p[0]], [s, c, p[1]], [0, 0, 1]]; };
  M.matrixPose = (T) => [T[0][2], T[1][2], Math.atan2(T[1][0], T[0][0])];
  M.matmul = (A, B) => A.map((row) => [0, 1, 2].map((j) => row[0] * B[0][j] + row[1] * B[1][j] + row[2] * B[2][j]));
  M.transformPoints = (T, pts) => pts.map((p) => [p[0] * T[0][0] + p[1] * T[0][1] + T[0][2], p[0] * T[1][0] + p[1] * T[1][1] + T[1][2]]);
  M.composePose = (pose, inc) => M.matrixPose(M.matmul(M.poseMatrix(pose), M.poseMatrix(inc)));
  M.chainPoses = (start, incs) => {                                 // dead reckoning
    const poses = [start.slice()];
    for (const inc of incs) poses.push(M.composePose(poses[poses.length - 1], inc));
    return poses;
  };

  /* ---------- drive_data: one lap around the island, and what the wheels report ---------- */
  M.trueIncrements = () => {
    const STEP = 0.25, TURN_RADIUS = 1.0, arcStep = Math.PI / 12;
    const arc = Array(6).fill([2 * TURN_RADIUS * Math.sin(arcStep / 2), 0.0, arcStep]);
    const longSide = Array(18).fill([STEP, 0.0, 0.0]), shortSide = Array(12).fill([STEP, 0.0, 0.0]);
    const incs = [];
    for (const straight of [longSide, shortSide, longSide, shortSide]) incs.push(...straight, ...arc);
    return incs.map(([d, , a]) => [d * Math.cos(a / 2), d * Math.sin(a / 2), a]);
  };
  // noise: the 84 pairs (distance, turn) that drive_log(seed=0) draws; bias: WHEEL_BIAS (0.004 in the class version)
  M.wheelIncrements = (bias, noise) => M.trueIncrements().map(([forward, left, turn], i) => {
    const dist = Math.hypot(forward, left) + noise[i][0], t = turn + bias + noise[i][1];
    return [dist * Math.cos(t / 2), dist * Math.sin(t / 2), t];
  });
  M.drift = (bias, noise, start) => {                               // b05_odom_map.py
    const truth = M.chainPoses(start, M.trueIncrements()), wheel = M.chainPoses(start, M.wheelIncrements(bias, noise));
    return { truth, wheel,
      posErr: wheel.map((p, k) => Math.hypot(p[0] - truth[k][0], p[1] - truth[k][1])),
      headErr: wheel.map((p, k) => Math.abs(M.wrap(p[2] - truth[k][2])) * RAD) };
  };

  /* ---------- icp_tools ---------- */
  /* H = U diag(S) Vt for a 2x2 matrix in closed form, S[0] >= S[1] >= 0: the decomposition np.linalg.svd returns
     (up to the signs of a pair of columns, which the product V D U^T does not depend on). */
  M.svd2 = (H) => {
    const a = H[0][0], b = H[0][1], c = H[1][0], d = H[1][1];
    const E = (a + d) / 2, F = (a - d) / 2, G = (c + b) / 2, K = (c - b) / 2;
    const Q = Math.hypot(E, K), R = Math.hypot(F, G), sy = Q - R, sg = sy < 0 ? -1 : 1;
    const a1 = Math.atan2(G, F), a2 = Math.atan2(K, E), th = (a2 - a1) / 2, ph = (a2 + a1) / 2;
    return { U: [[Math.cos(ph), -Math.sin(ph)], [Math.sin(ph), Math.cos(ph)]], S: [Q + R, Math.abs(sy)],
      Vt: [[Math.cos(th), -Math.sin(th)], [sg * Math.sin(th), sg * Math.cos(th)]] };
  };
  const mul2 = (A, B) => [[A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
    [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]]];
  const tr2 = (A) => [[A[0][0], A[1][0]], [A[0][1], A[1][1]]];
  // best_fit_transform: the rotation and translation (3x3) that best overlay paired source points on target points
  M.bestFit = (source, target) => {
    const n = source.length, mean = (pts, k) => pts.reduce((s, p) => s + p[k], 0) / n;
    const sc = [mean(source, 0), mean(source, 1)], tc = [mean(target, 0), mean(target, 1)];
    const H = [[0, 0], [0, 0]];                                     // (source - center).T @ (target - center)
    for (let i = 0; i < n; i++) {
      const sx = source[i][0] - sc[0], sy = source[i][1] - sc[1], tx = target[i][0] - tc[0], ty = target[i][1] - tc[1];
      H[0][0] += sx * tx; H[0][1] += sx * ty; H[1][0] += sy * tx; H[1][1] += sy * ty;
    }
    const { U, Vt } = M.svd2(H), V = tr2(Vt), Ut = tr2(U), VUt = mul2(V, Ut);
    const det = VUt[0][0] * VUt[1][1] - VUt[0][1] * VUt[1][0];
    const R = mul2(mul2(V, [[1, 0], [0, Math.sign(det)]]), Ut);     // D rules out the mirrored answer
    const T = [[R[0][0], R[0][1], tc[0] - (R[0][0] * sc[0] + R[0][1] * sc[1])],
      [R[1][0], R[1][1], tc[1] - (R[1][0] * sc[0] + R[1][1] * sc[1])], [0, 0, 1]];
    return { T, H, det, sourceCenter: sc, targetCenter: tc };
  };
  // steps 1 and 2 of icp(): the nearest target point of every moved source point, and which pairs are kept
  M.icpPairs = (T, source, target, limit = 0.5) => {
    const moved = M.transformPoints(T, source), idx = [], dist = [];
    let sum = 0, kept = 0;
    for (const p of moved) {
      let best = Infinity, bi = -1;
      for (let j = 0; j < target.length; j++) {
        const dx = p[0] - target[j][0], dy = p[1] - target[j][1], d2 = dx * dx + dy * dy;
        if (d2 < best) { best = d2; bi = j; }
      }
      const d = Math.sqrt(best);
      idx.push(bi); dist.push(d); sum += Math.min(d, limit);
      if (d < limit) kept++;
    }
    return { moved, idx, dist, kept, mean: sum / moved.length };    // mean: far pairs count as the limit
  };
  /* icp() one iteration at a time. solve() is one pass of the Python loop: pair, drop, best fit, accumulate, test. */
  M.icpState = (source, target, initT, maxIter = 60, limit = 0.5, tol = 1e-6) => {
    const S = { T: initT ? initT.map((r) => r.slice()) : [[1, 0, 0], [0, 1, 0], [0, 0, 1]], iter: 0, history: [], done: false, reason: '' };
    S.pairs = () => M.icpPairs(S.T, source, target, limit);
    S.solve = () => {
      if (S.done) return S;
      const P = S.pairs(), src = [], tgt = [];
      P.dist.forEach((d, i) => { if (d < limit) { src.push(P.moved[i]); tgt.push(target[P.idx[i]]); } });
      S.history.push(P.mean);
      const delta = M.bestFit(src, tgt).T;
      S.T = M.matmul(delta, S.T);
      S.iter++;
      let dev = 0;
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) dev = Math.max(dev, Math.abs(delta[i][j] - (i === j ? 1 : 0)));
      if (dev < tol) { S.done = true; S.reason = 'tol'; } else if (S.iter >= maxIter) { S.done = true; S.reason = 'max'; }
      return S;
    };
    S.run = () => { while (!S.done) S.solve(); return S; };
    return S;
  };
  M.icp = (source, target, initT, maxIter, limit, tol) => { const S = M.icpState(source, target, initT, maxIter, limit, tol).run(); return { T: S.T, history: S.history, reason: S.reason }; };
  // b10_icp_init.pose_error: position error (m) and angle error (deg) of a transform against the true pose
  M.poseError = (T, truth) => { const p = M.matrixPose(T); return [Math.hypot(p[0] - truth[0], p[1] - truth[1]), Math.abs(M.wrap(p[2] - truth[2])) * RAD]; };
  // the first guess of b10's second experiment: the true pose with only the heading wrong
  M.guess = (truth, wrongDeg) => M.poseMatrix([truth[0], truth[1], truth[2] + wrongDeg * (Math.PI / 180)]);

  /* ---------- grid_tools and b12_logodds: one cell ---------- */
  M.logOdds = (p) => Math.log(p / (1 - p));
  M.toProbability = (l) => 1 - 1 / (1 + Math.exp(l));
  // observations: a string of 'O' (a ray ended in the cell) and 'F' (a ray passed through); limit: clip at ±limit or null
  M.cell = (observations, occupied = 0.85, free = -0.4, limit = null) => {
    let value = 0;
    const values = [], probs = [];
    for (const obs of observations) {
      value += obs === 'O' ? occupied : free;
      if (limit != null) value = Math.max(-limit, Math.min(limit, value));
      values.push(value); probs.push(M.toProbability(value));
    }
    return { value, values, probs };
  };
  // how many 'free' observations push a cell with log-odds `start` below zero
  M.missesToFlip = (start, free = -0.4) => { let v = start, n = 0; while (v >= 0 && n < 100000) { v += free; n++; } return n; };

  /* ---------- particle_tools.resample and the effective sample size ---------- */
  M.neff = (w) => 1 / w.reduce((s, v) => s + v * v, 0);
  M.resample = (w, u) => {                                           // one comb with n evenly spaced teeth
    const n = w.length, cum = [];
    w.reduce((s, v) => { cum.push(s + v); return s + v; }, 0);
    const comb = Array.from({ length: n }, (_, i) => (u + i) / n);
    const idx = comb.map((c) => { let k = 0; while (k < n && cum[k] < c) k++; return Math.min(k, n - 1); });   // np.searchsorted(cum, c)
    return { cum, comb, idx };
  };

  window.Ch11Models = M;
  if (typeof document === 'undefined' || !document.createElement) return;      // loaded by test_widgets.js

  /* ---------- page helpers (from the chapter-8 widgets) ---------- */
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
  const f = (x, n = 2) => { const t = Number(x).toFixed(n); return /^-0\.?0*$/.test(t) ? t.slice(1) : t; };
  const big = (x) => (x < 100 ? Number(x).toPrecision(3) : x < 1e6 ? f(x, 1) : Number(x).toExponential(2));   // odds can be huge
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
  const pageData = () => { try { return JSON.parse((document.getElementById('widget-data') || { textContent: '{}' }).textContent || '{}'); } catch (e) { return {}; } };

  /* a canvas chart with pixel margins: set(x0, x1, y0, y1), then draw in data coordinates */
  function chart(box, margin) {
    const canvas = h('canvas', {});
    box.append(canvas);
    const ctx = canvas.getContext('2d'), m = Object.assign({ l: 44, r: 10, t: 10, b: 24 }, margin);
    const C = { ctx, m, draw: null, w: 0, h: 0, x0: 0, x1: 1, y0: 0, y1: 1 };
    C.set = (x0, x1, y0, y1) => Object.assign(C, { x0, x1, y0, y1 });
    // an equal-scale window (1 m is as long across as up) that contains the box x0..x1, y0..y1
    C.fit = (x0, x1, y0, y1) => {
      const pw = C.w - m.l - m.r, ph = C.h - m.t - m.b, s = Math.min(pw / (x1 - x0), ph / (y1 - y0));
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
      C.set(cx - pw / s / 2, cx + pw / s / 2, cy - ph / s / 2, cy + ph / s / 2);
      return s;                                                    // pixels per metre
    };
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
    C.ring = (x, y, r, color, width = 1.4) => { ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath(); ctx.arc(C.X(x), C.Y(y), r, 0, 2 * Math.PI); ctx.stroke(); ctx.restore(); };
    C.rect = (x0, y0, x1, y1, color, alpha = 1) => { ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.fillRect(C.X(x0), C.Y(y1), C.X(x1) - C.X(x0), C.Y(y0) - C.Y(y1)); ctx.restore(); };
    C.disc = (x, y, radius, color, alpha = 1) => { ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.beginPath(); ctx.arc(C.X(x), C.Y(y), Math.abs(C.X(x + radius) - C.X(x)), 0, 2 * Math.PI); ctx.fill(); ctx.restore(); };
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

  /* the room of room_scene.py seen from above (m): inner walls 10 x 8, the island, four pillars, three boxes */
  const ROOM = {
    walls: [[-0.2, -0.2, 10.2, 0], [-0.2, 8, 10.2, 8.2], [-0.2, 0, 0, 8], [10, 0, 10.2, 8]],
    boxes: [[3, 3, 7, 5], [2.0, 7.3, 3.2, 7.9], [8.5, 0.1, 9.3, 0.9], [7.1, 7.5, 7.7, 7.9]],
    pillars: [[0.7, 0.7, 0.25], [5, 0.6, 0.2], [9.2, 4.3, 0.3], [0.7, 5.3, 0.2]],
  };
  function drawRoom(C, color, alpha, ox = 0, oy = 0) {
    for (const [x0, y0, x1, y1] of ROOM.walls.concat(ROOM.boxes)) C.rect(x0 - ox, y0 - oy, x1 - ox, y1 - oy, color, alpha);
    for (const [x, y, r] of ROOM.pillars) C.disc(x - ox, y - oy, r, color, alpha);
  }
  // a robot marker: a dot (or a ring) with a short tick toward its heading
  function robot(C, pose, color, hollow) {
    if (hollow) C.ring(pose[0], pose[1], 5, color, 1.6); else C.dot(pose[0], pose[1], 5, color);
    const len = 14 / Math.abs(C.X(1) - C.X(0));
    C.path([[pose[0], pose[1]], [pose[0] + len * Math.cos(pose[2]), pose[1] + len * Math.sin(pose[2])]], color, 2.2);
  }

  /* ======================= 11차시 11.2: wheel bias and the bending path (a replay of b05) ======================= */
  function wDrift(root) {
    shell(root, '바퀴 치우침과 휘는 길', '바퀴가 걸음마다 조금씩 더 돌았다고 세면, 증분을 이어 붙인 길이 참 길에서 벗어납니다');
    const data = pageData().drift;
    if (!data || !data.noise || data.noise.length !== 84) { root.append(note('주행 자료가 없어 이 위젯을 그리지 못했습니다.')); return; }
    const box = canvasBox('r54'), ro = readout();
    const bias = slider('ch11-d-bias', '치우침 b(rad)', 0, 0.008, 0.001, data.bias, '', upd, 3);
    const step = slider('ch11-d-step', '걸음 k', 0, 84, 1, 84, '', upd, 0);
    root.append(h('div', { class: 'w-grid' }, box,
      h('div', { class: 'w-side' }, bias.el, step.el,
        legend([['var(--ink)', '참 길'], ['var(--sol-b)', '바퀴 오도메트리로 쌓은 길'], ['var(--bad)', '위치 오차', true]]), ro)),
      note('b05_odom_map.py와 같은 계산입니다. 바퀴 잡음은 수업 판과 같은 값(씨앗 0)이라, 치우침 0.004에서 예제의 출력과 같은 숫자가 나옵니다. 치우침을 바꿔도 잡음은 그대로입니다. 회색은 방의 벽, 섬, 기둥, 상자입니다.'));
    const C = chart(box, { l: 6, r: 6, t: 6, b: 6 });
    const far = M.drift(0.008, data.noise, data.start).wheel;         // the most bent path the slider offers
    const view = [Math.min(-0.2, ...far.map((p) => p[0])) - 0.4, Math.max(10.2, ...far.map((p) => p[0])) + 0.4,
      Math.min(-0.2, ...far.map((p) => p[1])) - 0.4, Math.max(8.2, ...far.map((p) => p[1])) + 0.4];
    let D;
    C.draw = (c) => {
      C.fit(...view);
      drawRoom(C, c.ghost, 0.55);
      const k = step.get();
      C.path(D.truth.map((p) => [p[0], p[1]]), c.ink, 1.2, null, 0.35);
      C.path(D.truth.slice(0, k + 1).map((p) => [p[0], p[1]]), c.ink, 2.2);
      C.path(D.wheel.slice(0, k + 1).map((p) => [p[0], p[1]]), c.b, 2.2);
      C.path([[D.truth[k][0], D.truth[k][1]], [D.wheel[k][0], D.wheel[k][1]]], c.bad, 1.4, [4, 4]);
      robot(C, D.truth[k], c.ink);
      robot(C, D.wheel[k], c.b);
    };
    function upd() {
      const b = bias.get(), k = step.get();
      D = M.drift(b, data.noise, data.start);
      const line = (n) => `${String(n).padStart(2)}걸음 뒤: 위치 오차 ${f(D.posErr[n], 3)}m, 방향 오차 ${f(D.headErr[n], 1)}도`;
      ro.innerHTML = [21, 42, 63, 84].map((n) => (n === k ? span('hl', line(n)) : esc(line(n)))).join('\n') +
        ([21, 42, 63, 84].includes(k) ? '' : '\n' + span('hl', line(k))) +
        esc(`\n치우침 몫 k × b = ${k} × ${f(b, 3)}rad = `) + span('b2', `${f(k * b * RAD, 2)}도`) +
        esc(`\n잡음 몫의 표준편차 0.004 × √${k} = ${f(0.004 * Math.sqrt(k) * RAD, 2)}도`);
      C.render();
    }
    upd();
  }

  /* ======================= 12차시 11.3: ICP one step at a time (the second experiment of b10) ======================= */
  function wIcp(root) {
    shell(root, 'ICP 한 걸음씩', '0.5m 떨어진 두 스캔입니다. 짝을 짓고, 회전과 이동을 풀고, 다시 짝을 짓습니다');
    const data = pageData().icp;
    if (!data || !data.target || !data.source) { root.append(note('스캔 자료가 없어 이 위젯을 그리지 못했습니다.')); return; }
    const { target, source, truth } = data, LIMIT = 0.5;
    const box = canvasBox('r43'), ro = readout();
    let S, lines = false;
    const wrong = slider('ch11-i-wrong', '처음 추측의 방향 오차', 0, 90, 5, 30, '°', reset, 0);
    const bPair = button('짝 짓기', () => { lines = true; show(); }, true);
    const bSolve = button('회전·이동 풀기', () => { S.solve(); lines = false; show(); });
    const bMore = button('한 번 더', () => { S.solve(); lines = true; show(); });
    const bRun = button('끝까지', () => { S.run(); lines = true; show(); });
    const bReset = button('처음으로', reset);
    root.append(h('div', { class: 'w-grid' }, box,
      h('div', { class: 'w-side' }, wrong.el, h('div', { class: 'row' }, bPair, bSolve, bMore, bRun, bReset),
        legend([['var(--sol-a)', '이전 스캔(기준, 그대로 둠)'], ['var(--sol-b)', '지금 스캔(옮기는 쪽)'], ['var(--ink-2)', '짝'], ['var(--bad)', '버린 짝(0.5m보다 멂)']]), ro)),
      note('b10_icp_init.py의 둘째 실험과 같은 두 스캔(주행 기록의 0번과 2번)이고, 계산은 icp_tools.py의 icp와 best_fit_transform을 옮긴 것입니다. 처음 추측은 정답 (0.5m, 0m, 0도)에서 방향만 틀리게 준 것입니다. 끝까지 돌린 결과는 파이썬 icp의 결과와 같습니다(0, 15, 30, 45, 60, 90도는 예제의 출력). 검은 점은 이전 로봇 자리, 빈 동그라미는 지금 로봇의 참 자리, 주황 점은 지금까지 찾은 자리입니다. 회색은 방의 평면도입니다.'));
    const C = chart(box, { l: 4, r: 4, t: 4, b: 4 });
    let P;
    C.draw = (c) => {
      C.fit(-6.4, 7.7, -3.6, 7.1);
      drawRoom(C, c.ghost, 0.3, 2.75, 1.5);                         // the plan in the frame of the previous robot pose
      if (lines) {
        P.moved.forEach((p, i) => {
          const q = target[P.idx[i]];
          if (P.dist[i] < LIMIT) C.path([p, q], c.ink2, 1, null, 0.8);
        });
      }
      for (const q of target) C.dot(q[0], q[1], 2, c.a);
      P.moved.forEach((p, i) => C.dot(p[0], p[1], 2, lines && P.dist[i] >= LIMIT ? c.bad : c.b));
      robot(C, [0, 0, 0], c.ink);
      robot(C, truth, c.ink, true);
      robot(C, M.matrixPose(S.T), c.b);
    };
    function show() {
      P = S.pairs();
      const pose = M.matrixPose(S.T), [pos, ang] = M.poseError(S.T, truth), off = pos > 0.1 || ang > 5;
      const state = !S.done ? esc('아직 더 움직일 수 있습니다')
        : esc(S.reason === 'tol' ? `더 움직일 것이 없어 ${S.iter}번 만에 멈췄습니다. ` : '60번을 다 썼습니다(멈춤 조건에는 닿지 못함). ') +
          (!off ? span('ok', '정답 가까이에 닿았습니다')
            : span('bad', S.reason === 'tol' ? '정답이 아닌 자리입니다(가짜 골짜기)' : '정답에 닿기 전에 반복이 끝났습니다'));
      ro.innerHTML = esc(`처음 추측 (0.5m, 0m, ${f(wrong.get(), 0)}도) · 반복 ${S.iter}번\n`) +
        esc(`짝 ${P.moved.length}개 가운데 ${P.kept}개를 쓰고 ${P.moved.length - P.kept}개를 버림\n짝 사이 평균 거리 `) + span('hl', `${f(P.mean, 4)}m`) +
        esc(`\n지금까지 찾은 이동 (${f(pose[0], 3)}m, ${f(pose[1], 3)}m), 회전 ${f(pose[2] * RAD, 2)}도\n정답과의 차이: 위치 `) +
        span(off ? 'bad' : 'hl', `${f(pos, 3)}m`) + esc(', 각 ') + span(off ? 'bad' : 'hl', `${f(ang, 2)}도`) + '\n' + state;
      bPair.disabled = lines;
      bSolve.disabled = !lines || S.done;
      bMore.disabled = bRun.disabled = S.done;
      [bPair, bSolve, bMore].forEach((b) => b.classList.remove('main'));
      (S.done ? bReset : !lines ? bPair : S.iter === 0 ? bSolve : bMore).classList.add('main');
      bReset.classList.toggle('main', S.done);
      C.render();
    }
    function reset() { S = M.icpState(source, target, M.guess(truth, wrong.get())); lines = false; show(); }
    reset();
  }

  /* ======================= 12차시 11.4: one cell of the occupancy grid ======================= */
  function wCell(root) {
    shell(root, '한 칸의 로그 오즈', '레이가 이 칸에서 끝나면 +0.85, 지나가면 빈칸 증거를 더합니다. 확률과 오즈는 그 값에서 계산합니다');
    const box = canvasBox('r32'), ro = readout();
    let obs = '', free = -0.4;
    const clip = check('ch11-c-clip', '±5에서 자르기', true, upd);
    const add = (o) => { obs += o; upd(); };
    const freePick = choice([[-0.4, '빈칸 증거 -0.4'], [-0.85, '빈칸 증거 -0.85']], free, (k) => { free = Number(k); upd(); });
    const presets = [['벽 칸', 'OOOOO'], ['빈 바닥', 'FFFFF'], ['지나간 사람', 'FFOOFFF'], ['벽을 100번 봄', 'O'.repeat(100)]];
    root.append(h('div', { class: 'w-grid' }, box,
      h('div', { class: 'w-side' },
        h('div', { class: 'row' }, button('찬: 레이가 여기서 끝남', () => add('O'), true), button('빈: 레이가 지나감', () => add('F'), true), button('처음으로', () => { obs = ''; upd(); })),
        h('div', { class: 'row' }, presets.map(([label, s]) => button(label, () => { obs = s; upd(); }))),
        h('div', { class: 'row' }, freePick.el, clip.el), ro)),
      note('grid_tools.py의 log_odds, to_probability와 b12_logodds.py의 덧셈을 옮긴 것입니다. 곡선은 로그 오즈에 대한 확률이고(참고 자료 5의 마지막 그림과 같은 곡선), 가로축 아래 줄은 같은 자리의 오즈 e^l입니다. 점은 이 칸이 지나온 값입니다. b12는 자르지 않고 더하고, 지도를 만드는 insert_scan은 ±5에서 자릅니다.'));
    const C = chart(box, { l: 58, r: 14, t: 12, b: 38 });
    let R;
    C.draw = (c) => {
      C.set(-6.5, 6.5, 0, 1);
      const xs = [-5, -2.5, 0, 2.5, 5];
      C.grid(c, xs, [0, 0.5, 1], (x) => String(x), (y) => f(y, 1));
      xs.forEach((x) => C.text(Math.exp(x) < 10 ? String(Number(Math.exp(x).toPrecision(2))) : f(Math.exp(x), 0), C.X(x), C.h - C.m.b + 26, c.ink2, 'center', 10.5));
      C.text('로그 오즈', C.m.l - 6, C.h - C.m.b + 12, c.ink2, 'right', 10.5);        // row titles in the left margin
      C.text('오즈', C.m.l - 6, C.h - C.m.b + 26, c.ink2, 'right', 10.5);
      C.text('확률', C.m.l + 6, C.m.t + 8, c.ink2, 'left', 10.5);
      C.path([[-6.5, 0.5], [6.5, 0.5]], c.ink2, 1, [4, 4]);
      C.path([[0, 0], [0, 1]], c.ink2, 1, [4, 4]);
      if (clip.get()) for (const x of [-5, 5]) C.path([[x, 0], [x, 1]], c.bad, 1, [2, 4]);
      C.path(Array.from({ length: 131 }, (_, i) => { const l = -6.5 + i * 0.1; return [l, M.toProbability(l)]; }), c.accent, 2);
      const lim = (l) => Math.max(-6.4, Math.min(6.4, l));
      R.values.forEach((l) => C.dot(lim(l), M.toProbability(lim(l)), 3, c.b, 0.55));
      C.dot(lim(R.value), M.toProbability(lim(R.value)), 6, c.b);
      C.ring(lim(R.value), M.toProbability(lim(R.value)), 6, c.ink, 1.2);
    };
    function upd() {
      R = M.cell(obs, 0.85, free, clip.get() ? 5 : null);
      const l = R.value, p = M.toProbability(l), n = obs.length;
      const word = (s) => (s.length > 14 ? `${s.slice(0, 6).replace(/O/g, '찬').replace(/F/g, '빈')} … (모두 ${s.length}번)` : s.replace(/O/g, '찬').replace(/F/g, '빈') || '(아직 없음)');
      const flow = R.probs.length > 12 ? '… → ' + R.probs.slice(-6).map((v) => f(v, 2)).join(' → ') : R.probs.map((v) => f(v, 2)).join(' → ');
      ro.innerHTML = esc(`관측 ${n}번: ${word(obs)}\n로그 오즈 `) + span('hl', f(l, 2)) + esc(' | 오즈 ') + span('hl', big(Math.exp(l))) +
        esc(' | 확률 ') + span('hl', f(p, 4)) +
        esc(`\n확률의 흐름: ${flow || '0.50 (모름)'}\n판정: `) + (l > 0 ? span('b2', '찬칸 쪽(확률 > 0.5)') : l < 0 ? span('a', '빈칸 쪽(확률 < 0.5)') : esc('모름(확률 = 0.5)')) +
        (l > 0 ? esc(`\n빈칸 쪽으로 넘어가려면 빈칸 관측 ${M.missesToFlip(l, free)}번`) : '');
      C.render();
    }
    upd();
  }

  /* ======================= 13차시 11.5: effective sample size and the resampling comb ======================= */
  function wComb(root) {
    shell(root, '유효 입자 수와 빗', '무게를 줄자로 펴고, 같은 간격의 빗을 대서 이가 닿는 입자를 뽑습니다');
    const box = canvasBox('strip4'), ro = readout();
    const NAMES = ['입자 0', '입자 1', '입자 2', '입자 3'];
    const raw = [0.7, 0.1, 0.1, 0.1].map((v, i) => slider(`ch11-r-w${i}`, NAMES[i], 0.01, 1, 0.01, v, '', upd, 2));
    const u = slider('ch11-r-u', '빗의 자리 u', 0, 0.99, 0.01, 0.5, '', upd, 2);
    const presets = [[0.7, 0.1, 0.1, 0.1, 0.5], [0.4, 0.4, 0.1, 0.1, 0.3], [0.25, 0.25, 0.25, 0.25, 0.5]];
    const pick = h('div', { class: 'row' }, presets.map((p) => button(`(${p.slice(0, 4).join(', ')})`, () => { p.slice(0, 4).forEach((v, i) => raw[i].set(v)); u.set(p[4]); upd(); })));
    root.append(h('div', { class: 'w-grid stack' }, box,
      h('div', { class: 'w-side' }, raw.map((s) => s.el), u.el, pick, ro)),
      note('particle_tools.py의 resample과 같은 계산입니다(계통 재표본). 슬라이더의 값은 합이 1이 되게 나눈 뒤 무게로 씁니다. 띠의 칸 너비가 무게이고, 세로 선이 빗의 이입니다. 무게가 큰 입자에는 이가 여러 개 닿습니다.'));
    const C = chart(box, { l: 8, r: 8, t: 20, b: 20 });
    const tone = (c) => [c.a, c.b, c.good, c.accent];
    let W, Rs;
    C.draw = (c) => {
      C.set(0, 1, 0, 1);
      let x0 = 0;
      W.forEach((w, i) => {
        C.rect(x0, 0.15, x0 + w, 0.85, tone(c)[i], 0.45);
        if (C.X(x0 + w) - C.X(x0) > 26) C.text(String(i), (C.X(x0) + C.X(x0 + w)) / 2, C.Y(0.5), c.ink, 'center', 12, true);
        x0 += w;
      });
      Rs.comb.forEach((t, i) => { C.path([[t, 0], [t, 1]], c.ink, 1.6); C.text(String(Rs.idx[i]), C.X(t), C.m.t - 9, c.ink, 'center', 11, true); });
      for (const t of [0, 0.5, 1]) C.text(f(t, 1), C.X(t), C.h - 8, c.ink2, t === 0 ? 'left' : t === 1 ? 'right' : 'center', 10.5);
    };
    function upd() {
      const sum = raw.reduce((s, r) => s + r.get(), 0);
      W = raw.map((r) => r.get() / sum);
      Rs = M.resample(W, u.get());
      const counts = W.map((_, i) => Rs.idx.filter((k) => k === i).length);
      ro.innerHTML = esc(`무게 (${W.map((w) => f(w, 2)).join(', ')})\n유효 입자 수 1 / Σw² = 1 / ${f(W.reduce((s, w) => s + w * w, 0), 3)} = `) + span('hl', f(M.neff(W), 2)) +
        esc(`\n빗 (${Rs.comb.map((t) => f(t, 3)).join(', ')})\n뽑힌 번호 `) + span('hl', `(${Rs.idx.join(', ')})`) +
        esc(`   입자마다 ${counts.join(', ')}개`);
      C.render();
    }
    upd();
  }

  const REGISTRY = { drift: wDrift, icp: wIcp, cell: wCell, comb: wComb };
  const TITLES = { drift: '바퀴 치우침과 휘는 길', icp: 'ICP 한 걸음씩', cell: '한 칸의 로그 오즈', comb: '유효 입자 수와 빗' };
  const style = document.createElement('style');
  style.textContent = '.legend{padding:0 2px}.legend span{display:inline-flex;align-items:center}.widget .row .b{white-space:nowrap}' +
    '.widget button.b:disabled{opacity:.45;cursor:default}.widget .w-canvas{touch-action:auto}' +
    '.w-canvas.r43{aspect-ratio:4/3}.w-canvas.r54{aspect-ratio:5/4}.w-canvas.r32{aspect-ratio:3/2}.w-canvas.strip4{aspect-ratio:4/1}' +
    '@media (max-width:720px){.w-canvas.strip4{aspect-ratio:5/2}}';
  document.head.append(style);
  window.initWidgets = function () {
    const made = [];
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (make && !el.children.length) { make(el); made.push(TITLES[el.dataset.widget]); }
    });
    const n = document.getElementById('widget-note');
    if (n && made.length) {
      n.textContent = `위젯 ${made.length}개(${made.join(', ')})는 영문판 코드의 계산을 자바스크립트로 옮긴 것입니다. 위젯이 내는 숫자가 파이썬 실행의 숫자와 같은지 확인해 두었습니다. ICP 위젯과 치우침 위젯은 수업 예제와 같은 스캔, 같은 바퀴 잡음을 씁니다.`;
    }
    const again = () => redraws.forEach((fn) => fn());
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again);
    new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  };
})();
