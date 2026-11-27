/* Interactive widgets for the chapter-6 page (book chapter 6 "URDF and visualization").
   Published next to urdf.html as a supporting file: the page has an empty <div class="widget" data-widget="..."> at each
   place, and a place with no widget here stays empty and hidden. Each widget is a function(el) in REGISTRY.
   No widget runs ROS 2 or MuJoCo. The models port calculations of the English code in R/en/06-urdf
   (urdf_kinematics.py on two_link_arm.urdf, mycobot_urdf.py, b17_tf_time.py, b22_trace.py and lab28.py,
   supplement28/so101_torque.py) and the widget section of R/ch6/notes.md.
   test_widgets.js checks the models against the verified numbers. */
(function () {
  'use strict';
  const DEG = Math.PI / 180;

  /* ---------- small linear algebra ---------- */
  const rx = (a) => [[1, 0, 0], [0, Math.cos(a), -Math.sin(a)], [0, Math.sin(a), Math.cos(a)]];
  const ry = (a) => [[Math.cos(a), 0, Math.sin(a)], [0, 1, 0], [-Math.sin(a), 0, Math.cos(a)]];
  const rz = (a) => [[Math.cos(a), -Math.sin(a), 0], [Math.sin(a), Math.cos(a), 0], [0, 0, 1]];
  const mm3 = (A, B) => A.map((r) => [0, 1, 2].map((j) => r[0] * B[0][j] + r[1] * B[1][j] + r[2] * B[2][j]));
  const col = (R, j) => [R[0][j], R[1][j], R[2][j]];
  const I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
  const T4 = (R, p) => [[...R[0], p[0]], [...R[1], p[1]], [...R[2], p[2]], [0, 0, 0, 1]];
  const mm4 = (A, B) => A.map((r) => [0, 1, 2, 3].map((j) => r[0] * B[0][j] + r[1] * B[1][j] + r[2] * B[2][j] + r[3] * B[3][j]));
  const trans = (p) => T4(I3, p);
  const rot = (R) => T4(R, [0, 0, 0]);
  const pos = (T) => [T[0][3], T[1][3], T[2][3]];
  const rot3 = (T) => [0, 1, 2].map((i) => [T[i][0], T[i][1], T[i][2]]);
  const EYE4 = trans([0, 0, 0]);

  /* ---------- models (pure functions, exported for test_widgets.js) ---------- */
  const M = {};

  // URDF trees: [joint, type, parent, child, axis, range]. The three chapter files and the SO-101 table of notes 6.9.
  M.TREES = {
    two: { label: '두관절팔', file: 'two_link_arm.urdf', joints: [
      ['shoulder', 'revolute', 'base_link', 'upper_arm', 'z', '±180°'], ['elbow', 'revolute', 'upper_arm', 'forearm', 'z', '±150°'],
      ['tip_joint', 'fixed', 'forearm', 'tip', '', '']] },
    arm6: { label: '예제 팔', file: 'example_arm.urdf.xacro', joints: [
      ['joint1', 'revolute', 'base_link', 'link1', 'z', '±180°'], ['joint2', 'revolute', 'link1', 'link2', 'y', '±180°'],
      ['joint3', 'revolute', 'link2', 'link3', 'y', '±180°'], ['joint4', 'revolute', 'link3', 'link4', 'z', '±180°'],
      ['joint5', 'revolute', 'link4', 'link5', 'y', '±180°'], ['joint6', 'revolute', 'link5', 'link6', 'z', '±180°'],
      ['tip_joint', 'fixed', 'link6', 'tip', '', '']] },
    arm3: { label: '3관절 팔', file: 'three_joint_arm.urdf.xacro', joints: [
      ['pan', 'revolute', 'base_link', 'shoulder_link', 'z', '±180°'], ['lift', 'revolute', 'shoulder_link', 'upper_arm', 'y', '±90°'],
      ['elbow', 'revolute', 'upper_arm', 'forearm', 'y', '±149°'], ['tip_joint', 'fixed', 'forearm', 'tip', '', '']] },
    so101: { label: 'SO-101', file: 'so101_new_calib.urdf', joints: [
      ['shoulder_pan', 'revolute', 'base_link', 'shoulder_link', 'z', '-110~110°'],
      ['shoulder_lift', 'revolute', 'shoulder_link', 'upper_arm_link', 'z', '-100~100°'],
      ['elbow_flex', 'revolute', 'upper_arm_link', 'lower_arm_link', 'z', '-96.8~96.8°'],
      ['wrist_flex', 'revolute', 'lower_arm_link', 'wrist_link', 'z', '-95~95°'],
      ['wrist_roll', 'revolute', 'wrist_link', 'gripper_link', 'z', '-157.2~162.8°'],
      ['gripper', 'revolute', 'gripper_link', 'moving_jaw_so101_v1_link', 'z', '-10~100°'],
      ['gripper_frame_joint', 'fixed', 'gripper_link', 'gripper_frame_link', '', '']] },
  };
  M.tree = (key) => {
    const R = M.TREES[key], kids = {}, parent = {}, info = {};
    for (const [name, type, p, c, axis, range] of R.joints) {
      (kids[p] = kids[p] || []).push([name, c]);
      parent[c] = [name, p];
      info[name] = { type, axis, range };
    }
    const links = [...new Set(R.joints.flatMap((j) => [j[2], j[3]]))];
    return { ...R, kids, parent, info, links, root: links.find((l) => !parent[l]), leaves: links.filter((l) => !kids[l]) };
  };
  // urdf_parser_py URDF.get_chain(root, end, links=...): links and joints alternate from the root
  M.getChain = (key, end, links = true) => {
    const T = M.tree(key), out = [];
    for (let cur = end; cur !== T.root;) {
      const [j, p] = T.parent[cur];
      out.unshift(...(links ? [j, cur] : [j]));
      cur = p;
    }
    if (links) out.unshift(T.root);
    return out;
  };

  // two_link_arm.urdf through urdf_kinematics.urdf_forward_kinematics: origin_transform @ joint_motion per joint
  M.twoLink = (q1deg, q2deg, noAxis) => {
    const upper = mm4(trans([0, 0, 0.05]), rot(rz(q1deg * DEG)));
    const fore = mm4(mm4(upper, trans([0.4, 0, 0])), rot(noAxis ? rx(q2deg * DEG) : rz(q2deg * DEG)));  // no <axis>: default x
    return { upper, fore, tip: mm4(fore, trans([0.3, 0, 0])) };
  };

  // URDF origin rpy (fixed axes, Rz Ry Rx) against MuJoCo euler (default eulerseq "xyz": moving axes, Rx Ry Rz), step 0..3
  M.rpy = (r, p, y, step = 3) => {
    const X = rx(r * DEG), Y = ry(p * DEG), Z = rz(y * DEG);
    const urdf = [I3, X, mm3(Y, X), mm3(Z, mm3(Y, X))][step];
    const mujoco = [I3, X, mm3(X, Y), mm3(mm3(X, Y), Z)][step];
    let diff = 0;
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) diff = Math.max(diff, Math.abs(urdf[i][j] - mujoco[i][j]));
    return { urdf, mujoco, diff };
  };

  // slide 30: a pillar of radius 0.03 at (0.3, 0.12) and an upper arm rod of radius r turning about the shoulder
  const PILLAR = [0.3, 0.12], PILLAR_R = 0.03;
  M.contactDeg = (r) => (Math.atan2(PILLAR[1], PILLAR[0]) - Math.asin((PILLAR_R + r) / Math.hypot(...PILLAR))) / DEG;
  M.gap = (r, thDeg) => Math.hypot(...PILLAR) * Math.sin(Math.atan2(PILLAR[1], PILLAR[0]) - thDeg * DEG) - PILLAR_R - r;

  // b17_tf_time.py: base_link -> link1 yaw 0 deg at 1 s and 90 deg at 2 s, static link1 -> tip 0.5 m ahead
  M.buffer = (t) => {
    if (t < 1 - 1e-9) return { error: 'Lookup would require extrapolation into the past' };
    if (t > 2 + 1e-9) return { error: 'Lookup would require extrapolation into the future' };
    const s = t - 1, yaw = 90 * s;                   // slerp between two turns about the same axis: the angle grows linearly
    const R = rz(yaw * DEG), tip = [0.5 * Math.cos(yaw * DEG), 0.5 * Math.sin(yaw * DEG), 0];
    const inv = [0, 1, 2].map((i) => -(R[0][i] * tip[0] + R[1][i] * tip[1] + R[2][i] * tip[2]));   // -R^T p
    return { s, yaw, tip, lin: [(1 - s) * 0.5, s * 0.5, 0], inv };
  };

  // supplement28/so101_torque.py output: torque of the arm's own weight (Nm) and the horizontal distance to the tip (m)
  M.SO101 = { shoulder_lift: [0.8549, 0.4067], elbow_flex: [0.4527, 0.2941], wrist_flex: [0.1171, 0.1592] };
  M.servo = (joint, kgcm, s60, bits, gear) => {
    const [tau, r] = M.SO101[joint], g = 9.81, kgcmNm = g / 100;
    const nm = kgcm * kgcmNm, degs = 60 / s60, rpm = degs / 360 * 60;
    return { tau, r, nm, extra: (nm - tau) / (g * r), step: r * 2 * Math.PI / 2 ** bits, degs, omega: degs * DEG,
      v: r * degs * DEG, rpm, motor: Math.round(rpm) * gear, rated: 6.5 * kgcmNm, stall6: 16.5 * kgcmNm, stall74: 19.5 * kgcmNm };
  };

  // mycobot_urdf.py: DH_TABLE (d mm, a mm, alpha deg, offset deg) and LIMITS_DEG
  M.DH = [[131.22, 0, 90, 0], [0, -110.4, 0, -90], [0, -96, 0, 0], [63.4, 0, 90, -90], [75.05, 0, -90, 90], [45.6, 0, 0, 0]];
  M.LIMITS = [[-168, 168], [-140, 140], [-150, 150], [-150, 150], [-155, 160], [-180, 180]];
  const stepMatrix = (kind, v) => (kind === 'theta' ? rot(rz(v)) : kind === 'alpha' ? rot(rx(v)) : kind === 'd' ? trans([0, 0, v]) : trans([v, 0, 0]));
  // the elementary moves of each row in order, without the ones that do nothing (fig_dh_steps.py keeps the nonzero steps)
  M.dhSteps = (qdeg, conv) => {
    const steps = [];
    M.DH.forEach(([d, a, al, o], i) => {
      const th = (qdeg[i] + o) * DEG;
      const parts = conv === 'modified' ? [['alpha', al * DEG], ['a', a], ['theta', th], ['d', d]]
        : [['theta', th], ['d', d], ['a', a], ['alpha', al * DEG]];
      for (const [kind, v] of parts) if (Math.abs(v) > 1e-12) steps.push({ row: i + 1, kind, value: v });
    });
    let T = EYE4;
    for (const s of steps) { s.before = T; T = mm4(T, stepMatrix(s.kind, s.value)); s.after = T; }
    return steps;
  };
  M.dhChain = (qdeg, conv) => {
    let T = EYE4;
    const origins = [[0, 0, 0]];
    M.DH.forEach(([d, a, al, o], i) => {
      const th = (qdeg[i] + o) * DEG, A = conv === 'modified'
        ? mm4(mm4(mm4(rot(rx(al * DEG)), trans([a, 0, 0])), rot(rz(th))), trans([0, 0, d]))
        : mm4(mm4(mm4(rot(rz(th)), trans([0, 0, d])), trans([a, 0, 0])), rot(rx(al * DEG)));
      T = mm4(T, A);
      origins.push(pos(T));
    });
    return { T, origins };
  };

  // b22_trace.py and lab28.py on three_joint_arm.urdf.xacro (no ROS): inverse kinematics with np.clip, forward kinematics back
  M.LIFT_LIMIT = 90;                    // lift: +-pi/2
  M.ELBOW_LIMIT = 2.6 / DEG;           // elbow: +-2.6 rad = 148.97 deg
  M.ik3 = (t, L1, L2) => {
    const pan = Math.atan2(t[1], t[0]), hz = Math.hypot(t[0], t[1]), vt = t[2] - 0.1;
    const c = (hz * hz + vt * vt - L1 * L1 - L2 * L2) / (2 * L1 * L2);
    const e = Math.acos(Math.max(-1, Math.min(1, c)));
    return [pan, Math.atan2(hz, vt) - Math.atan2(L2 * Math.sin(e), L1 + L2 * Math.cos(e)), e];
  };
  M.fk3 = (q, L1, L2) => {          // returns the elbow and tip in the vertical plane (horizontal, height) and the tip in 3D
    const [pan, lift, e] = q, elbow = [L1 * Math.sin(lift), 0.1 + L1 * Math.cos(lift)];
    const tipPlane = [elbow[0] + L2 * Math.sin(lift + e), elbow[1] + L2 * Math.cos(lift + e)];
    return { elbow, tipPlane, tip: [tipPlane[0] * Math.cos(pan), tipPlane[0] * Math.sin(pan), tipPlane[1]] };
  };
  M.circle = (radius, L1, L2) => {
    const rows = [];
    for (let k = 0; k <= 72; k++) {
      const ph = 2 * Math.PI * k / 72, target = [0.22 + radius * Math.cos(ph), radius * Math.sin(ph), 0.05];
      const q = M.ik3(target, L1, L2), f = M.fk3(q, L1, L2);
      rows.push({ target, q, ...f, off: Math.hypot(f.tip[0] - target[0], f.tip[1] - target[1], f.tip[2] - target[2]) });
    }
    const deg = (i) => rows.map((r) => r.q[i] / DEG);
    const pan = deg(0), lift = deg(1), elbow = deg(2);
    return { rows, maxOff: Math.max(...rows.map((r) => r.off)), nOff: rows.filter((r) => r.off > 1e-3).length,
      pan: [Math.min(...pan), Math.max(...pan)], lift: [Math.min(...lift), Math.max(...lift)],
      elbow: [Math.min(...elbow), Math.max(...elbow)], reach: Math.sqrt((L1 + L2) ** 2 - 0.05 ** 2), far: 0.22 + radius };
  };

  window.Ch6Models = M;
  if (typeof document === 'undefined' || !document.createElement) return;      // loaded by test_widgets.js

  /* ---------- page helpers (adapted from the day-2 widgets) ---------- */
  const redraws = [];
  function colors() {
    const s = getComputedStyle(document.documentElement), g = (n) => s.getPropertyValue('--' + n).trim();
    return { ink: g('ink'), ink2: g('ink-2'), rule: g('rule'), grid: g('grid'), accent: g('accent'), a: g('sol-a'), b: g('sol-b'),
      ghost: g('ghost'), x: g('ax-x'), y: g('ax-y'), z: g('ax-z'), bad: g('bad'), good: g('good'), paper: g('paper'), sheet: g('sheet') };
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
  const f = (x, n = 3) => { const t = Number(x).toFixed(n); return /^-0\.?0*$/.test(t) ? t.slice(1) : t; };
  const vec = (v, n = 3) => '(' + v.map((x) => f(x, n)).join(', ') + ')';
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const pyList = (a) => '[' + a.map((s) => `'${s}'`).join(', ') + ']';

  function shell(root, title, sub) { root.append(h('div', { class: 'w-head' }, h('b', {}, title), sub ? h('span', {}, sub) : null)); }
  function slider(id, label, min, max, step, value, unit, onInput, digits) {
    const input = h('input', { type: 'range', id, min, max, step, value });
    const out = h('output', { for: id });
    const d = digits != null ? digits : (String(step).split('.')[1] || '').length;
    const show = () => { out.textContent = Number(input.value).toFixed(d) + unit; };
    input.addEventListener('input', () => { show(); onInput(); });
    show();
    return { el: h('div', { class: 'ctl' }, h('label', { for: id }, label), input, out), input,
      get: () => Number(input.value), set: (v) => { input.value = v; show(); }, setMax: (m) => { input.max = m; show(); } };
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

  function drawKit(ctx, px) {
    const K = {};
    K.line = (pts, color, width = 1.5, dash = null, alpha = 1) => {
      ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath(); pts.forEach((p, i) => { const q = px(p); if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
      ctx.stroke(); ctx.restore();
    };
    K.dot = (p, r, color, alpha = 1) => { const q = px(p); ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.beginPath(); ctx.arc(q[0], q[1], r, 0, 2 * Math.PI); ctx.fill(); ctx.restore(); };
    K.ring = (p, r, color, width = 2) => { const q = px(p); ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath(); ctx.arc(q[0], q[1], r, 0, 2 * Math.PI); ctx.stroke(); ctx.restore(); };
    K.arrow = (p0, p1, color, width = 2.5, alpha = 1) => {
      const a = px(p0), b = px(p1), len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = width; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      if (len > 3) {
        const ang = Math.atan2(b[1] - a[1], b[0] - a[0]), s = Math.min(9, len * 0.5);
        ctx.beginPath(); ctx.moveTo(b[0], b[1]);
        ctx.lineTo(b[0] - s * Math.cos(ang - 0.42), b[1] - s * Math.sin(ang - 0.42));
        ctx.lineTo(b[0] - s * Math.cos(ang + 0.42), b[1] - s * Math.sin(ang + 0.42)); ctx.closePath(); ctx.fill();
      }
      ctx.restore();
    };
    K.text = (s, p, color, align = 'left', dx = 0, dy = 0, size = 12, bold = false) => {
      const q = px(p); ctx.save(); ctx.fillStyle = color; ctx.font = `${bold ? '600 ' : ''}${size}px "IBM Plex Sans KR", "Malgun Gothic", sans-serif`;
      ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.fillText(s, q[0] + dx, q[1] + dy); ctx.restore();
    };
    return K;
  }

  /* 2D canvas with world coordinates (equal scale) */
  function plot(box, bounds, equal = true) {
    const canvas = h('canvas', {});
    box.append(canvas);
    const ctx = canvas.getContext('2d');
    const P = { ctx, canvas, bounds, draw: null, w: 0, h: 0 };
    function layout() {
      const dpr = window.devicePixelRatio || 1, w = box.clientWidth, hh = box.clientHeight;
      if (!w || !hh) return false;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(hh * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      P.w = w; P.h = hh;
      const b = P.bounds, pad = 12;
      let sx = (w - 2 * pad) / (b.x1 - b.x0), sy = (hh - 2 * pad) / (b.y1 - b.y0);
      if (equal) sx = sy = Math.min(sx, sy);
      P.sx = sx; P.sy = sy; P.ox = w / 2 - sx * (b.x0 + b.x1) / 2; P.oy = hh / 2 + sy * (b.y0 + b.y1) / 2;
      return true;
    }
    P.px = (p) => [P.ox + P.sx * p[0], P.oy - P.sy * p[1]];
    Object.assign(P, drawKit(ctx, P.px));
    P.render = () => { if (layout() && P.draw) { ctx.clearRect(0, 0, P.w, P.h); P.draw(colors()); } };
    P.grid = (c, step) => {
      const b = P.bounds;
      ctx.save(); ctx.strokeStyle = c.grid; ctx.lineWidth = 1;
      for (let x = Math.ceil(b.x0 / step) * step; x <= b.x1 + 1e-9; x += step) { const a = P.px([x, b.y0]), d = P.px([x, b.y1]); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(d[0], d[1]); ctx.stroke(); }
      for (let y = Math.ceil(b.y0 / step) * step; y <= b.y1 + 1e-9; y += step) { const a = P.px([b.x0, y]), d = P.px([b.x1, y]); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(d[0], d[1]); ctx.stroke(); }
      ctx.restore();
    };
    new ResizeObserver(() => P.render()).observe(box);
    redraws.push(P.render);
    return P;
  }

  /* 3D view: orthographic projection, drag to turn. views = horizontal centres of side-by-side copies (fractions of the width). */
  function view3d(box, o) {
    const canvas = h('canvas', {});
    box.append(canvas);
    const ctx = canvas.getContext('2d');
    const V = { ctx, az: o.az, el: o.el, center: o.center || [0, 0, 0], radius: o.radius, views: o.views || [0.5], draw: null, w: 0, h: 0, k: 0 };
    function layout() {
      const dpr = window.devicePixelRatio || 1, w = box.clientWidth, hh = box.clientHeight;
      if (!w || !hh) return false;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(hh * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      V.w = w; V.h = hh; V.s = 0.47 * Math.min(w / V.views.length, hh) / V.radius;
      return true;
    }
    V.px = (p) => {
      const ca = Math.cos(V.az), sa = Math.sin(V.az), ce = Math.cos(V.el), se = Math.sin(V.el);
      const x = p[0] - V.center[0], y = p[1] - V.center[1], z = p[2] - V.center[2];
      return [V.w * V.views[V.k] + V.s * (-sa * x + ca * y), V.h * (o.cy || 0.5) - V.s * (-se * ca * x - se * sa * y + ce * z)];
    };
    Object.assign(V, drawKit(ctx, V.px));
    V.axes = (c, origin, R, len, alpha = 1, width = 2.4, labels = true) => {
      ['x', 'y', 'z'].forEach((n, j) => {
        const tip = [0, 1, 2].map((i) => origin[i] + len * R[i][j]);
        V.arrow(origin, tip, c[n], width, alpha);
        if (labels) V.text(n, [0, 1, 2].map((i) => origin[i] + 1.16 * len * R[i][j]), c[n], 'center', 0, 0, 12, true);
      });
    };
    V.render = () => { if (layout() && V.draw) { ctx.clearRect(0, 0, V.w, V.h); V.k = 0; V.draw(colors()); } };
    let last = null;
    canvas.addEventListener('pointerdown', (e) => { last = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener('pointermove', (e) => {
      if (!last) return;
      V.az -= (e.clientX - last[0]) * 0.012;
      V.el = Math.max(-1.3, Math.min(1.3, V.el + (e.clientY - last[1]) * 0.012));
      last = [e.clientX, e.clientY];
      V.render();
    });
    const end = () => { last = null; };
    canvas.addEventListener('pointerup', end);
    canvas.addEventListener('pointercancel', end);
    new ResizeObserver(() => V.render()).observe(box);
    redraws.push(V.render);
    return V;
  }

  /* ======================= 24차시: URDF tree ======================= */
  function wTree(root) {
    shell(root, 'URDF 나무: 링크와 관절', '링크를 누르면 뿌리에서 그 링크까지의 사슬을 봅니다');
    let key = 'two', sel = 'tip';
    const pick = choice(Object.entries(M.TREES).map(([k, t]) => [k, t.label]), key, (k) => { key = k; sel = M.tree(k).leaves[0]; draw(); });
    const fig = h('div', { class: 'w-tree' });
    const ro = h('div', { class: 'readout', 'aria-live': 'polite' });
    root.append(h('div', { class: 'w-grid stack' }, h('div', { class: 'w-side' }, pick.el, fig, ro)),
      h('p', { class: 'w-note' }, '세 팔은 이 장의 URDF와 xacro 파일이고, SO-101은 SO-ARM100 저장소의 so101_new_calib.urdf(6.9절 표)입니다. 들여쓰기는 check_urdf 출력처럼 부모 아래 자식입니다. 관절 범위는 파일의 rad 값을 도로 바꾼 것입니다. SO-101의 관절은 모두 axis가 z이고 rpy로 관절 좌표계를 돌려 놓았습니다.'));
    fig.addEventListener('click', (e) => { const g = e.target.closest('[data-link]'); if (g) { sel = g.dataset.link; draw(); } });
    fig.addEventListener('keydown', (e) => {
      const g = e.target.closest('[data-link]');
      if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); sel = g.dataset.link; draw(); fig.querySelector(`[data-link="${sel}"]`).focus(); }
    });
    function draw() {
      const T = M.tree(key), rows = [];
      (function walk(link, depth) {
        rows.push({ kind: 'link', depth, name: link });
        for (const [j, child] of T.kids[link] || []) { rows.push({ kind: 'joint', depth: depth + 1, name: j }); walk(child, depth + 1); }
      })(T.root, 0);
      const chain = new Set(M.getChain(key, sel));
      const RH = 21, IND = 16, X0 = 6;
      let W = 0;
      const parts = [];
      const linkRow = {};
      rows.forEach((r, i) => { if (r.kind === 'link') linkRow[r.name] = i; });
      rows.forEach((r, i) => {
        const x = X0 + r.depth * IND, y = i * RH + 2;
        if (r.kind === 'link') {
          const w = r.name.length * 7.3 + 14, on = chain.has(r.name), me = r.name === sel;
          W = Math.max(W, x + w);
          parts.push(`<g data-link="${r.name}" tabindex="0" role="button" aria-label="${r.name}">` +
            `<rect x="${x}" y="${y}" width="${w}" height="${RH - 4}" rx="4" style="fill:${me ? 'var(--accent-soft)' : 'var(--sheet)'};stroke:${on ? 'var(--accent)' : 'var(--rule)'};stroke-width:${on ? 2 : 1}"/>` +
            `<text x="${x + 7}" y="${y + (RH - 4) / 2 + 4}" style="fill:var(--ink);font:500 12px var(--mono)">${r.name}</text></g>`);
        } else {
          const inf = T.info[r.name], on = chain.has(r.name);
          const parentRow = linkRow[T.parent[rows[i + 1].name][1]];
          const lx = X0 + (r.depth - 1) * IND + 8, top = parentRow * RH + 2 + (RH - 4), midChild = (i + 1) * RH + 2 + (RH - 4) / 2;
          const label = `${r.name} · ${inf.type}${inf.axis ? ' · 축 ' + inf.axis : ''}${inf.range ? ' · ' + inf.range : ''}`;
          W = Math.max(W, x + 4 + label.length * 6.4);
          const stroke = on ? 'var(--accent)' : 'var(--ghost)';
          parts.push(`<path d="M${lx} ${top} V${midChild} H${x}" style="fill:none;stroke:${stroke};stroke-width:${on ? 2 : 1.2}${inf.type === 'fixed' ? ';stroke-dasharray:4 3' : ''}"/>`);
          parts.push(`<text x="${x + 4}" y="${y + (RH - 4) / 2 + 4}" style="fill:${on ? 'var(--ink)' : 'var(--ink-2)'};font:11px var(--body)">${esc(label)}</text>`);
        }
      });
      W = Math.ceil(W + 8);
      const H = rows.length * RH + 4;
      fig.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" role="img" aria-label="${esc(T.file)}의 링크와 관절 나무. 점선은 고정(fixed) 관절입니다.">${parts.join('')}</svg>`;
      const nJ = T.joints.length, branch = Object.entries(T.kids).filter(([, k]) => k.length > 1).map(([l]) => l);
      ro.innerHTML = esc(`get_chain('${T.root}', '${sel}')\n  = ${pyList(M.getChain(key, sel))}\n` +
        `get_chain('${T.root}', '${sel}', links=False)\n  = ${pyList(M.getChain(key, sel, false))}\n`) +
        `<span class="hl">${esc(T.file)}: 링크 ${T.links.length}개, 관절 ${nJ}개</span> (관절 수 = 링크 수 - 1, 뿌리 ${esc(T.root)} 하나)` +
        (branch.length ? `\n${esc(branch.join(', '))}에서 자식이 둘로 갈라집니다. 가지는 괜찮습니다. 부모가 둘인 링크(고리)는 URDF로 적을 수 없습니다.` : '');
    }
    draw();
  }

  /* ======================= 24차시: two-link chain ======================= */
  function wChain(root) {
    shell(root, '두관절팔 사슬 따라가기', '관절마다 Trans(xyz) · Rot(axis, q)를 곱합니다. 위에서 본 그림');
    const box = canvasBox(), side = h('div', { class: 'w-side' }), ro = h('div', { class: 'readout', 'aria-live': 'polite' });
    const q1 = slider('ch6-chain-q1', 'shoulder', -180, 180, 1, 30, '°', upd, 0);
    const q2 = slider('ch6-chain-q2', 'elbow', -150, 150, 1, 45, '°', upd, 0);
    const noAx = check('ch6-chain-noaxis', 'elbow의 axis 줄을 지움 (lab24)', false, upd);
    const presets = h('div', { class: 'row' }, ...[[0, 0], [90, 0], [90, 90], [30, 45], [90, -90]]
      .map(([a, b]) => button(`(${a}, ${b})`, () => { q1.set(a); q2.set(b); upd(); })));
    side.append(q1.el, q2.el, noAx.el, presets, ro);
    root.append(h('div', { class: 'w-grid' }, box, side),
      h('p', { class: 'w-note' }, '계산은 urdf_kinematics.py가 two_link_arm.urdf에 하는 곱셈과 같습니다. 화살표는 좌표계의 x축(빨강)과 y축(초록)입니다. axis를 지우면 팔꿈치가 기본값 x축(위팔이 뻗은 방향)으로 돌아서, 아래팔은 제자리에서 비틀리고 손끝은 쭉 편 자리에 남습니다.'));
    const P = plot(box, { x0: -0.78, x1: 0.78, y0: -0.78, y1: 0.78 });
    let S;
    P.draw = (c) => {
      P.grid(c, 0.1);
      P.line([[-0.78, 0], [0.78, 0]], c.rule, 1); P.line([[0, -0.78], [0, 0.78]], c.rule, 1);
      P.line([[0, 0], pos(S.fore), pos(S.tip)].map((p) => [p[0], p[1]]), c.accent, 6, null, 0.85);
      P.dot([0, 0], 6, c.ink);
      for (const [name, T] of [['upper_arm', S.upper], ['forearm', S.fore], ['tip', S.tip]]) {
        const o = pos(T), R = rot3(T);
        P.arrow([o[0], o[1]], [o[0] + 0.12 * R[0][0], o[1] + 0.12 * R[1][0]], c.x, 2.2);
        P.arrow([o[0], o[1]], [o[0] + 0.12 * R[0][1], o[1] + 0.12 * R[1][1]], c.y, 2.2);
        P.dot([o[0], o[1]], 3.5, c.ink);
        P.text(name, [o[0], o[1]], c.ink2, 'left', 8, name === 'tip' ? -12 : 12, 11);
      }
      P.text('base_link', [0, 0], c.ink2, 'right', -8, 12, 11);
    };
    function upd() {
      S = M.twoLink(q1.get(), q2.get(), noAx.get());
      const lines = [['upper_arm', S.upper], ['forearm', S.fore], ['tip', S.tip]].map(([n, T]) => {
        const R = rot3(T), ang = Math.atan2(R[1][0], R[0][0]) / DEG;
        const extra = noAx.get() && n !== 'upper_arm' ? `  z축 ${vec(col(R, 2))}` : `  x축 ${f(ang, 1)}°`;
        return `${n.padEnd(9)} 원점 ${vec(pos(T))}${extra}`;
      });
      ro.innerHTML = esc(lines.slice(0, 2).join('\n')) + `\n<span class="hl">${esc(lines[2])}</span>`;
      P.render();
    }
    upd();
  }

  /* ======================= 24차시: rpy ======================= */
  function wRpy(root) {
    shell(root, 'rpy 약속: URDF와 MuJoCo euler', '같은 세 숫자, 다른 곱셈 순서');
    const box = canvasBox('short'), side = h('div', { class: 'w-side' }), ro = h('div', { class: 'readout', 'aria-live': 'polite' });
    const r = slider('ch6-rpy-r', '롤 r', -180, 180, 1, 90, '°', upd, 0);
    const p = slider('ch6-rpy-p', '피치 p', -180, 180, 1, 0, '°', upd, 0);
    const y = slider('ch6-rpy-y', '요 y', -180, 180, 1, 90, '°', upd, 0);
    const st = slider('ch6-rpy-step', '단계', 0, 3, 1, 3, '', upd, 0);
    const presets = h('div', { class: 'row' }, ...[[90, 0, 90], [10, 20, 30], [0, 90, 0], [0, 0, 0]]
      .map(([a, b, d]) => button(`(${a}, ${b}, ${d})`, () => { r.set(a); p.set(b); y.set(d); st.set(3); upd(); })));
    side.append(r.el, p.el, y.el, st.el, presets, ro);
    root.append(h('div', { class: 'w-grid stack' }, box, side),
      h('p', { class: 'w-note' }, '왼쪽은 URDF의 rpy(부모의 고정 축으로 롤, 피치, 요 순서: Rz·Ry·Rx), 오른쪽은 MuJoCo euler 기본값(방금 돈 자기 축으로 x, y, z 순서: Rx·Ry·Rz)입니다. 흐린 축은 부모 좌표계입니다. 단계를 줄이면 앞의 회전만 적용한 모습입니다. 그림을 끌면 보는 방향이 바뀝니다.'));
    const V = view3d(box, { az: 35 * DEG, el: 22 * DEG, radius: 1.25, views: [0.25, 0.75], cy: 0.55 });
    let S;
    V.draw = (c) => {
      [['URDF rpy  Rz·Ry·Rx', S.urdf], ['MuJoCo euler  Rx·Ry·Rz', S.mujoco]].forEach(([title, R], k) => {
        V.k = k;
        V.axes(c, [0, 0, 0], I3, 1, 0.22, 1.6, false);
        V.axes(c, [0, 0, 0], R, 0.85, 1, 2.8, true);
        V.ctx.save(); V.ctx.fillStyle = c.ink; V.ctx.font = '600 12px "IBM Plex Sans KR", sans-serif'; V.ctx.textAlign = 'center';
        V.ctx.fillText(title, V.w * V.views[k], 16); V.ctx.restore();
      });
    };
    const STEP_TEXT = ['회전 전', '1단계: 롤(x축)만', '2단계: 롤 다음 피치', '3단계: 롤, 피치, 요 모두'];
    function upd() {
      S = M.rpy(r.get(), p.get(), y.get(), st.get());
      const ax = (R) => ['x', 'y', 'z'].map((n, j) => `${n} ${vec(col(R, j))}`).join('  ');
      ro.innerHTML = esc(`${STEP_TEXT[st.get()]}\nURDF   ${ax(S.urdf)}\nMuJoCo ${ax(S.mujoco)}\n`) +
        `<span class="${S.diff > 1e-9 ? 'bad' : 'ok'}">두 행렬의 칸 차이 최대 ${f(S.diff, 3)}</span>`;
      V.render();
    }
    upd();
  }

  /* ======================= 25차시: collision margin ======================= */
  function wCollision(root) {
    shell(root, 'collision 여유와 첫 접촉 각도', '위에서 본 위팔과 기둥 (슬라이드 30)');
    const box = canvasBox('short'), side = h('div', { class: 'w-side' }), ro = h('div', { class: 'readout', 'aria-live': 'polite' });
    const r = slider('ch6-col-r', '막대 반지름', 0.01, 0.05, 0.001, 0.025, ' m', upd, 3);
    const th = slider('ch6-col-th', '어깨 각도', 0, 20, 0.1, 10, '°', upd, 1);
    const presets = h('div', { class: 'row' }, button('collision 0.025', () => { r.set(0.025); upd(); }), button('visual 0.020', () => { r.set(0.02); upd(); }),
      button('첫 접촉으로', () => { th.set(Math.floor(M.contactDeg(r.get()) * 10) / 10); upd(); }));
    side.append(r.el, th.el, presets, ro);
    root.append(h('div', { class: 'w-grid stack' }, box, side),
      h('p', { class: 'w-note' }, '어깨에서 각도 θ로 뻗은 막대(길이 0.4 m)의 표면이 기둥(반지름 0.03 m, 중심 (0.3, 0.12))에 닿는 각도는 θ = 21.80° - asin((0.03 + r) / 0.3231)입니다. 점선 막대는 visual 크기(0.02 m)입니다. MuJoCo로 0.1도씩 찾은 값은 12.1도와 12.9도였습니다.'));
    const P = plot(box, { x0: -0.03, x1: 0.46, y0: -0.07, y1: 0.19 });
    const bar = (c, rad, ang, color, fill, dash) => {
      const u = [Math.cos(ang), Math.sin(ang)], n = [-u[1], u[0]], L = 0.4;
      const pts = [[rad * n[0], rad * n[1]], [L * u[0] + rad * n[0], L * u[1] + rad * n[1]], [L * u[0] - rad * n[0], L * u[1] - rad * n[1]], [-rad * n[0], -rad * n[1]]];
      const ctx = P.ctx;
      ctx.save(); ctx.beginPath(); pts.forEach((p, i) => { const q = P.px(p); if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }); ctx.closePath();
      if (fill) { ctx.globalAlpha = 0.35; ctx.fillStyle = color; ctx.fill(); ctx.globalAlpha = 1; }
      ctx.strokeStyle = color; ctx.lineWidth = 1.5; if (dash) ctx.setLineDash([4, 3]); ctx.stroke(); ctx.restore();
    };
    P.draw = (c) => {
      P.grid(c, 0.05);
      const g = M.gap(r.get(), th.get()), color = g <= 0 ? c.bad : c.accent;
      const qc = P.px(PILLAR), ctx = P.ctx;
      ctx.save(); ctx.fillStyle = c.ghost; ctx.beginPath(); ctx.arc(qc[0], qc[1], PILLAR_R * P.sx, 0, 2 * Math.PI); ctx.fill(); ctx.restore();
      P.text('기둥', PILLAR, c.ink, 'center', 0, -PILLAR_R * P.sx - 9, 11);
      const tc = M.contactDeg(r.get()) * DEG;
      P.line([[0, 0], [0.44 * Math.cos(tc), 0.44 * Math.sin(tc)]], c.ink2, 1, [3, 4]);
      bar(c, r.get(), th.get() * DEG, color, true, false);
      bar(c, 0.02, th.get() * DEG, c.ink2, false, true);
      P.dot([0, 0], 5, c.ink);
      P.text('어깨', [0, 0], c.ink2, 'right', -6, 12, 11);
    };
    function upd() {
      const tc = M.contactDeg(r.get()), g = M.gap(r.get(), th.get());
      ro.innerHTML = esc(`θ접촉 = 21.80° - asin((0.03 + ${f(r.get(), 3)}) / 0.3231)\n`) + `<span class="hl">첫 접촉 ${f(tc, 2)}°</span>\n` +
        (g > 0 ? esc(`어깨 ${f(th.get(), 1)}°: 기둥 표면까지 ${f(g * 1000, 1)} mm 남음`) : `<span class="bad">${esc(`어깨 ${f(th.get(), 1)}°: 이미 닿았습니다 (${f(-g * 1000, 1)} mm 겹침)`)}</span>`);
      P.render();
    }
    upd();
  }

  /* ======================= 27차시: tf2 buffer and time ======================= */
  function wBuffer(root) {
    shell(root, 'tf2 버퍼의 시간: 보간과 외삽', 'b17: 1초에 0도, 2초에 90도, 손끝은 0.5 m 앞에 고정');
    const box = canvasBox(), side = h('div', { class: 'w-side' }), ro = h('div', { class: 'readout', 'aria-live': 'polite' });
    const t = slider('ch6-buf-t', '물을 시각', 0.4, 2.6, 0.05, 1.25, ' 초', upd, 2);
    const rev = check('ch6-buf-rev', "순서를 바꿔 묻기 lookup_transform('tip', 'base_link')", false, upd);
    const presets = h('div', { class: 'row' }, ...[1.25, 1.5, 1.75, 0.5, 2.5].map((v) => button(`${v}초`, () => { t.set(v); upd(); })),
      button('Time() (가장 최근)', () => { t.set(2); upd(true); }));
    side.append(t.el, rev.el, presets, ro);
    root.append(h('div', { class: 'w-grid' }, box, side),
      h('p', { class: 'w-note' }, '두 기록 사이의 회전은 slerp로 이어서 손끝이 원호(점선)를 따라갑니다. 손끝 위치를 직선으로 이었다면 속이 빈 점처럼 원 안쪽을 지납니다. 기록 밖의 시각은 답하지 않고 외삽 오류를 냅니다. Time()(0초)은 "가장 최근 것"이라 2초의 변환이 옵니다.'));
    const P = plot(box, { x0: -0.12, x1: 0.62, y0: -0.12, y1: 0.62 });
    let S;
    P.draw = (c) => {
      P.grid(c, 0.1);
      const arc = Array.from({ length: 31 }, (_, i) => [0.5 * Math.cos(i * 3 * DEG), 0.5 * Math.sin(i * 3 * DEG)]);
      P.line(arc, c.ink2, 1.2, [4, 4]);
      P.line([[0.5, 0], [0, 0.5]], c.ghost, 1, [2, 4]);
      P.dot([0, 0], 5, c.ink); P.text('base_link', [0, 0], c.ink2, 'left', 7, 11, 11);
      P.dot([0.5, 0], 4, c.ink2); P.text('1초 기록', [0.5, 0], c.ink2, 'right', -6, 12, 11);
      P.dot([0, 0.5], 4, c.ink2); P.text('2초 기록', [0, 0.5], c.ink2, 'left', 8, -2, 11);
      if (S.error) { P.text('외삽 오류: 답이 없습니다', [0.25, 0.27], c.bad, 'center', 0, 0, 13, true); return; }
      P.ring([S.lin[0], S.lin[1]], 5, c.b, 2);
      P.arrow([0, 0], [S.tip[0], S.tip[1]], c.accent, 2.6);
      P.dot([S.tip[0], S.tip[1]], 5.5, c.accent);
      P.arrow([S.tip[0], S.tip[1]], [S.tip[0] + 0.1 * Math.cos(S.yaw * DEG), S.tip[1] + 0.1 * Math.sin(S.yaw * DEG)], c.x, 2);
      P.text('tip', [S.tip[0], S.tip[1]], c.accent, 'left', 8, 10, 12, true);
    };
    function upd(latest) {
      const tv = t.get();
      S = M.buffer(tv);
      if (S.error) {
        ro.innerHTML = `<span class="bad">${esc(`${f(tv, 2)} s -> ${S.error}`)}</span>`;
      } else {
        const head = latest === true ? 'Time()으로 물음 -> 가장 최근 것: 2 초\n' : '';
        const main = rev.get()
          ? `${f(tv, 2)}초 lookup_transform('tip', 'base_link') 이동: ${vec(S.inv)}\n(손끝에서 보면 바닥 원점은 자기 x축 뒤 0.5 m)`
          : `${f(tv, 2)}초의 손끝: (${f(S.tip[0])}, ${f(S.tip[1])}), 허리 ${f(S.yaw, 1)}도  (s = ${f(S.s, 2)})`;
        ro.innerHTML = esc(head) + `<span class="hl">${esc(main)}</span>\n` + esc(`손끝 위치를 직선으로 이었다면: (${f(S.lin[0])}, ${f(S.lin[1])}), 원점에서 ${f(Math.hypot(S.lin[0], S.lin[1]))} m`);
      }
      P.render();
    }
    upd();
  }

  /* ======================= 28차시: servo numbers ======================= */
  function wServo(root) {
    shell(root, '서보 숫자 계산기 (STS3215, SO-101)', '사양표의 숫자를 N·m, mm, m/s로');
    const box = canvasBox('strip'), side = h('div', { class: 'w-side' }), ro = h('div', { class: 'readout', 'aria-live': 'polite' });
    let joint = 'shoulder_lift', bits = 12;
    const pickJ = choice([['shoulder_lift', '어깨'], ['elbow_flex', '팔꿈치'], ['wrist_flex', '손목']], joint, (k) => { joint = k; upd(); });
    const kg = slider('ch6-servo-kg', '토크 kg·cm', 5, 35, 0.5, 19.5, '', upd, 1);
    const sp = slider('ch6-servo-sp', '속도 s/60°', 0.1, 0.4, 0.002, 0.192, '', upd, 3);
    const gear = slider('ch6-servo-gear', '기어비', 100, 500, 1, 345, '', upd, 0);
    const pickB = choice([[10, '10비트'], [12, '12비트'], [14, '14비트']], bits, (k) => { bits = +k; upd(); });
    const presets = h('div', { class: 'row' }, button('정지 19.5 @7.4V', () => { kg.set(19.5); upd(); }), button('정지 16.5 @6V', () => { kg.set(16.5); upd(); }),
      button('정격 6.5 @6V', () => { kg.set(6.5); upd(); }), button('12V 판 30', () => { kg.set(30); upd(); }));
    side.append(pickJ.el, kg.el, presets, sp.el, gear.el, pickB.el, ro);
    root.append(h('div', { class: 'w-grid stack' }, box, side),
      h('p', { class: 'w-note' }, '쭉 편 SO-101(옛 보정 0도)의 제 무게 토크와 손끝까지의 수평 거리는 so101_torque.py의 출력입니다(어깨 0.8549 N·m, 0.4067 m). 1 kg·cm = 0.0981 N·m. 더 들 수 있는 무게 = (서보 토크 - 제 무게 토크) / (g × 손끝 거리). 모터 RPM은 보강 11처럼 관절 RPM을 반올림해 기어비를 곱했습니다.'));
    const P = plot(box, { x0: -0.12, x1: 3.15, y0: -0.75, y1: 1.05 }, false);
    let S;
    P.draw = (c) => {
      for (let x = 0; x <= 3.001; x += 0.5) { P.line([[x, -0.35], [x, 0.95]], c.grid, 1); P.text(f(x, 1), [x, -0.35], c.ink2, 'center', 0, 11, 11); }
      P.text('N·m', [3.15, -0.35], c.ink2, 'right', 0, 26, 11);
      const ctx = P.ctx, a = P.px([0, 0.5]), b = P.px([S.tau, 0.1]);
      ctx.save(); ctx.fillStyle = c.accent; ctx.globalAlpha = 0.8; ctx.fillRect(a[0], a[1], b[0] - a[0], b[1] - a[1]); ctx.restore();
      P.text(`제 무게 ${f(S.tau, 3)}`, [0, 0.5], c.ink, 'left', 0, -10, 12, true);
      for (const [v, name, color] of [[S.rated, '정격', c.bad], [S.stall74, '정지 7.4V', c.ink2]]) {
        P.line([[v, -0.3], [v, 0.95]], color, 1.5, [5, 4]);
        P.text(name, [v, 0.95], color, 'center', 0, -2, 11);
      }
      P.line([[S.nm, -0.3], [S.nm, 0.95]], c.b, 3);
      P.text(`선택 ${f(S.nm, 3)}`, [S.nm, -0.3], c.b, 'left', 5, -10, 12, true);
    };
    function upd() {
      S = M.servo(joint, kg.get(), sp.get(), bits, gear.get());
      const extra = S.extra * 1000;
      ro.innerHTML = esc(`${f(kg.get(), 1)} kg·cm = ${f(S.nm, 3)} N·m   제 무게 토크 ${f(S.tau, 4)} N·m, 손끝까지 ${f(S.r, 4)} m\n`) +
        `<span class="${extra < 0 ? 'bad' : 'hl'}">${esc(`손끝에 더 들 수 있는 무게 ${Math.round(extra)} g${extra < 0 ? ' (제 무게도 못 버팀)' : ''}`)}</span>\n` +
        esc(`엔코더 ${bits}비트: 한 칸 ${f(360 / 2 ** bits, 3)}° -> 손끝 ${f(S.step * 1000, 2)} mm\n` +
          `속도 ${f(sp.get(), 3)} s/60° = ${f(S.degs, 1)}°/s = ${f(S.omega, 2)} rad/s = ${f(S.rpm, 1)} RPM -> 손끝 ${f(S.v, 2)} m/s\n` +
          `기어 1:${gear.get()} -> 모터 ${Math.round(S.rpm)} × ${gear.get()} = ${S.motor.toLocaleString('en-US')} RPM`);
      P.render();
    }
    upd();
  }

  /* ======================= 28차시: myCobot DH, one step at a time ======================= */
  function wDh(root) {
    shell(root, 'myCobot 280 DH 표 한 단계씩', '표준 DH Rz·Tz·Tx·Rx, 수정 DH Rx·Tx·Rz·Tz');
    const box = canvasBox(), side = h('div', { class: 'w-side' }), ro = h('div', { class: 'readout', 'aria-live': 'polite' });
    let conv = 'standard';
    const pickC = choice([['standard', '표준 DH'], ['modified', '수정 DH']], conv, (k) => { conv = k; upd(true); });
    const qs = M.LIMITS.map(([lo, hi], i) => slider(`ch6-dh-q${i + 1}`, `J${i + 1}`, lo, hi, 1, 0, '°', () => upd(true), 0));
    const st = slider('ch6-dh-step', '단계', 0, 12, 1, 12, '', () => upd(false), 0);
    const setQ = (v) => { v.forEach((x, i) => qs[i].set(x)); upd(true); };
    const presets = h('div', { class: 'row' }, button('모두 0도', () => setQ([0, 0, 0, 0, 0, 0])), button('어깨만 -90도', () => setQ([0, -90, 0, 0, 0, 0])),
      button('허리만 90도', () => setQ([90, 0, 0, 0, 0, 0])), button('◀', () => { st.set(Math.max(0, st.get() - 1)); upd(false); }), button('▶', () => { st.set(Math.min(+st.input.max, st.get() + 1)); upd(false); }));
    side.append(pickC.el, st.el, presets, h('div', { class: 'w-sliders' }, qs.map((s) => s.el)), ro);
    root.append(h('div', { class: 'w-grid' }, box, side),
      h('p', { class: 'w-note' }, '표는 mycobot_urdf.py의 DH_TABLE(mm)입니다. 0이 아닌 움직임만 한 단계로 셉니다(0도 자세의 표준 DH는 12단계, fig_dh_steps.py와 같음). 회색 선은 지나온 길, 굵은 선은 이번 단계, 화살표는 지금 좌표계의 x(빨강), y(초록), z(파랑)입니다. 그림을 끌면 보는 방향이 바뀝니다.'));
    const V = view3d(box, { az: -55 * DEG, el: 18 * DEG, radius: 300, center: [40, -20, 180] });
    let steps = [], S;
    V.draw = (c) => {
      const g = [-200, -100, 0, 100, 200, 300];
      for (const v of g) { V.line([[v, -200, 0], [v, 300, 0]], c.grid, 1); V.line([[-200, v, 0], [300, v, 0]], c.grid, 1); }
      V.axes(c, [0, 0, 0], I3, 70, 0.3, 1.6, false);
      const n = st.get(), path = [[0, 0, 0], ...steps.slice(0, n).map((s) => pos(s.after))];
      V.line(path, c.ghost, 3);
      path.forEach((p) => V.dot(p, 2.5, c.ghost));
      const cur = n ? steps[n - 1] : null;
      if (cur && (cur.kind === 'd' || cur.kind === 'a')) V.line([pos(cur.before), pos(cur.after)], c.b, 5);
      if (cur && (cur.kind === 'theta' || cur.kind === 'alpha')) V.axes(c, pos(cur.before), rot3(cur.before), 60, 0.25, 2, false);
      const T = n ? cur.after : EYE4;
      V.axes(c, pos(T), rot3(T), 60, 1, 2.6, true);
      if (n === steps.length) V.text(`손끝 ${vec(pos(T), 1)}`, pos(T), c.ink, 'left', 12, -14, 12, true);
    };
    const dir = (v) => { const k = [0, 1, 2].reduce((a, i) => (Math.abs(v[i]) > Math.abs(v[a]) ? i : a), 0); return [['앞(+x)', '뒤(-x)'], ['+y', '옆(-y)'], ['위', '아래']][k][v[k] > 0 ? 0 : 1]; };
    function describe(s) {
      const R0 = rot3(s.before), R1 = rot3(s.after);
      if (s.kind === 'theta') return `${s.row}줄 θ+오프셋: z축 둘레로 ${f(s.value / DEG, 0)}° 돌기, x축 ${dir(col(R0, 0))} -> ${dir(col(R1, 0))}`;
      if (s.kind === 'alpha') return `${s.row}줄 α: x축 둘레로 ${f(s.value / DEG, 0)}° 비틀기, z축 ${dir(col(R0, 2))} -> ${dir(col(R1, 2))}`;
      if (s.kind === 'd') return `${s.row}줄 d: z축(${dir(col(R0, 2))}) 방향으로 ${s.value} mm`;
      return `${s.row}줄 a: x축(${dir(col(R0, 0))}) 방향으로 ${s.value} mm` + (s.value < 0 ? `, 실제로는 ${dir(col(R0, 0).map((x) => -x))}으로 ${-s.value} mm` : '');
    }
    function upd(reset) {
      const q = qs.map((s) => s.get());
      const atEnd = st.get() >= +st.input.max;
      steps = M.dhSteps(q, conv);
      st.setMax(steps.length);
      if (reset && atEnd) st.set(steps.length);
      if (st.get() > steps.length) st.set(steps.length);
      S = { std: M.dhChain(q, 'standard'), mod: M.dhChain(q, 'modified') };
      const n = st.get(), T = n ? steps[n - 1].after : EYE4, mine = conv === 'modified' ? S.mod : S.std;
      ro.innerHTML = esc(`단계 ${n}/${steps.length}: ${n ? describe(steps[n - 1]) : '받침 좌표계'}\n지금 원점 ${vec(pos(T), 2)} mm\n`) +
        esc(`줄마다 원점 (${conv === 'modified' ? '수정' : '표준'} DH): ${mine.origins.slice(1).map((o) => vec(o, 2)).join(' ')}\n`) +
        `<span class="hl">${esc(`표준 DH 손끝 ${vec(pos(S.std.T), 2)} mm, z축 ${vec(col(rot3(S.std.T), 2), 3)}`)}</span>\n` +
        `<span class="${conv === 'modified' ? 'bad' : 'dim'}">${esc(`수정 DH 손끝 ${vec(pos(S.mod.T), 2)} mm`)}</span>`;
      V.render();
    }
    upd(true);
  }

  /* ======================= 28차시: 3-joint arm draws a circle ======================= */
  function wCircle(root) {
    shell(root, '3관절 팔로 원 그리기', '역기구학 -> 각도 -> 손끝, 닿는 범위와 관절 한계');
    const top = canvasBox(), sideV = canvasBox('short'), chart = canvasBox('short');
    const side = h('div', { class: 'w-side' }), ro = h('div', { class: 'readout', 'aria-live': 'polite' });
    const rad = slider('ch6-cir-r', '반지름', 0.02, 0.2, 0.01, 0.08, ' m', upd, 2);
    const up = slider('ch6-cir-up', 'upper', 0.15, 0.3, 0.01, 0.2, ' m', upd, 2);
    const fo = slider('ch6-cir-fo', 'fore', 0.1, 0.25, 0.01, 0.18, ' m', upd, 2);
    const k = slider('ch6-cir-k', '걸음', 0, 72, 1, 0, '', upd, 0);
    const presets = h('div', { class: 'row' }, ...[[0.08, 0.2, 0.18, 'b22'], [0.08, 0.25, 0.15, 'upper 0.25 fore 0.15'], [0.15, 0.2, 0.18, '0.15'], [0.18, 0.2, 0.18, '0.18']]
      .map(([a, b, d, name]) => button(name, () => { rad.set(a); up.set(b); fo.set(d); upd(); })));
    side.append(rad.el, up.el, fo.el, k.el, presets, ro);
    root.append(h('div', { class: 'w-grid' }, top, side), h('div', { class: 'w-grid' }, sideV, chart),
      h('p', { class: 'w-note' }, '원은 높이 0.05 m, 중심 (0.22, 0), 73점(b22, lab28)입니다. 역기구학은 b22의 함수 그대로이고(np.clip 포함), 손끝은 그 각도로 순기구학을 다시 한 값입니다. 점선 원은 손끝이 닿는 가로 거리 √((L1+L2)² - 0.05²)입니다. 오른쪽 아래 그래프의 점선은 관절 한계(lift 90°, elbow 2.6 rad = 149°)입니다. URDF의 limit은 아무도 대신 지켜 주지 않으므로, 넘어도 각도는 그대로 발행됩니다.'));
    const PT = plot(top, { x0: -0.06, x1: 0.46, y0: -0.26, y1: 0.26 });
    const PS = plot(sideV, { x0: -0.06, x1: 0.46, y0: -0.03, y1: 0.37 });
    const PC = plot(chart, { x0: -13, x1: 86, y0: -82, y1: 200 }, false);
    let S;
    PT.draw = (c) => {
      PT.grid(c, 0.05);
      const ring = (r0, cx) => Array.from({ length: 91 }, (_, i) => [cx + r0 * Math.cos(i * 4 * DEG), r0 * Math.sin(i * 4 * DEG)]);
      PT.line(ring(S.reach, 0), c.ink2, 1.2, [4, 4]);
      PT.line(S.rows.map((r) => [r.target[0], r.target[1]]), c.bad, 2);
      PT.line(S.rows.map((r) => [r.tip[0], r.tip[1]]), c.accent, 2);
      const r = S.rows[k.get()];
      PT.line([[0, 0], [r.tip[0], r.tip[1]]], c.ink2, 1, [2, 3]);
      PT.ring([r.target[0], r.target[1]], 6, c.bad, 2);
      PT.dot([r.tip[0], r.tip[1]], 4.5, c.accent);
      PT.dot([0, 0], 5, c.ink);
      PT.text('위에서 본 손끝', [-0.06, 0.26], c.ink2, 'left', 2, 6, 11);
      PT.text(`닿는 거리 ${f(S.reach)} m`, [S.reach * Math.cos(-40 * DEG), S.reach * Math.sin(-40 * DEG)], c.ink2, 'left', 4, 8, 11);
    };
    PS.draw = (c) => {
      PS.grid(c, 0.05);
      PS.line([[-0.06, 0], [0.46, 0]], c.rule, 1.5);
      const r = S.rows[k.get()], hz = Math.hypot(r.target[0], r.target[1]);
      PS.line([[0, 0], [0, 0.1], r.elbow, r.tipPlane], c.accent, 5, null, 0.9);
      [[0, 0.1], r.elbow].forEach((p) => PS.dot(p, 4, c.ink));
      PS.dot(r.tipPlane, 4, c.accent);
      PS.ring([hz, 0.05], 6, c.bad, 2);
      PS.text('세로 평면 (가로 거리, 높이)', [-0.06, 0.37], c.ink2, 'left', 2, 8, 11);
      const lift = r.q[1] / DEG, e = r.q[2] / DEG;
      PS.text(`lift ${f(lift, 1)}°`, [0, 0.1], Math.abs(lift) > M.LIFT_LIMIT ? c.bad : c.ink, 'left', 8, 12, 12, true);
      PS.text(`elbow ${f(e, 1)}°`, r.elbow, Math.abs(e) > M.ELBOW_LIMIT ? c.bad : c.ink, 'left', 8, -10, 12, true);
    };
    PC.draw = (c) => {
      for (const v of [-50, 0, 50, 100, 150]) { PC.line([[0, v], [72, v]], c.grid, 1); PC.text(String(v), [0, v], c.ink2, 'right', -4, 0, 10); }
      for (const v of [0, 24, 48, 72]) PC.text(String(v), [v, -62], c.ink2, 'center', 0, 12, 10);
      PC.line([[0, M.LIFT_LIMIT], [72, M.LIFT_LIMIT]], c.b, 1.2, [5, 4]);
      PC.line([[0, M.ELBOW_LIMIT], [72, M.ELBOW_LIMIT]], c.a, 1.2, [5, 4]);
      const ends = [['pan', 0, c.ink2], ['lift', 1, c.b], ['elbow', 2, c.a]].map(([n, i, color]) => {
        PC.line(S.rows.map((r, s) => [s, r.q[i] / DEG]), color, 2);
        return { n, color, y: PC.px([72, S.rows[72].q[i] / DEG])[1] };
      }).sort((a, b) => a.y - b.y);
      ends.forEach((e, j) => { if (j && e.y < ends[j - 1].y + 13) e.y = ends[j - 1].y + 13; });     // keep the end labels apart
      ends.forEach((e) => { PC.ctx.save(); PC.ctx.fillStyle = e.color; PC.ctx.font = '600 11px "IBM Plex Sans KR", sans-serif'; PC.ctx.textBaseline = 'middle'; PC.ctx.fillText(e.n, PC.px([72, 0])[0] + 4, e.y); PC.ctx.restore(); });
      PC.line([[k.get(), -62], [k.get(), 172]], c.ink, 1, [2, 3]);
      PC.text('관절 각도(도), 걸음 0~72', [-13, 200], c.ink2, 'left', 2, 8, 11);
    };
    function upd() {
      S = M.circle(rad.get(), up.get(), fo.get());
      const r = S.rows[k.get()], q = r.q.map((v) => v / DEG);
      const overL = S.lift[1] > M.LIFT_LIMIT, overE = S.elbow[1] > M.ELBOW_LIMIT;
      ro.innerHTML = esc(`걸음 ${k.get()}: 목표 ${vec(r.target)} -> pan ${f(q[0], 2)}°, lift ${f(q[1], 2)}°, elbow ${f(q[2], 2)}°\n`) +
        esc(`가장 먼 점 ${f(S.far, 2)} m, 닿는 가로 거리 ${f(S.reach, 3)} m\n`) +
        `<span class="${S.nOff ? 'bad' : 'hl'}">${esc(`1 mm 넘게 벗어난 점 ${S.nOff}개, 목표와 최대 차이 ${S.maxOff < 1e-9 ? S.maxOff.toExponential(1) : f(S.maxOff * 100, 2) + ' cm'}`)}</span>\n` +
        esc(`허리 ${f(S.pan[0], 1)}~${f(S.pan[1], 1)}°, `) +
        `<span class="${overL ? 'bad' : ''}">${esc(`lift 최대 ${f(S.lift[1], 1)}°${overL ? ' (한계 90° 넘음)' : ''}`)}</span>` + esc(', ') +
        `<span class="${overE ? 'bad' : ''}">${esc(`elbow ${f(S.elbow[0], 1)}~${f(S.elbow[1], 1)}°${overE ? ' (한계 149° 넘음)' : ''}`)}</span>`;
      PT.render(); PS.render(); PC.render();
    }
    upd();
  }

  const REGISTRY = { tree: wTree, chain: wChain, rpy: wRpy, collision: wCollision, buffer: wBuffer, servo: wServo, dh: wDh, circle: wCircle };
  const style = document.createElement('style');
  style.textContent = '.w-tree{overflow-x:auto;max-width:100%}.w-tree svg{display:block;max-width:100%;height:auto}' +
    '.w-tree [data-link]{cursor:pointer}.w-tree [data-link]:focus{outline:none}.w-tree [data-link]:focus-visible rect{stroke:var(--accent);stroke-width:3}' +
    '.w-sliders{display:flex;flex-direction:column;gap:4px}.w-sliders .ctl{grid-template-columns:34px minmax(0,1fr) 50px}' +
    '.readout .bad{color:var(--bad)}';
  document.head.append(style);
  window.initWidgets = function () {
    let made = 0;
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (make && !el.children.length) { make(el); made++; }
    });
    const note = document.getElementById('widget-note');
    if (note && made) {
      note.textContent = `위젯 ${made}개(URDF 나무, 두관절팔 사슬, rpy 약속, collision 여유, tf2 버퍼의 시간, 서보 숫자, myCobot DH 한 단계씩, 3관절 팔로 원 그리기)는 ROS 2나 MuJoCo를 돌리지 않고 영문판 코드의 계산을 자바스크립트로 옮긴 것입니다. 위젯이 내는 숫자는 검증한 출력과 같은지 확인해 두었습니다.`;
    }
    const again = () => redraws.forEach((fn) => fn());
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again);
    new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  };
})();
