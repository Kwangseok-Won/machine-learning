/* Page "사진 한 장의 3D: 깊이 모호성" (book section 10.6, class example b11_depth_ambiguity.py).
   Part 1, geometry: pure functions that port the class code (camera_tools.py: look_at, make_camera, project;
   b11_depth_ambiguity.py: ray, find_by_length) and careful.py. test_depth.js loads this file in Node and compares
   them with data.json, which gen_data.py writes from a run of the class code.
   Part 2, figures: inline SVG drawn from the page state. It runs only in a browser. */
(function () {
  'use strict';

  /* ================= Part 1: geometry ================= */
  const G = {};
  const add = (a, b) => a.map((v, i) => v + b[i]);
  const sub = (a, b) => a.map((v, i) => v - b[i]);
  const mul = (a, k) => a.map((v) => v * k);
  const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);
  const norm = (a) => Math.sqrt(dot(a, a));
  const unit = (a) => mul(a, 1 / norm(a));
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const matVec = (M, v) => M.map((row) => dot(row, v));
  G.vec = { add, sub, mul, dot, norm, unit, cross };

  /* camera_tools.py look_at: columns = camera axes seen in the world (x right, y down, z forward) */
  G.lookAt = (position, target) => {
    const z = unit(sub(target, position));
    const x = unit(cross(z, [0, 0, 1]));
    const y = cross(z, x);
    return [0, 1, 2].map((i) => [x[i], y[i], z[i]]);
  };
  /* camera_tools.py make_camera: P = K [R_camera_world | t], principal point at the pixel centre */
  G.makeCamera = (position, target, focal = 600, width = 640, height = 480) => {
    const Rwc = G.lookAt(position, target);
    const Rcw = [0, 1, 2].map((i) => [0, 1, 2].map((j) => Rwc[j][i]));
    const t = mul(matVec(Rcw, position), -1);
    const K = [[focal, 0, (width - 1) / 2], [0, focal, (height - 1) / 2], [0, 0, 1]];
    return K.map((k) => [0, 1, 2, 3].map((j) => (j < 3 ? k[0] * Rcw[0][j] + k[1] * Rcw[1][j] + k[2] * Rcw[2][j] : dot(k, t))));
  };
  /* camera_tools.py project: multiply in homogeneous coordinates, then divide by the depth */
  G.project = (P, X) => {
    const h = matVec(P, [X[0], X[1], X[2], 1]);
    return [h[0] / h[2], h[1] / h[2]];
  };
  /* solve M x = r for a 3x3 matrix (Cramer's rule); numpy.linalg.solve in the class code */
  G.solve3 = (M, r) => {
    const det = (A) => A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0]) +
      A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]);
    const d = det(M);
    return [0, 1, 2].map((c) => det(M.map((row, i) => row.map((v, j) => (j === c ? r[i] : v)))) / d);
  };
  /* b11 ray: the half-line of one pixel, from P = [M | p]. Camera centre -M^-1 p, unit direction M^-1 [u, v, 1] */
  G.ray = (P, pixel) => {
    const M = P.map((row) => row.slice(0, 3)), p = P.map((row) => row[3]);
    return { center: mul(G.solve3(M, p), -1), direction: unit(G.solve3(M, [pixel[0], pixel[1], 1])) };
  };
  /* the numbers inside find_by_length: b = d.(C - S), the discriminant b^2 - (|C - S|^2 - L^2),
     s0 = -b (where the ray is nearest to the start point) and h (that nearest distance) */
  G.inside = (start, center, direction, length) => {
    const w = sub(center, start), b = dot(direction, w);
    const disc = b * b - (dot(w, w) - length * length);
    const foot = add(center, mul(direction, -b));
    return { b, disc, s0: -b, foot, h: norm(sub(foot, start)) };
  };
  /* b11 find_by_length, as the class wrote it: no point or two points on the whole line */
  G.findByLength = (start, center, direction, length) => {
    const { b, disc } = G.inside(start, center, direction, length);
    if (disc < 0) return [];
    return [-1, 1].map((sign) => add(center, mul(direction, -b + sign * Math.sqrt(disc))));
  };
  /* careful.py find_by_length_careful: distances s > 0 along the half-line, nearest first; one at a touch */
  G.distancesCareful = (start, center, direction, length, tol = 1e-12) => {
    const d = unit(direction);
    const { b, disc } = G.inside(start, center, d, length);
    if (disc < -tol) return [];
    const all = disc <= tol ? [-b] : [-b - Math.sqrt(disc), -b + Math.sqrt(disc)];
    return all.filter((s) => s > 0);
  };
  G.findByLengthCareful = (start, center, direction, length, tol = 1e-12) => {
    const d = unit(direction);
    return G.distancesCareful(start, center, d, length, tol).map((s) => add(center, mul(d, s)));
  };
  /* every arm that fits: elbow candidates on the elbow ray, and for each its wrist candidates on the wrist ray.
     Names follow the printed lines of the class code: pose "k-j" = elbow candidate k with its wrist candidate j. */
  G.armPoses = (center, shoulder, elbowDirection, wristDirection, upper, fore) => {
    const elbows = G.distancesCareful(shoulder, center, elbowDirection, upper).map((s, k) => {
      const point = add(center, mul(elbowDirection, s));
      const wrists = G.distancesCareful(point, center, wristDirection, fore).map((ws, j) =>
        ({ name: (k + 1) + '-' + (j + 1), s: ws, point: add(center, mul(wristDirection, ws)) }));
      return { index: k + 1, s, point, wrists };
    });
    const poses = [];
    for (const e of elbows) for (const w of e.wrists) poses.push({ name: w.name, elbow: e.point, wrist: w.point, elbowS: e.s, wristS: w.s });
    return { elbows, poses };
  };
  /* the simplified side view: plane coordinates [z, y, 0]; a mark at 'mark' pixels on the screen gives this ray */
  G.markDirection = (mark, focal) => unit([focal, mark, 0]);
  G.markOf = (z, y, focal) => focal * y / z;
  G.tangentMark = (shoulderZ, length, focal) => focal * Math.tan(Math.asin(length / shoulderZ));
  /* the second camera of section 5: on a circle of radius 3 m round the person, phi = 0 at the front camera */
  G.orbitPosition = (phiDeg) => [3 * Math.cos(phiDeg * Math.PI / 180), -3 * Math.sin(phiDeg * Math.PI / 180), 1.3];
  /* a viewpoint for the 3D sketch: the eye on a sphere round the target. Axes as in look_at when it is not
     straight above (x right, y down, z forward), and defined straight above too. */
  G.viewAxes = (azDeg, elDeg) => {
    const az = azDeg * Math.PI / 180, el = elDeg * Math.PI / 180;
    const out = [Math.cos(el) * Math.cos(az), Math.cos(el) * Math.sin(az), Math.sin(el)];
    const forward = mul(out, -1), right = [-Math.sin(az), Math.cos(az), 0];
    return { out, forward, right, down: cross(forward, right) };
  };
  G.viewFromEye = (eye, target) => {
    const v = sub(eye, target), dist = norm(v);
    return { az: Math.atan2(v[1], v[0]) * 180 / Math.PI, el: Math.asin(v[2] / dist) * 180 / Math.PI, dist };
  };
  G.viewProject = (view, target, X, focal) => {
    const ax = G.viewAxes(view.az, view.el), eye = add(target, mul(ax.out, view.dist)), r = sub(X, eye);
    const depth = dot(r, ax.forward);
    return [focal * dot(r, ax.right) / depth, focal * dot(r, ax.down) / depth, depth];
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = G;
  if (typeof document === 'undefined') return;

  /* ================= Part 2: figures ================= */
  const DATA = JSON.parse(document.getElementById('depth-data').textContent);
  const L = DATA.planar, SET = DATA.setup, PTS = DATA.points;
  const NS = 'http://www.w3.org/2000/svg';
  const DEG = 180 / Math.PI;
  const $ = (id) => document.getElementById(id);
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const fx = (v, d) => { const s = v.toFixed(d); return /^-0(\.0*)?$/.test(s) ? s.slice(1) : s; };
  const fill = (node, attrs, kids) => {
    for (const [k, v] of Object.entries(attrs || {})) if (v !== null && v !== undefined && v !== false) node.setAttribute(k, v);
    for (const kid of kids.flat()) if (kid !== null && kid !== undefined && kid !== false) node.append(kid);
    return node;
  };
  const el = (tag, attrs, ...kids) => fill(document.createElementNS(NS, tag), attrs, kids);      // SVG element
  const ht = (tag, attrs, ...kids) => fill(document.createElement(tag), attrs, kids);            // HTML element
  const textWidth = (s) => { let w = 0; for (const ch of String(s)) w += ch.charCodeAt(0) > 0x2E80 ? 12.7 : (ch === ' ' ? 3.8 : 7.4); return w; };

  /* a drawing that is redrawn at the true pixel size of its holder, so that its words keep their size on a phone */
  const SURFACES = [];                           // every drawing's redraw: called again when the web fonts have arrived
  function surface(holder, heightOf, draw) {
    const svg = el('svg', { role: 'img', 'aria-label': holder.dataset.label || '' });
    holder.append(svg);
    let W = 0;
    const redraw = () => {
      W = Math.max(240, Math.round(holder.clientWidth));
      const H = Math.round(heightOf(W));
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.replaceChildren();
      draw(svg, W, H, holder);
    };
    const changed = () => { if (Math.round(holder.clientWidth) !== W && holder.clientWidth > 0) redraw(); };
    if (window.ResizeObserver) new ResizeObserver(changed).observe(holder);
    window.addEventListener('resize', changed);
    SURFACES.push(redraw);
    redraw();
    return { svg, redraw };
  }

  /* handles are HTML boxes laid over the drawing: touch-action works on them, and it does not on shapes inside an SVG
     (a touch on such a shape scrolled the page in Chromium). list = [{ name, x, y, size }] in the drawing's pixels */
  function setHandles(holder, list) {
    const old = [...holder.querySelectorAll('.grab')];
    list.forEach((h, i) => {
      const box = old[i] || holder.appendChild(ht('div', { class: 'grab', 'aria-hidden': 'true' }));
      box.dataset.drag = h.name;
      Object.assign(box.style, { left: h.x.toFixed(1) + 'px', top: h.y.toFixed(1) + 'px', width: h.size + 'px', height: h.size + 'px' });
    });
    old.slice(list.length).forEach((box) => box.remove());
  }
  /* dragging: elements with data-drag start it; 'root' (the holder or the svg) keeps the pointer, so a redraw does
     not end the drag. Positions are given in the drawing's own pixels. */
  function draggable(root, onDrag) {
    let active = null, last = null;
    const svg = root.tagName.toLowerCase() === 'svg' ? root : root.querySelector('svg');
    const pos = (e) => { const r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal; return [(e.clientX - r.left) * vb.width / r.width, (e.clientY - r.top) * vb.height / r.height]; };
    root.addEventListener('pointerdown', (e) => {
      const h = e.target.closest && e.target.closest('[data-drag]');
      if (!h) return;
      active = h.dataset.drag; last = pos(e);
      try { root.setPointerCapture(e.pointerId); } catch (err) { /* synthetic pointers have no capture */ }
      e.preventDefault();
      onDrag(active, last[0], last[1], 0, 0, e);
    });
    root.addEventListener('pointermove', (e) => {
      if (!active) return;
      const p = pos(e);
      onDrag(active, p[0], p[1], p[0] - last[0], p[1] - last[1], e);
      last = p;
    });
    const end = () => { active = null; };
    root.addEventListener('pointerup', end);
    root.addEventListener('pointercancel', end);
  }

  /* labels that step aside: each tries a few places round its point and takes the first free one. The width of a
     label is measured in the drawing itself (an estimate was off by a few pixels, enough for two labels to touch),
     each label keeps a small margin, and when no place next to the point is free the places are tried once more,
     a little farther out.
     A name belongs to the dot it stands next to. So the name of a dot (a point given with lab.dot) does not take a
     place that lies nearer to another dot; when every free place does, it takes one all the same and a thin line
     ties it to its own dot. */
  function labeler(svg, W, H) {
    const taken = [], dots = [];
    const PAD = 2, LINE = 18;
    const free = (b) => b.x >= 2 && b.y >= 2 && b.x + b.w <= W - 2 && b.y + b.h <= H - 2 &&
      !taken.some((o) => b.x < o.x + o.w && o.x < b.x + b.w && b.y < o.y + o.h && o.y < b.y + b.h);
    // from the written part of a label box to a point; 0 inside
    const reach = (b, x, y) => Math.hypot(Math.max(b.x + PAD - x, 0, x - (b.x + b.w - PAD)), Math.max(b.y + 2 - y, 0, y - (b.y + b.h - 2)));
    const isDot = (x, y) => dots.some((q) => Math.abs(q[0] - x) < 1 && Math.abs(q[1] - y) < 1);
    const own = (b, x, y) => { const mine = reach(b, x, y); return !dots.some((q) => (Math.abs(q[0] - x) >= 1 || Math.abs(q[1] - y) >= 1) && reach(b, q[0], q[1]) < mine + 2); };
    // a corner spot starts a full gap away both ways, so it clears the square kept free round its own point
    const SPOT = { r: [1, 0], l: [-1, 0], t: [0, -1], b: [0, 1], tr: [1, -1], br: [1, 1], tl: [-1, -1], bl: [-1, 1] };
    return {
      keep(x, y, r) { taken.push({ x: x - r, y: y - r, w: 2 * r, h: 2 * r }); },
      dot(x, y, r) { dots.push([x, y]); taken.push({ x: x - r, y: y - r, w: 2 * r, h: 2 * r }); },
      put(text, x, y, order, gap, cls, optional) {
        const node = el('text', { class: cls || null }, text);
        svg.append(node);
        let width = textWidth(text);
        try { const measured = node.getComputedTextLength(); if (measured > 0) width = measured; } catch (err) { /* not laid out: keep the estimate */ }
        const w = width + 2 * PAD, h = LINE, named = isDot(x, y);
        let best = null, found = false, loose = null;
        for (const extra of optional ? [0] : [0, 9, 18, 27]) {
          for (const key of order.split(',')) {
            const [ux, uy] = SPOT[key], g = gap + extra;
            const bx = ux > 0.1 ? x + ux * g : ux < -0.1 ? x + ux * g - w : x - w / 2;
            const by = uy > 0.1 ? y + uy * g : uy < -0.1 ? y + uy * g - h : y - h / 2;
            const box = { x: bx, y: by, w, h };
            if (!best) best = box;
            if (!free(box)) continue;
            if (!named || own(box, x, y)) { best = box; found = true; break; }
            if (!loose) loose = box;
          }
          if (found) break;
        }
        if (optional && !found) { node.remove(); return false; }
        // no place that is both free and nearest to its own dot: the name takes a free place (or, with none left,
        // its first choice) and a line ties it to its own dot
        const tie = named && !found;
        if (!found && loose) best = loose;
        best.x = clamp(best.x, 2, Math.max(2, W - 2 - w));
        best.y = clamp(best.y, 2, Math.max(2, H - 2 - h));
        taken.push(best);
        fill(node, { x: (best.x + PAD).toFixed(1), y: (best.y + 13.5).toFixed(1), 'data-tied': tie ? '1' : null }, []);
        if (tie) {
          const tx = clamp(x, best.x + PAD, best.x + w - PAD), ty = clamp(y, best.y + 2, best.y + h - 2);
          svg.insertBefore(el('line', { x1: x.toFixed(1), y1: y.toFixed(1), x2: tx.toFixed(1), y2: ty.toFixed(1), class: 'tie' }), node);
        }
        return true;
      },
    };
  }

  /* ---------- the side view of sections 1 to 4 ---------- */
  const SIDE = { padL: 34, padR: 8, padT: 12, padB: 12, kMax: 400 };
  function sideFrame(W, yr, zMax) {
    const k = Math.min((W - SIDE.padL - SIDE.padR) / zMax, SIDE.kMax);
    const x0 = SIDE.padL + (W - SIDE.padL - SIDE.padR - k * zMax) / 2;
    return { k, yr, zMax, H: k * (yr[1] - yr[0]) + SIDE.padT + SIDE.padB, X: (z) => x0 + z * k, Y: (y) => SIDE.padT + (yr[1] - y) * k,
      inv: (px, py) => [(px - x0) / k, yr[1] - (py - SIDE.padT) / k] };
  }
  const ORIGIN = [0, 0, 0], SHOULDER = [L.shoulder_z, 0, 0];

  function drawSide(svg, W, fr, m) {
    const { X, Y, k } = fr, lab = labeler(svg, W, fr.H), F = L.focal_px, SZ = L.screen_z, S = SHOULDER;
    const at = (p) => [X(p[0]), Y(p[1])];
    const seg = (p, q, cls) => { const a = at(p), b = at(q); return el('line', { x1: a[0].toFixed(1), y1: a[1].toFixed(1), x2: b[0].toFixed(1), y2: b[1].toFixed(1), class: cls }); };
    const dot = (p, r, cls) => { const a = at(p); return el('circle', { cx: a[0].toFixed(1), cy: a[1].toFixed(1), r, class: cls }); };
    const along = (d, z) => { let t = z / d[0]; if (d[1] > 1e-9) t = Math.min(t, (fr.yr[1] - 0.03) / d[1]); return mul(d, t); };
    const dE = G.markDirection(m.elbowMark, F), dW = m.wristMark === null ? null : G.markDirection(m.wristMark, F);
    const arm = dW ? G.armPoses(ORIGIN, S, dE, dW, L.upper, L.fore) : null;
    const elbows = arm ? arm.elbows : m.circle ? G.distancesCareful(S, ORIGIN, dE, L.upper).map((s, i) => ({ index: i + 1, s, point: mul(dE, s) })) : [];
    const chosen = arm && m.select !== 'all' ? arm.poses.find((p) => p.name === m.select) : null;

    if (m.circle) svg.append(el('circle', { cx: X(S[0]), cy: Y(0), r: L.upper * k, class: 'circ-a' }));
    if (arm) for (const e of elbows) svg.append(el('circle', { cx: X(e.point[0]), cy: Y(e.point[1]), r: L.fore * k, class: 'circ-b' }));
    const zMax = fr.zMax, zGrip = zMax - 0.07;
    svg.append(seg(ORIGIN, [zMax, 0], m.axisName ? 'ray' : 'ray thin'), seg(ORIGIN, along(dE, zMax), 'ray'));
    if (dW) svg.append(seg(ORIGIN, along(dW, zMax), 'ray'));
    const top = (dW ? L.wrist_mark_range[1] : L.elbow_mark_range[1]) * SZ / F + 0.03;
    svg.append(seg([SZ, -0.06], [SZ, top], 'screen'));
    const [cx, cy] = at(ORIGIN);
    svg.append(el('rect', { x: cx - 27, y: cy - 9, width: 18, height: 18, rx: 2, class: 'cam' }),
      el('path', { d: `M${cx - 10} ${cy - 6}L${cx} ${cy}L${cx - 10} ${cy + 6}Z`, class: 'cam' }));

    let corner = null, hAt = null;
    if (m.foot) {                       // the perpendicular from the shoulder to the ray, with its right angle
      const foot = mul(dE, S[0] * dE[0]), h = S[0] * dE[1], [px, py] = at(foot);
      if (h * k > 3) {
        svg.append(seg(S, foot, 'guide'));
        if (h * k > 18) {
          const q = 11, uR = [-dE[0], dE[1]], uS = [dE[1], dE[0]];
          const p1 = [px + q * uR[0], py + q * uR[1]], p2 = [p1[0] + q * uS[0], p1[1] + q * uS[1]], p3 = [px + q * uS[0], py + q * uS[1]];
          corner = el('polyline', { points: [p1, p2, p3].map((p) => p.map((v) => v.toFixed(1)).join(',')).join(' '), class: 'right-angle' });
        }
        lab.keep(px, py, 7);
        hAt = [(X(S[0]) + px) / 2, (Y(0) + py) / 2];
      }
    }
    const lines = [];
    for (const e of elbows) lines.push({ a: S, b: e.point, cls: 'upper', on: !chosen || chosen.elbow === e.point });
    if (arm) for (const p of arm.poses) lines.push({ a: p.elbow, b: p.wrist, cls: 'fore', on: !chosen || chosen === p });
    lines.sort((u, v) => u.on - v.on);
    for (const l of lines) svg.append(seg(l.a, l.b, l.cls + (l.on ? '' : ' dim')));
    if (corner) svg.append(corner);
    const probe = m.probe === undefined ? null : mul(dE, m.probe);
    if (probe) svg.append(seg(S, probe, 'would'));

    svg.append(dot(S, 5, 'dot'));
    for (const e of elbows) svg.append(dot(e.point, 5.5, 'dot e'));
    if (arm) for (const p of arm.poses) svg.append(dot(p.wrist, 5, 'dot w' + (!chosen || chosen === p ? '' : ' dim')));
    for (const v of [0, m.elbowMark].concat(dW ? [m.wristMark] : [])) svg.append(dot([SZ, v * SZ / F], 4.5, 'mark'));

    const handles = [];
    const grip = (name, p, shown) => {            // the ring is drawn here; the box that takes the pointer is laid over it
      const [x, y] = at(p);
      if (shown) { svg.append(el('circle', { cx: x, cy: y, r: 9, class: 'grip' }), el('circle', { cx: x, cy: y, r: 3, class: 'grip-dot' })); lab.keep(x, y, 12); }
      handles.push({ name, x, y, size: shown ? 48 : 30 });
    };
    const drag = m.drag || [];
    if (drag.includes('elbow')) { grip('elbow', [SZ, m.elbowMark * SZ / F], false); grip('elbow', along(dE, zGrip), true); }
    if (drag.includes('wrist')) { grip('wrist', [SZ, m.wristMark * SZ / F], false); grip('wrist', along(dW, zGrip), true); }
    if (drag.includes('probe')) grip('probe', probe, true);

    const keep = (p, r) => { const a = at(p); lab.keep(a[0], a[1], r); };
    const named = (p, r) => { const a = at(p); lab.dot(a[0], a[1], r); };
    named(S, 8); elbows.forEach((e) => named(e.point, 8)); if (arm) arm.poses.forEach((p) => named(p.wrist, 8));
    // a name should not lie on a bone either: two places on the far half of every bone are kept free.
    // (Keeping the rays free as well left too few places for the wrist names, which sit on a ray.)
    for (const l of lines) for (const f of [0.6, 0.8]) keep(add(l.a, mul(sub(l.b, l.a), f)), 5);
    if (hAt) lab.put('h', hAt[0], hAt[1], 'r,l,tr,tl,br,bl', 7, 't2');
    lab.keep(cx - 14, cy, 14);
    const short = W < 520;                       // on a phone the elbow candidates are named by their number alone
    lab.put('카메라', cx - 14, cy + 13, 'b', 1, 't2');
    lab.put('화면', X(SZ), Y(-0.06), 'b,br', 3, 't2');
    lab.put('어깨', X(S[0]), Y(0), 'b,br,bl,r', 9);
    elbows.forEach((e, i) => { const a = at(e.point); lab.put(elbows.length === 1 ? '팔꿈치' : (short ? '' : '팔꿈치 ') + e.index, a[0], a[1], elbows.length === 1 ? 't,tl,tr' : i === 0 ? 'tl,bl,b,l,t' : 'br,tr,b,r,t', 9, short && elbows.length > 1 ? 'num strong' : ''); });
    if (arm) arm.poses.forEach((p) => { const a = at(p.wrist); lab.put(p.name, a[0], a[1], 't,tl,tr,b,bl,br,l,r', 9, 'num strong'); });
    if (probe) {
      const a = at(probe);
      lab.put(m.probeName, a[0], a[1], 't,tr,tl', 14);
      lab.put(fx(norm(sub(probe, S)), 2) + ' m', (X(S[0]) + a[0]) / 2, (Y(0) + a[1]) / 2, 'r,l,b', 8, 'num');
    }
    // the rays are named at their far ends, and only where there is room (the text names them too).
    // These names come last, so now the rays themselves are kept free: a name must not lie on another ray.
    for (const d of [[1, 0, 0], dE].concat(dW ? [dW] : [])) {
      const a0 = at(ORIGIN), a1 = at(along(d, zMax)), n = Math.max(2, Math.round(Math.hypot(a1[0] - a0[0], a1[1] - a0[1]) / 16));
      for (let i = 1; i <= n; i++) lab.keep(a0[0] + (a1[0] - a0[0]) * i / n, a0[1] + (a1[1] - a0[1]) * i / n, 3);
    }
    const rayLabel = (name, d, order) => {       // at the far end, or else beside the grip or a little nearer
      for (const z of [zMax, zGrip - 0.06, zGrip - 0.3]) { const a = at(along(d, z)); if (lab.put(name, a[0] - 2, a[1], order, 6, 't2', true)) return; }
    };
    if (dW) rayLabel('손목 광선', dW, 'tl,bl');
    rayLabel(m.rayName || '팔꿈치 광선', dE, dW ? 'bl,tl' : 'tl,bl');
    if (m.axisName) lab.put(m.axisName, X(zMax) - 2, Y(0), 'bl,tl', 5, 't2', true);
    return { arm, elbows, handles };
  }

  /* ---------- line charts: one curve, hairline grid, labelled axes, a crosshair on hover ---------- */
  let clipCount = 0;
  function plot(svg, W, H, p) {
    const mL = 44, mR = 14, mT = 26, mB = 38;
    const X = (x) => mL + (x - p.xr[0]) / (p.xr[1] - p.xr[0]) * (W - mL - mR);
    const Y = (y) => H - mB - (y - p.yr[0]) / (p.yr[1] - p.yr[0]) * (H - mT - mB);
    for (const t of p.yticks) svg.append(el('line', { x1: mL, y1: Y(t), x2: W - mR, y2: Y(t), class: 'gridline' }),
      el('text', { x: mL - 7, y: Y(t) + 4, 'text-anchor': 'end', class: 'num t2' }, p.yfmt(t)));
    const xticks = W < 460 && p.xticks.length > 6 ? p.xticks.filter((_, i) => i % 2 === 0) : p.xticks;
    for (const t of xticks) svg.append(el('line', { x1: X(t), y1: H - mB, x2: X(t), y2: H - mB + 4, class: 'axis' }),
      el('text', { x: X(t), y: H - mB + 17, 'text-anchor': 'middle', class: 'num t2' }, p.xfmt(t)));
    svg.append(el('line', { x1: mL, y1: H - mB, x2: W - mR, y2: H - mB, class: 'axis' }),
      el('text', { x: 6, y: 14, class: 't2' }, p.ylabel), el('text', { x: W - mR, y: H - 5, 'text-anchor': 'end', class: 't2' }, p.xlabel));
    const id = 'depth-clip-' + (++clipCount), pts = [], curve = [];
    svg.append(el('clipPath', { id }, el('rect', { x: mL, y: mT - 8, width: W - mL - mR, height: H - mT - mB + 8 })));
    for (let i = 0; i <= 160; i++) {
      const x = p.xr[0] + (p.xr[1] - p.xr[0]) * i / 160, px = X(x), py = Y(p.fn(x));
      pts.push(px.toFixed(1) + ',' + py.toFixed(1));
      if (py >= mT - 8 && py <= H - mB) curve.push([px, py]);
    }
    svg.append(el('polyline', { points: pts.join(' '), class: 'curve', 'clip-path': `url(#${id})` }));
    // the tick numbers and the curve are places no label may cover: keepClear(lab) tells a labeler so
    const ticks = p.yticks.map((t) => [mL - 7 - textWidth(p.yfmt(t)) / 2, Y(t)]).concat(xticks.map((t) => [X(t), H - mB + 13]));
    const keepClear = (lab) => { for (const c of curve) lab.keep(c[0], c[1], 4); for (const t of ticks) lab.keep(t[0], t[1], 9); };
    svg.plotState = { p, X, Y, W, left: mL, right: W - mR, top: mT, bottom: H - mB, keepClear };
    return svg.plotState;
  }
  function hoverable(svg) {
    let tip = null;
    const hide = () => { if (tip) { tip.remove(); tip = null; } };
    const show = (e) => {
      const q = svg.plotState;
      hide();
      if (!q || !q.p.tip) return;
      const r = svg.getBoundingClientRect(), px = (e.clientX - r.left) * q.W / r.width;
      if (px < q.left || px > q.right) return;
      const x = q.p.xr[0] + (px - q.left) / (q.right - q.left) * (q.p.xr[1] - q.p.xr[0]), y = q.p.fn(x);
      const text = q.p.tip(x, y), w = textWidth(text) + 14, py = clamp(q.Y(y), q.top, q.bottom);
      const bx = px + 10 + w > q.W - 4 ? px - 10 - w : px + 10, by = clamp(py - 32, 2, q.bottom - 24);
      tip = el('g', { class: 'tip', 'pointer-events': 'none' },
        el('line', { x1: px, y1: q.top, x2: px, y2: q.bottom, class: 'hover-line' }), el('circle', { cx: px, cy: py, r: 4, class: 'mark' }),
        el('rect', { x: bx, y: by, width: w, height: 22, rx: 4 }), el('text', { x: bx + 7, y: by + 15.5 }, text));
      svg.append(tip);
    };
    svg.addEventListener('pointermove', show);
    svg.addEventListener('pointerdown', show);
    svg.addEventListener('pointerleave', hide);
  }
  const range = (a, b, step) => { const out = []; for (let i = 0; a + i * step <= b + 1e-9; i++) out.push(Math.round((a + i * step) * 1e6) / 1e6); return out; };
  /* bind a range input: set(value) from the user, show(value) writes the slider and its output */
  function slider(id, format, onInput) {
    const input = $(id), out = $(id + '-out');
    input.addEventListener('input', () => onInput(Number(input.value)));
    return (value) => { input.value = value; out.textContent = format(value); };
  }

  /* ---------- section 1: the still picture ---------- */
  function stillFigure(root) {
    let fr;
    surface(root.querySelector('[data-role=side]'), (W) => (fr = sideFrame(W, [-0.34, 0.46], 1.6)).H, (svg, W) => drawSide(svg, W, fr,
      { elbowMark: L.arm_default.elbow_mark, wristMark: L.arm_default.wrist_mark, circle: true, select: 'all', axisName: '어깨 광선' }));
  }

  /* ---------- section 2: a point slides along its ray ---------- */
  function rayFigure(root) {
    const st = { mark: L.ray_default.mark, s: L.ray_default.s };
    const d = G.markDirection(st.mark, L.focal_px), lo = 0.45, hi = 1.55;
    let fr;
    const side = surface(root.querySelector('[data-role=side]'), (W) => (fr = sideFrame(W, [-0.16, 0.44], 1.6)).H, (svg, W, H, holder) => setHandles(holder, drawSide(svg, W, fr,
      { elbowMark: st.mark, wristMark: null, circle: false, probe: st.s, probeName: '점', rayName: '광선', drag: ['probe'] }).handles));
    const show = slider('ray-s', (v) => fx(v, 2) + ' m', (v) => { st.s = v; update(); });
    function update() {
      const p = mul(d, st.s);
      show(st.s);
      $('ray-mark').textContent = `어깨 표시에서 위로 ${fx(G.markOf(p[0], p[1], L.focal_px), 0)}픽셀. 점을 밀어도 그대로입니다`;
      $('ray-cam').textContent = fx(st.s, 2) + ' m';
      $('ray-sh').textContent = fx(norm(sub(p, SHOULDER)), 3) + ' m';
      side.redraw();
    }
    draggable(side.svg.parentNode, (name, px, py) => { const [z, y] = fr.inv(px, py); st.s = clamp(Math.round((z * d[0] + y * d[1]) * 100) / 100, lo, hi); update(); });
    update();
  }

  /* ---------- section 3: the ray and the circle, the graph and the triangle ---------- */
  function circleFigure(root) {
    const st = { mark: L.circle_default.elbow_mark };
    const tangent = L.tangent_mark, classLike = L.class_like_mark, [lo, hi] = L.elbow_mark_range;
    const snap = (v) => (Math.abs(v - tangent) <= 0.5 ? tangent : v);
    const solve = () => {
      const d = G.markDirection(st.mark, L.focal_px);
      return { d, w: G.inside(SHOULDER, ORIGIN, d, L.upper), s: G.distancesCareful(SHOULDER, ORIGIN, d, L.upper) };
    };
    let fr;
    const side = surface(root.querySelector('[data-role=side]'), (W) => (fr = sideFrame(W, [-0.34, 0.46], 1.44)).H, (svg, W, H, holder) => setHandles(holder, drawSide(svg, W, fr,
      { elbowMark: st.mark, wristMark: null, circle: true, foot: true, drag: ['elbow'], axisName: '어깨 광선' }).handles));
    const graph = surface(root.querySelector('[data-role=graph]'), (W) => clamp(W * 0.52, 200, 260), (svg, W, H) => {
      const { w, s } = solve(), lab = labeler(svg, W, H);
      const q = plot(svg, W, H, { xr: [0.4, 1.6], yr: [0, 0.8], xticks: range(0.4, 1.6, 0.2), yticks: range(0, 0.8, 0.2), xfmt: (t) => fx(t, 1), yfmt: (t) => fx(t, 1),
        xlabel: '광선 위에서 카메라까지의 거리 (m)', ylabel: '어깨까지의 거리 (m)', fn: (x) => Math.hypot(x - w.s0, w.h),
        tip: (x, y) => `카메라에서 ${fx(x, 2)} m, 어깨까지 ${fx(y, 3)} m` });
      svg.append(el('line', { x1: q.left, y1: q.Y(L.upper), x2: q.right, y2: q.Y(L.upper), class: 'limit' }));
      svg.append(el('line', { x1: q.X(w.s0), y1: q.Y(w.h), x2: q.X(w.s0), y2: q.bottom, class: 'guide' }));
      svg.append(el('circle', { cx: q.X(w.s0), cy: q.Y(w.h), r: 4, class: 'dot hollow' }));
      for (const v of s) { svg.append(el('circle', { cx: q.X(v), cy: q.Y(L.upper), r: 5.5, class: 'dot e' })); lab.dot(q.X(v), q.Y(L.upper), 7); }
      lab.keep(q.X(w.s0), q.Y(w.h), 6);
      q.keepClear(lab);
      // the name of the 0.30 m line comes first: at the right end under the line, or else at the left end, and only
      // where the curve leaves room (the caption under the graph names the line too)
      if (!lab.put('위팔 길이 0.30 m', q.right - 2, q.Y(L.upper), 'bl,tl', 4, 't2', true)) lab.put('위팔 길이 0.30 m', q.left + 4, q.Y(L.upper), 'br,tr', 4, 't2', true);
      // The candidates. Between them the curve runs under the 0.30 m line, so the room above the line is free there:
      // far apart, the names go inside. Closer, each goes on its own outer side (inside, the names would swap
      // places). Very close, they go below the line.
      const apart = s.length === 2 ? q.X(s[1]) - q.X(s[0]) : 0;
      const order = apart > 130 ? ['tr,t,tl,l', 'tl,t,tr,r'] : apart > 50 ? ['tl,t,l', 'tr,t,r'] : ['bl,tl,l,t', 'br,tr,r,t'];
      s.forEach((v, i) => lab.put(s.length === 1 ? '후보 하나' : '후보 ' + (i + 1), q.X(v), q.Y(L.upper), s.length === 1 ? 't,tr,tl,r,l' : order[i], 8));
      lab.put('h = ' + fx(w.h, 3) + ' m', q.X(w.s0), q.Y(w.h), w.h > 0.12 ? 'br,bl,b,r,l' : 'tr,tl,t,r,l', 9, 't2');
    });
    hoverable(graph.svg);
    const tri = surface(root.querySelector('[data-role=triangle]'), (W) => Math.round((W - 30) / 1.38 * 0.47 + 40), (svg, W, H) => {
      const { d, s } = solve(), k = (W - 30) / 1.38, X = (z) => 20 + z * k, Y = (y) => H - 24 - y * k, lab = labeler(svg, W, H);
      const at = (p) => [X(p[0]), Y(p[1])], far = mul(d, Math.min(1.36 / d[0], d[1] > 1e-9 ? 0.44 / d[1] : 9));
      const line = (p, q, cls) => { const a = at(p), b = at(q); svg.append(el('line', { x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: cls })); };
      svg.append(el('circle', { cx: X(SHOULDER[0]), cy: Y(0), r: L.upper * k, class: 'guide' }));
      line(ORIGIN, far, 'ray');
      line(ORIGIN, SHOULDER, 'known');
      const gamma = Math.atan2(d[1], d[0]), r = 38;
      if (gamma > 0.01) svg.append(el('path', { d: `M${X(0) + r} ${Y(0)}A${r} ${r} 0 0 0 ${(X(0) + r * Math.cos(gamma)).toFixed(1)} ${(Y(0) - r * Math.sin(gamma)).toFixed(1)}`, class: 'arc' }));
      const es = s.map((v) => mul(d, v));
      es.forEach((e) => line(SHOULDER, e, 'upper'));
      svg.append(el('circle', { cx: X(0), cy: Y(0), r: 4.5, class: 'dot' }), el('circle', { cx: X(SHOULDER[0]), cy: Y(0), r: 4.5, class: 'dot' }));
      es.forEach((e) => { svg.append(el('circle', { cx: X(e[0]), cy: Y(e[1]), r: 5, class: 'dot e' })); lab.dot(X(e[0]), Y(e[1]), 7); });
      lab.keep(X(0), Y(0), 6); lab.keep(X(SHOULDER[0]), Y(0), 6);
      lab.put('카메라', X(0), Y(0), 'b,br', 6, 't2');
      lab.put('어깨', X(SHOULDER[0]), Y(0), 'b,br', 6, 't2');
      lab.put('D', X(SHOULDER[0] / 2), Y(0), 'b', 5, 'strong');
      if (gamma > 0.01) lab.put('γ', X(0) + r + 4, Y(0) - (r + 4) * Math.sin(gamma / 2), 'r', 2, 'strong');
      es.forEach((e, i) => {
        lab.put(es.length === 1 ? '팔꿈치' : '팔꿈치 ' + (i + 1), X(e[0]), Y(e[1]), i === 0 ? 't,tl,l' : 't,tr,r', 8);
        lab.put('a', (X(e[0]) + X(SHOULDER[0])) / 2, (Y(e[1]) + Y(0)) / 2, i === 0 ? 'tr,t,bl' : 'br,r,tl', 6, 'strong');
      });
    });
    const show = slider('cir-mark', (v) => fx(v, Math.abs(v - Math.round(v)) < 1e-9 ? 0 : 1) + ' px', (v) => { st.mark = snap(v); update(); });
    function update() {
      const { d, w, s } = solve(), gamma = Math.atan2(st.mark, L.focal_px) * DEG;
      show(st.mark);
      $('cir-mark').value = Math.round(st.mark);
      $('cir-len').textContent = fx(st.mark, 1) + '픽셀 (어깨 표시에서 팔꿈치 표시까지)';
      $('cir-ang').textContent = fx(gamma, 2) + '도';
      $('cir-h').textContent = fx(w.h, 3) + ' m' + (s.length === 0 ? `. 위팔 길이보다 ${fx((w.h - L.upper) * 100, 1)} cm 큽니다` : '');
      $('cir-s').textContent = s.length ? s.map((v) => fx(v, 3) + ' m').join(', ') : '없음';
      $('cir-gap').textContent = s.length === 2 ? fx((s[1] - s[0]) * 100, 2) + ' cm' : s.length === 1 ? '0 cm. 두 후보가 한 점입니다' : '없음';
      $('cir-arm').textContent = s.length ? s.map((v) => fx(Math.acos(clamp(dot(unit(sub(mul(d, v), SHOULDER)), d), -1, 1)) * DEG, 1) + '도').join(', ') : '없음';
      const status = $('cir-status');
      status.className = 'status' + (s.length === 0 ? ' none' : s.length === 1 ? ' one' : '');
      status.textContent = s.length === 0 ? '광선이 원과 만나지 않습니다. 이 표시에 맞는 팔꿈치가 없습니다.'
        : s.length === 1 ? '광선이 원에 닿습니다. 팔꿈치 후보는 하나이고, 위팔은 광선과 직각입니다.'
          : st.mark === 0 ? '광선이 어깨를 지납니다. 후보는 어깨 앞 30 cm와 뒤 30 cm이고, 위팔은 광선과 나란합니다.'
            : Math.abs(st.mark - classLike) < 1e-6 ? '광선이 원을 얕게 스칩니다. 두 후보 사이가 수업 예제와 같습니다.'
              : '광선이 원과 두 점에서 만납니다. 팔꿈치 후보가 둘입니다.';
      const g = Math.atan2(d[1], d[0]) * DEG;
      $('tri-read').textContent = `아는 것은 D = ${fx(L.shoulder_z, 2)} m, a = ${fx(L.upper, 2)} m, γ = ${fx(g, 2)}도입니다. ` +
        (s.length === 2 ? `맞는 변이 둘입니다. s = ${fx(s[0], 3)} m 또는 ${fx(s[1], 3)} m.` : s.length === 1 ? `맞는 변이 하나입니다. s = ${fx(s[0], 3)} m.` : '이 각으로는 삼각형이 닫히지 않습니다.');
      side.redraw(); graph.redraw(); tri.redraw();
    }
    draggable(side.svg.parentNode, (name, px, py) => { const [z, y] = fr.inv(px, py); if (z > 0.08) { st.mark = snap(clamp(Math.round(L.focal_px * y / z), lo, hi)); update(); } });
    for (const b of root.querySelectorAll('button[data-set]')) b.addEventListener('click', () => {
      st.mark = b.dataset.set === 'tangent' ? tangent : b.dataset.set === 'class' ? classLike : Number(b.dataset.set);
      update();
    });
    update();
  }

  /* ---------- section 4: the wrist ray, 2 x 2 poses ---------- */
  function armFigure(root) {
    const first = { e: L.arm_default.elbow_mark, w: L.arm_default.wrist_mark, sel: 'all' }, st = { ...first };
    let fr;
    const side = surface(root.querySelector('[data-role=side]'), (W) => (fr = sideFrame(W, [-0.34, 0.62], 1.6)).H, (svg, W, H, holder) => setHandles(holder, drawSide(svg, W, fr,
      { elbowMark: st.e, wristMark: st.w, circle: true, select: st.sel, drag: ['elbow', 'wrist'], axisName: '어깨 광선' }).handles));
    const px = (v) => fx(v, 0) + ' px';
    const showE = slider('arm-elbow', px, (v) => { st.e = v; update(); }), showW = slider('arm-wrist', px, (v) => { st.w = v; update(); });
    const buttons = [...root.querySelectorAll('button[data-pose]')];
    function photo(pose, selected) {                // the screen seen from the camera: three marks on one line
      const y = (v) => 146 - v * 132 / L.wrist_mark_range[1], x = 32;
      const svg = el('svg', { viewBox: '0 0 64 158', role: 'img', 'aria-label': (pose ? '자세 ' + pose.name : '표시만') + '의 화면' },
        el('rect', { x: 1, y: 1, width: 62, height: 156, rx: 5, class: 'gridline' }),
        pose && el('line', { x1: x, y1: y(0), x2: x, y2: y(st.e), class: 'upper' }), pose && el('line', { x1: x, y1: y(st.e), x2: x, y2: y(st.w), class: 'fore' }),
        [0, st.e, st.w].map((v) => el('circle', { cx: x, cy: y(v), r: 4, class: 'mark' })));
      return ht('figure', null, ht('div', { class: 'fig' + (selected ? ' sel' : '') }, svg), ht('figcaption', null, pose ? '자세 ' + pose.name : '표시만'));
    }
    function update() {
      const arm = G.armPoses(ORIGIN, SHOULDER, G.markDirection(st.e, L.focal_px), G.markDirection(st.w, L.focal_px), L.upper, L.fore);
      if (st.sel !== 'all' && !arm.poses.some((p) => p.name === st.sel)) st.sel = 'all';
      showE(st.e); showW(st.w);
      for (const b of buttons) {
        const name = b.dataset.pose;
        b.disabled = name !== 'all' && !arm.poses.some((p) => p.name === name);
        b.setAttribute('aria-pressed', String(name === st.sel));
      }
      const n = arm.poses.length, status = $('arm-status');
      status.className = 'status' + (n === 0 ? ' none' : n < 4 ? ' one' : '');
      status.textContent = arm.elbows.length === 0 ? '팔꿈치 광선이 원과 만나지 않아 들어맞는 자세가 없습니다.'
        : `들어맞는 자세는 ${n}개입니다. ` + arm.elbows.map((e) => `팔꿈치 후보 ${arm.elbows.length === 1 ? '하나' : e.index}에서 손목 ${e.wrists.length}개`).join(', ') + '.';
      $('arm-table').replaceChildren(...(n ? arm.poses.map((p) => ht('tr', p.name === st.sel ? { class: 'sel' } : null,
        ht('td', null, p.name), ht('td', { class: 'n' }, fx(p.elbowS, 3) + ' m'), ht('td', { class: 'n' }, fx(p.wristS, 3) + ' m')))
        : [ht('tr', null, ht('td', { colspan: 3 }, '들어맞는 자세가 없습니다.'))]));
      $('arm-photos').replaceChildren(...(n ? arm.poses.map((p) => photo(p, p.name === st.sel)) : [photo(null, false)]));
      side.redraw();
    }
    draggable(side.svg.parentNode, (name, x, y) => {
      const [z, v] = fr.inv(x, y);
      if (z <= 0.08) return;
      const r = name === 'elbow' ? L.elbow_mark_range : L.wrist_mark_range, mark = clamp(Math.round(L.focal_px * v / z), r[0], r[1]);
      if (name === 'elbow') st.e = mark; else st.w = mark;
      update();
    });
    for (const b of buttons) b.addEventListener('click', () => { st.sel = b.dataset.pose; update(); });
    root.querySelector('button[data-reset]').addEventListener('click', () => { Object.assign(st, first); update(); });
    update();
  }

  /* ---------- section 5: the class numbers ---------- */
  const P_FRONT = G.makeCamera(SET.camera, SET.target, SET.focal_px, SET.width, SET.height);
  const RAY_E = G.ray(P_FRONT, DATA.pixels.elbow), RAY_W = G.ray(P_FRONT, DATA.pixels.wrist), RAY_S = G.ray(P_FRONT, DATA.pixels.shoulder);
  const ARM3 = G.armPoses(RAY_E.center, PTS.shoulder, RAY_E.direction, RAY_W.direction, SET.upper, SET.fore);
  const pixelText = (uv) => `(${fx(uv[0], 2)}, ${fx(uv[1], 2)})`;

  function pushFigure(root) {
    const w = G.inside(PTS.shoulder, RAY_E.center, RAY_E.direction, SET.upper), half = Math.sqrt(w.disc);
    const s1 = w.s0 - half, s2 = w.s0 + half, gapCm = (s2 - s1) * 100, st = { push: SET.push * 100 };
    const fn = (s) => Math.hypot(s - w.s0, w.h);
    const graph = surface(root.querySelector('[data-role=graph]'), (W) => clamp(W * 0.5, 250, 340), (svg, W, H) => {
      const lab = labeler(svg, W, H);
      const q = plot(svg, W, H, { xr: [2.7, 3.5], yr: [0.1, 0.56], xticks: range(2.7, 3.5, 0.1), yticks: range(0.1, 0.5, 0.1), xfmt: (t) => fx(t, 1), yfmt: (t) => fx(t, 1),
        xlabel: '팔꿈치 픽셀의 광선 위에서 카메라까지의 거리 (m)', ylabel: '어깨까지의 거리 (m)', fn, tip: (x, y) => `카메라에서 ${fx(x, 3)} m, 어깨까지 ${fx(y, 3)} m` });
      const sPush = s2 + SET.push, sNow = s2 + st.push / 100, yA = q.Y(SET.upper);
      svg.append(el('line', { x1: q.left, y1: yA, x2: q.right, y2: yA, class: 'limit' }));
      const span = (a, b, y, text) => {                 // a measured stretch along the ray
        svg.append(el('path', { d: `M${q.X(a)} ${y - 5}V${y + 5}M${q.X(a)} ${y}H${q.X(b)}M${q.X(b)} ${y - 5}V${y + 5}`, class: 'span' }));
        lab.put(text, (q.X(a) + q.X(b)) / 2, y, 'b', 4, 'num strong');
      };
      span(s1, s2, yA + 20, fx(gapCm, 2) + ' cm');
      span(s2, sPush, yA + 46, fx(SET.push * 100, 0) + ' cm');
      svg.append(el('line', { x1: q.X(s2), y1: yA, x2: q.X(s2), y2: yA + 46, class: 'guide' }), el('line', { x1: q.X(s1), y1: yA, x2: q.X(s1), y2: yA + 20, class: 'guide' }),
        el('line', { x1: q.X(sPush), y1: q.Y(fn(sPush)), x2: q.X(sPush), y2: yA + 46, class: 'guide' }));
      const x = q.X(sPush), y = q.Y(fn(sPush));
      svg.append(el('path', { d: `M${x - 5} ${y - 5}L${x + 5} ${y + 5}M${x + 5} ${y - 5}L${x - 5} ${y + 5}`, class: 'cross' }));
      svg.append(el('circle', { cx: q.X(s1), cy: yA, r: 5.5, class: 'dot hollow' }), el('circle', { cx: q.X(s2), cy: yA, r: 5.5, class: 'dot e' }));
      svg.append(el('circle', { cx: q.X(sNow), cy: q.Y(fn(sNow)), r: 8, class: 'now' }));
      [[s1, SET.upper], [s2, SET.upper], [sPush, fn(sPush)]].forEach(([a, b]) => lab.dot(q.X(a), q.Y(b), 8));
      q.keepClear(lab);
      lab.put('후보 1', q.X(s1), yA, 'tl,t,l,bl,b', 8);
      lab.put('후보 2 (진짜 팔꿈치)', q.X(s2), yA, 'tr,t,br,r', 8);
      lab.put(`30 cm 민 점: 위팔 ${fx(fn(sPush), 3)} m`, x, y, 'l,tl,bl,t', 10);
      if (!lab.put('위팔 길이 0.30 m', q.right - 2, yA, 'tl,bl', 4, 't2', true)) lab.put('위팔 길이 0.30 m', q.left + 4, yA, 'tr,br', 4, 't2');   // at the right end, where the curve is far above
    });
    hoverable(graph.svg);
    const show = slider('push', (v) => (v > 0 ? '+' : '') + fx(v, Math.abs(v * 2 - Math.round(v * 2)) < 1e-9 ? 1 : 2) + ' cm', (v) => { st.push = v; update(); });
    function update() {
      const point = add(PTS.elbow, mul(RAY_E.direction, st.push / 100)), r = norm(sub(point, PTS.shoulder));
      show(st.push);
      $('push-px').textContent = pixelText(G.project(P_FRONT, point)) + '. 밀어도 그대로입니다';
      $('push-cam').textContent = fx(norm(sub(point, RAY_E.center)), 4) + ' m';
      $('push-sh').textContent = fx(r, 3) + ' m. ' + (Math.abs(r - SET.upper) < 5e-4 ? '위팔 길이 0.300 m와 같습니다' : `위팔 길이 0.300 m와 ${fx(Math.abs(r - SET.upper) * 100, 1)} cm 다릅니다`);
      graph.redraw();
    }
    for (const b of root.querySelectorAll('button[data-push]')) b.addEventListener('click', () => { st.push = b.dataset.push === 'gap' ? -gapCm : Number(b.dataset.push); update(); });
    update();
  }

  function viewFigure(root) {
    const T = [0.08, -0.3, 1.64];                               // the sketch looks at the middle of the arm
    const spanOf = (W) => (W < 420 ? 0.95 : 1.1);               // metres across the width
    const st = { phi: 90, follow: 'second', az: 0, el: 0, dist: 3 };
    const secondP = () => G.makeCamera(G.orbitPosition(st.phi), SET.target, SET.focal_px, SET.width, SET.height);
    const gapAt = (phi) => { const Q = G.makeCamera(G.orbitPosition(phi), SET.target, SET.focal_px, SET.width, SET.height); return norm(sub(G.project(Q, ARM3.elbows[1].point), G.project(Q, ARM3.elbows[0].point))); };
    const settle = () => {
      if (st.follow === 'top') Object.assign(st, { az: 90, el: 90, dist: 3 });
      else if (st.follow) Object.assign(st, G.viewFromEye(st.follow === 'front' ? SET.camera : G.orbitPosition(st.phi), T));
    };
    const holder = root.querySelector('[data-role=view]');
    const view = surface(holder, (W) => clamp(Math.round(W * 0.86), 250, 430), (svg, W, H) => {
      const F = W * st.dist / spanOf(W), lab = labeler(svg, W, H);
      const pr = (X) => { const [x, y, depth] = G.viewProject(st, T, X, F); return [W / 2 + x, H / 2 + y, depth]; };
      const line = (a, b, cls) => {                 // drawn only where it lies inside the picture
        const p = pr(a), q = pr(b);
        if (p[2] <= 0.05 || q[2] <= 0.05) return;
        let t0 = 0, t1 = 1;
        const dx = q[0] - p[0], dy = q[1] - p[1];
        for (const [den, num] of [[-dx, p[0]], [dx, W - p[0]], [-dy, p[1]], [dy, H - p[1]]]) {
          if (Math.abs(den) < 1e-12) { if (num < 0) return; continue; }
          const t = num / den;
          if (den < 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t);
        }
        if (t0 >= t1) return;
        svg.append(el('line', { x1: (p[0] + t0 * dx).toFixed(1), y1: (p[1] + t0 * dy).toFixed(1), x2: (p[0] + t1 * dx).toFixed(1), y2: (p[1] + t1 * dy).toFixed(1), class: cls }));
      };
      for (const [i, j] of PTS.bones) if (!((i === 6 && j === 8) || (i === 8 && j === 10))) line(PTS.keypoints[i], PTS.keypoints[j], 'skel');
      const head = pr(mul(add(PTS.keypoints[3], PTS.keypoints[4]), 0.5));          // midway between the ears
      if (head[2] > 0.05) svg.append(el('circle', { cx: head[0].toFixed(1), cy: head[1].toFixed(1), r: (F * 0.1 / head[2]).toFixed(1), class: 'skel' }));
      for (const r of [RAY_S, RAY_E, RAY_W]) line(add(r.center, mul(r.direction, 1.2)), add(r.center, mul(r.direction, 4.8)), r === RAY_S ? 'ray thin' : 'ray');
      for (const e of ARM3.elbows) line(PTS.shoulder, e.point, 'upper');
      for (const p of ARM3.poses) line(p.elbow, p.wrist, 'fore');
      const groups = [];
      const note = (X, name, kind) => {
        const p = pr(X), g = groups.find((o) => o.kind === kind && Math.hypot(o.x - p[0], o.y - p[1]) < 3);
        if (g) g.names.push(name); else groups.push({ x: p[0], y: p[1], names: [name], kind });
      };
      note(PTS.shoulder, '어깨', 's');
      ARM3.elbows.forEach((e) => note(e.point, String(e.index), 'e'));
      ARM3.poses.forEach((p) => note(p.wrist, p.name, 'w'));
      for (const g of groups) { svg.append(el('circle', { cx: g.x.toFixed(1), cy: g.y.toFixed(1), r: 5, class: 'dot ' + (g.kind === 's' ? '' : g.kind) })); lab.dot(g.x, g.y, 7); }
      // the name of an elbow dot goes on the side that points away from the other elbow dot. (With a fixed side,
      // "팔꿈치 1" stood next to the dot of candidate 2 in every view in which candidate 1 is the right one of the two.)
      const elbowDots = groups.filter((g) => g.kind === 'e');
      const awayFrom = (g) => {
        const other = elbowDots.find((o) => o !== g);
        if (!other) return 'l,tl,bl,b';
        const ux = g.x - other.x, uy = g.y - other.y;
        if (Math.abs(ux) >= Math.abs(uy)) return ux < 0 ? 'bl,tl,l,t,b' : 'br,tr,r,t,b';   // off the ray that runs through both dots
        return uy < 0 ? 'tl,tr,t,l,r' : 'bl,br,b,l,r';
      };
      for (const g of groups) {
        if (g.kind === 's') lab.put('어깨', g.x, g.y, 'b,r,l,br', 8);
        else if (g.kind === 'e') lab.put(g.names.length === 2 ? '팔꿈치 1과 2' : '팔꿈치 ' + g.names[0], g.x, g.y, awayFrom(g), 9);
        else lab.put(g.names.length === 4 ? '손목 넷 모두' : g.names.join(', '), g.x, g.y, 't,tr,tl,r,l', 9, g.names.length === 4 ? '' : 'num strong');
      }
      // which way the world axes point in this view: the person faces +x, +y is to the left of the person, +z is up
      const ax = G.viewAxes(st.az, st.el), o = [48, H - 44];
      for (const [name, v] of [['앞', [1, 0, 0]], ['왼쪽', [0, 1, 0]], ['위', [0, 0, 1]]]) {
        const tip = [o[0] + 22 * dot(v, ax.right), o[1] + 22 * dot(v, ax.down)];
        if (Math.hypot(tip[0] - o[0], tip[1] - o[1]) < 6) continue;        // an axis seen end-on
        svg.append(el('line', { x1: o[0], y1: o[1], x2: tip[0].toFixed(1), y2: tip[1].toFixed(1), class: 'axis-arrow' }));
        lab.put(name, tip[0], tip[1], Math.abs(tip[1] - o[1]) > Math.abs(tip[0] - o[0]) ? (tip[1] < o[1] ? 't,r,l' : 'b,r,l') : (tip[0] >= o[0] ? 'r,t,b' : 'l,t,b'), 3, 't2');
      }
      // name the camera side of the elbow ray when the ray shows as a line
      let spot = null;
      for (let s = 2.8; s >= 0.6; s -= 0.05) { const p = pr(add(RAY_E.center, mul(RAY_E.direction, s))); if (p[2] > 0.05 && p[0] > 60 && p[0] < W - 60 && p[1] > 24 && p[1] < H - 24) spot = p; else break; }
      const e2 = pr(ARM3.elbows[1].point);
      if (spot && Math.hypot(spot[0] - e2[0], spot[1] - e2[1]) > 70) lab.put('정면 카메라 쪽', spot[0], spot[1], 't,b,tr,tl', 8, 't2', true);   // only where there is room
    });
    const chart = surface(root.querySelector('[data-role=gapchart]'), (W) => clamp(W * 0.5, 190, 230), (svg, W, H) => {
      const lab = labeler(svg, W, H);
      const q = plot(svg, W, H, { xr: [0, 90], yr: [0, 28], xticks: range(0, 90, 15), yticks: [0, 10, 20], xfmt: (t) => fx(t, 0), yfmt: (t) => fx(t, 0),
        xlabel: '둘째 카메라 각도 (도)', ylabel: '픽셀 간격', fn: gapAt, tip: (x, y) => `${fx(x, 0)}도에서 ${fx(y, 2)}픽셀` });
      const g = gapAt(st.phi);
      svg.append(el('line', { x1: q.X(st.phi), y1: q.Y(g), x2: q.X(st.phi), y2: q.bottom, class: 'guide' }), el('circle', { cx: q.X(st.phi), cy: q.Y(g), r: 6, class: 'mark' }));
      lab.keep(q.X(st.phi), q.Y(g), 8);
      q.keepClear(lab);
      lab.put(fx(g, 2) + '픽셀', q.X(st.phi), q.Y(g), 'tl,l,t,tr,br,r', 9, 'num strong');
    });
    hoverable(chart.svg);
    view.svg.setAttribute('data-drag', 'turn');
    const viewButtons = [...root.querySelectorAll('button[data-view]')];
    const showAz = slider('view-az', (v) => fx(v, 0) + '도', (v) => { st.az = -v; st.follow = null; update(); });
    const showEl = slider('view-el', (v) => fx(v, 0) + '도', (v) => { st.el = v; st.follow = null; update(); });
    const showPhi = slider('cam2-phi', (v) => fx(v, 0) + '도', (v) => { st.phi = v; update(); });
    const rows = [['어깨', PTS.shoulder], ...ARM3.elbows.map((e) => ['팔꿈치 후보 ' + e.index + (e.index === 2 ? ' (진짜)' : ''), e.point]),
      ...ARM3.poses.map((p) => ['손목 ' + p.name + (p.name === '2-2' ? ' (진짜)' : ''), p.wrist])];
    function update() {
      settle();
      const Q = secondP(), gap = gapAt(st.phi);
      showAz(Math.round(-st.az)); showEl(Math.round(st.el)); showPhi(st.phi);
      for (const b of viewButtons) b.setAttribute('aria-pressed', String(b.dataset.view === st.follow));
      $('px-table').replaceChildren(...rows.map(([name, X]) => ht('tr', null, ht('td', null, name),
        ht('td', { class: 'n' }, pixelText(G.project(P_FRONT, X))), ht('td', { class: 'n' }, pixelText(G.project(Q, X))))));
      $('cam2-gap').textContent = `${fx(st.phi, 0)}도에서 ${fx(gap, 2)}픽셀`;
      $('view-status').textContent = st.follow === 'front' ? '정면 카메라 자리에서 본 모습입니다. 네 자세가 한 팔로 겹칩니다.'
        : st.follow === 'second' ? `둘째 카메라 자리(${fx(st.phi, 0)}도)에서 본 모습입니다. 그 카메라의 사진에서 두 팔꿈치 후보는 ${fx(gap, 2)}픽셀 떨어져 있습니다.`
          : st.follow === 'top' ? '위에서 내려다본 모습입니다. 왼쪽이 정면 카메라 쪽이고, 후보들이 광선 위에 앞뒤로 놓여 있습니다.'
            : '직접 돌린 자리에서 본 모습입니다.';
      view.redraw(); chart.redraw();
    }
    draggable(view.svg, (name, x, y, dx, dy, e) => {
      if (!dx && !dy) return;
      st.follow = null;
      st.az = ((st.az - dx * 0.45 + 540) % 360) - 180;
      if (e.pointerType !== 'touch') st.el = clamp(st.el + dy * 0.45, -20, 90);      // on a phone, up and down scrolls the page
      update();
    });
    for (const b of viewButtons) b.addEventListener('click', () => { st.follow = b.dataset.view; update(); });
    update();
  }

  /* ---------- the contents rail, and formulas that are wider than a phone ---------- */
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
  /* a table or a code block that is wider than its box scrolls sideways inside it: make it reachable by keyboard */
  function fitScrollers() {
    for (const box of document.querySelectorAll('main .tbl, main pre')) {
      if (box.scrollWidth > box.clientWidth + 1) fill(box, { tabindex: '0', role: 'region', 'aria-label': box.dataset.name || (box.tagName !== 'PRE' ? '옆으로 넘기는 표' : box.classList.contains('out') ? '옆으로 넘기는 출력' : '옆으로 넘기는 코드') }, []);
      else { box.removeAttribute('tabindex'); box.removeAttribute('role'); box.removeAttribute('aria-label'); }
    }
  }
  function start() {
    const figures = { still: stillFigure, ray: rayFigure, circle: circleFigure, arm: armFigure, push: pushFigure, view: viewFigure };
    for (const root of document.querySelectorAll('[data-fig]')) {
      try { figures[root.dataset.fig](root); } catch (err) { console.error('figure ' + root.dataset.fig, err); }
    }
    buildToc();
    fitScrollers();
    window.addEventListener('resize', fitScrollers);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { for (const redraw of SURFACES) redraw(); fitScrollers(); });
    let tries = 0;
    const waitMath = () => {
      if (window.MathJax && MathJax.startup && MathJax.startup.promise) { MathJax.startup.promise.then(fitMath); window.addEventListener('resize', fitMath); }
      else if (++tries < 50) setTimeout(waitMath, 200);
    };
    waitMath();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
