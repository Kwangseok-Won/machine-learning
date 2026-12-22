/* Interactive widgets for the chapter-10 page (book chapter 10 "Human pose and motion estimation").
   Published next to pose.html as a supporting file: the page has an empty <div class="widget" data-widget="..."> at
   each place, and a place with no widget here stays empty and hidden. Each widget is a function(el) in REGISTRY.
   No widget runs a neural network. The models port the calculations of the English code in R/en/10-human-pose
   (arm_tools.py, human_model.py, camera_tools.py, two_link.py, retarget_tools.py, b13, b14) and the formulas of the
   widget section of R/ch10/notes.md; test_widgets.js checks them against the verified outputs and the notes' values. */
(function () {
  'use strict';
  const M = {};
  const D2R = Math.PI / 180;

  /* ---------- small vector helpers ---------- */
  const add = (a, b) => a.map((v, i) => v + b[i]);
  const sub = (a, b) => a.map((v, i) => v - b[i]);
  const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);
  const norm = (a) => Math.sqrt(dot(a, a));
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const matVec = (R, v) => R.map((row) => dot(row, v));
  const matMul = (A, B) => A.map((row) => B[0].map((_, j) => row.reduce((s, v, k) => s + v * B[k][j], 0)));
  M.vec = { add, sub, dot, norm, cross };

  /* ---------- arm_tools.py: Rodrigues' formula R = I + sin q [k]x + (1 - cos q) [k]x^2 ---------- */
  M.axisRotation = (k, q) => {
    const K = [[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]], KK = matMul(K, K), s = Math.sin(q), c = 1 - Math.cos(q);
    return [0, 1, 2].map((i) => [0, 1, 2].map((j) => (i === j ? 1 : 0) + s * K[i][j] + c * KK[i][j]));
  };

  /* ---------- human_model.py ---------- */
  M.UPPER = 0.30; M.FORE = 0.27;
  M.NAMES = ['nose', 'left_eye', 'right_eye', 'left_ear', 'right_ear', 'left_shoulder', 'right_shoulder', 'left_elbow',
    'right_elbow', 'left_wrist', 'right_wrist', 'left_hip', 'right_hip', 'left_knee', 'right_knee', 'left_ankle', 'right_ankle'];
  M.INDEX = Object.fromEntries(M.NAMES.map((n, i) => [n, i]));
  M.BONES = [['nose', 'left_eye'], ['nose', 'right_eye'], ['left_eye', 'left_ear'], ['right_eye', 'right_ear'],
    ['left_shoulder', 'right_shoulder'], ['left_hip', 'right_hip'], ['left_shoulder', 'left_hip'], ['right_shoulder', 'right_hip'],
    ['left_shoulder', 'left_elbow'], ['left_elbow', 'left_wrist'], ['right_shoulder', 'right_elbow'], ['right_elbow', 'right_wrist'],
    ['left_hip', 'left_knee'], ['left_knee', 'left_ankle'], ['right_hip', 'right_knee'], ['right_knee', 'right_ankle']];
  M.FIXED = { nose: [0.10, 0, 1.62], left_eye: [0.08, 0.035, 1.66], right_eye: [0.08, -0.035, 1.66], left_ear: [0, 0.075, 1.63],
    right_ear: [0, -0.075, 1.63], left_shoulder: [0, 0.18, 1.45], right_shoulder: [0, -0.18, 1.45], left_hip: [0, 0.10, 0.95],
    right_hip: [0, -0.10, 0.95], left_knee: [0.02, 0.10, 0.52], right_knee: [0.02, -0.10, 0.52], left_ankle: [0, 0.10, 0.08],
    right_ankle: [0, -0.10, 0.08] };
  // human_arm(side): (fixed position relative to the previous joint, axis) for abduction, flexion, rotation, elbow
  M.humanArm = (side) => [[[0, 0, 0], [side, 0, 0]], [[0, 0, 0], [0, -1, 0]], [[0, 0, 0], [0, 0, 1]], [[0, 0, -M.UPPER], [0, -1, 0]]];
  // arm_points(side, q): elbow and wrist relative to the shoulder (forward_kinematics with tip [0, 0, -0.27])
  M.armPoints = (side, q) => {
    let R = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], p = [0, 0, 0];
    M.humanArm(side).forEach(([pos, axis], i) => { p = add(p, matVec(R, pos)); R = matMul(R, M.axisRotation(axis, q[i])); });
    return { elbow: p, wrist: add(p, matVec(R, [0, 0, -M.FORE])) };
  };
  M.keypoints3d = (rightArm = [0, 0, 0, 0], leftArm = [0, 0, 0, 0]) => {
    const pts = M.NAMES.map((n) => (M.FIXED[n] ? M.FIXED[n].slice() : [0, 0, 0]));
    for (const [side, name, q] of [[-1, 'right', rightArm], [1, 'left', leftArm]]) {
      const sh = pts[M.INDEX[name + '_shoulder']], a = M.armPoints(side, q);
      pts[M.INDEX[name + '_elbow']] = add(sh, a.elbow);
      pts[M.INDEX[name + '_wrist']] = add(sh, a.wrist);
    }
    return pts;
  };

  /* ---------- camera_tools.py ---------- */
  M.lookAt = (pos, target) => {           // columns = camera axes in the world: x right, y down, z forward
    let z = sub(target, pos); z = z.map((v) => v / norm(z));
    let x = cross(z, [0, 0, 1]); x = x.map((v) => v / norm(x));
    const y = cross(z, x);
    return [0, 1, 2].map((i) => [x[i], y[i], z[i]]);
  };
  M.makeCamera = (pos, target, f = 600, w = 640, h = 480) => {
    const Rwc = M.lookAt(pos, target), Rcw = [0, 1, 2].map((i) => [0, 1, 2].map((j) => Rwc[j][i]));
    const t = matVec(Rcw, pos).map((v) => -v), K = [[f, 0, (w - 1) / 2], [0, f, (h - 1) / 2], [0, 0, 1]];
    return matMul(K, Rcw.map((row, i) => [...row, t[i]]));
  };
  M.project = (P, X) => { const s = matVec(P, [...X, 1]); return [s[0] / s[2], s[1] / s[2], s[2]]; };
  // angle_between_deg (b13): the same formula in 2D and 3D, with the cosine clipped to [-1, 1]
  M.angleBetween = (a, c, b) => {
    const u = sub(a, c), v = sub(b, c);
    return Math.acos(Math.min(1, Math.max(-1, dot(u, v) / (norm(u) * norm(v))))) / D2R;
  };
  M.B13_CAMERAS = [['정면', [3, 0, 1.3]], ['오른쪽 45도', [2.1, -2.1, 1.3]], ['위', [0.3, 0, 4.0]]];
  M.orbitCamera = (phiDeg) => [3 * Math.cos(phiDeg * D2R), 3 * Math.sin(phiDeg * D2R), 1.3];
  // b13 for one right-arm pose: the 3D angle and the photo angle seen by each camera (all look at [0, 0, 1.3])
  M.viewAngles = (qDeg, cameras = M.B13_CAMERAS) => {
    const pts = M.keypoints3d(qDeg.map((v) => v * D2R)), ids = ['right_shoulder', 'right_elbow', 'right_wrist'].map((n) => M.INDEX[n]);
    const arm = ids.map((i) => pts[i]);
    return { pts, true: M.angleBetween(...arm),
      views: cameras.map(([name, pos]) => {
        const P = M.makeCamera(pos, [0, 0, 1.3]), px = arm.map((X) => M.project(P, X).slice(0, 2));
        return { name, pos, P, angle: M.angleBetween(...px) };
      }) };
  };

  /* ---------- the heatmap play (notes, widget (다)) ---------- */
  M.HMAP = 56;
  M.heatmap = (sigma, h1 = 10, h2 = 0, c1 = [15, 28], c2 = [40, 28]) => {
    const n = M.HMAP, z = new Float64Array(n * n);
    let best = -Infinity, bi = 0;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const g = (c, hh) => hh * Math.exp(-((x - c[0]) ** 2 + (y - c[1]) ** 2) / (2 * sigma * sigma));
      const v = g(c1, h1) + (h2 > 0 ? g(c2, h2) : 0);
      z[y * n + x] = v;
      if (v > best) { best = v; bi = y * n + x; }
    }
    let above = 0, sum = 0;
    for (const v of z) { if (v > best / 2) above++; sum += Math.exp(v - best); }
    return { z, n, best, peak: [bi % n, Math.floor(bi / n)], above, prob: 1 / sum,
      middle: h2 > 0 ? [(c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2] : null };
  };

  /* ---------- two cameras on a 3 m circle (section 10.5, b10) ---------- */
  M.B10 = { 5: [161.7, 24.8], 15: [53.6, 10.3], 30: [26.0, 7.9], 60: [14.0, 7.9], 90: [10.1, 9.2], 120: [8.4, 13.2] };
  M.baseline = (gammaDeg, noisePx, dist = 3, f = 600) => {
    const sigma = dist * noisePx / f * 1000, s = Math.sin(gammaDeg * D2R / 2), c = Math.cos(gammaDeg * D2R / 2);
    return { sigma, depth: sigma / (Math.SQRT2 * s), side: sigma / (Math.SQRT2 * c), lenRatio: 1 / s, widthRatio: 1 / c };
  };

  /* ---------- the price of smoothing (section 10.7) ---------- */
  M.FPS = 30;
  M.filterTheory = (type, k, fHz, fps = M.FPS) => {
    const dt = 1 / fps, w = 2 * Math.PI * fHz, wd = w * dt;
    if (type === 'ma') {
      const N = k, mag = N === 1 || fHz === 0 ? 1 : Math.abs(Math.sin(N * wd / 2) / (N * Math.sin(wd / 2)));
      return { jitter: 1 / Math.sqrt(N), meanLag: (N - 1) / 2 * dt * 1000, lag: (N - 1) / 2 * dt * 1000, mag };
    }
    const a = k, r = 1 - a, tau = dt * r / a;
    const re = 1 - r * Math.cos(wd), im = r * Math.sin(wd);
    return { jitter: Math.sqrt(a / (2 - a)), meanLag: tau * 1000, tau,
      lag: fHz === 0 ? tau * 1000 : Math.atan2(im, re) / w * 1000, mag: a / Math.hypot(re, im),
      lagCont: fHz === 0 ? tau * 1000 : Math.atan(w * tau) / w * 1000 };
  };
  M.movingAverage = (v, N) => v.map((_, k) => { const s = v.slice(Math.max(0, k - N + 1), k + 1); return s.reduce((a, b) => a + b, 0) / s.length; });
  M.lowPass = (v, a) => { const out = [v[0]]; for (let k = 1; k < v.length; k++) out.push(out[k - 1] + a * (v[k] - out[k - 1])); return out; };
  // a fixed noise sequence (mulberry32 + Box-Muller), so that a change in the plot comes from the filter alone
  M.noise = (n, seed = 7) => {
    let s = seed >>> 0;
    const rnd = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const out = [];
    while (out.length < n) { const u = 1 - rnd(), v = rnd(), r = Math.sqrt(-2 * Math.log(u)); out.push(r * Math.cos(2 * Math.PI * v), r * Math.sin(2 * Math.PI * v)); }
    return out.slice(0, n);
  };
  M.rms = (a, b) => Math.sqrt(a.reduce((s, v, i) => s + (v - b[i]) ** 2, 0) / a.length);

  /* ---------- retargeting (two_link.py, retarget_tools.py, b14) ---------- */
  M.twoLinkTip = (q, l1, l2) => [l1 * Math.cos(q[0]) + l2 * Math.cos(q[0] + q[1]), l1 * Math.sin(q[0]) + l2 * Math.sin(q[0] + q[1])];
  M.ik2 = (target, l1, l2) => {          // inverse_kinematics2: 0 to 2 answers, shoulder wrapped to [-pi, pi)
    const [x, y] = target, c2 = (x * x + y * y - l1 * l1 - l2 * l2) / (2 * l1 * l2);
    if (Math.abs(c2) > 1) return [];
    const ang = Math.acos(c2), elbows = Math.abs(Math.abs(c2) - 1) <= 1e-8 + 1e-5 ? [ang] : [-ang, ang];
    const wrap = (v) => { const t = (v + Math.PI) % (2 * Math.PI); return (t < 0 ? t + 2 * Math.PI : t) - Math.PI; };
    return elbows.map((e) => [wrap(Math.atan2(y, x) - Math.atan2(l2 * Math.sin(e), l1 + l2 * Math.cos(e))), e]);
  };
  M.retarget = (shoulderDeg, elbowDeg, l1 = 0.4, l2 = 0.3) => {
    const s = shoulderDeg * D2R, e = elbowDeg * D2R, scale = (l1 + l2) / (M.UPPER + M.FORE);
    const wrist = M.twoLinkTip([s, e], M.UPPER, M.FORE), target = wrist.map((v) => v * scale);
    const jointHand = M.twoLinkTip([s, e], l1, l2), jointErr = norm(sub(jointHand, target)) * 1000;
    let sols = M.ik2(target, l1, l2), aim = target, stretched = false;
    if (!sols.length) { aim = target.map((v) => v / norm(target) * (l1 + l2) * 0.999); sols = M.ik2(aim, l1, l2); stretched = true; }
    const ref = [s, e], tip = sols.reduce((b, q) => (norm(sub(q, ref)) < norm(sub(b, ref)) ? q : b));
    const tipHand = M.twoLinkTip(tip, l1, l2);
    return { scale, wrist, target, jointHand, jointErr, sols, tip, tipHand, tipErr: norm(sub(tipHand, target)) * 1000, stretched, l1, l2 };
  };

  if (typeof window !== 'undefined') window.Ch10Models = M;
  if (typeof module !== 'undefined') module.exports = M;
  if (typeof document === 'undefined' || !document.createElement) return;      // loaded by test_widgets.js

  /* ---------- page helpers (adapted from the chapter-7 widgets) ---------- */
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
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const span = (cls, s) => `<span class="${cls}">${esc(s)}</span>`;
  const vec = (v, n = 3) => '(' + v.map((x) => f(x, n)).join(', ') + ')';
  function shell(root, title, sub) { root.append(h('div', { class: 'w-head' }, h('b', {}, title), sub ? h('span', {}, sub) : null)); }
  function slider(id, label, min, max, step, value, unit, onInput, digits) {
    const input = h('input', { type: 'range', id, min, max, step, value });
    const out = h('output', { for: id });
    const d = digits != null ? digits : (String(step).split('.')[1] || '').length;
    const show = () => { out.textContent = Number(input.value).toFixed(d) + unit; };
    input.addEventListener('input', () => { show(); onInput(); });
    show();
    return { el: h('div', { class: 'ctl' }, h('label', { for: id }, label), input, out), input,
      get: () => Number(input.value), set: (v) => { input.value = v; show(); } };
  }
  function button(label, onClick, main) { return h('button', { type: 'button', class: 'b' + (main ? ' main' : ''), onclick: onClick }, label); }
  function choice(options, value, onChange) {
    const row = h('div', { class: 'row' });
    const btns = options.map(([k, label]) => {
      const b = button(label, () => { set(k); onChange(k); });
      b.dataset.k = k;
      row.append(b);
      return b;
    });
    function set(k) { btns.forEach((b) => { b.classList.toggle('main', b.dataset.k === String(k)); b.setAttribute('aria-pressed', b.dataset.k === String(k)); }); }
    set(value);
    return { el: row, set };
  }
  const canvasBox = (cls = '') => h('div', { class: 'w-canvas ' + cls });
  const readout = () => h('div', { class: 'readout', 'aria-live': 'polite' });
  const legend = (items) => h('div', { class: 'legend' }, items.map(([color, label, dash]) =>
    h('span', {}, h('i', { style: `background:${dash ? 'none' : color};${dash ? `border-top:2px dashed ${color};height:0` : ''}` }), label)));
  const note = (text) => h('p', { class: 'w-note' }, text);

  /* a canvas with pixel margins: set(x0, x1, y0, y1) for data coordinates; equal = same scale on both axes */
  function chart(box, margin) {
    const canvas = h('canvas', {});
    box.append(canvas);
    const ctx = canvas.getContext('2d'), m = Object.assign({ l: 44, r: 10, t: 10, b: 24 }, margin);
    const C = { ctx, m, draw: null, w: 0, h: 0, x0: 0, x1: 1, y0: 0, y1: 1 };
    C.set = (x0, x1, y0, y1, equal) => {
      Object.assign(C, { x0, x1, y0, y1 });
      if (equal) {                       // widen the shorter range so that one unit is as long on both axes
        const sx = (C.w - m.l - m.r) / (x1 - x0), sy = (C.h - m.t - m.b) / (y1 - y0);
        if (sx > sy) { const half = (C.w - m.l - m.r) / sy / 2, mid = (x0 + x1) / 2; C.x0 = mid - half; C.x1 = mid + half; }
        else { const half = (C.h - m.t - m.b) / sx / 2, mid = (y0 + y1) / 2; C.y0 = mid - half; C.y1 = mid + half; }
      }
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
    C.poly = (pts, color, alpha = 1) => {
      ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.beginPath();
      pts.forEach(([x, y], i) => { if (i) ctx.lineTo(C.X(x), C.Y(y)); else ctx.moveTo(C.X(x), C.Y(y)); }); ctx.closePath(); ctx.fill(); ctx.restore();
    };
    C.dot = (x, y, r, color, ring) => {
      ctx.save(); ctx.beginPath(); ctx.arc(C.X(x), C.Y(y), r, 0, 2 * Math.PI);
      if (ring) { ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.stroke(); } else { ctx.fillStyle = color; ctx.fill(); }
      ctx.restore();
    };
    C.clip = () => { ctx.beginPath(); ctx.rect(m.l, m.t, C.w - m.l - m.r, C.h - m.t - m.b); ctx.clip(); };
    C.grid = (c, xs, ys, fx, fy) => {
      ctx.save(); ctx.strokeStyle = c.grid; ctx.lineWidth = 1;
      for (const x of xs) { ctx.beginPath(); ctx.moveTo(C.X(x), m.t); ctx.lineTo(C.X(x), C.h - m.b); ctx.stroke(); }
      for (const y of ys) { ctx.beginPath(); ctx.moveTo(m.l, C.Y(y)); ctx.lineTo(C.w - m.r, C.Y(y)); ctx.stroke(); }
      ctx.restore();
      if (fx) for (const x of xs) C.text(fx(x), C.X(x), C.h - m.b + 12, c.ink2, 'center', 10.5);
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
  const ticks = (a, b, step) => { const out = []; for (let v = Math.ceil(a / step) * step; v <= b + 1e-9; v += step) out.push(+v.toFixed(6)); return out; };
  const boneColor = (c, a, b) => (a.startsWith('left') && b.startsWith('left') ? c.a : a.startsWith('right') && b.startsWith('right') ? c.b : c.ghost);

  /* ======================= 10.1: the human arm and the photo of it ======================= */
  function wArm(root) {
    shell(root, '사람 팔 순기구학과 사진 속 각도', '관절 네 개를 돌리면 팔꿈치와 손목이 움직이고, 카메라를 돌리면 같은 자세의 사진 속 각도가 바뀝니다');
    const box = canvasBox('photo'), ro = readout();
    const q = [
      slider('ch10-arm-ab', '옆들기', -30, 180, 1, 120, '°', upd, 0),
      slider('ch10-arm-fl', '앞들기', -60, 180, 1, 0, '°', upd, 0),
      slider('ch10-arm-ro', '비틀기', -180, 180, 1, -90, '°', upd, 0),
      slider('ch10-arm-el', '팔꿈치', 0, 150, 1, 60, '°', upd, 0)];
    const presets = [['차렷', [0, 0, 0, 0]], ['손 흔들기', [120, 0, -90, 60]], ['앞으로 뻗고 팔꿈치 90도', [10, 70, 0, 90]],
      ['경례', [0, 90, 0, 90]], ['옆으로 들고 팔꿈치 90도', [90, 0, 0, 90]]];
    const presetRow = h('div', { class: 'row' }, presets.map(([label, v]) => button(label, () => { v.forEach((x, i) => q[i].set(x)); upd(); })));
    let cam = '0';
    const orbit = slider('ch10-arm-cam', '둘레 각', -180, 180, 5, 0, '°', () => { cam = 'orbit'; camPick.set('orbit'); upd(); }, 0);
    const camPick = choice([['0', '정면'], ['1', '오른쪽 45도'], ['2', '위'], ['orbit', '둘레 각']], cam, (k) => { cam = k; upd(); });
    root.append(h('div', { class: 'w-grid' }, h('div', {}, box,
      legend([['var(--sol-b)', '사람의 오른쪽(움직이는 팔)'], ['var(--sol-a)', '사람의 왼쪽'], ['var(--ghost)', '가운데']])),
      h('div', { class: 'w-side' }, ...q.map((s) => s.el), h('div', {}, '자세'), presetRow, h('div', {}, '카메라 (모두 [0, 0, 1.3]을 봄)'), camPick.el, orbit.el, ro)),
      note('human_model.py의 오른팔(축 넷)을 3장 arm_tools.py의 순기구학으로 계산하고, camera_tools.py의 카메라(초점 600px, 640×480)로 찍은 사진입니다. 정면, 오른쪽 45도, 위는 b13의 카메라 [3, 0, 1.3], [2.1, -2.1, 1.3], [0.3, 0, 4.0]이고, 둘레 각은 반지름 3m, 높이 1.3m 원 위의 카메라입니다(0도가 정면, -45도 근처가 오른쪽 45도). 2D 사이각은 사진 속 어깨, 팔꿈치, 손목 세 점으로, 3D 사이각은 3D 점으로 잽니다.'));
    const C = chart(box, { l: 0, r: 0, t: 0, b: 0 });
    let V, camNow;
    C.draw = (c) => {
      C.set(0, 640, 480, 0);
      const ctx = C.ctx;
      ctx.save(); ctx.strokeStyle = c.rule; ctx.strokeRect(0.5, 0.5, C.w - 1, C.h - 1); ctx.restore();
      const px = V.pts.map((X) => M.project(camNow.P, X));
      for (const [a, b] of M.BONES) {
        const i = M.INDEX[a], j = M.INDEX[b];
        if (px[i][2] <= 0 || px[j][2] <= 0) continue;
        const arm = a.startsWith('right_') && b.startsWith('right_') && (a.includes('elbow') || b.includes('elbow'));
        C.path([px[i], px[j]], boneColor(c, a, b), arm ? 5 : 2.5);
      }
      px.forEach((p, i) => { if (p[2] > 0) C.dot(p[0], p[1], i === M.INDEX.right_elbow ? 4.5 : 3, c.ink); });
      C.text(`사진 속 오른팔 사이각 ${f(camNow.angle, 1)}°`, 10, 16, c.ink, 'left', 12.5, true);
      C.text(`3D 사이각 ${f(V.true, 1)}°`, 10, 34, c.ink2, 'left', 12);
    };
    function upd() {
      const qd = q.map((s) => s.get()), cams = [...M.B13_CAMERAS, ['둘레 ' + orbit.get() + '도', M.orbitCamera(orbit.get())]];
      V = M.viewAngles(qd, cams);
      camNow = V.views[cam === 'orbit' ? 3 : Number(cam)];
      const a = M.armPoints(-1, qd.map((v) => v * D2R)), wristW = V.pts[M.INDEX.right_wrist];
      ro.innerHTML = esc(`관절각 [옆들기, 앞들기, 비틀기, 팔꿈치] = [${qd.join(', ')}]도\n어깨 기준 팔꿈치 ${vec(a.elbow)} m\n어깨 기준 손목 `) +
        span('hl', vec(a.wrist)) + esc(` m\n월드 좌표 손목 ${vec(wristW, 2)} m\n팔꿈치 사이각: 3D `) + span('hl', f(V.true, 1) + '도') +
        esc(' / ' + V.views.slice(0, 3).map((v) => `${v.name} ${f(v.angle, 1)}도`).join(' / ')) +
        esc(`\n지금 카메라(${camNow.name}): 사진 속 `) + span(Math.abs(camNow.angle - V.true) > 5 ? 'bad' : 'ok', f(camNow.angle, 1) + '도');
      C.render();
    }
    upd();
  }

  /* ======================= 10.3: heatmap, score, spread, softmax ======================= */
  function wHeatmap(root) {
    shell(root, '히트맵 놀이', '봉우리의 퍼짐과 둘째 봉우리를 바꾸면 키포인트, 점수, 퍼짐, 확률이 어떻게 달라지는지 봅니다');
    const box = canvasBox(), ro = readout();
    const sg = slider('ch10-hm-s', '퍼짐 σ', 0.8, 5, 0.1, 2, '칸', upd, 1);
    const h1 = slider('ch10-hm-h1', '봉우리 높이', 4, 18, 0.5, 10, '', upd, 1);
    const h2 = slider('ch10-hm-h2', '둘째 봉우리', 0, 18, 0.5, 0, '', upd, 1);
    root.append(h('div', { class: 'w-grid' }, h('div', {}, box,
      legend([['var(--accent)', '칸의 값(진할수록 큼)'], ['var(--bad)', '가장 높은 칸(키포인트)'], ['var(--ink)', '절반을 넘는 칸']])),
      h('div', { class: 'w-side' }, sg.el, h1.el, h2.el, ro)),
      note('56×56 칸에 가우스 봉우리를 그린 합성 히트맵입니다(첫 봉우리는 칸 (15, 28), 둘째는 (40, 28)). 칸의 값은 로짓이라 범위가 없고, 가장 높은 칸이 키포인트, 그 값이 점수입니다. 확률은 3136칸 전체에 소프트맥스를 씌워 얻습니다. 그림은 가장 높은 칸을 가장 진하게 칠하는 상대 밝기입니다. 그래서 봉우리가 하나일 때 높이만 바꾸면 그림은 그대로이고 점수와 확률만 바뀝니다. 봉우리 하나, 높이 10이면 σ 1.0, 1.5, 2.0, 3.0, 4.0에서 절반을 넘는 칸이 5, 9, 21, 37, 69개이고 가장 높은 칸의 확률이 0.814, 0.549, 0.334, 0.153, 0.087입니다.'));
    const C = chart(box, { l: 0, r: 0, t: 0, b: 0 });
    let H;
    C.draw = (c) => {
      const n = H.n, cw = C.w / n, ch = C.h / n, ctx = C.ctx;
      ctx.save(); ctx.fillStyle = c.sheet; ctx.fillRect(0, 0, C.w, C.h);
      ctx.strokeStyle = c.grid; ctx.lineWidth = 1;
      for (let k = 0; k <= n; k += 8) {
        ctx.beginPath(); ctx.moveTo(k * cw, 0); ctx.lineTo(k * cw, C.h); ctx.moveTo(0, k * ch); ctx.lineTo(C.w, k * ch); ctx.stroke();
      }
      ctx.strokeStyle = c.rule; ctx.strokeRect(0.5, 0.5, C.w - 1, C.h - 1);
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
        const v = H.z[y * n + x] / H.best;
        if (v < 0.02) continue;
        ctx.globalAlpha = Math.min(1, v); ctx.fillStyle = c.accent;
        ctx.fillRect(x * cw, y * ch, cw + 0.5, ch + 0.5);
      }
      ctx.globalAlpha = 1; ctx.strokeStyle = c.ink; ctx.lineWidth = 1;
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (H.z[y * n + x] > H.best / 2) ctx.strokeRect(x * cw + 0.5, y * ch + 0.5, cw - 1, ch - 1);
      ctx.strokeStyle = c.bad; ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.arc((H.peak[0] + 0.5) * cw, (H.peak[1] + 0.5) * ch, Math.max(cw, 6) * 1.2, 0, 2 * Math.PI); ctx.stroke();
      if (H.middle) {
        const X = (H.middle[0] + 0.5) * cw, Y = (H.middle[1] + 0.5) * ch, r = 7;
        ctx.strokeStyle = c.ink; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(X - r, Y - r); ctx.lineTo(X + r, Y + r); ctx.moveTo(X + r, Y - r); ctx.lineTo(X - r, Y + r); ctx.stroke();
        C.text('회귀라면 여기', X, Y + 16, c.ink, 'center', 11.5, true);
      }
      ctx.restore();
    };
    function upd() {
      H = M.heatmap(sg.get(), h1.get(), h2.get());
      let lines = esc(`가장 높은 칸(키포인트): (${H.peak[0]}, ${H.peak[1]}), 그 값(점수) `) + span('hl', f(H.best, 1)) +
        esc(`\n절반(${f(H.best / 2, 1)})을 넘는 칸: `) + span(H.above > 30 ? 'bad' : 'ok', H.above + '개') +
        esc(h2.get() > 0 && Math.min(h1.get(), h2.get()) > H.best / 2 ? ' (두 봉우리가 모두 절반을 넘어 두 곳이 함께 밝습니다. 왼발목과 오른발목처럼)'
          : H.above > 30 ? ' (넓게 퍼짐: 이 근처 어딘가)' : H.above <= 12 ? ' (뾰족함: 확신)' : '') +
        esc('\n소프트맥스로 바꾼 가장 높은 칸의 확률: ') + span('hl', f(H.prob, 3));
      if (H.middle) {
        lines += esc(`\n정답이 반은 x 15, 반은 x 40이었다면 제곱 오차로 배운 회귀는 그 가운데 x ${f(H.middle[0], 1)}를 냅니다. 두 봉우리 사이의 허공입니다.`);
        if (Math.abs(h1.get() - h2.get()) < 0.25) lines += esc('\n두 봉우리가 같은 높이라 가장 높은 칸은 먼저 찾은 쪽(왼쪽)입니다.');
      }
      ro.innerHTML = lines;
      C.render();
    }
    upd();
  }

  /* ======================= 10.5: how far apart the two cameras should be ======================= */
  function wBaseline(root) {
    shell(root, '두 카메라의 사이각과 3D 오차', '사이각을 좁히면 두 광선의 흔들림 띠가 겹치는 마름모가 앞뒤로 길어집니다');
    const box = canvasBox('wide'), ro = readout();
    const gm = slider('ch10-bl-g', '사이각 γ', 5, 150, 1, 30, '°', upd, 0);
    const px = slider('ch10-bl-px', '픽셀 잡음', 0.5, 5, 0.5, 2, 'px', upd, 1);
    root.append(h('div', { class: 'w-grid stack' }, box,
      legend([['var(--sol-a)', '왼쪽 카메라의 광선과 흔들림 띠'], ['var(--sol-b)', '오른쪽 카메라'], ['var(--bad)', '두 띠가 겹친 곳(확대)']]),
      h('div', { class: 'w-side' }, gm.el, px.el, ro)),
      note('위에서 본 그림입니다. 사람은 원점에 서서 +x(오른쪽)를 보고, 카메라 둘은 반지름 3m 원 위에서 정면으로부터 좌우로 γ/2씩 벌어져 있습니다(b10). 오른쪽 상자는 사람 둘레를 크게 늘린 것으로, 띠의 반폭이 광선의 옆 흔들림 σ = 3m × 잡음 ÷ 600px입니다. 상자는 σ를 단위로 그려서 픽셀 잡음을 바꾸면 그림은 그대로이고 수치만 바뀝니다. 수치는 교안 79쪽의 식이고, 사이각이 b10의 표와 같을 때(잡음 2px) 시뮬레이션 값을 함께 적습니다.'));
    const C = chart(box, { l: 0, r: 0, t: 0, b: 0 });
    let B;
    C.draw = (c) => {
      const ctx = C.ctx, W = C.w, Hh = C.h, split = W * 0.56, g = gm.get() * D2R / 2;
      // left panel: top view to scale
      const sc = Math.min((split - 40) / 3.6, (Hh - 30) / 6.4), ox = 26, oy = Hh / 2;
      const P = (x, y) => [ox + x * sc, oy - y * sc];
      ctx.save();
      ctx.strokeStyle = c.grid; ctx.setLineDash([4, 4]); ctx.beginPath(); ctx.arc(ox, oy, 3 * sc, -Math.PI / 2, Math.PI / 2); ctx.stroke(); ctx.setLineDash([]);
      const cams = [[3 * Math.cos(g), 3 * Math.sin(g), c.a], [3 * Math.cos(g), -3 * Math.sin(g), c.b]];
      for (const [x, y, col] of cams) {
        const [X, Y] = P(x, y);
        ctx.strokeStyle = col; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(X, Y); ctx.lineTo(ox, oy); ctx.stroke();
        ctx.fillStyle = col; ctx.fillRect(X - 6, Y - 5, 12, 10);
      }
      ctx.fillStyle = c.ink; ctx.beginPath(); ctx.arc(ox, oy, 5, 0, 2 * Math.PI); ctx.fill();
      C.text('사람', ox - 4, oy + 16, c.ink2, 'left', 11);
      C.text(`γ = ${gm.get()}°`, 8, 16, c.ink, 'left', 12, true);
      // right panel: zoom on the crossing of the two bands
      const zx = split + 8, zw = W - zx - 6, cx = zx + zw / 2, cy = Hh / 2, k = Math.min(zw, Hh) * 0.09;   // sigma -> k px
      ctx.strokeStyle = c.rule; ctx.strokeRect(zx + 0.5, 6.5, zw - 1, Hh - 13);
      ctx.beginPath(); ctx.rect(zx + 1, 7, zw - 2, Hh - 14); ctx.clip();
      const L = Math.max(zw, Hh) * 2;
      for (const [sgn, col] of [[1, c.a], [-1, c.b]]) {
        const d = [Math.cos(g), sgn * Math.sin(g)], nrm = [-d[1], d[0]];
        const corner = (s, t) => [cx + d[0] * t * L + nrm[0] * s * k, cy - (d[1] * t * L + nrm[1] * s * k)];
        ctx.globalAlpha = 0.18; ctx.fillStyle = col; ctx.beginPath();
        [corner(1, -1), corner(1, 1), corner(-1, 1), corner(-1, -1)].forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
        ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1;
        ctx.strokeStyle = col; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(...corner(0, -1)); ctx.lineTo(...corner(0, 1)); ctx.stroke();
      }
      const ax = k / Math.sin(g), ay = k / Math.cos(g);
      ctx.fillStyle = c.bad; ctx.globalAlpha = 0.55; ctx.beginPath();
      ctx.moveTo(cx - ax, cy); ctx.lineTo(cx, cy - ay); ctx.lineTo(cx + ax, cy); ctx.lineTo(cx, cy + ay); ctx.closePath(); ctx.fill();
      ctx.globalAlpha = 1; ctx.restore();
      C.text('확대', zx + 8, 20, c.ink, 'left', 11.5, true);
      C.text('앞뒤(깊이) →', zx + 8, Hh - 18, c.ink2, 'left', 11);
    };
    function upd() {
      B = M.baseline(gm.get(), px.get());
      const sim = px.get() === 2 && M.B10[gm.get()];
      ro.innerHTML = esc(`광선의 옆 흔들림 σ = 3m × ${f(px.get(), 1)}px ÷ 600px = ${f(B.sigma, 1)}mm\n앞뒤(깊이) σ/(√2·sin(γ/2)) = `) +
        span(B.depth > 3 * B.side ? 'bad' : 'hl', f(B.depth, 1) + 'mm') + esc(`\n좌우 σ/(√2·cos(γ/2)) = `) + span('hl', f(B.side, 1) + 'mm') +
        esc(`\n마름모의 앞뒤 길이는 띠 폭의 1/sin(γ/2) = ${f(B.lenRatio, 2)}배, 좌우 폭은 1/cos(γ/2) = ${f(B.widthRatio, 2)}배`) +
        esc(sim ? `\nb10의 시뮬레이션(2px, ${gm.get()}도): 앞뒤 ${f(sim[0], 1)}mm, 좌우 ${f(sim[1], 1)}mm` +
          (gm.get() <= 15 ? '. 좌우가 식보다 큰 것은 손목이 두 카메라의 가운데 선 밖에 있어 깊이 오차가 옆으로 새기 때문입니다' : '') : '');
      C.render();
    }
    upd();
  }

  /* ======================= 10.7: smoothing costs lag ======================= */
  function wSmoothing(root) {
    shell(root, '거르기의 대가', '거를수록 떨림은 줄고 늦음은 커집니다. 흔드는 빠르기를 바꿔 보세요');
    const box = canvasBox('wide'), ro = readout();
    let type = 'lp';
    const pick = choice([['lp', '1차 저역통과'], ['ma', '이동 평균']], type, (k) => { type = k; upd(); });
    const al = slider('ch10-sm-a', '알파 α', 0.05, 1, 0.05, 0.5, '', upd, 2);
    const nw = slider('ch10-sm-n', '창 N', 1, 15, 1, 9, '', upd, 0);
    const fq = slider('ch10-sm-f', '흔드는 빠르기', 0, 3, 0.1, 1.5, 'Hz', upd, 1);
    root.append(h('div', { class: 'w-grid stack' }, box,
      legend([['var(--ghost)', '측정(떨림 15mm)'], ['var(--ink)', '참값'], ['var(--sol-b)', '거른 값']]),
      h('div', { class: 'w-side' }, pick.el, al.el, nw.el, fq.el, ro)),
      note('30fps로 4초(120프레임) 동안 크기 150mm로 흔드는 손의 위치에 표준편차 15mm 떨림을 넣었습니다. 떨림은 고정된 난수 한 벌이라 그래프가 바뀌는 것은 거르기 때문입니다(b12의 난수와는 다릅니다). 이론 값은 10.7절의 식입니다. 저역통과의 늦음은 30fps 필터를 그대로 계산한 값이고, 괄호 안은 교안 82쪽의 연속 시간 근사입니다. 빠르기 0Hz는 가만히 있는 손입니다.'));
    const C = chart(box, { l: 46, r: 10, t: 20, b: 26 });
    const N = 120, A = 150, SIG = 15, noise = M.noise(N).map((v) => v * SIG), times = Array.from({ length: N }, (_, k) => k / M.FPS);
    let S;
    C.draw = (c) => {
      C.set(0, 4, -A - 60, A + 60);
      C.grid(c, ticks(0, 4, 0.5), ticks(-200, 200, 100), (x) => x + 's', (y) => y);
      times.forEach((t, k) => C.dot(t, S.meas[k], 2, c.ghost));
      C.path(times.map((t, k) => [t, S.truth[k]]), c.ink, 2);
      C.path(times.map((t, k) => [t, S.filt[k]]), c.b, 2.2);
      C.text('위치(mm)', C.m.l + 4, 9, c.ink2, 'left', 10.5);
    };
    function upd() {
      const fz = fq.get(), k = type === 'lp' ? al.get() : nw.get();
      al.input.disabled = type !== 'lp'; nw.input.disabled = type !== 'ma';
      const truth = times.map((t) => A * Math.sin(2 * Math.PI * fz * t)), meas = truth.map((v, i) => v + noise[i]);
      const filt = type === 'lp' ? M.lowPass(meas, k) : M.movingAverage(meas, k);
      S = { truth, meas, filt };
      const T = M.filterTheory(type, k, fz);
      const name = type === 'lp' ? `저역통과 α ${f(k, 2)}` : `이동 평균 창 ${k}`;
      ro.innerHTML = esc(`${name}\n떨림 배율(가만히 있는 점): ${type === 'lp' ? '√(α/(2-α))' : '1/√N'} = ${f(T.jitter, 3)} → 15mm가 `) + span('ok', f(15 * T.jitter, 1) + 'mm') +
        esc(`\n평균 늦음(아주 느린 변화): ${f(T.meanLag / (1000 / M.FPS), 2)}프레임 = ${f(T.meanLag, 1)}ms`) +
        (fz > 0 ? esc(`\n${f(fz, 1)}Hz로 흔들 때: 늦음 `) + span(T.lag > 50 ? 'bad' : 'hl', f(T.lag, 1) + 'ms') +
          esc(type === 'lp' ? ` (연속 근사 ${f(T.lagCont, 1)}ms)` : '') + esc(', 남는 크기 ') + span(T.mag < 0.85 ? 'bad' : 'hl', f(T.mag, 3) + '배') : '') +
        esc(`\n이 그래프의 RMS 오차: 거르기 전 ${f(M.rms(meas, truth), 1)}mm → 거른 뒤 `) + span('hl', f(M.rms(filt, truth), 1) + 'mm');
      C.render();
    }
    upd();
  }

  /* ======================= 10.8: joint mapping and tip mapping ======================= */
  function wRetarget(root) {
    shell(root, '관절 매핑과 손끝 매핑', '사람 팔꿈치를 굽히거나 로봇 마디 길이를 바꾸면 두 방법의 로봇 손이 어디로 가는지 봅니다');
    const box = canvasBox(), ro = readout();
    const el = slider('ch10-rt-e', '사람 팔꿈치', 0, 150, 1, 60, '°', upd, 0);
    const sh = slider('ch10-rt-s', '사람 어깨', -30, 90, 1, 30, '°', upd, 0);
    const l1 = slider('ch10-rt-l1', '로봇 위팔', 0.2, 0.6, 0.002, 0.4, 'm', upd, 3);
    const l2 = slider('ch10-rt-l2', '로봇 아래팔', 0.2, 0.5, 0.002, 0.3, 'm', upd, 3);
    const row = h('div', { class: 'row' }, button('로봇 0.4 / 0.3m (3장, b14)', () => { l1.set(0.4); l2.set(0.3); upd(); }),
      button('사람과 같은 비율 0.342 / 0.308m', () => { l1.set(0.342); l2.set(0.308); upd(); }));
    root.append(h('div', { class: 'w-grid' }, h('div', {}, box,
      legend([['var(--ghost)', '사람 팔 × 배율', true], ['var(--sol-a)', '관절 매핑'], ['var(--sol-b)', '손끝 매핑'], ['var(--bad)', '손 목표']])),
      h('div', { class: 'w-side' }, el.el, sh.el, l1.el, l2.el, row, ro)),
      note('몸 앞 세로 평면의 그림입니다(가로는 몸 바깥쪽, 세로는 위, 어깨가 원점). 사람 팔(0.30, 0.27m)을 배율 k = 로봇 팔 길이 ÷ 0.57m로 늘린 손이 목표입니다. 관절 매핑은 사람의 [어깨, 팔꿈치] 각을 그대로 넣고, 손끝 매핑은 목표를 3장의 해석적 역기구학으로 풀어 두 답 가운데 관절 매핑의 각도에 가까운 쪽을 고릅니다(retarget_tools.py의 tip_mapping). 어깨 30도에서 팔꿈치 25, 60, 95도가 b14의 세 줄입니다.'));
    const C = chart(box, { l: 30, r: 10, t: 10, b: 24 });
    let T;
    C.draw = (c) => {
      const reach = Math.max(0.75, (T.l1 + T.l2) * 1.08);
      C.set(-reach * 0.55, reach, -reach * 0.55, reach, true);
      C.grid(c, ticks(C.x0, C.x1, 0.2), ticks(C.y0, C.y1, 0.2), (x) => f(x, 1), (y) => f(y, 1));
      const s = sh.get() * D2R, e = el.get() * D2R, k = T.scale;
      const hEl = [M.UPPER * Math.cos(s) * k, M.UPPER * Math.sin(s) * k];
      C.path([[0, 0], hEl, T.target], c.ghost, 3, [6, 5]);
      const pts = (q) => [[0, 0], [T.l1 * Math.cos(q[0]), T.l1 * Math.sin(q[0])], M.twoLinkTip(q, T.l1, T.l2)];
      C.path(pts([s, e]), c.a, 4);
      C.path(pts(T.tip), c.b, 4, null, 0.85);
      C.dot(0, 0, 4.5, c.ink);
      C.dot(T.target[0], T.target[1], 7, c.bad, true);
    };
    function upd() {
      T = M.retarget(sh.get(), el.get(), l1.get(), l2.get());
      const deg = (q) => '[' + q.map((v) => f(v / D2R, 1)).join(', ') + ']';
      const other = T.sols.length > 1 ? T.sols.find((q) => q !== T.tip) : null;
      ro.innerHTML = esc(`로봇 팔 ${f(T.l1 + T.l2, 3)}m ÷ 사람 팔 0.57m = 배율 ${f(T.scale, 3)}\n사람 손 ${vec(T.wrist)} → 손 목표 ${vec(T.target)}\n관절 매핑: 관절 [${f(sh.get(), 1)}, ${f(el.get(), 1)}]도 → 로봇 손 ${vec(T.jointHand)}, 목표와 `) +
        span(T.jointErr > 5 ? 'bad' : 'ok', f(T.jointErr, 1) + 'mm') +
        esc(`\n손끝 매핑: 관절 ${deg(T.tip)}도 → 로봇 손 ${vec(T.tipHand)}, 목표와 `) + span(T.tipErr > 5 ? 'bad' : 'ok', f(T.tipErr, 1) + 'mm') +
        esc(other ? `\n   (고르지 않은 다른 답 ${deg(other)}도)` : '') + esc(T.stretched ? '\n   목표가 닿지 않아 같은 방향으로 팔 길이의 0.999배까지만 뻗었습니다' : '');
      C.render();
    }
    upd();
  }

  const REGISTRY = { arm: wArm, heatmap: wHeatmap, baseline: wBaseline, smoothing: wSmoothing, retarget: wRetarget };
  const style = document.createElement('style');
  style.textContent = '.w-canvas.photo{aspect-ratio:4/3}.ctl input:disabled{opacity:.45}.legend{padding:0 2px}.legend span{display:inline-flex;align-items:center}';
  document.head.append(style);
  window.initWidgets = function () {
    let made = 0;
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (make && !el.children.length) { make(el); made++; }
    });
    const n = document.getElementById('widget-note');
    if (n && made) {
      n.textContent = `위젯 ${made}개(사람 팔 순기구학과 사진 속 각도, 히트맵 놀이, 두 카메라의 사이각, 거르기의 대가, 관절 매핑과 손끝 매핑)는 영문판 코드와 노트의 계산을 자바스크립트로 옮긴 것입니다. 신경망은 돌리지 않습니다. 위젯이 내는 숫자는 검증한 출력과 노트의 검산 값과 같은지 확인해 두었습니다.`;
    }
    const again = () => redraws.forEach((fn) => fn());
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again);
    new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  };
})();
