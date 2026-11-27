/* Interactive widgets for the day-2 kinematics page. All math comes from math.js (window.KM),
   which test_math.js checks against the English Python code. Angles are entered in degrees. */
(function () {
  'use strict';
  const K = window.KM;
  const D = K.deg, R = K.rad;
  const redraws = [];

  /* ---------- small helpers ---------- */
  function colors() {
    const s = getComputedStyle(document.documentElement);
    const g = (n) => s.getPropertyValue('--' + n).trim();
    return { ink: g('ink'), ink2: g('ink-2'), rule: g('rule'), grid: g('grid'), accent: g('accent'), a: g('sol-a'),
      b: g('sol-b'), ghost: g('ghost'), x: g('ax-x'), y: g('ax-y'), z: g('ax-z'), bad: g('bad'), good: g('good'),
      paper: g('paper'), sheet: g('sheet'), soft: g('accent-soft') };
  }
  function h(tag, attrs, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === 'class') e.className = v;
      else if (k === 'html') e.innerHTML = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v);
    }
    for (const c of kids.flat()) if (c != null) e.append(c);
    return e;
  }
  const f = (x, n = 3) => { const v = Number(x); if (!isFinite(v)) return v > 0 ? 'inf' : String(v); const t = v.toFixed(n); return /^-0\.?0*$/.test(t) ? t.slice(1) : t; };
  const vec = (v, n = 3) => '(' + v.map((x) => f(x, n)).join(', ') + ')';
  const ex = (x, n = 2) => (x === 0 ? '0' : x.toExponential(n));
  const mat = (M, n = 4) => '[' + M.map((r) => '[' + r.map((x) => f(x, n)).join(', ') + ']').join(', ') + ']';
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

  function shell(root, title, sub) {
    root.append(h('div', { class: 'w-head' }, h('b', {}, title), sub ? h('span', {}, sub) : null));
  }
  function slider(id, label, min, max, step, value, unit, onInput, digits) {
    const input = h('input', { type: 'range', id, min, max, step, value });
    const out = h('output', { for: id });
    const d = digits != null ? digits : (String(step).split('.')[1] || '').length;
    const show = () => { out.textContent = Number(input.value).toFixed(d) + unit; };
    input.addEventListener('input', () => { show(); onInput(); });
    show();
    return { el: h('div', { class: 'ctl' }, h('label', { for: id }, label), input, out),
      get: () => Number(input.value), set: (v) => { input.value = v; show(); } };
  }
  function check(id, label, checked, onChange) {
    const input = h('input', { type: 'checkbox', id });
    input.checked = !!checked;
    input.addEventListener('change', onChange);
    return { el: h('label', { for: id }, input, label), get: () => input.checked };
  }
  function button(label, onClick, main) { return h('button', { type: 'button', class: 'b' + (main ? ' main' : ''), onclick: onClick }, label); }

  /* Canvas with a world coordinate frame. equal: same scale on both axes. */
  function plot(box, bounds, equal = true) {
    const canvas = h('canvas', {});
    box.append(canvas);
    const ctx = canvas.getContext('2d');
    const P = { ctx, canvas, bounds, draw: null, w: 0, h: 0 };
    function layout() {
      const dpr = window.devicePixelRatio || 1;
      const w = box.clientWidth, hh = box.clientHeight;
      if (!w || !hh) return false;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(hh * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      P.w = w; P.h = hh;
      const b = P.bounds, pad = 10;
      let sx = (w - 2 * pad) / (b.x1 - b.x0), sy = (hh - 2 * pad) / (b.y1 - b.y0);
      if (equal) sx = sy = Math.min(sx, sy);
      P.sx = sx; P.sy = sy;
      P.ox = w / 2 - sx * (b.x0 + b.x1) / 2; P.oy = hh / 2 + sy * (b.y0 + b.y1) / 2;
      return true;
    }
    P.px = (p) => [P.ox + P.sx * p[0], P.oy - P.sy * p[1]];
    P.world = (x, y) => [(x - P.ox) / P.sx, (P.oy - y) / P.sy];
    P.render = () => { if (layout() && P.draw) { ctx.clearRect(0, 0, P.w, P.h); P.draw(colors()); } };
    P.line = (pts, color, width = 1.5, dash = null, alpha = 1) => {
      ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath(); pts.forEach((p, i) => { const q = P.px(p); if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
      ctx.stroke(); ctx.restore();
    };
    P.dot = (p, r, color, alpha = 1) => { const q = P.px(p); ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.beginPath(); ctx.arc(q[0], q[1], r, 0, 2 * Math.PI); ctx.fill(); ctx.restore(); };
    P.ring = (p, r, color, width = 2) => { const q = P.px(p); ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath(); ctx.arc(q[0], q[1], r, 0, 2 * Math.PI); ctx.stroke(); ctx.restore(); };
    P.circle = (c, r, color, dash = [4, 4], width = 1) => {
      const q = P.px(c); ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = width; if (dash) ctx.setLineDash(dash);
      ctx.beginPath(); ctx.arc(q[0], q[1], Math.abs(r * P.sx), 0, 2 * Math.PI); ctx.stroke(); ctx.restore();
    };
    P.arrow = (p0, p1, color, width = 2.5, alpha = 1) => {
      const a = P.px(p0), b = P.px(p1);
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = width; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      if (len > 3) {
        const ang = Math.atan2(b[1] - a[1], b[0] - a[0]), s = Math.min(10, len * 0.6);
        ctx.beginPath(); ctx.moveTo(b[0], b[1]);
        ctx.lineTo(b[0] - s * Math.cos(ang - 0.4), b[1] - s * Math.sin(ang - 0.4));
        ctx.lineTo(b[0] - s * Math.cos(ang + 0.4), b[1] - s * Math.sin(ang + 0.4)); ctx.closePath(); ctx.fill();
      }
      ctx.restore();
    };
    P.text = (s, p, color, align = 'left', dx = 0, dy = 0, size = 12) => {
      const q = P.px(p); ctx.save(); ctx.fillStyle = color; ctx.font = `${size}px "IBM Plex Sans KR", "Malgun Gothic", sans-serif`;
      ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.fillText(s, q[0] + dx, q[1] + dy); ctx.restore();
    };
    P.grid = (c, step = 0.1) => {
      const b = P.bounds;
      ctx.save(); ctx.strokeStyle = c.grid; ctx.lineWidth = 1;
      for (let x = Math.ceil(b.x0 / step) * step; x <= b.x1 + 1e-9; x += step) { const a = P.px([x, b.y0]), d = P.px([x, b.y1]); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(d[0], d[1]); ctx.stroke(); }
      for (let y = Math.ceil(b.y0 / step) * step; y <= b.y1 + 1e-9; y += step) { const a = P.px([b.x0, y]), d = P.px([b.x1, y]); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(d[0], d[1]); ctx.stroke(); }
      ctx.strokeStyle = c.rule;
      const xa = P.px([b.x0, 0]), xb = P.px([b.x1, 0]), ya = P.px([0, b.y0]), yb = P.px([0, b.y1]);
      ctx.beginPath(); ctx.moveTo(xa[0], xa[1]); ctx.lineTo(xb[0], xb[1]); ctx.moveTo(ya[0], ya[1]); ctx.lineTo(yb[0], yb[1]); ctx.stroke();
      ctx.restore();
    };
    P.arm = (pts, color, width = 5, alpha = 1) => {
      P.line(pts, color, width, null, alpha);
      pts.forEach((p, i) => { if (i < pts.length - 1) P.dot(p, i ? 4 : 5.5, color, alpha); });
      P.dot(pts[pts.length - 1], 3.5, color, alpha);
    };
    P.target = (p, color) => { P.ring(p, 7, color, 2); P.line([[p[0] - 0.0001, p[1]], p], color, 1); const q = P.px(p); ctx.save(); ctx.fillStyle = color; ctx.beginPath(); ctx.arc(q[0], q[1], 2, 0, 7); ctx.fill(); ctx.restore(); };
    P.drag = (onMove) => {
      let down = false;
      const at = (e) => { const r = canvas.getBoundingClientRect(); return P.world(e.clientX - r.left, e.clientY - r.top); };
      canvas.addEventListener('pointerdown', (e) => { down = true; canvas.setPointerCapture(e.pointerId); onMove(at(e)); });
      canvas.addEventListener('pointermove', (e) => { if (down) onMove(at(e)); });
      canvas.addEventListener('pointerup', () => { down = false; });
      canvas.addEventListener('pointercancel', () => { down = false; });
    };
    new ResizeObserver(() => P.render()).observe(box);
    redraws.push(P.render);
    return P;
  }
  function canvasBox(cls = '') { return h('div', { class: 'w-canvas ' + cls }); }

  /* A two-axis chart frame for (x, y) data with tick labels. */
  function chartAxes(P, c, xt, yt, xlab, ylab, fmtY = (v) => String(v)) {
    const b = P.bounds, ctx = P.ctx;
    ctx.save(); ctx.strokeStyle = c.grid; ctx.lineWidth = 1;
    const dx0 = b.dx0 ?? b.x0, dy0 = b.dy0 ?? b.y0;
    for (const x of xt) { const a = P.px([x, dy0]), d = P.px([x, b.y1]); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(d[0], d[1]); ctx.stroke(); }
    for (const y of yt) { const a = P.px([dx0, y]), d = P.px([b.x1, y]); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(d[0], d[1]); ctx.stroke(); }
    ctx.restore();
    for (const x of xt) P.text(String(x), [x, dy0], c.ink2, 'center', 0, 10, 11);
    for (const y of yt) P.text(fmtY(y), [dx0, y], c.ink2, 'right', -5, 0, 11);
    if (xlab) P.text(xlab, [b.x1, dy0], c.ink2, 'right', 0, -9, 11);
    if (ylab) P.text(ylab, [dx0, b.y1], c.ink2, 'left', 4, 6, 11);
  }
  // bounds for charts leave room for tick labels on the left and bottom; dx0, dy0 = where the data starts
  const chartBounds = (x0, x1, y0, y1, padL = 0.12, padB = 0.12) => ({ x0: x0 - (x1 - x0) * padL, x1, y0: y0 - (y1 - y0) * padB, y1: y1 + (y1 - y0) * 0.12, dx0: x0, dy0: y0 });

  /* ======================= 3.1 joint types ======================= */
  function wJoint(root) {
    shell(root, '관절 종류 비교기', '회전 관절은 각도, 직선 관절은 거리를 바꿉니다');
    const box = canvasBox(); const P = plot(box, { x0: -0.42, x1: 0.42, y0: -0.42, y1: 0.42 });
    let kind = 'rev';
    const ang = slider('jt-ang', '회전 각', 0, 360, 1, 45, '°', draw);
    const dist = slider('jt-d', '밀어낸 거리', 0, 0.3, 0.01, 0.1, ' m', draw);
    const out = h('div', { class: 'readout' });
    const radios = h('div', { class: 'row' },
      ...[['rev', '회전 관절 (revolute)'], ['pri', '직선 관절 (prismatic)']].map(([v, t]) => {
        const r = h('input', { type: 'radio', name: 'jt-kind', id: 'jt-' + v, value: v });
        if (v === 'rev') r.checked = true;
        r.addEventListener('change', () => { kind = v; draw(); });
        return h('label', { for: 'jt-' + v }, r, t);
      }));
    root.append(h('div', { class: 'w-grid' }, box, h('div', { class: 'w-side' }, radios, ang.el, dist.el, out)));
    root.append(h('p', { class: 'w-note' }, '회전 관절은 위에서 본 x-y 평면, 직선 관절은 옆에서 본 x-z 평면입니다. 관절 좌표계에서 손끝은 (0.3, 0, 0)입니다.'));
    function draw() {
      const T = kind === 'rev' ? K.transform(K.Rz(R(ang.get())), [0, 0, 0]) : K.transform(K.eye(3), [0, 0, dist.get()]);
      const tip = K.matVec(T, [0.3, 0, 0, 1]).slice(0, 3);
      P.draw = (c) => {
        P.grid(c, 0.1);
        if (kind === 'rev') {
          P.circle([0, 0], 0.3, c.ghost);
          P.arrow([0, 0], [0.12, 0], c.x, 2); P.arrow([0, 0], [0, 0.12], c.y, 2);
          P.arm([[0, 0], [tip[0], tip[1]]], c.accent);
          P.text('x', [0.13, 0], c.x, 'left', 3); P.text('y', [0, 0.13], c.y, 'center', 0, -8);
        } else {
          P.line([[0, -0.4], [0, 0.4]], c.z, 1.5, [5, 4]);
          P.arrow([0, 0], [0.12, 0], c.x, 2); P.arrow([0, 0], [0, 0.12], c.z, 2);
          P.dot([0, tip[2]], 6, c.ink2);
          P.arm([[0, tip[2]], [tip[0], tip[2]]], c.accent);
          P.text('x', [0.13, 0], c.x, 'left', 3); P.text('z (미끄러지는 축)', [0, 0.4], c.z, 'left', 6, 6);
        }
      };
      P.render();
      out.innerHTML = 'T = ' + esc(mat(T, 3)).replace(/\], \[/g, '],\n     [') +
        '\n손끝 = T @ (0.3, 0, 0, 1) = <span class="hl">' + vec(tip) + '</span>' +
        '\n관절 원점까지 거리 = ' + f(K.norm(tip)) + ' m';
    }
    draw();
  }

  /* ======================= 3.2 forward kinematics + workspace ======================= */
  function wFk2(root) {
    shell(root, '2링크 팔 놀이터', '어깨 θ₁, 팔꿈치 θ₂를 돌려 손끝 (x, y)를 봅니다');
    const box = canvasBox(); const P = plot(box, { x0: -0.8, x1: 0.8, y0: -0.8, y1: 0.8 });
    const t1 = slider('fk-t1', '어깨 θ₁', -180, 180, 1, 30, '°', draw);
    const t2 = slider('fk-t2', '팔꿈치 θ₂', -180, 180, 1, 45, '°', draw);
    const l1 = slider('fk-l1', '위팔 L₁', 0.1, 0.5, 0.01, 0.4, ' m', () => { cloud = null; draw(); });
    const l2 = slider('fk-l2', '아래팔 L₂', 0.1, 0.5, 0.01, 0.3, ' m', () => { cloud = null; draw(); });
    const cl = check('fk-cloud', '작업 공간 점 찍기', false, draw);
    const lim = check('fk-lim', '관절 한계 (어깨 0~180°, 팔꿈치 ±150°)', false, draw);
    const out = h('div', { class: 'readout' });
    const presets = h('div', { class: 'row' }, ...[[0, 0], [30, 45], [0, 90], [0, 180], [90, 90], [45, -90]].map(([a, b]) =>
      button(`(${a}, ${b})`, () => { t1.set(a); t2.set(b); draw(); })));
    root.append(h('div', { class: 'w-grid' }, box, h('div', { class: 'w-side' }, t1.el, t2.el, l1.el, l2.el, presets, h('div', { class: 'row' }, cl.el, lim.el), out)));
    let cloud = null;
    function makeCloud(L1, L2) {        // 20,000 samples like b05 (own random generator, same idea)
      let s = 12345;                    // mulberry32: small seeded generator with exact 32-bit integer math
      const rnd = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
      const pts = [];
      for (let i = 0; i < 20000; i++) {
        const q = [(rnd() * 2 - 1) * Math.PI, (rnd() * 2 - 1) * Math.PI];
        pts.push({ p: K.fk2(q, L1, L2), inside: q[0] >= 0 && q[0] <= Math.PI && Math.abs(q[1]) <= R(150) });
      }
      return pts;
    }
    function draw() {
      const L1 = l1.get(), L2 = l2.get(), q = [R(t1.get()), R(t2.get())];
      const pts = K.armPoints(q, L1, L2), tip = pts[2];
      const span = Math.max(0.8, L1 + L2 + 0.08);
      P.bounds = { x0: -span, x1: span, y0: -span, y1: span };
      if (cl.get() && !cloud) cloud = makeCloud(L1, L2);
      const rMin = Math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * Math.cos(R(150)));
      P.draw = (c) => {
        P.grid(c, 0.1);
        if (cl.get()) for (const s of cloud) {
          if (lim.get() && !s.inside) P.dot(s.p, 1.2, c.ghost, 0.35);
          else P.dot(s.p, 1.2, c.accent, 0.35);
        }
        P.circle([0, 0], Math.abs(L1 - L2), c.ink2); P.circle([0, 0], L1 + L2, c.ink2);
        if (lim.get()) P.circle([0, 0], rMin, c.bad, [2, 4]);
        P.arm(pts, c.ink, 6);
        const a = q[0] + q[1];
        P.arrow(tip, [tip[0] + 0.1 * Math.cos(a), tip[1] + 0.1 * Math.sin(a)], c.x, 2);
        P.text(`(${f(tip[0])}, ${f(tip[1])})`, tip, c.ink, 'left', 10, -12);
      };
      P.render();
      const c1 = Math.cos(q[0]), c12 = Math.cos(q[0] + q[1]), s1 = Math.sin(q[0]), s12 = Math.sin(q[0] + q[1]);
      const okLim = q[0] >= -1e-12 && q[0] <= Math.PI + 1e-12 && Math.abs(q[1]) <= R(150) + 1e-12;
      out.innerHTML =
        `x = L₁cos θ₁ + L₂cos(θ₁+θ₂)\n  = ${f(L1, 2)}·${f(c1, 4)} + ${f(L2, 2)}·${f(c12, 4)} = <span class="hl">${f(tip[0], 4)}</span>\n` +
        `y = L₁sin θ₁ + L₂sin(θ₁+θ₂)\n  = ${f(L1, 2)}·${f(s1, 4)} + ${f(L2, 2)}·${f(s12, 4)} = <span class="hl">${f(tip[1], 4)}</span>\n` +
        `팔꿈치 ${vec(pts[1])}, 손끝이 향한 각 θ₁+θ₂ = ${f(t1.get() + t2.get(), 1)}°\n` +
        `어깨~손끝 거리 r = ${f(K.norm(tip))} m\n고리: ${f(Math.abs(L1 - L2))} ~ ${f(L1 + L2)} m` +
        (lim.get() ? `\n한계 안의 최소 거리 = √(L₁²+L₂²+2L₁L₂cos150°) = <span class="hl">${f(rMin)}</span> m\n지금 자세는 한계 ${okLim ? '안' : '<span class="bad">밖</span>'}` : '');
    }
    draw();
  }

  /* ======================= 3.3 six-joint arm viewer ======================= */
  function wFk6(root) {
    shell(root, '6자유도 팔 뷰어', '고정 위치 + 회전축을 관절마다 곱합니다. 그림을 끌면 보는 방향이 바뀝니다');
    const box = canvasBox(); const P = plot(box, { x0: -0.62, x1: 0.62, y0: -0.25, y1: 1.0 });
    const names = ['허리 (waist, z)', '어깨 (shoulder, y)', '팔꿈치 (elbow, y)', '손목1 (wrist1, z)', '손목2 (wrist2, y)', '손목3 (wrist3, z)'];
    const init = [30, 45, 60, 0, 45, 0];
    const sl = names.map((n, i) => slider('f6-' + i, n.split(' ')[0], -180, 180, 1, init[i], '°', draw));
    const out = h('div', { class: 'readout' });
    let az = R(-55), el = R(18);
    const presets = h('div', { class: 'row' },
      button('모두 0°', () => { sl.forEach((s) => s.set(0)); draw(); }),
      button('(30, 45, 60, 0, 45, 0)', () => { init.forEach((v, i) => sl[i].set(v)); draw(); }),
      button('(0, 90, 0, 0, 0, 0)', () => { [0, 90, 0, 0, 0, 0].forEach((v, i) => sl[i].set(v)); draw(); }));
    root.append(h('div', { class: 'w-grid' }, box, h('div', { class: 'w-side' }, ...sl.map((s) => s.el), presets, out)));
    root.append(h('p', { class: 'w-note' }, '축 색: x 빨강, y 초록, z 파랑. 바닥과 손끝에 좌표계를 0.12 m 길이로 그립니다. 관절 이름 옆 글자는 그 관절의 회전축입니다.'));
    let last = null;
    P.drag((w) => { if (last) { az -= (w[0] - last[0]) * 3; el = Math.max(R(-10), Math.min(R(80), el - (w[1] - last[1]) * 3)); } last = w; draw(true); });
    P.canvas.addEventListener('pointerup', () => { last = null; });
    function proj(p) {
      const r = [-Math.sin(az), Math.cos(az), 0];
      const u = [-Math.sin(el) * Math.cos(az), -Math.sin(el) * Math.sin(az), Math.cos(el)];
      return [p[0] * r[0] + p[1] * r[1] + p[2] * r[2], p[0] * u[0] + p[1] * u[1] + p[2] * u[2]];
    }
    function draw(viewOnly) {
      const frames = K.forwardKinematics(sl.map((s) => R(s.get())));
      const pos = frames.map((T) => [T[0][3], T[1][3], T[2][3]]);
      const tipT = frames[6];
      const axis = (T, j) => [T[0][j], T[1][j], T[2][j]];
      P.draw = (c) => {
        for (let i = -4; i <= 4; i++) {
          P.line([proj([i / 10, -0.4, 0]), proj([i / 10, 0.4, 0])], c.grid, 1);
          P.line([proj([-0.4, i / 10, 0]), proj([0.4, i / 10, 0])], c.grid, 1);
        }
        const L = 0.12;
        [[1, 0, 0], [0, 1, 0], [0, 0, 1]].forEach((a, j) => P.arrow(proj([0, 0, 0]), proj(K.scale(a, L)), [c.x, c.y, c.z][j], 2));
        P.line([[0, 0, 0], ...pos].map(proj), c.ink, 5);
        pos.slice(0, 6).forEach((p) => P.dot(proj(p), 4, c.ink));
        [0, 1, 2].forEach((j) => P.arrow(proj(pos[6]), proj(K.add(pos[6], K.scale(axis(tipT, j), L))), [c.x, c.y, c.z][j], 2));
        P.dot(proj(pos[6]), 3.5, c.accent);
      };
      P.render();
      if (viewOnly) return;
      const lab = ['waist', 'shoulder', 'elbow', 'wrist1', 'wrist2', 'wrist3', 'tip'];
      out.innerHTML = pos.map((p, i) => `${lab[i].padEnd(8)} ${vec(p)}`).join('\n').replace(/tip .*/, (m) => `<span class="hl">${m}</span>`) +
        `\n손끝 z축 ${vec(axis(tipT, 2))}`;
    }
    draw();
  }

  /* ======================= 3.3 DH chain of the 2-link arm ======================= */
  function wDh(root) {
    shell(root, 'DH 표 계산기', '표를 고치면 줄마다 4×4 행렬과 그 곱이 바뀝니다');
    const rows = [[30, 0, 0.4, 0], [45, 0, 0.3, 0]];
    const inputs = rows.map((r, i) => r.map((v, j) => {
      const inp = h('input', { type: 'number', id: `dh-${i}-${j}`, value: v, step: j % 3 === 0 ? 5 : 0.05 });
      inp.addEventListener('input', draw);
      return inp;
    }));
    const table = h('table', { class: 'dhtab' },
      h('thead', {}, h('tr', {}, h('th', {}, '관절'), h('th', {}, 'θ (°)'), h('th', {}, 'd (m)'), h('th', {}, 'a (m)'), h('th', {}, 'α (°)'))),
      h('tbody', {}, ...inputs.map((r, i) => h('tr', {}, h('td', {}, String(i + 1)), ...r.map((inp) => h('td', {}, inp))))));
    const mats = h('div', { class: 'mats' });
    const out = h('div', { class: 'readout' });
    root.append(h('div', { style: 'padding:14px;display:flex;flex-direction:column;gap:12px' },
      h('div', { class: 'tbl' }, table),
      h('div', { class: 'row' }, button('교재 값 (30°, 45°)', () => { rows.forEach((r, i) => r.forEach((v, j) => { inputs[i][j].value = v; })); draw(); }),
        button('α₁ = 90° 로 비틀기', () => { inputs[0][3].value = 90; draw(); })),
      h('div', { class: 'tbl' }, mats), out));
    function matTable(M, cap) {
      return h('table', { class: 'mat' }, h('caption', {}, cap),
        h('tbody', {}, ...M.map((r, i) => h('tr', {}, ...r.map((x, j) => h('td', { class: j === 3 && i < 3 ? 'p' : '' }, f(x, 3)))))));
    }
    function draw() {
      const v = inputs.map((r) => r.map((inp) => Number(inp.value) || 0));
      const Ts = v.map(([t, d, a, al]) => K.dh(R(t), d, a, R(al)));
      const prod = K.matMul(Ts[0], Ts[1]);
      mats.replaceChildren(matTable(Ts[0], 'T₁ = DH(줄 1)'), matTable(Ts[1], 'T₂ = DH(줄 2)'), matTable(prod, 'T₁ T₂ (바닥 → 손끝)'));
      const [a1, a2] = [v[0][2], v[1][2]], th1 = R(v[0][0]), th12 = R(v[0][0] + v[1][0]);
      const trig = [a1 * Math.cos(th1) + a2 * Math.cos(th12), a1 * Math.sin(th1) + a2 * Math.sin(th12)];
      const planar = v.every((r) => r[1] === 0 && r[3] === 0);
      out.innerHTML = `손끝 = T₁T₂의 오른쪽 열 = <span class="hl">${vec([prod[0][3], prod[1][3], prod[2][3]])}</span>\n` +
        `삼각 함수 식 (a를 링크 길이로): (${f(trig[0])}, ${f(trig[1])})` +
        (planar ? '  두 값이 같습니다 (d = α = 0인 평면 팔)' : '\n<span class="bad">d나 α가 0이 아니면 평면 팔이 아니므로 삼각 함수 식과 다릅니다.</span>');
    }
    draw();
  }

  /* ======================= 3.4 analytic IK ======================= */
  function wIk2(root) {
    shell(root, '역기구학 삼각형', '목표 점을 끌어 보세요. 팔꿈치 각은 코사인 법칙, 어깨 각은 atan2로 구합니다');
    const box = canvasBox(); const P = plot(box, { x0: -0.8, x1: 0.8, y0: -0.8, y1: 0.8 });
    let target = [0.5, 0.3];
    const xi = h('input', { type: 'number', id: 'ik-x', step: 0.01, value: 0.5 });
    const yi = h('input', { type: 'number', id: 'ik-y', step: 0.01, value: 0.3 });
    xi.addEventListener('input', () => { target = [Number(xi.value) || 0, target[1]]; draw(false); });
    yi.addEventListener('input', () => { target = [target[0], Number(yi.value) || 0]; draw(false); });
    const at = check('ik-atan', 'atan(y/x)로 계산한 틀린 팔도 보기', false, () => draw(false));
    const status = h('div', { class: 'status' });
    const out = h('div', { class: 'readout' });
    const presets = h('div', { class: 'row' }, ...[[0.5, 0.3], [0.7, 0], [0.3, 0.4], [-0.5, -0.3], [0.8, 0.2], [0.05, 0]].map((t) =>
      button(`(${t[0]}, ${t[1]})`, () => { target = t.slice(); draw(); })));
    const legend = h('div', { class: 'legend' }, h('span', {}, h('i', { style: 'background:var(--sol-a)' }), 'θ₂ < 0 인 답'),
      h('span', {}, h('i', { style: 'background:var(--sol-b)' }), 'θ₂ > 0 인 답'), h('span', {}, h('i', { style: 'background:var(--ghost)' }), 'atan(y/x)로 만든 팔'));
    root.append(h('div', { class: 'w-grid' }, box, h('div', { class: 'w-side' },
      h('div', { class: 'row' }, h('label', { for: 'ik-x' }, '목표 x'), xi, h('label', { for: 'ik-y' }, 'y'), yi), presets, at.el, status, out, legend)));
    P.drag((w) => { target = [Math.round(w[0] * 1000) / 1000, Math.round(w[1] * 1000) / 1000]; draw(); });
    function draw(syncInputs = true) {
      if (syncInputs) { xi.value = target[0]; yi.value = target[1]; }
      const res = K.ik2(target);
      const sols = res.solutions;
      const above = (q) => { const e = K.armPoints(q)[1]; return target[0] * e[1] - target[1] * e[0] > 0 ? '팔꿈치 위' : '팔꿈치 아래'; };
      P.draw = (c) => {
        P.grid(c, 0.1);
        P.circle([0, 0], 0.1, c.ink2); P.circle([0, 0], 0.7, c.ink2);
        if (at.get() && sols.length && Math.abs(target[0]) > 1e-12) {
          const s = sols[0];
          const wrong = [Math.atan(target[1] / target[0]) - s.beta, s.q[1]];
          P.arm(K.armPoints(wrong), c.ghost, 4, 0.9);
        }
        sols.forEach((s) => {
          const pts = K.armPoints(s.q);
          P.line([pts[0], pts[2]], c.ink2, 1, [3, 3]);
          P.arm(pts, s.q[1] < 0 ? c.a : c.b, 5);
        });
        P.target(target, sols.length ? c.ink : c.bad);
      };
      P.render();
      const L1 = K.UPPER_ARM, L2 = K.FOREARM;
      let txt = `1) r² = x² + y² = ${f(target[0])}² + ${f(target[1])}² = ${f(res.r2, 4)}  (r = ${f(res.r, 4)} m)\n` +
        `2) c₂ = (r² − L₁² − L₂²) / (2 L₁ L₂) = (${f(res.r2, 4)} − 0.16 − 0.09) / 0.24 = <span class="hl">${f(res.c2, 4)}</span>\n`;
      if (!sols.length) {
        status.className = 'status no';
        status.textContent = res.r > L1 + L2 ? `닿지 않음: r = ${f(res.r)} m가 L₁+L₂ = 0.7 m보다 깁니다 (고리 바깥, c₂ > 1)` : `닿지 않음: r = ${f(res.r)} m가 |L₁−L₂| = 0.1 m보다 짧습니다 (구멍 안, c₂ < −1)`;
        txt += `3) |c₂| > 1 이라 arccos가 없습니다. 답 0개`;
      } else {
        status.className = 'status ok';
        status.textContent = `답 ${sols.length}개` + (sols.length === 1 ? ' (팔을 다 펴거나 다 접은 경계)' : '');
        const t2 = D(Math.abs(sols[0].q[1]));
        txt += `3) θ₂ = ±arccos(c₂) = ±${f(t2, 2)}°  (안쪽 각 γ = 180° − ${f(t2, 2)}° = ${f(180 - t2, 2)}°)\n` +
          `4) atan2(y, x) = ${f(D(res.direction), 2)}°`;
        sols.forEach((s, i) => {
          const cls = s.q[1] < 0 ? 'a' : 'b2';
          txt += `\n${5 + i}) θ₂ = ${f(D(s.q[1]), 2)}°: β = atan2(L₂ sin θ₂, L₁ + L₂ cos θ₂) = ${f(D(s.beta), 2)}°\n` +
            `   θ₁ = ${f(D(res.direction), 2)}° − (${f(D(s.beta), 2)}°) = <span class="${cls}">${f(D(s.q[0]), 2)}°</span>  [${above(s.q)}]` +
            `\n   검산: 순기구학 → ${vec(K.fk2(s.q), 4)}`;
        });
        if (at.get() && Math.abs(target[0]) > 1e-12) {
          const wrong = Math.atan(target[1] / target[0]);
          txt += `\natan(y/x) = ${f(D(wrong), 2)}°  ← atan2와 ${Math.abs(D(wrong - res.direction)) > 1 ? '<span class="bad">다릅니다</span>' : '같습니다'}`;
        }
      }
      out.innerHTML = txt;
    }
    draw();
  }

  /* ======================= 3.5 Jacobian ======================= */
  function wJac(root) {
    shell(root, '야코비안 열과 손끝 속도', '열 i = 관절 i만 1 rad/s로 돌 때의 손끝 속도. 화살표 1 m = 1 m/s');
    const box = canvasBox(); const P = plot(box, { x0: -0.8, x1: 0.8, y0: -0.8, y1: 0.8 });
    const t1 = slider('jc-t1', '어깨 θ₁', -180, 180, 1, 30, '°', draw);
    const t2 = slider('jc-t2', '팔꿈치 θ₂', -180, 180, 1, 45, '°', draw);
    const w1 = slider('jc-w1', 'q̇₁', -1, 1, 0.05, 0.5, ' rad/s', draw, 2);
    const w2 = slider('jc-w2', 'q̇₂', -1, 1, 0.05, -0.2, ' rad/s', draw, 2);
    const out = h('div', { class: 'readout' });
    const legend = h('div', { class: 'legend' }, h('span', {}, h('i', { style: 'background:var(--sol-a)' }), 'J열1 × q̇₁'),
      h('span', {}, h('i', { style: 'background:var(--sol-b)' }), 'J열2 × q̇₂'), h('span', {}, h('i', { style: 'background:var(--accent)' }), 'v = J q̇ (합)'),
      h('span', {}, h('i', { style: 'background:var(--ghost)' }), '열 그대로 (1 rad/s)'));
    const presets = h('div', { class: 'row' }, button('(30°, 45°)', () => { t1.set(30); t2.set(45); draw(); }), button('쭉 편 팔 (0°, 0°)', () => { t1.set(0); t2.set(0); draw(); }));
    root.append(h('div', { class: 'w-grid' }, box, h('div', { class: 'w-side' }, t1.el, t2.el, w1.el, w2.el, presets, out, legend)));
    function draw() {
      const q = [R(t1.get()), R(t2.get())], qd = [w1.get(), w2.get()];
      const pts = K.armPoints(q), tip = pts[2];
      const J = K.jacobian2(q), Jn = K.numericalJacobian((x) => K.fk2(x), q);
      const c1 = [J[0][0], J[1][0]], c2 = [J[0][1], J[1][1]];
      const v = K.matVec(J, qd);
      const diff = Math.max(...J.flat().map((x, i) => Math.abs(x - Jn.flat()[i])));
      P.draw = (c) => {
        P.grid(c, 0.1);
        P.circle([0, 0], K.norm(tip), c.ghost);
        P.arm(pts, c.ink, 5);
        P.arrow(tip, K.add(tip, c1), c.ghost, 1.5, 0.8); P.arrow(tip, K.add(tip, c2), c.ghost, 1.5, 0.8);
        P.arrow(tip, K.add(tip, K.scale(c1, qd[0])), c.a, 2.5);
        P.arrow(tip, K.add(tip, K.scale(c2, qd[1])), c.b, 2.5);
        P.arrow(tip, K.add(tip, v), c.accent, 3.5);
      };
      P.render();
      out.innerHTML = `J (공식)     ${mat(J)}\nJ (유한 차분) ${mat(Jn)}\n가장 큰 차이 ${ex(diff)}\n` +
        `v = J q̇ = <span class="hl">${vec(v, 4)}</span> m/s\n` +
        `열1 길이 ${f(K.norm(c1), 4)} = 어깨~손끝 거리 ${f(K.norm(tip), 4)}\n열1 · 손끝 = ${f(c1[0] * tip[0] + c1[1] * tip[1], 6)}  (수직)`;
    }
    draw();
  }

  /* ======================= 3.6 Newton IK stepper ======================= */
  function wNewton(root) {
    shell(root, '뉴턴 걸음 관찰기', '한 걸음씩 눌러 보며 J Δq = e 가 손끝을 어떻게 옮기는지 봅니다');
    const box = canvasBox(); const P = plot(box, { x0: -0.8, x1: 0.8, y0: -0.8, y1: 0.8 });
    const cbox = canvasBox('short'); const C = plot(cbox, chartBounds(0, 10, -17, 0), false);
    let target = [0.5, 0.3], hist = [];
    const s1 = slider('nw-s1', '시작 θ₁', -180, 180, 1, 0, '°', reset);
    const s2 = slider('nw-s2', '시작 θ₂', -180, 180, 1, 30, '°', reset);
    const method = h('select', { id: 'nw-m' }, h('option', { value: 'pinv' }, '의사역행렬 (b15)'), h('option', { value: 'dls' }, 'DLS 감쇠 최소제곱'));
    method.addEventListener('change', reset);
    const lam = slider('nw-l', 'λ (DLS)', 0.001, 0.2, 0.001, 0.05, '', reset, 3);
    const ms = h('input', { type: 'number', id: 'nw-ms', min: 0, step: 0.05, value: 0 });
    ms.addEventListener('input', reset);
    const out = h('div', { class: 'readout' });
    const presets = h('div', { class: 'row' }, ...[[90, -30], [0, 30], [45, 45], [60, -20]].map(([a, b]) => button(`시작 (${a}, ${b})`, () => { s1.set(a); s2.set(b); reset(); })));
    root.append(h('div', { class: 'w-grid' }, box, h('div', { class: 'w-side' },
      h('div', { class: 'row' }, button('한 걸음', step, true), button('끝까지', run), button('처음으로', reset)),
      s1.el, s2.el, presets, h('div', { class: 'row' }, h('label', { for: 'nw-m' }, '방법'), method), lam.el,
      h('div', { class: 'row' }, h('label', { for: 'nw-ms' }, '걸음 제한 (m, 0 = 없음)'), ms), cbox, out)));
    root.append(h('p', { class: 'w-note' }, '팔 그림에서 목표를 끌어 옮길 수 있습니다. 작은 그래프는 반복 횟수에 따른 남은 거리 (log₁₀, m)이고, 빨간 점선이 멈추는 기준 1e-9 m입니다.'));
    P.drag((w) => { target = w; reset(); });
    const err = (q) => K.norm(K.sub(target, K.fk2(q)));
    const opts = () => ({ method: method.value, lambda: lam.get(), maxStep: Number(ms.value) > 0 ? Number(ms.value) : null });
    function reset() { hist = [[R(s1.get()), R(s2.get())]]; draw(); }
    function step() { const q = hist[hist.length - 1]; if (err(q) < 1e-9 || hist.length > 60) return; hist.push(K.ikStep2(q, target, opts())); draw(); }
    function run() { for (let k = 0; k < 25; k++) { const q = hist[hist.length - 1]; if (err(q) < 1e-9 || hist.length > 60) break; hist.push(K.ikStep2(q, target, opts())); } draw(); }
    function draw() {
      const q = hist[hist.length - 1];
      P.draw = (c) => {
        P.grid(c, 0.1);
        P.circle([0, 0], 0.1, c.ink2); P.circle([0, 0], 0.7, c.ink2);
        hist.slice(0, -1).forEach((h_, i) => P.arm(K.armPoints(h_), c.ghost, 3, 0.25 + 0.5 * i / hist.length));
        P.line(hist.map((h_) => K.fk2(h_)), c.b, 1.5, [4, 3]);
        P.arm(K.armPoints(q), c.accent, 5);
        P.target(target, c.ink);
      };
      P.render();
      const errs = hist.map(err);
      const n = Math.max(8, errs.length - 1);
      C.bounds = chartBounds(0, n, -17, 0, 0.13, 0.16);
      C.draw = (c) => {
        chartAxes(C, c, Array.from({ length: Math.floor(n / 2) + 1 }, (_, i) => i * 2), [-15, -10, -5, 0], '반복', 'log₁₀ 남은 거리', (v) => String(v));
        const pts = errs.map((e, i) => [i, Math.max(-17, Math.log10(Math.max(e, 1e-17)))]);
        C.line(pts, c.accent, 2);
        pts.forEach((p) => C.dot(p, 3, c.accent));
        C.line([[0, -9], [n, -9]], c.bad, 1, [3, 3]);
      };
      C.render();
      const rows = hist.map((h_, i) => `${String(i).padStart(2)}회  ${errs[i].toExponential(2).padStart(9)} m  (${f(D(h_[0]), 2)}°, ${f(D(h_[1]), 2)}°)`);
      let nextTxt = '';
      if (errs[errs.length - 1] >= 1e-9) {
        const e = K.sub(target, K.fk2(q)), J = K.jacobian2(q);
        const dq = K.sub(K.ikStep2(q, target, opts()), q);
        nextTxt = `\n다음 걸음: e = ${vec(e, 4)}, det J = ${f(J[0][0] * J[1][1] - J[0][1] * J[1][0], 4)}\n           Δq = (${f(D(dq[0]), 2)}°, ${f(D(dq[1]), 2)}°)`;
      } else {
        const w = q.map((x) => D(K.wrap(x)));
        nextTxt = `\n<span class="hl">도착</span>: ${hist.length - 1}회, 감싼 각 (${f(w[0], 1)}°, ${f(w[1], 1)}°)`;
      }
      out.innerHTML = rows.slice(-12).join('\n') + nextTxt;
    }
    reset();
  }

  /* ======================= 3.7 singularity: det J and ellipse ======================= */
  function wSingular(root) {
    shell(root, '특이점과 속도 타원', '크기 1인 관절 속도가 만드는 손끝 속도 (0.25배로 줄여 그림, b19와 같음)');
    const box = canvasBox(); const P = plot(box, { x0: -0.8, x1: 0.8, y0: -0.8, y1: 0.8 });
    const cbox = canvasBox('short'); const C = plot(cbox, chartBounds(-180, 180, -0.13, 0.13, 0.16, 0.16), false);
    const t1 = slider('sg-t1', '어깨 θ₁', -180, 180, 1, 25, '°', draw);
    const t2 = slider('sg-t2', '팔꿈치 θ₂', -180, 180, 0.5, 60, '°', draw, 1);
    const out = h('div', { class: 'readout' });
    const presets = h('div', { class: 'row' }, ...[90, 45, 10, 1, 0, 180].map((v) => button(`θ₂ = ${v}°`, () => { t2.set(v); draw(); })));
    root.append(h('div', { class: 'w-grid' }, box, h('div', { class: 'w-side' }, t1.el, t2.el, presets, cbox, out)));
    root.append(h('p', { class: 'w-note' }, '아래 그래프는 det J = L₁L₂ sin θ₂ (가로축 θ₂, 도)입니다. 어깨를 움직여도 값이 그대로입니다.'));
    function draw() {
      const q = [R(t1.get()), R(t2.get())];
      const pts = K.armPoints(q), tip = pts[2], J = K.jacobian2(q);
      const sv = K.svd2n(J);
      const det = J[0][0] * J[1][1] - J[0][1] * J[1][0];
      P.draw = (c) => {
        P.grid(c, 0.1);
        P.arm(pts, c.ink, 5);
        const ell = [];
        for (let k = 0; k <= 100; k++) { const t = 2 * Math.PI * k / 100; ell.push(K.add(tip, K.scale(K.matVec(J, [Math.cos(t), Math.sin(t)]), 0.25))); }
        P.line(ell, c.accent, 2.5);
        P.line([K.sub(tip, K.scale(sv.U[0], 0.25 * sv.s[0])), K.add(tip, K.scale(sv.U[0], 0.25 * sv.s[0]))], c.a, 1.5, [4, 3]);
        P.line([K.sub(tip, K.scale(sv.U[1], 0.25 * sv.s[1])), K.add(tip, K.scale(sv.U[1], 0.25 * sv.s[1]))], c.b, 2.5);
      };
      P.render();
      C.draw = (c) => {
        chartAxes(C, c, [-180, -90, 0, 90, 180], [-0.12, 0, 0.12], 'θ₂', 'det J', (v) => v.toFixed(2));
        const curve = []; for (let d = -180; d <= 180; d += 2) curve.push([d, 0.12 * Math.sin(R(d))]);
        C.line(curve, c.ink2, 1.5);
        C.dot([t2.get(), det], 5, Math.abs(det) < 0.01 ? c.bad : c.accent);
      };
      C.render();
      const cond = sv.s[1] > 1e-12 ? sv.s[0] / sv.s[1] : Infinity;
      out.innerHTML = `det J = L₁L₂ sin θ₂ = 0.12 × ${f(Math.sin(q[1]), 5)} = <span class="${Math.abs(det) < 0.01 ? 'bad' : 'hl'}">${f(det, 5)}</span>\n` +
        `특이값 σ₁ = ${f(sv.s[0], 5)}  (<span class="a">점선</span>, 가장 잘 움직이는 방향)\n` +
        `특이값 σ₂ = ${f(sv.s[1], 5)}  (<span class="b2">실선</span>, 가장 못 움직이는 방향)\n` +
        `σ₁ σ₂ = ${f(sv.s[0] * sv.s[1], 5)} = |det J|\n조건수 κ = σ₁/σ₂ = ${isFinite(cond) ? f(cond, 1) : 'inf'}` +
        (sv.s[1] < 1e-9 ? '\n<span class="bad">계수(rank) 1: 팔 방향으로는 손끝이 움직이지 못합니다</span>' : '');
    }
    draw();
  }

  /* ======================= 3.7 pseudo-inverse vs DLS ======================= */
  function wDls(root) {
    shell(root, '의사역행렬 대 DLS', '특이점 근처에서 손끝을 0.1 m/s로 움직이라고 하면 관절 속도가 얼마나 필요한가 (어깨 0°)');
    const cbox = canvasBox('short'); const C = plot(cbox, chartBounds(0, 0.8, 0, 40, 0.1, 0.14), false);
    const t2 = slider('dl-t2', '팔꿈치 θ₂', 0, 30, 0.1, 1, '°', draw, 1);
    const lam = slider('dl-l', 'λ', 0, 0.2, 0.005, 0.05, '', draw, 3);
    let dir = 'x';
    const radios = h('div', { class: 'row' }, ...[['x', '바깥 (x) 0.1 m/s'], ['y', '옆 (y) 0.1 m/s']].map(([v, t]) => {
      const r = h('input', { type: 'radio', name: 'dl-dir', id: 'dl-' + v, value: v });
      if (v === 'x') r.checked = true;
      r.addEventListener('change', () => { dir = v; draw(); });
      return h('label', { for: 'dl-' + v }, r, t);
    }));
    const out = h('div', { class: 'readout' });
    root.append(h('div', { class: 'w-grid' }, h('div', { class: 'w-side' }, t2.el, lam.el, radios, out),
      h('div', { class: 'w-side' }, cbox, h('div', { class: 'legend' }, h('span', {}, h('i', { style: 'background:var(--bad)' }), '의사역행렬 배율 1/σ'),
        h('span', {}, h('i', { style: 'background:var(--accent)' }), 'DLS 배율 σ/(σ²+λ²)'), h('span', {}, h('i', { style: 'background:var(--sol-b)' }), '지금 자세의 σ₂')))));
    function draw() {
      const q = [0, R(t2.get())], J = K.jacobian2(q), L = lam.get();
      const v = dir === 'x' ? [0.1, 0] : [0, 0.1];
      const sv = K.svd2n(J);
      const qp = K.matVec(K.pinv(J), v);
      const qd = L > 0 ? K.matVec(K.dampedInverse(J, L), v) : qp;
      const tp = K.matVec(J, qp), td = K.matVec(J, qd);
      C.draw = (c) => {
        chartAxes(C, c, [0, 0.2, 0.4, 0.6, 0.8], [0, 10, 20, 30, 40], 'σ', '배율', (y) => String(y));
        const a = [], b = [];
        for (let k = 1; k <= 200; k++) { const s = 0.8 * k / 200; a.push([s, Math.min(40, 1 / s)]); b.push([s, Math.min(40, L > 0 ? s / (s * s + L * L) : 1 / s)]); }
        C.line(a, c.bad, 1.5, [4, 3]); C.line(b, c.accent, 2.5);
        C.line([[sv.s[1], 0], [sv.s[1], 40]], c.b, 1.5);
        C.text(`σ₂ = ${f(sv.s[1], 5)}`, [sv.s[1], 36], c.b, 'left', 6, 0, 11);
      };
      C.render();
      const gain = (s) => (L > 0 ? s / (s * s + L * L) : 1 / s);
      out.innerHTML = `σ₁ = ${f(sv.s[0], 5)}, σ₂ = ${f(sv.s[1], 5)}\n` +
        `σ₂ 방향 배율: 의사역행렬 1/σ₂ = ${f(1 / sv.s[1], 1)}, DLS = ${f(gain(sv.s[1]), 3)}\n\n` +
        `의사역행렬  q̇ = <span class="bad">${vec(qp, 3)}</span> rad/s  |q̇| = ${f(K.norm(qp), 2)}\n` +
        `            손끝 = ${vec(tp, 3)} m/s\n` +
        `DLS λ=${f(L, 3)}  q̇ = <span class="hl">${vec(qd, 3)}</span> rad/s  |q̇| = ${f(K.norm(qd), 2)}\n` +
        `            손끝 = ${vec(td, 3)} m/s` +
        (K.norm(qp) > 6.2832 ? `\n<span class="bad">의사역행렬은 팔꿈치가 1초에 ${f(Math.abs(qp[1]) / (2 * Math.PI), 1)}바퀴 돌아야 합니다</span>` : '');
    }
    draw();
  }

  /* ======================= 3.8 joint limits ======================= */
  function wLimits(root) {
    shell(root, '관절 한계 지키기', 'b21과 같은 DLS(λ = 0.01) 50회 반복. 한 걸음마다 np.clip으로 범위 밖 관절을 한계에 붙입니다');
    const box = canvasBox(); const P = plot(box, { x0: -0.8, x1: 0.8, y0: -0.8, y1: 0.8 });
    const cbox = canvasBox('short'); const C = plot(cbox, chartBounds(0, 50, -400, 450, 0.14, 0.16), false);
    const s1 = slider('lm-s1', '시작 θ₁', -180, 180, 1, 90, '°', run);
    const s2 = slider('lm-s2', '시작 θ₂', -180, 180, 1, 10, '°', run);
    const keep = check('lm-keep', '한계 지키기 (keep_limits)', true, run);
    const lims = [['lm-a', -90], ['lm-b', 90], ['lm-c', 0], ['lm-d', 150]].map(([id, v]) => { const i = h('input', { type: 'number', id, value: v, step: 10 }); i.addEventListener('input', run); return i; });
    const kk = slider('lm-k', '반복 보기', 0, 50, 1, 50, '회', draw, 0);
    const out = h('div', { class: 'readout' });
    root.append(h('div', { class: 'w-grid' }, box, h('div', { class: 'w-side' }, s1.el, s2.el, keep.el,
      h('div', { class: 'row' }, h('label', { for: 'lm-a' }, '어깨'), lims[0], '~', lims[1], '°'),
      h('div', { class: 'row' }, h('label', { for: 'lm-c' }, '팔꿈치'), lims[2], '~', lims[3], '°'),
      kk.el, cbox, h('div', { class: 'legend' }, h('span', {}, h('i', { style: 'background:var(--sol-a)' }), 'θ₁'), h('span', {}, h('i', { style: 'background:var(--sol-b)' }), 'θ₂'), h('span', {}, h('i', { style: 'background:var(--bad)' }), '한계')), out)));
    let hist = [];
    const target = [0.5, 0.3];
    function run() {
      const lo = [R(Number(lims[0].value)), R(Number(lims[2].value))], hi = [R(Number(lims[1].value)), R(Number(lims[3].value))];
      const o = { method: 'dls', lambda: 0.01 };
      if (keep.get()) { o.lower = lo; o.upper = hi; }
      hist = [[R(s1.get()), R(s2.get())]];
      for (let k = 0; k < 50; k++) hist.push(K.ikStep2(hist[k], target, o));
      draw();
    }
    function draw() {
      const k = kk.get(), q = hist[k];
      const lv = lims.map((i) => Number(i.value));
      P.draw = (c) => {
        P.grid(c, 0.1);
        hist.slice(0, k).forEach((h_) => P.arm(K.armPoints(h_), c.ghost, 2, 0.35));
        P.arm(K.armPoints(q), c.accent, 5);
        P.target(target, c.ink);
      };
      P.render();
      const all = hist.flat().map(D).concat(lv);
      const y0 = Math.min(...all) - 20, y1 = Math.max(...all) + 20;
      C.bounds = chartBounds(0, 50, y0, y1, 0.16, 0.16);
      const step = (y1 - y0) > 500 ? 200 : (y1 - y0) > 200 ? 100 : 50;
      const ticks = []; for (let t = Math.ceil(y0 / step) * step; t <= y1; t += step) ticks.push(t);
      C.draw = (c) => {
        chartAxes(C, c, [0, 10, 20, 30, 40, 50], ticks, '반복', '각도 (°)');
        lv.forEach((v) => C.line([[0, v], [50, v]], c.bad, 1, [3, 3]));
        C.line(hist.map((h_, i) => [i, D(h_[0])]), c.a, 2);
        C.line(hist.map((h_, i) => [i, D(h_[1])]), c.b, 2);
        C.line([[k, y0], [k, y1]], c.ink2, 1);
      };
      C.render();
      const fin = hist[50], dist = K.norm(K.sub(target, K.fk2(fin)));
      const inside = fin[0] >= R(lv[0]) - 1e-9 && fin[0] <= R(lv[1]) + 1e-9 && fin[1] >= R(lv[2]) - 1e-9 && fin[1] <= R(lv[3]) + 1e-9;
      out.innerHTML = `${k}회째: (${f(D(q[0]), 1)}°, ${f(D(q[1]), 1)}°)\n50회 뒤: 어깨 ${f(D(fin[0]), 1)}°, 팔꿈치 ${f(D(fin[1]), 1)}°\n` +
        `남은 거리 ${ex(dist, 1)} m, 한계 안? ${inside ? '<span class="hl">예</span>' : '<span class="bad">아니요</span>'}\n` +
        `−180~180°로 감싸면 (${f(D(K.wrap(fin[0])), 1)}°, ${f(D(K.wrap(fin[1])), 1)}°)`;
    }
    run();
  }

  /* ======================= 3.8 redundant arm, null space ======================= */
  function wRedundant(root) {
    shell(root, '3링크 팔과 영공간', '손끝 (x, y) 두 개에 관절 셋. 슬라이더는 손끝을 붙잡은 채 관절만 움직입니다 (b22)');
    const box = canvasBox(); const P = plot(box, { x0: -0.95, x1: 0.95, y0: -0.95, y1: 0.95 });
    let target = [0.5, 0.3];
    const starts = [[0, 30, 30], [90, -60, -60], [-30, 90, 60]];
    const sel = h('select', { id: 'rd-start' }, ...starts.map((s, i) => h('option', { value: i }, `시작 (${s.join(', ')})°`)));
    sel.value = 2;
    const ns = slider('rd-n', '영공간 걸음', -150, 150, 1, 0, '', draw, 0);
    const out = h('div', { class: 'readout' });
    root.append(h('div', { class: 'w-grid' }, box, h('div', { class: 'w-side' },
      h('div', { class: 'row' }, h('label', { for: 'rd-start' }, '처음 답'), sel), ns.el,
      h('p', { style: 'margin:0;font-size:var(--t-xs);color:var(--ink-2)' }, '한 걸음 = 손목을 0.002 rad 돌리고 싶다는 요청 z = (0, 0, ±0.002)을 I − J⁺J로 거른 뒤, 남은 작은 오차를 J⁺로 고칩니다. 목표를 끌면 처음 답을 다시 구합니다.'),
      out)));
    P.drag((w) => { target = w; solve(ns.get()); });
    let q0 = null;
    function solve(steps = 0) { q0 = K.solve3(starts[Number(sel.value)].map(R), target); ns.set(steps); draw(); }
    function draw() {
      const n = ns.get(), z = [0, 0, n >= 0 ? 0.002 : -0.002];
      const ghosts = [];
      let q = q0.slice(), worst = K.norm(K.sub(K.tip3(q), target));
      for (let k = 1; k <= Math.abs(n); k++) {
        if (k % 25 === 0) ghosts.push(q.slice());
        q = K.nullStep(q, target, z);
        worst = Math.max(worst, K.norm(K.sub(K.tip3(q), target)));
      }
      const J = K.jacobian3(q), N = K.nullSpace(J);
      const r0 = J[0], r1 = J[1];
      let nv = [r0[1] * r1[2] - r0[2] * r1[1], r0[2] * r1[0] - r0[0] * r1[2], r0[0] * r1[1] - r0[1] * r1[0]];
      nv = K.scale(nv, (nv[2] < 0 ? -1 : 1) / K.norm(nv));
      const JN = K.matMul(J, N).flat().reduce((m, x) => Math.max(m, Math.abs(x)), 0);
      const reach = K.norm(target) <= 0.9;
      P.draw = (c) => {
        P.grid(c, 0.1);
        P.circle([0, 0], 0.9, c.ink2);
        P.arm(K.points3(q0), c.ghost, 3, 0.6);
        ghosts.forEach((g) => P.arm(K.points3(g), c.ghost, 2, 0.45));
        P.arm(K.points3(q), c.accent, 5);
        P.target(target, reach ? c.ink : c.bad);
      };
      P.render();
      out.innerHTML = `처음 답 (${q0.map((x) => f(D(x), 1)).join(', ')})°\n지금   <span class="hl">(${q.map((x) => f(D(x), 1)).join(', ')})°</span>\n` +
        `손끝 ${vec(K.tip3(q), 4)}, 목표와 가장 크게 벌어졌던 거리 ${ex(worst)} m\n` +
        `J = ${mat(J, 3)}\n영공간 단위 방향 (어깨, 팔꿈치, 손목) = ${vec(nv)}\n가장 큰 |J (I − J⁺J)| 성분 = ${ex(JN)}` +
        (reach ? '' : '\n<span class="bad">목표가 0.9 m 밖이라 닿지 않습니다</span>');
    }
    sel.addEventListener('change', () => solve());
    solve(150);     // open on a moved state: the first answer in grey, 25-step ghosts, the arm after 150 steps
  }

  const REGISTRY = { joint: wJoint, fk2: wFk2, fk6: wFk6, dh: wDh, ik2: wIk2, jac: wJac, newton: wNewton, singular: wSingular, dls: wDls, limits: wLimits, redundant: wRedundant };
  window.initWidgets = function () {
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (!make) { el.textContent = '위젯을 찾지 못했습니다: ' + el.dataset.widget; return; }
      try { make(el); } catch (e) { el.append(h('p', { class: 'w-note' }, '위젯 오류: ' + e.message)); console.error(e); }
    });
    const again = () => redraws.forEach((r) => r());
    if (window.matchMedia) window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again);
    new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  };
})();
