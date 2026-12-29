/* Page "마찰 원뿔 그림 풀이": deck learn1b pages 33 and 34 (session 2, book section 15.2) and the class test bench
   (gripper_test_scene.py, b04_slip_sweep.py and b05_friction_cone.py in the English rewrite).

   Part 1 is the computation: Coulomb's law for one contact, the slope, the formula for the grip force, and the class
   bench as a run of MuJoCo in the browser, written step by step like the class functions. test_cone.js runs Part 1 in
   Node and compares it with data.json, which gen_data.py made by running the class code. Part 2 draws the figures;
   every number they show comes from Part 1 or from the data embedded in the page. */
(function () {
  'use strict';

  /* ================= Part 1: the computation ================= */
  const G = {};
  G.DEG = 180 / Math.PI;
  /* A force whose tilt differs from the cone's half angle by less than this (degrees) counts as "on the edge". */
  G.EDGE_TOL = 0.15;
  G.halfAngle = (mu) => Math.atan(mu) * G.DEG;
  G.tilt = (n, t) => Math.atan2(t, n) * G.DEG;

  /* One contact: the finger presses with n, t is the tangential force that is needed to keep the box in place (both in
     newtons). Friction gives at most mu * n, so `actual` is the tangential force that really arises. */
  G.judge = (n, t, mu) => {
    const tilt = G.tilt(n, t), half = G.halfAngle(mu), over = tilt - half;
    return { tilt, half, ratio: t / n, limit: mu * n, actual: Math.min(t, mu * n), lack: Math.max(t - mu * n, 0),
      state: over > G.EDGE_TOL ? 'slip' : over < -G.EDGE_TOL ? 'hold' : 'edge' };
  };
  /* min_grip_force() of b03_min_force.py, with the operations in the same order */
  G.minForce = (mass, mu, accel = 0, fingers = 2, g = 9.81) => mass * (g + accel) / (mu * fingers);
  /* The square pyramid of MuJoCo's default setting lies inside the cone, its edges on the two contact axes: the share of
     mu * n that it gives against a pull at `deg` from an edge. */
  G.pyramidShare = (deg) => 1 / (Math.abs(Math.cos(deg / G.DEG)) + Math.abs(Math.sin(deg / G.DEG)));
  /* A box on a slope of `deg` degrees; forces as shares of its weight, the acceleration in m/s^2. */
  G.slope = (deg, mu, g = 9.81) => {
    const n = Math.cos(deg / G.DEG), t = Math.sin(deg / G.DEG), j = G.judge(n, t, mu);
    return Object.assign(j, { n, t, accel: j.state === 'slip' ? g * (t - mu * n) : 0 });
  };

  /* ---- the class bench in the browser: gripper_test_scene.py and the experiment of b04_slip_sweep.py ---- */
  G.benchOption = (cone, impratio) => [cone === 'elliptic' ? 'cone="elliptic"' : '', impratio === 1 ? '' : `impratio="${impratio}"`].filter(Boolean).join(' ');
  G.benchXml = (template, v) => template.replace('{GRIP} {GRIP}', `${v.grip} ${v.grip}`).replace('{MASS}', v.mass)
    .split('{PAD}').join(v.pad).replace('{OPTION}', G.benchOption(v.cone, v.impratio));
  /* grip for 0.5 s, lift 6.5 cm in 1 s along 3s^2 - 2s^3, wait 0.5 s; one row every `every` steps, like gen_data.py's record() */
  G.benchRun = (mj, xml, o) => {
    const height = (o && o.height) || 0.065, every = (o && o.every) || 10, fingerMax = 0.04, start0 = 0.425;
    const model = mj.MjModel.from_xml_string(xml), data = new mj.MjData(model), buf = new mj.DoubleBuffer(6);
    try {
      const id = (kind, name) => { const i = mj.mj_name2id(model, kind.value === undefined ? kind : kind.value, name); if (i < 0) throw new Error('no ' + name); return i; };
      const K = mj.mjtObj;
      const left = model.jnt_qposadr[id(K.mjOBJ_JOINT, 'finger_l')], right = model.jnt_qposadr[id(K.mjOBJ_JOINT, 'finger_r')];
      const grip = id(K.mjOBJ_ACTUATOR, 'grip'), lift = id(K.mjOBJ_ACTUATOR, 'lift');
      const tcp = id(K.mjOBJ_SITE, 'tcp'), box = id(K.mjOBJ_BODY, 'box'), pad = id(K.mjOBJ_GEOM, 'pad_l');
      const gap = () => data.site_xpos[3 * tcp + 2] - data.xpos[3 * box + 2];
      const padForce = () => {                                    // the left pad's force on the box in the world frame: [y, z]
        let y = 0, z = 0;
        const contacts = data.contact;
        for (let i = 0; i < data.ncon; i++) {
          const c = contacts.get(i);
          if (c.geom1 === pad || c.geom2 === pad) {
            mj.mj_contactForce(model, data, i, buf);
            const f = buf.GetView(), r = c.frame;                 // frame.T @ force[:3]
            y += r[1] * f[0] + r[4] * f[1] + r[7] * f[2];
            z += r[2] * f[0] + r[5] * f[1] + r[8] * f[2];
          }
          c.delete();
        }
        contacts.delete();
        return [y, z];
      };
      const rows = [];
      let count = 0;
      const record = () => {
        if (count % every === 0) {
          const f = padForce();
          rows.push({ width: data.qpos[left] + data.qpos[right], lift: data.site_xpos[3 * tcp + 2] - start0, gap: gap(), n: Math.abs(f[0]), t: f[1] });
        }
        count++;
      };
      const runFor = (seconds, eachStep) => { const end = data.time + seconds; while (data.time < end - 1e-9) { if (eachStep) eachStep(); mj.mj_step(model, data); } };
      data.qpos[left] = fingerMax; data.qpos[right] = fingerMax;   // make_bench(): start wide open
      data.ctrl[grip] = 2 * fingerMax;
      mj.mj_forward(model, data);
      data.ctrl[grip] = 0;                                         // close all the way
      runFor(0.5, record);
      const startGap = gap(), t0 = data.time, h0 = data.ctrl[lift];
      runFor(1.5, () => { const s = Math.min(data.time - t0, 1); data.ctrl[lift] = h0 + (height - h0) * (3 * s ** 2 - 2 * s ** 3); record(); });
      const slip = (gap() - startGap) * 1000;
      if (count % every === 0) record();
      return { width: rows.map((r) => r.width), lift: rows.map((r) => r.lift), slip: rows.map((r) => (r.gap - startGap) * 1000),
        n: rows.map((r) => r.n), t: rows.map((r) => r.t), gap0: startGap * 1000, end: slip, steps: count };
    } finally { buf.delete(); data.delete(); model.delete(); }
  };

  /* How a run of the bench ended, read from its rows. The pads reach 45 mm below the top of the box when they grip it, so a slip
     beyond that means that the box is out: it never left the table ('stay') or it rose and fell out ('lost'); otherwise it slid
     between the pads ('slid') or was held ('held'). top: how far the box rose (mm). share: the median of T / (mu N) while the
     box slid along the pads; edge: every one of them lies at 1, on the edge of the cone. */
  G.SEEN = 0.95;                                                 // a slip from this size on (mm) is drawn and counts
  G.REACH = 45;
  G.outcome = (run, mu) => {
    const top = Math.max(...run.slip.map((s, i) => 1000 * run.lift[i] - s)), end = run.slip[run.slip.length - 1];
    const shares = run.n.map((n, i) => (n > 0.02 && run.slip[i] > G.SEEN && run.slip[i] < G.REACH ? run.t[i] / (mu * n) : NaN)).filter((x) => !Number.isNaN(x)).sort((a, b) => a - b);
    return { kind: end > G.REACH ? (top > 2 ? 'lost' : 'stay') : end > G.SEEN ? 'slid' : 'held', top,
      share: shares.length ? shares[Math.floor(shares.length / 2)] : null, edge: shares.length > 0 && shares[0] > 0.98 };
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = G;
  if (typeof document === 'undefined') return;

  /* ================= Part 2: figures ================= */
  const DATA = JSON.parse(document.getElementById('cone-data').textContent);
  const P = DATA.params;
  const NS = 'http://www.w3.org/2000/svg';
  const MINUS = '−';
  const $ = (id) => document.getElementById(id);
  // a number and its unit stay on one line, and so does a particle after a degree sign or a closing bracket
  const glue = (text) => String(text).replace(/(\d) (?=(?:N|kg|mm|cm|m|MB)(?![A-Za-z]))/g, '$1\u00a0').replace(/([\u00b0)])(?=[\uac00-\ud7a3])/g, '$1\u2060');
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const rad = (deg) => deg / G.DEG;
  const gk = (grip) => (Number.isInteger(grip) ? grip.toFixed(1) : String(grip));      // the runs are filed under Python's text of the force: 3.0
  /* numbers as the page writes them: a real minus sign, no "-0.000" */
  const fx = (v, d) => { let s = Number(v).toFixed(d); if (/^-0(\.0*)?$/.test(s)) s = s.slice(1); return s.replace('-', MINUS); };
  const fill = (node, attrs, kids) => {
    for (const [k, v] of Object.entries(attrs || {})) if (v !== null && v !== undefined && v !== false) node.setAttribute(k, v);
    for (const kid of kids.flat()) if (kid !== null && kid !== undefined && kid !== false) node.append(kid);
    return node;
  };
  const el = (tag, attrs, ...kids) => fill(document.createElementNS(NS, tag), attrs, kids);      // SVG element
  const ht = (tag, attrs, ...kids) => fill(document.createElement(tag), attrs, kids);            // HTML element
  const textWidth = (s) => { let w = 0; for (const ch of String(s)) w += ch.charCodeAt(0) > 0x2E80 ? 12.7 : (ch === ' ' ? 3.8 : 7.4); return w; };
  const n1 = (x) => Number(x).toFixed(1);
  const API = window.__cone = window.__cone || {};
  API.G = G;
  API.figs = {};
  const reduced = () => Boolean(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const darkQ = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  /* a drawing that is redrawn at the true pixel size of its holder, so that its words keep their size on a phone */
  const SURFACES = [];
  function surface(holder, heightOf, draw) {
    const svg = el('svg', { role: 'img', 'aria-label': holder.dataset.label || '' });
    holder.append(svg);
    let W = 0;
    const redraw = () => {
      W = Math.max(240, Math.round(holder.clientWidth));
      const H = Math.round(heightOf(W));
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.replaceChildren();
      draw(svg, W, H);
    };
    const changed = () => { if (Math.round(holder.clientWidth) !== W && holder.clientWidth > 0) redraw(); };
    if (window.ResizeObserver) new ResizeObserver(changed).observe(holder);
    window.addEventListener('resize', changed);
    SURFACES.push(redraw);
    redraw();
    return { svg, redraw };
  }
  const svgPos = (svg, e) => { const r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal; return [(e.clientX - r.left) * vb.width / r.width, (e.clientY - r.top) * vb.height / r.height]; };

  /* labels that step aside: each tries a few places round its point and takes the first free one, or else the one that
     covers least (a word over a word counts more than a word over a line, and the border most) */
  function labeler(svg, W, H) {
    const taken = [], PAD = 2, LINE = 18;
    const crowd = (b) => {
      let sum = 20 * ((Math.max(0, 2 - b.x) + Math.max(0, b.x + b.w - W + 2)) * b.h + (Math.max(0, 2 - b.y) + Math.max(0, b.y + b.h - H + 2)) * b.w);
      for (const o of taken) {
        const w = Math.min(b.x + b.w, o.x + o.w) - Math.max(b.x, o.x), h = Math.min(b.y + b.h, o.y + o.h) - Math.max(b.y, o.y);
        if (w > 0 && h > 0) sum += w * h * (o.word ? 6 : 1);
      }
      return sum;
    };
    const SPOT = { r: [1, 0], l: [-1, 0], t: [0, -1], b: [0, 1], tr: [1, -1], br: [1, 1], tl: [-1, -1], bl: [-1, 1] };
    return {
      keep(x, y, r) { taken.push({ x: x - r, y: y - r, w: 2 * r, h: 2 * r }); },
      keepBox(x, y, w, h) { taken.push({ x, y, w, h, word: true }); },
      /* keep a line free: small boxes along it */
      keepLine(x1, y1, x2, y2, r) { const n = Math.max(1, Math.ceil(Math.hypot(x2 - x1, y2 - y1) / 10)); for (let i = 0; i <= n; i++) taken.push({ x: x1 + (x2 - x1) * i / n - r, y: y1 + (y2 - y1) * i / n - r, w: 2 * r, h: 2 * r }); },
      put(text, x, y, order, gap, cls, optional) {
        const node = el('text', { class: cls || null }, text);
        svg.append(node);
        let width = textWidth(text);
        try { const measured = node.getComputedTextLength(); if (measured > 0) width = measured; } catch (err) { /* not laid out: keep the estimate */ }
        const w = width + 2 * PAD, h = LINE;
        let best = null, least = Infinity, found = false;
        for (const extra of optional ? [0, 6] : [0, 9, 18, 27, 40]) {
          for (const key of order.split(',')) {
            const [ux, uy] = SPOT[key], g = gap + extra;
            const bx = ux > 0.1 ? x + ux * g : ux < -0.1 ? x + ux * g - w : x - w / 2;
            const by = uy > 0.1 ? y + uy * g : uy < -0.1 ? y + uy * g - h : y - h / 2;
            const box = { x: bx, y: by, w, h, word: true }, cost = crowd(box);
            if (cost < least) { best = box; least = cost; }
            if (!cost) { found = true; break; }
          }
          if (found) break;
        }
        if (optional && !found) { node.remove(); return false; }
        best.x = clamp(best.x, 2, Math.max(2, W - 2 - w));
        best.y = clamp(best.y, 2, Math.max(2, H - 2 - h));
        taken.push(best);
        fill(node, { x: n1(best.x + PAD), y: n1(best.y + 13.5) }, []);
        return true;
      },
    };
  }

  /* an arrow: a shaft that ends inside its filled head. cls: force, need, nrm, tan, weight, left (and part for thin dashes) */
  function arrow(x1, y1, x2, y2, cls, head) {
    const dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy);
    if (len < 1.5) return el('g', { class: 'ar ' + cls });
    const h = Math.min(head || (/force|need/.test(cls) ? 15 : 11), len * 0.75), w = h * 0.42, ux = dx / len, uy = dy / len;
    const bx = x2 - ux * h, by = y2 - uy * h;
    return el('g', { class: 'ar ' + cls },
      el('line', { x1: n1(x1), y1: n1(y1), x2: n1(x2 - ux * h * 0.8), y2: n1(y2 - uy * h * 0.8) }),
      el('polygon', { points: `${n1(x2)},${n1(y2)} ${n1(bx - uy * w)},${n1(by + ux * w)} ${n1(bx + uy * w)},${n1(by - ux * w)}` }));
  }
  /* the state of a force, never by colour alone: holds = dot, on the edge = triangle, slips = cross */
  const STATE = { hold: { word: '버팀', long: '원뿔 안' }, edge: { word: '가장자리', long: '막 미끄러지려는 끝' }, slip: { word: '미끄러짐', long: '원뿔 밖' } };
  function stateMark(state, x, y, r) {
    if (state === 'hold') return el('circle', { cx: n1(x), cy: n1(y), r, class: 'st-hold' });
    if (state === 'edge') return el('path', { d: `M${n1(x)},${n1(y - r * 1.3)} L${n1(x + r * 1.2)},${n1(y + r * 0.9)} L${n1(x - r * 1.2)},${n1(y + r * 0.9)} Z`, class: 'st-edge' });
    const d = `M${n1(x - r)},${n1(y - r)} L${n1(x + r)},${n1(y + r)} M${n1(x + r)},${n1(y - r)} L${n1(x - r)},${n1(y + r)}`;
    return el('g', null, el('path', { d, class: 'st-under' }), el('path', { d, class: 'st-slip' }));
  }
  const SAID = new WeakMap();                                // the sentence is a live region: write it only when it changes, not at every frame of a replay
  function setStatus(node, state, text) {
    if (SAID.get(node) === state + text) return;
    SAID.set(node, state + text);
    if (state) node.dataset.state = state; else delete node.dataset.state;
    const icon = state ? el('svg', { viewBox: '0 0 16 16', 'aria-hidden': 'true' }, state === 'hold' ? el('circle', { cx: 8, cy: 8, r: 6, class: 'st-hold' })
      : state === 'edge' ? el('path', { d: 'M8,1 L15,14 L1,14 Z', class: 'st-edge' }) : el('path', { d: 'M3,3 L13,13 M13,3 L3,13', class: 'st-slip' })) : null;
    node.replaceChildren(...[icon, glue(text)].filter(Boolean));
  }
  /* a circular arc from the direction a1 to a2 (screen angles in radians, y down) */
  const arcPath = (cx, cy, r, a1, a2) => {
    const p = (a) => `${n1(cx + r * Math.cos(a))},${n1(cy + r * Math.sin(a))}`;
    return `M${p(a1)} A${n1(r)},${n1(r)} 0 ${Math.abs(a2 - a1) > Math.PI ? 1 : 0} ${a2 > a1 ? 1 : 0} ${p(a2)}`;
  };

  /* bind a range input: the returned function writes the slider and its output */
  function slider(id, format, onInput) {
    const input = $(id), out = $(id + '-out');
    input.addEventListener('input', () => onInput(Number(input.value)));
    return (value) => { input.value = value; out.textContent = format(value); input.setAttribute('aria-valuetext', format(value)); };
  }
  function readout(dl, rows) { dl.replaceChildren(...rows.flatMap(([k, v]) => [ht('dt', null, k), ht('dd', null, glue(v))])); }
  function pressGroup(buttons, isOn) { for (const b of buttons) b.setAttribute('aria-pressed', String(Boolean(isOn(b)))); }
  const buttonsOf = (root, name) => [...root.querySelectorAll(`[data-${name}]`)];
  /* a pointer that draws on a figure: `move(x, y)` in drawing coordinates while it is down */
  function dragOn(holder, surf, move) {
    let down = false;
    const go = (e) => { const [x, y] = svgPos(surf().svg, e); move(x, y); };
    holder.addEventListener('pointerdown', (e) => { if (e.button) return; down = true; try { holder.setPointerCapture(e.pointerId); } catch (err) { /* synthetic */ } go(e); });
    holder.addEventListener('pointermove', (e) => { if (down) go(e); });
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) holder.addEventListener(t, () => { down = false; });
  }

  /* ---------- section 1: page 33 with a finger, whose force on whom ---------- */
  function contactFigure(root) {
    const st = { phi: 30, show: 'box', lay: 'p33' }, MU = 1;
    const holder = root.querySelector('[data-role=pic]'), status = root.querySelector('.status');
    const shows = buttonsOf(root, 'show'), lays = buttonsOf(root, 'lay'), sets = buttonsOf(root, 'phi');
    const setPhi = slider('con-phi', (x) => `${fx(x, 0)}°`, (x) => { st.phi = x; update(); });
    let geo = null;
    const surf = surface(holder, (W) => clamp(W * 0.56, 392, 480), (svg, W, H) => {
      const flat = st.lay === 'p33', phi = rad(st.phi);
      const L = flat ? clamp(H * 0.34, 118, 160) : clamp(Math.min(W * 0.37, H * 0.36), 104, 164), mouth = L * 1.08 * MU, squash = 0.13;
      // the contact point (far enough from the left border for the cone on the finger's side); v points into the box, u is
      // the way in which friction holds the box
      const C = flat ? [W * 0.5, H * 0.5] : [Math.max(W * 0.4, L * 1.08 + mouth * squash + 6), H * 0.5];
      const v = flat ? [0, 1] : [1, 0], u = flat ? [-1, 0] : [0, -1];
      const at = (a, b) => [C[0] + u[0] * a + v[0] * b, C[1] + u[1] * a + v[1] * b];
      const poly = (pts) => pts.map((p) => `${n1(p[0])},${n1(p[1])}`).join(' ');
      const line = (p, q, cls, more) => el('line', Object.assign({ x1: n1(p[0]), y1: n1(p[1]), x2: n1(q[0]), y2: n1(q[1]), class: cls }, more));
      geo = { C, v };
      const onBox = st.show !== 'finger', onFinger = st.show !== 'box', s = onBox ? 1 : -1;      // s: the side whose parts are drawn

      // the box and the finger with its round tip
      const half = flat ? Math.min(W * 0.46, 330) : H * 0.47, deep = flat ? H - C[1] - 8 : W - C[0] - 8;
      svg.append(el('polygon', { points: poly([at(-half, 0), at(half, 0), at(half, deep), at(-half, deep)]), class: 'box-body' }));
      const w = 34, back = flat ? C[1] - 8 : C[0] - 8, tipA = at(-w, -w), tipB = at(w, -w);
      svg.append(el('path', { d: `M${poly([at(-w, -back)])} L${poly([tipA])} A${w},${w} 0 0 ${flat ? 1 : 0} ${poly([tipB])} L${poly([at(w, -back)])} Z`, class: 'pad-body' }));

      // the cone(s): the tip at the contact, half angle arctan(mu) = 45 degrees, a flat ellipse at the mouth
      const cone = (sign, far) => {
        const d = L * 1.08, e1 = at(-mouth, sign * d), e2 = at(mouth, sign * d), rx = flat ? mouth : mouth * squash, ry = flat ? mouth * squash : mouth;
        svg.append(el('path', { d: `M${n1(C[0])},${n1(C[1])} L${poly([e1])} A${n1(rx)},${n1(ry)} 0 0 ${(sign > 0) === flat ? 0 : 1} ${poly([e2])} Z`, class: far ? 'cone-far' : 'cone' }),
          el('ellipse', { cx: n1((e1[0] + e2[0]) / 2), cy: n1((e1[1] + e2[1]) / 2), rx: n1(rx), ry: n1(ry), class: 'cone-edge' + (far ? ' far' : '') }),
          el('polyline', { points: poly([e1, C, e2]), class: 'cone-edge' + (far ? ' far' : '') }));
      };
      if (onFinger) cone(-1, onBox);
      if (onBox) cone(1, false);
      svg.append(line(at(0, s * -L * 0.25), at(0, s * L * 1.2), 'mid'));

      const n = L * Math.cos(phi), t = L * Math.sin(phi), lim = MU * n, j = G.judge(n, t, MU), out = j.state === 'slip', held = Math.min(t, lim);
      const tip = at(s * t, s * n), real = at(s * held, s * n), nEnd = at(0, s * n), tEnd = at(s * held, 0), other = at(-s * held, -s * n);
      // page 33's own line: the same straight line on the other side of the face
      const slideEnd = at(-t * 1.04, -n * 1.04);
      if (st.show === 'box') svg.append(line(C, slideEnd, 'slide-line'));
      // the two parts, along the normal and along the face, with the dotted sides of their rectangle
      svg.append(line(nEnd, tip, 'tie', { 'stroke-dasharray': '2 3' }), line(at(s * t, 0), tip, 'tie', { 'stroke-dasharray': '2 3' }));
      svg.append(arrow(C[0], C[1], nEnd[0], nEnd[1], 'nrm'));
      if (t > 1.5) svg.append(arrow(C[0], C[1], tEnd[0], tEnd[1], 'tan'));
      if (out) svg.append(line(tEnd, at(s * t, 0), 'lack'));
      // what friction works against: something pulls the box along the face, on page 34 its weight
      const pulls = onBox && t > 2, start = flat ? Math.max(46, half - L - 14) : 62, pa = at(-start, flat ? 30 : 44), pb = at(-start - t, flat ? 30 : 44);
      if (pulls) svg.append(arrow(pa[0], pa[1], pb[0], pb[1], 'weight'));
      // the force that is looked at, then the other one of the pair
      if (out) svg.append(arrow(C[0], C[1], tip[0], tip[1], 'need'), arrow(C[0], C[1], real[0], real[1], 'force'), stateMark('slip', tip[0], tip[1], 5.5));
      else svg.append(arrow(C[0], C[1], tip[0], tip[1], 'force'));
      if (st.show === 'both') svg.append(arrow(C[0], C[1], other[0], other[1], 'force'));
      // the tilt of the force
      const aAxis = Math.atan2(s * v[1], s * v[0]);
      let turn = Math.atan2(tip[1] - C[1], tip[0] - C[0]) - aAxis;
      if (turn > Math.PI) turn -= 2 * Math.PI;
      if (turn < -Math.PI) turn += 2 * Math.PI;
      if (st.phi >= 4) svg.append(el('path', { d: arcPath(C[0], C[1], 40, aAxis, aAxis + turn), class: 'arc' }));
      svg.append(el('circle', { cx: n1(C[0]), cy: n1(C[1]), r: 6, class: 'touch' }));

      // words: what must not be covered first, then each name at the first free place round its point
      const lab = labeler(svg, W, H), side = onBox ? 'in-box' : 't-side', bold = 'strong ' + side;
      const keep = (p, q, r) => lab.keepLine(p[0], p[1], q[0], q[1], r);
      lab.keep(C[0], C[1], 9);
      keep(C, tip, 4); keep(C, nEnd, 3); keep(C, tEnd, 3);
      if (out) keep(C, real, 4);
      if (pulls) keep(pa, pb, 5);
      if (st.show === 'both') keep(C, other, 4);
      if (st.show === 'box') keep(C, slideEnd, 3);
      const sign = onBox ? 1 : -1;                                             // names may cross the pale cone of the other side
      for (const k of [-1, 1]) { const e = at(k * mouth, sign * L * 1.08); keep([C[0] + (e[0] - C[0]) * 0.15, C[1] + (e[1] - C[1]) * 0.15], e, 1); }
      const plain = (text, p, anchor, cls) => svg.append(el('text', { x: n1(p[0]), y: n1(p[1]), 'text-anchor': anchor, class: cls }, text));
      const nameBox = flat ? [C[0] - half + 14, C[1] + (onBox ? deep - 14 : 26)] : [W - 20, C[1] - half + 24], tight = !flat && onFinger && C[0] - L < 84, nameFinger = flat ? [C[0], 34] : tight ? [12, C[1] - w - 9] : [30, C[1] + 5];
      const brief = tight || W < 330;                                           // no room for the long names: the legend has them
      plain('손가락', nameFinger, flat ? 'middle' : 'start', 'big on-box');
      plain('상자', nameBox, flat ? 'start' : 'end', 'big on-box');
      lab.keepBox(nameFinger[0] - (flat ? 20 : 0), nameFinger[1] - 14, 40, 18);
      if (st.phi >= 4) {                                                        // between the arrow and the axis; on the axis's other side when there is no room
        const roomy = st.phi >= 26, a = roomy ? aAxis + turn / 2 : aAxis - Math.sign(turn) * 0.3, r = roomy ? 63 : 58, x = C[0] + r * Math.cos(a), y = C[1] + r * Math.sin(a);
        plain(`${st.phi}°`, [x, y + 4], 'middle', 'num strong ' + side);
        lab.keepBox(x - 14, y - 9, 28, 18);
      }
      if (out) {
        lab.put('필요한 힘', tip[0], tip[1], flat ? (s > 0 ? 'l,bl,b' : 'r,tr,t') : (s > 0 ? 'r,tr,t' : 'l,bl,b'), 11, bold);
        lab.put('실제 힘', real[0], real[1], flat ? (s > 0 ? 'b,bl,br' : 't,tr,tl') : (s > 0 ? 'r,br,tr' : 'l,bl,tl'), 6, bold);
      } else lab.put(onBox ? '손가락이 상자를 미는 힘' : '상자가 손가락을 되미는 힘', tip[0], tip[1], flat ? (s > 0 ? 'b,bl,br,l' : 't,tr,tl,r') : (s > 0 ? 'tr,r,t,br' : 'bl,l,b,tl'), 6, bold);
      if (st.show === 'both') lab.put('상자가 손가락을 되미는 힘', other[0], other[1], flat ? 't,tr,r,tl' : 'bl,l,b,tl', 6, 'strong');
      if (st.show === 'box') lab.put('33쪽이 그린 선', slideEnd[0], slideEnd[1], flat ? 'r,tr,t' : 'b,l,bl', 7, 't2');
      const nAt = at(0, s * n * (flat ? 0.78 : 0.95)), tAt = out && !flat ? at(s * held * 0.5, 0) : tEnd;
      lab.put(brief ? '수직력' : '수직력(누르는 몫)', nAt[0], nAt[1], flat ? (s > 0 ? 'r,l' : 'l,r') : (s > 0 ? 'b,t' : 't,b'), 7, side);
      if (t > 1.5) lab.put(brief ? '접선력' : '접선력(마찰이 버티는 몫)', tAt[0], tAt[1], flat ? (s > 0 ? 'tl,t,bl' : 'br,b,tr') : out ? (s > 0 ? 'l,bl,tl' : 'r,br,tr') : (s > 0 ? 'tl,l,tr,t' : 'br,r,b'), 6, onBox ? null : 'in-box');
      if (out) { const m = at(s * (t + lim) / 2, 0); lab.put('모자란 몫', m[0], m[1], flat ? (s > 0 ? 'b,t' : 't,b') : (s > 0 ? 'l,r' : 'r,l'), 6, flat === onBox ? 'in-box' : null); }
      if (pulls) lab.put(flat ? '상자를 끄는 힘' : '무게가 끄는 힘', flat ? (pa[0] + pb[0]) / 2 : pb[0], flat ? pa[1] : pb[1], flat ? 'b,t,br' : 'r,b,br', flat ? 6 : 8, 'in-box');
      const nameCone = at(-s * L * 0.5, s * L * 1.22);
      lab.put('마찰 원뿔(반각 45°)', nameCone[0], nameCone[1], flat ? (s > 0 ? 'b,br' : 't,tl') : (s > 0 ? 'r,br' : 'l,bl'), 0, side, true);
      if (flat && st.show === 'box' && st.phi < 50) plain('닿은 점', [C[0] + 34, C[1] - 8], 'start', null);
    });
    dragOn(holder, () => surf, (x, y) => {
      if (!geo) return;
      const dx = x - geo.C[0], dy = y - geo.C[1], len = Math.hypot(dx, dy);
      if (len < 14) return;
      const c = Math.abs(dx * geo.v[0] + dy * geo.v[1]) / len;
      st.phi = clamp(Math.round(Math.acos(clamp(c, 0, 1)) * G.DEG), 0, 80);
      update();
    });
    for (const b of shows) b.addEventListener('click', () => { st.show = b.dataset.show; update(); });
    for (const b of lays) b.addEventListener('click', () => { st.lay = b.dataset.lay; update(); });
    for (const b of sets) b.addEventListener('click', () => { st.phi = Number(b.dataset.phi); update(); });
    function update() {
      setPhi(st.phi);
      pressGroup(shows, (b) => b.dataset.show === st.show);
      pressGroup(lays, (b) => b.dataset.lay === st.lay);
      pressGroup(sets, (b) => Number(b.dataset.phi) === st.phi);
      surf.redraw();
      const j = G.judge(Math.cos(rad(st.phi)), Math.sin(rad(st.phi)), MU);
      setStatus(status, j.state, j.state === 'hold'
        ? `버팀: 힘이 면에 수직인 방향에서 ${st.phi}° 기울었습니다. μ가 1이면 원뿔은 45°까지이므로 원뿔 안입니다. 마찰이 필요한 만큼 버텨서 상자가 제자리에 있습니다.`
        : j.state === 'edge' ? '가장자리: 힘이 꼭 45° 기울었습니다. 마찰이 버틸 수 있는 끝이고, 막 미끄러지려는 상태입니다.'
          : `미끄러짐: 상자를 붙잡으려면 ${st.phi}° 기운 힘이 필요한데 마찰은 45°까지만 버팁니다. 실제로 걸리는 힘은 원뿔 가장자리에 머물고, 모자란 만큼 상자가 끌려갑니다.`);
      API.figs.contact = { state: Object.assign({}, st), judge: j };
    }
    update();
  }

  /* ---------- the plane of page 34: normal force across, tangential force up, one newton equally long both ways ---------- */
  function forceFrame(W, H, nMax, tLo, tHi, m) {
    const k = Math.min((W - m.l - m.r) / nMax, (H - m.t - m.b) / (tHi - tLo));
    const x0 = m.l, y0 = m.t + tHi * k;
    return { W, H, m, k, nMax, tLo, tHi, X: (n) => x0 + n * k, Y: (t) => y0 - t * k, right: x0 + nMax * k, top: m.t, bottom: m.t + (tHi - tLo) * k };
  }
  /* the frame for a drawing of a given size that has to show nMax and tNeed: one newton stays equally long both ways, and
     the axis that has room left goes on to the border */
  function fitFrame(W, H, nMax, tNeed, low, m) {
    const w = W - m.l - m.r, h = H - m.t - m.b, k = Math.min(w / nMax, h * (1 - low) / tNeed), span = h / k;
    return forceFrame(W, H, w / k, -low * span, (1 - low) * span, m);
  }
  const niceStep = (span, count) => { const raw = span / count, p = 10 ** Math.floor(Math.log10(raw)), q = raw / p; return (q < 1.5 ? 1 : q < 3.5 ? 2 : q < 7.5 ? 5 : 10) * p; };
  function drawForceAxes(svg, f, o) {
    const step = o.step || 0.5, digits = step < 1 ? 1 : 0;
    for (let n = 0; n <= f.nMax + 1e-9; n += step) {
      svg.append(el('line', { x1: n1(f.X(n)), y1: n1(f.top), x2: n1(f.X(n)), y2: n1(f.bottom), class: n ? 'gridline' : 'axis' }));
      if (!o.sparse || Math.round(n / step) % 2 === 0) svg.append(el('text', { x: n1(f.X(n)), y: n1(f.bottom + 16), 'text-anchor': 'middle', class: 'num t2' }, fx(n, digits)));
    }
    for (let t = Math.ceil(f.tLo / step - 1e-9) * step; t <= f.tHi + 1e-9; t += step) {
      const zero = Math.abs(t) < 1e-9;
      svg.append(el('line', { x1: n1(f.X(0)), y1: n1(f.Y(t)), x2: n1(f.right), y2: n1(f.Y(t)), class: zero ? 'axis' : 'gridline' }));
      if (!o.sparse || Math.round(t / step) % 2 === 0) svg.append(el('text', { x: n1(f.X(0) - (o.finger ? 22 : 6)), y: n1(f.Y(t) + 4), 'text-anchor': 'end', class: 'num t2' }, fx(t, digits)));
    }
    svg.append(el('text', { x: n1(f.right), y: n1(f.bottom + 33), 'text-anchor': 'end', class: 't2' }, o.xName || '수직력: 손가락이 누르는 힘(N)'));
  }
  const keepAxes = (lab, f, finger) => { lab.keepBox(0, f.bottom + 3, f.W, 34); lab.keepBox(0, f.top - 8, f.X(0) - (finger ? 21 : 5), f.bottom - f.top + 16); };
  /* the wedge: everything with |t| <= mu n, up to the right border */
  function drawWedge(svg, f, mu, cls, edgeCls) {
    const cut = (t) => { const lim = t > 0 ? f.tHi : -f.tLo, n = lim / mu; return n < f.nMax ? [[f.X(n), f.Y(Math.sign(t) * lim)], [f.right, f.Y(Math.sign(t) * lim)]] : [[f.right, f.Y(Math.sign(t) * mu * f.nMax)]]; };
    const up = cut(1), down = cut(-1);
    const pts = [[f.X(0), f.Y(0)], ...up, ...down.slice().reverse()];
    if (cls) svg.append(el('polygon', { points: pts.map((p) => `${n1(p[0])},${n1(p[1])}`).join(' '), class: cls }));
    for (const e of [up[0], down[0]]) svg.append(el('line', { x1: n1(f.X(0)), y1: n1(f.Y(0)), x2: n1(e[0]), y2: n1(e[1]), class: edgeCls || 'cone-edge' }));
  }
  /* the finger at the left border and the force arrows of one contact */
  function drawForce(svg, f, n, t, j) {
    const o = [f.X(0), f.Y(0)], tip = [f.X(n), f.Y(t)], real = [f.X(n), f.Y(j.actual)];
    if (j.state === 'slip') svg.append(arrow(o[0], o[1], tip[0], tip[1], 'need'), arrow(o[0], o[1], real[0], real[1], 'force'),
      el('line', { x1: n1(real[0]), y1: n1(real[1]), x2: n1(tip[0]), y2: n1(tip[1]), class: 'lack' }), stateMark('slip', tip[0], tip[1], 5.5));
    else svg.append(arrow(o[0], o[1], tip[0], tip[1], 'force'), stateMark(j.state, tip[0], tip[1], j.state === 'hold' ? 5.5 : 6));
    return { o, tip, real };
  }

  /* ---------- section 2: page 34, the wedge with sliders; the 3D cone reads the same state ---------- */
  function wedgeFigure(root) {
    const st = { grip: 1.1, mass: P.mass, dir: 0, mu: P.mu, pyr: false };
    const holder = root.querySelector('[data-role=wedge]'), status = root.querySelector('.status'), dl = root.querySelector('.readout');
    const runs = buttonsOf(root, 'grip'), pyrBtn = root.querySelector('[data-toggle=pyr]'), pyrLegend = root.querySelector('[data-legend=pyr]');
    const setGrip = slider('wed-n', (x) => `${fx(x, 2)} N`, (x) => { st.grip = x; update(); });
    const setMass = slider('wed-m', (x) => `${fx(x, 2)} kg → ${fx(x * P.g / 2, 3)} N`, (x) => { st.mass = x; update(); });
    const setDir = slider('wed-d', (x) => `${fx(x, 0)}°`, (x) => { st.dir = x; stopTurn(); update(); });
    const setMu = slider('wed-mu', (x) => fx(x, 2), (x) => { st.mu = x; update(); });
    const M = { l: 58, r: 14, t: 14, b: 44 }, NMAX = 3.5, TLO = -1.0, THI = 2.4;
    let f = null;
    const need = () => st.mass * P.g / 2;
    const surf = surface(holder, (W) => { const k = (W - M.l - M.r) / NMAX; return M.t + M.b + k * (THI - TLO); }, (svg, W, H) => {
      f = forceFrame(W, H, NMAX, TLO, THI, M);
      const t = need(), j = G.judge(st.grip, t, st.mu);
      svg.append(el('rect', { x: n1(f.X(0) - 16), y: n1(f.top), width: 16, height: n1(f.bottom - f.top), class: 'pad-body' }));
      drawForceAxes(svg, f, { step: 0.5, sparse: W < 420, finger: true });
      drawWedge(svg, f, st.mu, 'cone');
      const share = G.pyramidShare(st.dir);
      if (st.pyr) drawWedge(svg, f, st.mu * share, null, 'pyr-edge');
      // the height the weight asks for: the tip of the arrow slides along this line when the grip changes
      svg.append(el('line', { x1: n1(f.X(0)), y1: n1(f.Y(t)), x2: n1(f.right), y2: n1(f.Y(t)), class: 'ref' }));
      const classic = Math.abs(st.mass - P.mass) < 1e-9;
      if (classic) for (const a of DATA.arrows) svg.append(el('circle', { cx: n1(f.X(a.normal)), cy: n1(f.Y(a.tangential)), r: 4, class: 'run-pt' }));
      const nMin = t / st.mu;
      if (nMin <= NMAX - 0.02) svg.append(stateMark('edge', f.X(nMin), f.Y(t), 4.6));
      const q = drawForce(svg, f, st.grip, t, j);
      const a1 = -Math.atan2(t, st.grip), r = Math.min(38, Math.max(24, (q.tip[0] - q.o[0]) * 0.5));
      svg.append(el('path', { d: arcPath(q.o[0], q.o[1], r, 0, a1), class: 'arc' }));
      const lab = labeler(svg, W, H);
      lab.keepLine(q.o[0], q.o[1], q.tip[0], q.tip[1], 5);
      if (j.state === 'slip') lab.keepLine(q.o[0], q.o[1], q.real[0], q.real[1], 5);
      lab.keepBox(f.X(0) + 4, f.top, 158, 18);                                  // the name of the upright axis
      keepAxes(lab, f, true);
      if (classic) for (const a of DATA.arrows) lab.keep(f.X(a.normal), f.Y(a.tangential), 5);
      lab.put(`${fx(j.tilt, 1)}°`, q.o[0] + (r + 5) * Math.cos(a1 / 2), q.o[1] + (r + 5) * Math.sin(a1 / 2), 'r,br', 1, 'num strong');
      if (nMin <= NMAX - 0.02) {
        lab.keep(f.X(nMin), f.Y(t), 6);
        lab.put(`최소 ${fx(nMin, 3)} N`, f.X(nMin), f.Y(t), 'tl,t,tr,bl,b', 8, null);
      }
      if (classic) for (const a of DATA.arrows) if (Math.abs(a.grip - st.grip) > 0.2) lab.put(`${fx(a.grip, 1)} N`, f.X(a.normal), f.Y(a.tangential), 'b,t,br,tr', 7, 'num t2', true);
      lab.put(`상자 무게의 절반 ${fx(t, 3)} N`, f.right, f.Y(t), 'bl,tl', 5, 't2');
      if (j.state === 'slip') lab.put(`${fx(j.lack, 3)} N 모자람`, q.tip[0], (q.tip[1] + q.real[1]) / 2, 'r,tr,br,bl,tl,b,t', 10, null);
      svg.append(el('text', { x: n1(f.X(0) + 5), y: n1(f.top + 13), class: 't2' }, '접선력: 마찰이 버티는 힘(N)'));
      lab.put(st.mu >= 0.35 ? '원뿔 안: 버틸 수 있는 곳' : '원뿔', f.X(NMAX * 0.74), f.Y(Math.min(-0.42, -0.3 * st.mu)) - 13, 'b,bl,br', 0, null, true);
    });
    dragOn(holder, () => surf, (x) => { st.grip = clamp(Math.round((x - f.X(0)) / f.k / 0.05) * 0.05, 0.5, NMAX); st.grip = Math.round(st.grip * 100) / 100; update(); });
    for (const b of runs) b.addEventListener('click', () => { Object.assign(st, { grip: Number(b.dataset.grip), mass: P.mass, mu: P.mu, dir: 0 }); stopTurn(); update(); });
    pyrBtn.addEventListener('click', () => { st.pyr = !st.pyr; update(); });

    // one turn of the pull round the pressing direction: the wedge sweeps out the cone
    let turn = null;
    function stopTurn() { if (turn) { cancelAnimationFrame(turn.id); turn = null; } }
    API.turnWedge = () => {
      if (reduced()) { stopTurn(); st.dir = (Math.round(st.dir / 45) * 45 + 45) % 360; update(); return; }
      if (turn) { stopTurn(); update(); return; }
      const from = st.dir, t0 = performance.now(), MS = 6000;
      const step = (now) => {
        const s = clamp((now - t0) / MS, 0, 1);
        st.dir = Math.round(from + 360 * s) % 360;
        if (s >= 1) turn = null; else turn = { id: requestAnimationFrame(step) };
        update();
      };
      turn = { id: requestAnimationFrame(step) };
      update();
    };
    const listeners = new Set();
    let snap = null;
    API.cone = { get: () => snap, subscribe: (fn) => { listeners.add(fn); return () => listeners.delete(fn); } };
    function update() {
      setGrip(st.grip); setMass(st.mass); setDir(st.dir); setMu(st.mu);
      const t = need(), j = G.judge(st.grip, t, st.mu), share = G.pyramidShare(st.dir);
      const classic = Math.abs(st.mass - P.mass) < 1e-9 && st.mu === P.mu;
      pressGroup(runs, (b) => classic && Number(b.dataset.grip) === st.grip);
      pyrBtn.setAttribute('aria-pressed', String(st.pyr));
      if (pyrLegend) pyrLegend.hidden = !st.pyr;
      surf.redraw();
      const rows = [
        [j.state === 'slip' ? '필요한 접선력 ÷ 수직력' : '접선력 ÷ 수직력', `${fx(t, 3)} ÷ ${fx(st.grip, 3)} = ${fx(j.ratio, 3)}`],
        [j.state === 'slip' ? '필요한 힘이 기운 각' : '화살표가 기운 각', `arctan ${fx(j.ratio, 3)} = ${fx(j.tilt, 1)}°`],
        ['원뿔의 반각', `arctan ${fx(st.mu, 2)} = ${fx(j.half, 1)}°`],
        ['마찰의 한계 μN', `${fx(st.mu, 2)} × ${fx(st.grip, 3)} = ${fx(j.limit, 3)} N`],
      ];
      if (st.pyr) {
        const lim = st.mu * st.grip * share;
        rows.push(['각뿔의 한계', `이 방향에서 ${fx(share, 3)} × μN = ${fx(lim, 3)} N, ${t <= lim ? '버팀' : '놓침'}`]);
      }
      readout(dl, rows);
      const grip = `쥐는 힘 ${fx(st.grip, 2)} N`;
      setStatus(status, j.state, j.state === 'slip'
        ? `미끄러짐: ${grip}이면 마찰은 ${fx(j.limit, 3)} N까지만 버팁니다. 필요한 ${fx(t, 3)} N에 ${fx(j.lack, 3)} N 모자랍니다. 필요한 화살표가 원뿔 밖에 있습니다.`
        : j.state === 'edge' ? `가장자리: ${grip}이면 필요한 접선력 ${fx(t, 3)} N이 마찰의 한계와 거의 같습니다. 막 미끄러지려는 끝입니다.`
          : `버팀: ${grip}이면 마찰은 ${fx(j.limit, 3)} N까지 버틸 수 있습니다. 필요한 것은 ${fx(t, 3)} N뿐이라 화살표가 원뿔 안에 있습니다.`);
      snap = { n: st.grip, t, dir: st.dir, mu: st.mu, state: j.state, actual: j.actual, limit: j.limit, lack: j.lack, tilt: j.tilt, half: j.half, pyr: st.pyr, share, turning: Boolean(turn), nMax: NMAX };
      listeners.forEach((fn) => fn());
      API.figs.wedge = { state: Object.assign({}, st), judge: j, need: t, share };
    }
    update();
  }

  /* ---------- section 3: a box on a slope ---------- */
  function slopeFigure(root) {
    const st = { deg: 20, mu: 0.5 };
    const holder = root.querySelector('[data-role=slope]'), status = root.querySelector('.status'), dl = root.querySelector('.readout');
    const setDeg = slider('slo-d', (x) => `${fx(x, 0)}°`, (x) => { st.deg = x; update(); });
    const setMu = slider('slo-mu', (x) => fx(x, 2), (x) => { st.mu = x; update(); });
    const jumps = buttonsOf(root, 'jump');
    const surf = surface(holder, (W) => clamp(W * 0.86, 318, 400), (svg, W, H) => {
      const th = rad(st.deg), s = G.slope(st.deg, st.mu), lean = rad(s.half);
      const d = [Math.cos(th), Math.sin(th)], n = [Math.sin(th), -Math.cos(th)];         // down the slope and out of it (screen, y down)
      const M = [W * 0.47, H * 0.6], half = Math.min(W * 0.44, 230), bottom = H - 8;
      const on = (a, b) => [M[0] + d[0] * a + n[0] * b, M[1] + d[1] * a + n[1] * b];
      const lo = on(Math.min(half, (bottom - 16 - M[1]) / Math.max(d[1], 1e-6)), 0), hi = on(-Math.min(half, (M[1] - 10) / Math.max(d[1], 1e-6)), 0);
      svg.append(el('polygon', { points: [hi, lo, [lo[0], bottom], [hi[0], bottom]].map((p) => `${n1(p[0])},${n1(p[1])}`).join(' '), class: 'ground' }));
      // the box, its centre, and the point below the centre where the slope carries it
      const bw = 40, bh = 25, corner = [on(-bw, 0), on(bw, 0), on(bw, 2 * bh), on(-bw, 2 * bh)], centre = on(0, bh);
      const C = on(bh * Math.tan(th), 0), L = clamp(H * 0.34, 100, 132);
      // the cone stands on the slope and tilts with it
      const cd = L * 1.12, r1 = [C[0] + cd * (Math.cos(lean) * n[0] - Math.sin(lean) * d[0]) / Math.cos(lean), C[1] + cd * (Math.cos(lean) * n[1] - Math.sin(lean) * d[1]) / Math.cos(lean)];
      const r2 = [C[0] + cd * (n[0] + st.mu * d[0]), C[1] + cd * (n[1] + st.mu * d[1])];
      svg.append(el('polygon', { points: corner.map((p) => `${n1(p[0])},${n1(p[1])}`).join(' '), class: 'box-body' }));
      svg.append(el('polygon', { points: [C, r1, r2].map((p) => `${n1(p[0])},${n1(p[1])}`).join(' '), class: 'cone' }),
        el('polyline', { points: [r1, C, r2].map((p) => `${n1(p[0])},${n1(p[1])}`).join(' '), class: 'cone-edge' }),
        el('line', { x1: n1(C[0]), y1: n1(C[1]), x2: n1(C[0] + n[0] * cd * 1.12), y2: n1(C[1] + n[1] * cd * 1.12), class: 'mid' }));
      // weight and its two parts from the centre
      svg.append(arrow(centre[0], centre[1], centre[0] - n[0] * L * s.n, centre[1] - n[1] * L * s.n, 'nrm part'),
        arrow(centre[0], centre[1], centre[0] + d[0] * L * s.t, centre[1] + d[1] * L * s.t, 'tan part'),
        arrow(centre[0], centre[1], centre[0], centre[1] + L, 'weight'));
      // what the slope gives back: straight up when it holds, on the edge of the cone when it does not
      const need = [C[0], C[1] - L], out = s.state === 'slip';
      const real = [C[0] + L * (s.n * n[0] - s.actual * d[0]), C[1] + L * (s.n * n[1] - s.actual * d[1])];
      if (out) svg.append(arrow(C[0], C[1], need[0], need[1], 'need'), arrow(C[0], C[1], real[0], real[1], 'force'), stateMark('slip', need[0], need[1], 5.5));
      else svg.append(arrow(C[0], C[1], need[0], need[1], 'force'), stateMark(s.state, need[0], need[1], 5.5));
      if (out) { const p = on(bw + 7, bh * 1.75), len2 = Math.max(16, L * s.lack); svg.append(arrow(p[0], p[1], p[0] + d[0] * len2, p[1] + d[1] * len2, 'left')); }
      // the same angle twice: at the foot of the slope and between the normal and the vertical
      if (st.deg >= 5) {
        svg.append(el('line', { x1: n1(lo[0]), y1: n1(lo[1]), x2: n1(lo[0] - 86), y2: n1(lo[1]), class: 'tie' }),
          el('path', { d: arcPath(lo[0], lo[1], 62, Math.PI, Math.PI + th), class: 'arc' }),
          el('path', { d: arcPath(C[0], C[1], L * 0.66, -Math.PI / 2, -Math.PI / 2 + th), class: 'arc' }));
      }
      svg.append(el('circle', { cx: n1(C[0]), cy: n1(C[1]), r: 5, class: 'touch' }));
      const lab = labeler(svg, W, H);
      lab.keepLine(C[0], C[1], need[0], need[1], 4); lab.keepLine(centre[0], centre[1], centre[0], centre[1] + L, 4);
      for (const e of [r1, r2]) lab.keepLine(C[0] + (e[0] - C[0]) * 0.3, C[1] + (e[1] - C[1]) * 0.3, e[0], e[1], 1);
      if (out) lab.keepLine(C[0], C[1], real[0], real[1], 4);
      if (st.deg >= 5) {
        const a = Math.PI + th / 2, b = -Math.PI / 2 + th / 2;
        lab.put(`${st.deg}°`, lo[0] + 66 * Math.cos(a), lo[1] + 66 * Math.sin(a), 'l,t', 2, 'num strong');
        lab.put(`${st.deg}°`, C[0] + (L * 0.66 + 4) * Math.cos(b), C[1] + (L * 0.66 + 4) * Math.sin(b), 't,tr,r', 1, 'num strong', true);
      }
      lab.put(out ? '버티는 데 필요한 힘' : '비탈이 상자를 받치는 힘', need[0], need[1], out ? 'tr,r,t,tl' : 'l,t,tl,tr,r', 9, 'strong');
      if (out) lab.put('실제 힘(가장자리)', real[0], real[1], 'l,tl,bl', 7, null);
      lab.put('무게', centre[0], centre[1] + L, 'b,l,r', 3, null);
      lab.put('누르는 몫', centre[0] - n[0] * L * s.n, centre[1] - n[1] * L * s.n, 'bl,l,b', 3, null, true);
      if (st.deg >= 8) lab.put('미끄러뜨리는 몫', centre[0] + d[0] * L * s.t, centre[1] + d[1] * L * s.t, 'r,tr,br', 6, null, true);
      lab.put(`원뿔 반각 ${fx(s.half, 1)}°`, r1[0], r1[1], 'tl,t,l', 3, 't2', true);
      if (out) { const len2 = bw + 7 + Math.max(16, L * s.lack), e = on(len2, bh * 1.75); lab.put('남는 힘', e[0], e[1], 'r,tr,t', 5, null, true); }
    });
    for (const b of jumps) b.addEventListener('click', () => { const h = G.halfAngle(st.mu); st.deg = b.dataset.jump === 'below' ? Math.ceil(h - 1e-9) - 1 : Math.floor(h + 1e-9) + 1; if (G.slope(st.deg, st.mu).state === 'edge') st.deg += b.dataset.jump === 'below' ? -1 : 1; update(); });
    const listeners = new Set();
    let snap = null;
    API.slope = { get: () => snap, subscribe: (fn) => { listeners.add(fn); return () => listeners.delete(fn); } };
    function update() {
      setDeg(st.deg); setMu(st.mu);
      surf.redraw();
      const s = G.slope(st.deg, st.mu);
      readout(dl, [
        ['미끄러뜨리는 몫 ÷ 누르는 몫', `tan ${st.deg}° = ${fx(s.ratio, 3)}`],
        ['원뿔의 반각', `arctan ${fx(st.mu, 2)} = ${fx(s.half, 1)}°`],
        ['미끄러지는 가속도', `${fx(s.accel, 2)} m/s²`],
      ]);
      setStatus(status, s.state, s.state === 'hold'
        ? `버팀: 비탈이 ${st.deg}° 기울었으므로, 똑바로 위로 받치는 힘은 비탈면에 수직인 방향에서 ${st.deg}° 기울어 있습니다. ${fx(s.half, 1)}° 원뿔 안이라 상자가 멈춰 있습니다.`
        : s.state === 'edge' ? `가장자리: 비탈이 기운 각이 원뿔의 반각 ${fx(s.half, 1)}°와 거의 같습니다. 막 미끄러지려는 끝입니다.`
          : `미끄러짐: 상자를 받치려면 ${st.deg}° 기운 힘이 필요한데 마찰은 ${fx(s.half, 1)}°까지만 버팁니다. 상자가 미끄러져 내려갑니다.`);
      snap = { deg: st.deg, mu: st.mu, state: s.state, half: s.half, accel: s.accel, scene: DATA.scene };
      listeners.forEach((fn) => fn());
      API.figs.slope = { state: Object.assign({}, st), slope: s };
    }
    update();
  }

  /* ---------- MuJoCo 3.17.0 for the browser: the engine files of the site's lab kit, loaded only on request ----------
     ../lab/mujoco.js is an ES module whose binding layer makes functions from text (new Function). A viewer may forbid
     that, so the module is run as a classic script in which those functions come from inline scripts when they have to
     (the way of robotics/lab/engine.js). */
  const LAB = '../lab/';
  let mujocoPromise = null;
  function loadMujoco(progress) {
    if (!mujocoPromise) {
      mujocoPromise = (async () => {
        if (typeof WebAssembly !== 'object') throw new Error('no WebAssembly');
        let canEval = false, seq = 0;
        try { canEval = Function('return 7')() === 7; } catch (err) { canEval = false; }
        const inline = (code) => { const s = document.createElement('script'); s.textContent = code; document.head.append(s); s.remove(); };
        const make = function (...args) {                          // called with `new` like Function itself
          if (canEval) { try { return Function(...args); } catch (err) { canEval = false; } }
          const body = args.length ? String(args.pop()) : '', key = `__coneFn${++seq}`;
          inline(`window.${key} = function (${args.join(',')}\n) {\n${body}\n};`);
          const fn = window[key];
          delete window[key];
          if (typeof fn !== 'function') throw new Error('no dynamic code');
          return fn;
        };
        const url = (name) => new URL(LAB + name, document.baseURI).href;
        const get = async (name, kind) => { const r = await fetch(url(name)); if (!r.ok) throw new Error(`${name}: HTTP ${r.status}`); return r[kind](); };
        const [glue, wasm] = await Promise.all([get('mujoco.js', 'text'), get('mujoco.wasm', 'arrayBuffer')]);
        progress('MuJoCo를 준비하고 있습니다.');
        const count = (re) => (glue.match(re) || []).length;
        if (count(/import\.meta\.url/g) !== 4 || count(/export default loadMujoco;/g) !== 1 || count(/new Function\(/g) !== 2) throw new Error('unknown engine file');
        const body = glue.replace(/import\.meta\.url/g, '__metaUrl').replace('export default loadMujoco;', '').replace(/new Function\(/g, 'new __makeFunction(');
        inline(`window.__coneMujoco = function (__metaUrl, __makeFunction) {\n"use strict";\n${body}\nreturn loadMujoco;\n};`);
        const factory = window.__coneMujoco;
        delete window.__coneMujoco;
        if (typeof factory !== 'function') throw new Error('no dynamic code');
        const quiet = () => {};
        return factory(url('mujoco.js'), make)({ wasmBinary: new Uint8Array(wasm), print: quiet, printErr: quiet });
      })();
      mujocoPromise.catch(() => { mujocoPromise = null; });
    }
    return mujocoPromise;
  }
  API.loadMujoco = loadMujoco;

  /* ---------- section 4: the class bench, recorded runs and runs in the browser ---------- */
  function benchFigure(root) {
    const R = DATA.replay, last = R.n - 1, SEEN = G.SEEN;
    const st = { grip: 1.1, key: 'ell10', k: last, playing: false, live: null };       // live: a run made in this browser
    const status = root.querySelector('.status'), dl = root.querySelector('.readout'), sourceLine = root.querySelector('[data-role=source]');
    const grips = buttonsOf(root, 'grip'), keys = buttonsOf(root, 'key'), play = root.querySelector('[data-step=play]'), first = root.querySelector('[data-step=first]');
    const setK = slider('ben-t', (k) => `${fx(k * R.dt, 2)}초`, (k) => { stop(); st.k = k; update(); });
    const run = () => (st.live ? st.live.run : R.runs[`${st.key}/${gk(st.grip)}`]);
    const setup = () => (st.live ? st.live.v : { grip: st.grip, mass: P.mass, pad: P.pad_mu, cone: st.key.slice(0, 3) === 'ell' ? 'elliptic' : 'pyramidal', impratio: st.key.slice(3) === '10' ? 10 : 1 });
    const muOf = (v) => Math.max(v.pad, P.box_mu);                                     // MuJoCo's default: the larger of the two
    const phase = (k) => { const t = k * R.dt; return t < 0.5 - 1e-9 ? '쥐는 중' : t < 1.5 - 1e-9 ? '들어 올리는 중' : '들고 기다리는 중'; };

    // the bench from the front: y across, z up (metres), as on deck page 27
    const view = surface(root.querySelector('[data-role=bench]'), (W) => clamp(W * 0.98, 300, 400), (svg, W, H) => {
      const r = run(), v = setup(), k = Math.min(W / 0.18, H / 0.176);
      const X = (y) => W / 2 + y * k, Y = (z) => H - 12 - (z + 0.031) * k;              // z = 0 is the box's centre before the lift
      const lift = r.lift[st.k], q = r.width[st.k] / 2, boxZ = lift - (r.slip[st.k] + r.gap0) / 1000, tableZ = -0.025;
      svg.append(el('rect', { x: 0, y: n1(Y(tableZ)), width: W, height: n1(H - Y(tableZ)), class: 'table' }));
      svg.append(el('line', { x1: n1(X(0)), y1: 0, x2: n1(X(0)), y2: n1(Y(lift + 0.06)), class: 'rail' }));
      svg.append(el('rect', { x: n1(X(-0.05)), y: n1(Y(lift + 0.06)), width: n1(0.1 * k), height: n1(0.02 * k), class: 'pad-body' }));
      svg.append(el('rect', { x: n1(X(-0.025)), y: n1(Y(boxZ + 0.025)), width: n1(0.05 * k), height: n1(0.05 * k), class: 'box-body' }),
        el('line', { x1: n1(X(-0.025)), y1: n1(Y(boxZ)), x2: n1(X(0.025)), y2: n1(Y(boxZ)), class: 'box-mark' }));
      for (const side of [-1, 1]) {
        const x = side < 0 ? X(-q - 0.012) : X(q);
        svg.append(el('rect', { x: n1(x), y: n1(Y(lift + 0.04)), width: n1(0.012 * k), height: n1(0.06 * k), class: 'pad-body' }),
          el('line', { x1: n1(x), y1: n1(Y(lift)), x2: n1(x + 0.012 * k), y2: n1(Y(lift)), class: 'pad-mark' }));
      }
      // forces on the box, one newton = 34 px for the class's 0.2 kg, less for heavier trials: the weight's arrow ends inside the
      // picture also when the box stands on the table
      const n = r.n[st.k], t = r.t[st.k], kF = Math.min(34, 100 / Math.max(...r.n), (0.031 * k + 10) / (v.mass * P.g));
      const zc = clamp((Math.max(lift - 0.02, boxZ - 0.025) + Math.min(lift + 0.04, boxZ + 0.025)) / 2, boxZ - 0.02, boxZ + 0.02);
      if (n > 0.02) for (const side of [-1, 1]) {
        svg.append(arrow(X(side * 0.025) + side * n * kF, Y(zc), X(side * 0.025), Y(zc), 'nrm'),
          arrow(X(side * 0.025) - side * 9, Y(zc), X(side * 0.025) - side * 9, Y(zc) - t * kF, 'tan'));
      }
      svg.append(arrow(X(0), Y(boxZ), X(0), Y(boxZ) + v.mass * P.g * kF, 'weight'));
      const lab = labeler(svg, W, H);
      for (const side of [-1, 1]) lab.keepBox(Math.min(X(side * 0.025), X(side * 0.025) + side * n * kF), Y(zc) - 7, n * kF, 14);
      lab.keepBox(X(-0.025), Y(boxZ + 0.025), 0.05 * k, 0.05 * k);
      lab.keepBox(8, H - 23, 26, 18); lab.keepBox(8, 4, 88, 18);                          // the two fixed names below
      if (n > 0.02) lab.put(`누르는 힘 ${fx(n, 2)} N`, X(-0.025) - n * kF / 2, Y(zc), 'b,t,bl', 9, null);
      if (Math.abs(t) > 0.05) lab.put(`마찰 ${fx(t, 2)} N`, X(0.025) + 6, Y(zc) - Math.max(16, t * kF), 'tr,r,t', 4, null);
      lab.put(`무게 ${fx(v.mass * P.g, 2)} N`, X(0), Y(boxZ) + v.mass * P.g * kF, 'r,l,b', 7, null);
      const slip = r.slip[st.k];
      if (slip > SEEN) {                                                                // the marks of box and pads no longer meet
        const x = X(-0.025) + 0.25 * 0.05 * k;
        const low = Y(boxZ), high = Y(Math.min(lift, boxZ + 0.07));
        svg.append(el('line', { x1: n1(x), y1: n1(low), x2: n1(x), y2: n1(high), class: 'lack' }));
        if (slip > 6) svg.append(el('text', { x: n1(x + 6), y: n1((low + high) / 2 + 4), class: 'in-box num' }, `${fx(slip, 1)}`));
      }
      svg.append(el('text', { x: 8, y: n1(H - 9), class: 't2 on-box' }, '탁자'));
      svg.append(el('text', { x: 8, y: 18, class: 't2' }, '앞에서 본 시험대'));
    });
    // the left finger's force in the plane of page 34
    const wedge = surface(root.querySelector('[data-role=wedge]'), (W) => clamp(W * 0.62, 210, 280), (svg, W, H) => {
      const r = run(), v = setup(), mu = muOf(v), m = { l: 40, r: 12, t: 12, b: 42 };
      const need = 1.25 * Math.max(1.2, v.mass * P.g / 2, ...r.t), nMax = Math.max(3.5, 1.12 * Math.max(...r.n));
      const f = fitFrame(W, H, nMax, need, 0.09, m);
      drawForceAxes(svg, f, { step: niceStep(f.nMax, 7), sparse: W < 380 });
      drawWedge(svg, f, mu, 'cone');
      const half = v.mass * P.g / 2;
      svg.append(el('line', { x1: n1(f.X(0)), y1: n1(f.Y(half)), x2: n1(f.right), y2: n1(f.Y(half)), class: 'ref' }));
      const pts = [];
      for (let i = 0; i <= st.k; i++) pts.push(`${n1(f.X(r.n[i]))},${n1(f.Y(r.t[i]))}`);
      svg.append(el('polyline', { points: pts.join(' '), class: 'trail' }));
      const n = r.n[st.k], t = Math.max(0, r.t[st.k]), lab = labeler(svg, W, H);
      keepAxes(lab, f); lab.keepBox(f.X(0) + 4, f.top - 1, 60, 18);
      if (n > 0.02) {
        const j = G.judge(n, t, mu), state = j.state === 'slip' ? 'edge' : j.state;     // a contact force never leaves the cone
        svg.append(arrow(f.X(0), f.Y(0), f.X(n), f.Y(t), 'force'), stateMark(state, f.X(n), f.Y(t), 5.5));
        lab.keepLine(f.X(0), f.Y(0), f.X(n), f.Y(t), 5);
        lab.put(`${fx(j.tilt, 1)}°`, f.X(n), f.Y(t), 'tr,r,br,t', 7, 'num strong');
      }
      lab.put(`무게의 절반 ${fx(half, 3)} N`, f.right, f.Y(half), 'tl,bl', 4, 't2', true);
      svg.append(el('text', { x: n1(f.X(0) + 5), y: n1(f.top + 12), class: 't2' }, '접선력(N)'));
    });

    let timer = null;
    function stop() { if (timer) { clearInterval(timer); timer = null; } st.playing = false; }
    function start(from) {
      stop();
      if (reduced()) { st.k = last; update(); return; }
      st.k = from; st.playing = true;
      timer = setInterval(() => { if (st.k >= last) { stop(); update(); return; } st.k = Math.min(last, st.k + 1); update(); }, 40);   // half speed
      update();
    }
    play.addEventListener('click', () => { if (st.playing) { stop(); update(); } else start(st.k >= last ? 0 : st.k); });
    first.addEventListener('click', () => { stop(); st.k = 0; update(); });
    for (const b of grips) b.addEventListener('click', () => { st.live = null; st.grip = Number(b.dataset.grip); start(0); });
    for (const b of keys) b.addEventListener('click', () => { st.live = null; st.key = b.dataset.key; start(0); });

    function update() {
      const r = run(), v = setup(), mu = muOf(v), k = st.k, n = r.n[k], t = r.t[k], half = v.mass * P.g / 2;
      setK(k);
      pressGroup(grips, (b) => !st.live && Number(b.dataset.grip) === st.grip);
      pressGroup(keys, (b) => !st.live && b.dataset.key === st.key);
      play.textContent = st.playing ? '멈춤' : '재생';
      view.redraw(); wedge.redraw();
      const j = n > 0.02 ? G.judge(n, Math.max(0, t), mu) : null, out = G.outcome(r, mu);
      readout(dl, [
        ['시각', `${fx(k * R.dt, 2)}초, ${phase(k)}`],
        ['왼쪽 손가락', n > 0.02 ? `수직력 ${fx(n, 3)} N, 접선력 ${fx(t, 3)} N` : r.n.slice(0, k).some((x) => x > 0.02) ? '지금은 닿지 않음' : '아직 닿지 않음'],
        ['접선력 ÷ 수직력', j ? `${fx(Math.abs(t) / n, 3)} (μ = ${fx(mu, 2)})` : '없음'],        // while the pads close, t is a little below 0
        ['미끄러진 거리', `${fx(Math.max(0, r.slip[k]), 1)} mm${r.slip[k] > SEEN ? '(붉은 점선)' : ''}`],
      ]);
      const what = `쥐는 힘 ${fx(v.grip, 2)} N(식이 말하는 최소 ${fx(half / mu, 3)} N의 ${fx(v.grip * mu / half, 2)}배)`;
      const end = r.end;
      const state = { stay: 'slip', lost: 'slip', slid: 'edge', held: 'hold' }[out.kind];
      // why the box is not up: too little force, soft contact although the force lies inside the cone, or the start of the lift
      const why = v.grip * mu < half ? (out.kind === 'stay' && out.edge ? ' 미끄러지는 동안 손가락이 떨리며 닿았다 떨어졌다 하는데, 닿을 때마다 화살표 끝은 쐐기의 가장자리에 있습니다.' : ' 쥐는 힘이 모자랍니다.')
        : out.share !== null && out.share < 0.98 ? ' 그동안 화살표 끝은 쐐기 안에 있었으므로 힘은 모자라지 않았습니다. 이 설정에서는 접촉이 부드러워서 상자가 빠르게 흘러내립니다. 5절에서 보는 흐름입니다.'
          : ' 식의 최소는 가만히 들고 있을 때의 값이라, 들어 올리기 시작할 때는 조금 더 필요합니다.';
      setStatus(status, state, out.kind === 'stay' ? `못 듦: ${what}. 손가락만 올라가고 상자는 탁자에 남습니다. 미끄러진 거리는 ${fx(end, 1)} mm, 들어 올린 높이 전부입니다.${why}`
        : out.kind === 'lost' ? `들었다가 놓침: ${what}. 상자가 ${fx(out.top, 0)} mm까지 들렸다가 손가락 사이에서 아래로 빠졌습니다.${why}`
          : out.kind === 'slid' ? `미끄러지며 들림: ${what}. 상자가 손가락 안에서 ${fx(end, 1)} mm 미끄러졌습니다.`
            : `붙잡음: ${what}. 들어 올린 뒤까지 ${fx(end, 1)} mm만 움직였습니다.`);
      sourceLine.textContent = st.live ? `지금 보이는 것: 방금 이 브라우저에서 돌린 MuJoCo 3.17.0의 결과입니다(상자 ${fx(v.mass, 2)} kg, 패드 마찰 ${fx(v.pad, 2)}, ${v.cone === 'elliptic' ? '타원 원뿔' : '각뿔'}, impratio ${v.impratio}).`
        : `지금 보이는 것: 수업 코드를 Python의 MuJoCo ${DATA.mujoco}로 돌린 기록입니다(${v.cone === 'elliptic' ? '타원 원뿔, impratio 10' : '기본 설정: 각뿔, impratio 1'}).`;
      API.figs.bench = { state: { grip: st.grip, key: st.key, k, playing: st.playing, live: Boolean(st.live) }, n, t, slip: r.slip[k], end, status: state, outcome: out };
    }

    /* the reader's own runs */
    const liveBox = root.querySelector('details.live'), begin = root.querySelector('[data-live=begin]'), panel = root.querySelector('[data-role=live-panel]');
    const note = root.querySelector('[data-role=live-note]'), go = root.querySelector('[data-live=go]'), reset = root.querySelector('[data-live=reset]');
    const cones = buttonsOf(root, 'cone'), imps = buttonsOf(root, 'imp');
    const v0 = { grip: 1.1, mass: P.mass, pad: P.pad_mu, cone: 'elliptic', impratio: 10 }, v = Object.assign({}, v0);
    let engine = null;
    const setters = {
      grip: slider('liv-n', (x) => `${fx(x, 2)} N`, (x) => { v.grip = x; showLive(); }),
      mass: slider('liv-m', (x) => `${fx(x, 2)} kg`, (x) => { v.mass = x; showLive(); }),
      pad: slider('liv-mu', (x) => fx(x, 2), (x) => { v.pad = x; showLive(); }),
    };
    function showLive() {
      for (const key of ['grip', 'mass', 'pad']) setters[key](v[key]);
      pressGroup(cones, (b) => b.dataset.cone === v.cone);
      pressGroup(imps, (b) => Number(b.dataset.imp) === v.impratio);
      const mu = muOf(v);
      note.textContent = `이 값이면 식이 말하는 최소 쥐는 힘은 ${fx(G.minForce(v.mass, mu), 3)} N입니다(μ는 패드 ${fx(v.pad, 2)}와 상자 ${fx(P.box_mu, 1)} 가운데 큰 ${fx(mu, 2)}).`;
    }
    for (const b of cones) b.addEventListener('click', () => { v.cone = b.dataset.cone; showLive(); });
    for (const b of imps) b.addEventListener('click', () => { v.impratio = Number(b.dataset.imp); showLive(); });
    reset.addEventListener('click', () => { Object.assign(v, v0); showLive(); });
    begin.addEventListener('click', async () => {
      begin.disabled = true;
      note.textContent = 'MuJoCo 파일을 받고 있습니다.';
      try {
        engine = await loadMujoco((text) => { note.textContent = text; });
        begin.hidden = true; panel.hidden = false;
        showLive();
        go.focus({ preventScroll: true });
      } catch (err) {
        begin.disabled = false;
        note.textContent = 'MuJoCo를 불러오지 못했습니다. 위의 기록된 실행은 그대로 볼 수 있습니다.';
        console.warn('cone live bench:', err);
      }
    });
    go.addEventListener('click', () => {
      if (!engine) return;
      const t0 = performance.now();
      let result;
      try { result = G.benchRun(engine, G.benchXml(DATA.template, v)); } catch (err) { note.textContent = '이 값으로는 계산하지 못했습니다. 다른 값으로 해 보십시오.'; console.warn('cone live bench:', err); return; }
      const ms = performance.now() - t0;
      st.live = { v: Object.assign({}, v), run: result };
      API.lastLive = { v: st.live.v, end: result.end, ms, rows: result.n.length };
      note.textContent = `2초짜리 실험을 ${fx(ms / 1000, 2)}초에 계산했습니다. 미끄러진 거리 ${fx(result.end, 1)} mm. 위 그림이 이 결과를 보여 줍니다.`;
      start(0);
    });
    if (liveBox) showLiveLater();
    function showLiveLater() { for (const key of ['grip', 'mass', 'pad']) setters[key](v[key]); pressGroup(cones, (b) => b.dataset.cone === v.cone); pressGroup(imps, (b) => Number(b.dataset.imp) === v.impratio); }
    update();
  }

  /* ---------- section 5: the pyramid inside the cone, seen along the pressing direction ---------- */
  function limitFigure(root) {
    const D = DATA.limit, st = { deg: 45 };
    const dl = root.querySelector('.readout');
    const setDeg = slider('lim-d', (x) => `${fx(x, 1)}°`, (x) => { st.deg = x; update(); });
    const surf = surface(root.querySelector('[data-role=limit]'), (W) => clamp(W * 0.92, 280, 350), (svg, W, H) => {
      const R = Math.min(W * 0.35, H * 0.37), cx = W * 0.5, cy = H * 0.52;
      const at = (deg, r) => [cx + R * r * Math.sin(rad(deg)), cy - R * r * Math.cos(rad(deg))];       // 0 degrees points up
      svg.append(el('circle', { cx: n1(cx), cy: n1(cy), r: n1(R), class: 'cone' }), el('circle', { cx: n1(cx), cy: n1(cy), r: n1(R), class: 'cone-edge' }));
      const corners = [0, 90, 180, 270].map((a) => at(a, 1).map(n1).join(',')).join(' ');
      svg.append(el('polygon', { points: corners, class: 'pyr-fill' }), el('polygon', { points: corners, class: 'pyr-edge' }));
      svg.append(el('line', { x1: n1(cx), y1: n1(cy - R * 1.16), x2: n1(cx), y2: n1(cy + R * 1.16), class: 'gridline' }), el('line', { x1: n1(cx - R * 1.16), y1: n1(cy), x2: n1(cx + R * 1.16), y2: n1(cy), class: 'gridline' }));
      D.deg.forEach((a, i) => {
        const p = at(a, D.pyramid[i]), c = at(a, D.cone[i]);
        svg.append(el('rect', { x: n1(p[0] - 3.6), y: n1(p[1] - 3.6), width: 7.2, height: 7.2, class: 'd-pyr' }), el('circle', { cx: n1(c[0]), cy: n1(c[1]), r: 4, class: 'd-ell' }));
      });
      const share = G.pyramidShare(st.deg), pe = at(st.deg, share), ce = at(st.deg, 1);
      svg.append(arrow(cx, cy, at(st.deg, 1.18)[0], at(st.deg, 1.18)[1], 'tan'));
      const lab = labeler(svg, W, H);
      lab.keepLine(cx, cy, at(st.deg, 1.18)[0], at(st.deg, 1.18)[1], 5);
      D.deg.forEach((a, i) => { lab.keep(at(a, D.pyramid[i])[0], at(a, D.pyramid[i])[1], 4); lab.keep(at(a, D.cone[i])[0], at(a, D.cone[i])[1], 4); });
      lab.keepBox(cx - 66, cy - R * 1.16 - 19, 132, 18);                                  // the name of the upper side
      lab.put('원뿔 1.00', ce[0], ce[1], 'tr,r,t,br', 9, 'strong');
      lab.put(`각뿔 ${fx(share, 2)}`, pe[0], pe[1], 'l,bl,b,br', 9, 'strong');
      svg.append(el('text', { x: n1(cx), y: n1(cy - R * 1.16 - 5), 'text-anchor': 'middle', class: 't2' }, '위(무게를 버티는 쪽)'), el('text', { x: n1(cx - R * 1.16), y: n1(cy + 16), 'text-anchor': 'start', class: 't2' }, '옆'));
    });
    function update() {
      setDeg(st.deg);
      surf.redraw();
      const share = G.pyramidShare(st.deg), i = D.deg.indexOf(st.deg);
      const rows = [
        ['원뿔이 버티는 한계', '어느 방향이나 1.00 × μN'],
        ['각뿔이 버티는 한계', `이 방향에서 ${fx(share, 3)} × μN`],
      ];
      if (i >= 0) rows.push(['MuJoCo에서 잰 값', `원뿔 ${fx(D.cone[i], 2)}, 각뿔 ${fx(D.pyramid[i], 2)}`]);
      readout(dl, rows);
      API.figs.limit = { state: Object.assign({}, st), share };
    }
    update();
  }

  /* ---------- section 5: the box creeps while it is held still ---------- */
  function creepFigure(root) {
    const D = DATA.creep, KEYS = ['pyr1', 'ell1', 'pyr10', 'ell10'], NAMES = { pyr1: '각뿔, impratio 1(기본)', ell1: '원뿔, impratio 1', pyr10: '각뿔, impratio 10', ell10: '원뿔, impratio 10(수업)' };
    const SHORT = { pyr1: '각뿔, 1', ell1: '원뿔, 1', pyr10: '각뿔, 10', ell10: '원뿔, 10' };       // on a phone, beside the line ends
    const st = { grip: 10, at: null }, holder = root.querySelector('[data-role=creep]'), status = root.querySelector('.status');
    const grips = buttonsOf(root, 'grip'), body = root.querySelector('tbody[data-role=rows]');
    const count = D.runs[`pyr1/${gk(D.grips[0])}`].length, tEnd = (count - 1) * D.dt;
    let f = null;
    const series = (key) => D.runs[`${key}/${gk(st.grip)}`];
    const surf = surface(holder, (W) => clamp(W * 0.52, 260, 330), (svg, W, H) => {
      const m = { l: 40, r: W < 520 ? 58 : 170, t: 16, b: 42 }, yMax = Math.min(40, 1.12 * Math.max(...KEYS.map((k) => Math.max(...series(k)))));
      const X = (t) => m.l + t / tEnd * (W - m.l - m.r), Y = (y) => H - m.b - y / yMax * (H - m.t - m.b);
      f = { X, m, W, H };
      svg.append(el('rect', { x: n1(X(0)), y: m.t, width: n1(X(1) - X(0)), height: n1(H - m.t - m.b), class: 'shade' }));
      const step = niceStep(yMax, 5);
      for (let y = 0; y <= yMax + 1e-9; y += step) svg.append(el('line', { x1: m.l, y1: n1(Y(y)), x2: n1(W - m.r), y2: n1(Y(y)), class: y ? 'gridline' : 'axis' }), el('text', { x: m.l - 6, y: n1(Y(y) + 4), 'text-anchor': 'end', class: 'num t2' }, fx(y, 0)));
      for (let t = 0; t <= tEnd + 1e-9; t += 1) svg.append(el('text', { x: n1(X(t)), y: H - m.b + 16, 'text-anchor': 'middle', class: 'num t2' }, `${fx(t, 0)}`));
      svg.append(el('text', { x: n1(W - m.r), y: H - 7, 'text-anchor': 'end', class: 't2' }, '들기 시작한 뒤 지난 시간(초)'), el('text', { x: m.l + 4, y: m.t + 13, class: 't2' }, '흐른 거리(mm)'), W < 520 ? el('text', { x: n1((X(0) + X(1)) / 2), y: m.t + 33, 'text-anchor': 'middle', class: 't2' }, '들기') : el('text', { x: m.l + 4, y: m.t + 33, class: 't2' }, '들어 올리는 1초'),
        el('text', { x: n1(X(1) + 8), y: m.t + 33, class: 't2' }, W < 520 ? '들고 있음' : '가만히 들고 있는 동안'));
      const lab = labeler(svg, W, H), ends = [];
      svg.append(el('clipPath', { id: 'creep-clip' }, el('rect', { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b })));
      for (const key of KEYS) {
        const s = series(key);
        svg.append(el('polyline', { points: s.map((y, i) => `${n1(X(i * D.dt))},${n1(Y(y))}`).join(' '), class: 's-' + key, 'clip-path': 'url(#creep-clip)' }));
        ends.push([key, s[s.length - 1]]);
      }
      for (const [key, y] of ends) {                                                    // a name at the end of every line, or where it leaves the plot
        const name = (W < 520 ? SHORT : NAMES)[key], out = series(key).findIndex((v) => v > yMax);
        if (y <= yMax) lab.put(name, X(tEnd), Y(y), 'r,br,tr', W < 520 ? 5 : 8, null);
        else lab.put(name, X(out * D.dt), Y(yMax) + 8, 'r,br,bl', 6, null);
      }
      if (st.at !== null) {
        const i = st.at, x = X(i * D.dt);
        svg.append(el('line', { x1: n1(x), y1: m.t, x2: n1(x), y2: H - m.b, class: 'cross' }));
        for (const key of KEYS) if (series(key)[i] <= yMax) svg.append(el('circle', { cx: n1(x), cy: n1(Y(series(key)[i])), r: 4, class: key.startsWith('pyr') ? 'd-pyr' : 'd-ell' }));
      }
    });
    const pointAt = (e) => { const [x] = svgPos(surf.svg, e); return clamp(Math.round((x - f.m.l) / (f.W - f.m.l - f.m.r) * tEnd / D.dt), 0, count - 1); };
    holder.addEventListener('pointermove', (e) => { st.at = pointAt(e); update(); });
    holder.addEventListener('pointerdown', (e) => { st.at = pointAt(e); update(); });
    holder.addEventListener('pointerleave', () => { st.at = null; update(); });
    holder.addEventListener('keydown', (e) => {
      const step = { ArrowLeft: -2, ArrowRight: 2, Home: -1e3, End: 1e3 }[e.key];
      if (step === undefined) return;
      e.preventDefault();
      st.at = clamp((st.at === null ? 30 : st.at) + step, 0, count - 1);
      update();
    });
    for (const b of grips) b.addEventListener('click', () => { st.grip = Number(b.dataset.grip); st.at = null; update(); });
    function update() {
      pressGroup(grips, (b) => Number(b.dataset.grip) === st.grip);
      surf.redraw();
      const i = st.at === null ? 30 : st.at, t = i * D.dt;
      body.replaceChildren(...KEYS.map((key) => {
        const rate = D.rate[`${key}/${gk(st.grip)}`];
        return ht('tr', null, ht('td', null, NAMES[key]), ht('td', { class: 'n' }, `${fx(Math.max(0, series(key)[i]), 1)} mm`), ht('td', { class: 'n' }, rate === undefined ? '떨어짐' : `${fx(rate, 2)} mm/s`));
      }));
      root.querySelector('[data-role=when]').textContent = `${fx(t, 2)}초까지`;
      const tilt = G.tilt(st.grip, P.mass * P.g / 2), slow = D.rate[`pyr1/${gk(st.grip)}`];
      setStatus(status, null, `쥐는 힘 ${fx(st.grip, 1)} N이면 필요한 힘은 ${fx(tilt, 1)}°만 기울어 45° 원뿔 안에 있습니다. 그래도 상자는 ${slow === undefined ? '기본 설정에서 끝내 빠져나갑니다' : `기본 설정에서 1초에 ${fx(slow, 1)} mm씩 계속 내려갑니다`}.`);
      API.figs.creep = { state: Object.assign({}, st), rate: Object.fromEntries(KEYS.map((k) => [k, D.rate[`${k}/${gk(st.grip)}`]])) };
    }
    update();
  }

  /* ---------- section 6: the least grip force as the place where the weight's line meets the cone ---------- */
  function calcFigure(root) {
    const st = { mass: P.mass, mu: P.mu, accel: 0, safe: 2 };
    const holder = root.querySelector('[data-role=calc]'), status = root.querySelector('.status'), dl = root.querySelector('.readout'), examples = buttonsOf(root, 'case');
    const set = {
      mass: slider('cal-m', (x) => `${fx(x, 2)} kg`, (x) => { st.mass = x; update(); }),
      mu: slider('cal-mu', (x) => fx(x, 2), (x) => { st.mu = x; update(); }),
      accel: slider('cal-a', (x) => `${fx(x, 1)} m/s²`, (x) => { st.accel = x; update(); }),
      safe: slider('cal-s', (x) => `${fx(x, 1)}배`, (x) => { st.safe = x; update(); }),
    };
    const caseOf = (b) => { const [mass, mu, accel] = b.dataset.case.split(',').map(Number); return { mass, mu, accel }; };
    const surf = surface(holder, (W) => clamp(W * 0.5, 230, 300), (svg, W, H) => {
      const t = st.mass * (P.g + st.accel) / 2, nMin = t / st.mu, nSafe = nMin * st.safe, m = { l: 48, r: 14, t: 14, b: 44 };
      const f = fitFrame(W, H, Math.max(nSafe * 1.18, nMin * 1.4), t * 1.4, 0.04, m);
      drawForceAxes(svg, f, { step: niceStep(f.nMax, W < 420 ? 5 : 8) });
      drawWedge(svg, f, st.mu, 'cone');
      svg.append(el('line', { x1: n1(f.X(0)), y1: n1(f.Y(t)), x2: n1(f.right), y2: n1(f.Y(t)), class: 'ref' }));
      svg.append(el('line', { x1: n1(f.X(nMin)), y1: n1(f.Y(t)), x2: n1(f.X(nMin)), y2: n1(f.Y(0)), class: 'tie', 'stroke-dasharray': '2 3' }));
      svg.append(arrow(f.X(0), f.Y(0), f.X(nMin), f.Y(t), 'need'));
      if (st.safe > 1.001) svg.append(arrow(f.X(0), f.Y(0), f.X(nSafe), f.Y(t), 'force'), stateMark('hold', f.X(nSafe), f.Y(t), 5.5));
      svg.append(stateMark('edge', f.X(nMin), f.Y(t), 6));
      const lab = labeler(svg, W, H);
      keepAxes(lab, f); lab.keepBox(f.X(0) + 4, f.top - 1, 60, 18);
      lab.keepLine(f.X(0), f.Y(0), f.X(nMin), f.Y(t), 4);
      if (st.safe > 1.001) lab.keepLine(f.X(0), f.Y(0), f.X(nSafe), f.Y(t), 4);
      lab.put(`최소 ${fx(nMin, 2)} N`, f.X(nMin), f.Y(t), 'tl,t,tr,br', 9, 'strong');
      if (st.safe > 1.001) lab.put(`${fx(st.safe, 1)}배 ${fx(nSafe, 2)} N`, f.X(nSafe), f.Y(t), 't,tr,tl,b,bl', 9, 'strong');
      lab.put(`손가락 하나의 몫 ${fx(t, 2)} N`, f.right, f.Y(t), 'bl,tl', 5, 't2', true);
      svg.append(el('text', { x: n1(f.X(0) + 5), y: n1(f.top + 12), class: 't2' }, '접선력(N)'));
    });
    for (const b of examples) b.addEventListener('click', () => { Object.assign(st, caseOf(b), { safe: 2 }); update(); });
    function update() {
      for (const key of Object.keys(set)) set[key](st[key]);
      pressGroup(examples, (b) => { const c = caseOf(b); return c.mass === st.mass && c.mu === st.mu && c.accel === st.accel; });
      surf.redraw();
      const least = G.minForce(st.mass, st.mu, st.accel), grip = least * st.safe, tilt = G.tilt(grip, st.mass * (P.g + st.accel) / 2);
      readout(dl, [
        ['두 손가락이 버틸 힘', `m(g + a) = ${fx(st.mass, 2)} × (9.81 + ${fx(st.accel, 1)}) = ${fx(st.mass * (P.g + st.accel), 3)} N`],
        ['최소 쥐는 힘', `${fx(st.mass * (P.g + st.accel), 3)} ÷ (2 × ${fx(st.mu, 2)}) = ${fx(least, 2)} N`],
        [`안전율 ${fx(st.safe, 1)}배`, `${fx(least, 2)} × ${fx(st.safe, 1)} = ${fx(grip, 2)} N`],
        ['그때 화살표가 기운 각', `${fx(tilt, 1)}° (원뿔 반각 ${fx(G.halfAngle(st.mu), 1)}°)`],
      ]);
      setStatus(status, st.safe > 1.001 ? 'hold' : 'edge', st.safe > 1.001
        ? `손가락마다 ${fx(grip, 2)} N으로 쥐면 화살표가 원뿔 가장자리에서 ${fx(G.halfAngle(st.mu) - tilt, 1)}° 안쪽에 놓입니다.`
        : `안전율 1배는 원뿔 가장자리입니다. μ가 조금만 낮아도 미끄러집니다.`);
      API.figs.calc = { state: Object.assign({}, st), least, grip, tilt };
    }
    update();
  }

  /* ---------- the contents rail, formulas wider than a phone, wide tables and code ---------- */
  function buildToc() {
    const list = $('toc-list'), heads = [...document.querySelectorAll('main h2[id]')], details = $('toc-details'), now = $('toc-now');
    const links = heads.map((hd) => {
      const a = ht('a', { href: '#' + hd.id }, hd.dataset.short || hd.textContent);
      list.append(ht('li', null, a));
      a.addEventListener('click', () => { if (window.innerWidth <= 980) details.open = false; });
      return a;
    });
    let pending = false;
    const mark = () => {
      pending = false;
      let cur = heads[0];
      for (const hd of heads) if (hd.getBoundingClientRect().top < 140) cur = hd;
      links.forEach((a) => a.classList.toggle('on', a.hash === '#' + cur.id));
      now.textContent = cur.dataset.short || cur.textContent;
    };
    window.addEventListener('scroll', () => { if (!pending) { pending = true; requestAnimationFrame(mark); } }, { passive: true });
    mark();
    const wide = window.matchMedia('(min-width: 981px)'), sync = () => { details.open = wide.matches; };
    sync();
    wide.addEventListener('change', sync);
  }
  function fitMath() {
    for (const m of document.querySelectorAll('mjx-container:not([display])')) {
      m.classList.remove('mjx-wide');
      // the block around it: a formula inside <strong> or <a> has an inline parent, whose clientWidth is 0
      const line = m.closest('p, li, td, th, dt, dd, summary, figcaption, h2, h3, h4, div').clientWidth;
      if (line && m.getBoundingClientRect().width > line) m.classList.add('mjx-wide');
    }
  }
  function fitScrollers() {
    for (const box of document.querySelectorAll('main .tbl, main pre')) {
      if (box.scrollWidth > box.clientWidth + 1) fill(box, { tabindex: '0', role: 'region', 'aria-label': box.dataset.name || (box.tagName !== 'PRE' ? '옆으로 넘기는 표' : box.classList.contains('out') ? '옆으로 넘기는 출력' : '옆으로 넘기는 코드') }, []);
      else { box.removeAttribute('tabindex'); box.removeAttribute('role'); box.removeAttribute('aria-label'); }
    }
  }
  function start() {
    const figures = { contact: contactFigure, wedge: wedgeFigure, slope: slopeFigure, bench: benchFigure, limit: limitFigure, creep: creepFigure, calc: calcFigure };
    for (const root of document.querySelectorAll('.widget[data-fig]')) {
      try { figures[root.dataset.fig](root); } catch (err) { console.error('figure ' + root.dataset.fig, err); }
    }
    buildToc();
    fitScrollers();
    window.addEventListener('resize', fitScrollers);
    const redrawAll = () => { for (const redraw of SURFACES) redraw(); };
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { redrawAll(); fitScrollers(); });
    if (darkQ && darkQ.addEventListener) darkQ.addEventListener('change', redrawAll);
    if (window.MutationObserver) new MutationObserver(redrawAll).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-palette'] });
    let tries = 0;
    const waitMath = () => {
      if (window.MathJax && MathJax.startup && MathJax.startup.promise) { MathJax.startup.promise.then(fitMath); window.addEventListener('resize', fitMath); }
      else if (++tries < 50) setTimeout(waitMath, 200);
    };
    waitMath();
    API.ready = true;
    window.dispatchEvent(new Event('cone:ready'));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
