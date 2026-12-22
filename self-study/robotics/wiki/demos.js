/* Interactive demos for the translated Wikipedia articles. Vanilla JS + inline SVG.
   Every <figure class="demo" data-demo="NAME"> on the page is filled by DEMOS[NAME]. */
(function () {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const D2R = Math.PI / 180, R2D = 180 / Math.PI;
  const L1 = 0.4, L2 = 0.3; // textbook arm (m)

  // ---------- small helpers ----------
  function h(tag, attrs, parent, text) {
    const e = document.createElement(tag);
    if (attrs) for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function s(tag, attrs, parent, text) {
    const e = document.createElementNS(NS, tag);
    if (attrs) for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  const f = (x, n = 3) => (Math.abs(x) < 0.5 * Math.pow(10, -n) ? 0 : x).toFixed(n);
  const fs = (x, n = 3) => { const t = f(x, n); return (t[0] === '-' ? '' : ' ') + t; };
  const deg = (x, n = 1) => f(x * R2D, n) + '°';
  const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

  function frame(fig, title, sub, wide) {
    fig.textContent = '';
    const head = h('div', { class: 'demo-head' }, fig);
    h('h6', null, head, title);
    if (sub) h('span', null, head, sub);
    const body = h('div', { class: 'demo-body' + (wide ? ' wide' : '') }, fig);
    return body;
  }
  function stage(parent, w, hgt, label) {
    const box = h('div', { class: 'stage' }, parent);
    const svg = s('svg', { viewBox: `0 0 ${w} ${hgt}`, role: 'img', 'aria-label': label }, box);
    return svg;
  }
  function svgPoint(svg, ev) {
    const pt = svg.createSVGPoint();
    pt.x = ev.clientX; pt.y = ev.clientY;
    return pt.matrixTransform(svg.getScreenCTM().inverse());
  }
  // drag handles: pick(x, y) returns a key or null; move(key, x, y)
  function draggable(svg, pick, move) {
    let key = null;
    svg.addEventListener('pointerdown', (ev) => {
      const p = svgPoint(svg, ev);
      key = pick(p.x, p.y);
      if (key != null) { svg.setPointerCapture(ev.pointerId); ev.preventDefault(); move(key, p.x, p.y); }
    });
    svg.addEventListener('pointermove', (ev) => { if (key == null) return; const p = svgPoint(svg, ev); move(key, p.x, p.y); });
    const end = () => { key = null; };
    svg.addEventListener('pointerup', end); svg.addEventListener('pointercancel', end);
  }
  // The same handles from the keyboard: an arrow key moves the focused handle by 5 px, with Shift by 20 px. items() lists the
  // handles that the figure shows now, each as [key, name, [x, y], its position in words]; the returned function puts the
  // focus rings on them and is called after every drawing (the rings stay while the drawing is cleared, so the focus stays).
  function keyHandles(svg, items, move) {
    svg.setAttribute('role', 'group');
    const rings = {};
    const STEP = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    return () => {
      const shown = items();
      for (const k in rings) rings[k].style.display = shown.some((it) => it[0] === k) ? '' : 'none';
      shown.forEach(([k, name, at, words]) => {
        let ring = rings[k];
        if (!ring) {
          ring = rings[k] = s('circle', { r: 15, class: 'keyring', tabindex: 0, role: 'slider', 'aria-label': name + ', 화살표 키로 옮깁니다' }, svg);
          ring.addEventListener('keydown', (ev) => {
            const d = STEP[ev.key], px = ev.shiftKey ? 20 : 5;
            if (!d || ev.ctrlKey || ev.altKey || ev.metaKey) return;
            ev.preventDefault();
            move(k, +ring.getAttribute('cx') + d[0] * px, +ring.getAttribute('cy') + d[1] * px);
          });
        }
        ring.setAttribute('cx', at[0]); ring.setAttribute('cy', at[1]);
        ring.setAttribute('aria-valuenow', Math.round(at[0])); ring.setAttribute('aria-valuetext', words);
      });
    };
  }
  function slider(parent, id, label, min, max, step, value, unit, oninput) {
    const row = h('div', { class: 'ctl' }, parent);
    h('label', { for: id }, row, label);
    const out = h('output', { for: id }, row);
    const inp = h('input', { type: 'range', id, min, max, step, value }, row);
    const show = () => { out.textContent = (+inp.value).toFixed(step < 1 ? (step < 0.1 ? 2 : 1) : 0) + (unit || ''); };
    inp.addEventListener('input', () => { show(); oninput(); });
    show();
    return { get v() { return +inp.value; }, set v(x) { inp.value = x; show(); }, el: inp };
  }
  function buttons(parent, list) {
    const row = h('div', { class: 'btns' }, parent);
    list.forEach(([text, fn]) => { const b = h('button', { type: 'button' }, row, text); b.addEventListener('click', fn); });
    return row;
  }
  function seg(parent, id, items, value, onchange) {
    const row = h('div', { class: 'seg', role: 'group', id }, parent);
    const bs = items.map(([key, text]) => {
      const b = h('button', { type: 'button', 'aria-pressed': String(key === value), id: id + '-' + key }, row, text);
      b.addEventListener('click', () => { bs.forEach((x) => x.setAttribute('aria-pressed', 'false')); b.setAttribute('aria-pressed', 'true'); onchange(key); });
      return b;
    });
    return row;
  }
  function check(parent, id, label, value, onchange) {
    const row = h('label', { class: 'check', for: id }, parent);
    const c = h('input', { type: 'checkbox', id }, row);
    c.checked = value;
    h('span', null, row, label);
    c.addEventListener('change', () => onchange(c.checked));
    return c;
  }
  const clear = (g) => { while (g.firstChild) g.removeChild(g.firstChild); };
  const line = (g, a, b, cls, extra) => s('line', Object.assign({ x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: cls, 'stroke-width': 2 }, extra || {}), g);
  const circ = (g, c, r, cls, extra) => s('circle', Object.assign({ cx: c[0], cy: c[1], r, class: cls }, extra || {}), g);
  const text = (g, p, t, cls, extra) => s('text', Object.assign({ x: p[0], y: p[1], class: cls }, extra || {}), g, t);
  const poly = (g, pts, cls, extra, closed) => s(closed ? 'polygon' : 'polyline', Object.assign({ points: pts.map((p) => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' '), class: cls }, extra || {}), g);
  function arcPath(c, r, a0, a1) { // screen angles (y down): a measured counter-clockwise on screen
    const n = Math.max(2, Math.ceil(Math.abs(a1 - a0) / 0.08));
    const pts = [];
    for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; pts.push([c[0] + r * Math.cos(a), c[1] - r * Math.sin(a)]); }
    return pts;
  }
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
  const len = (a) => Math.hypot(a[0], a[1]);
  const angAt = (p, q, r) => { // angle at p between p->q and p->r
    const u = sub(q, p), v = sub(r, p);
    return Math.acos(Math.max(-1, Math.min(1, (u[0] * v[0] + u[1] * v[1]) / (len(u) * len(v)))));
  };
  const scrAng = (from, to) => Math.atan2(-(to[1] - from[1]), to[0] - from[0]);
  function angleArc(g, at, p1, p2, r, cls) {
    let a0 = scrAng(at, p1), a1 = scrAng(at, p2);
    let d = wrap(a1 - a0);
    poly(g, arcPath(at, r, a0, a0 + d), cls, { 'stroke-width': 2 });
    return a0 + d / 2;
  }

  // 3-D helpers (right-handed, z up). View: azimuth az, elevation el (radians).
  const v3 = {
    add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
    sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
    mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k],
    dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
    cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
    norm: (a) => Math.hypot(a[0], a[1], a[2]),
  };
  const m3 = {
    mul: (A, B) => A.map((r) => [0, 1, 2].map((j) => r[0] * B[0][j] + r[1] * B[1][j] + r[2] * B[2][j])),
    vec: (A, v) => A.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]),
    col: (A, j) => [A[0][j], A[1][j], A[2][j]],
    rx: (t) => [[1, 0, 0], [0, Math.cos(t), -Math.sin(t)], [0, Math.sin(t), Math.cos(t)]],
    ry: (t) => [[Math.cos(t), 0, Math.sin(t)], [0, 1, 0], [-Math.sin(t), 0, Math.cos(t)]],
    rz: (t) => [[Math.cos(t), -Math.sin(t), 0], [Math.sin(t), Math.cos(t), 0], [0, 0, 1]],
  };
  const m4 = {
    id: () => [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
    mul: (A, B) => A.map((r) => [0, 1, 2, 3].map((j) => r[0] * B[0][j] + r[1] * B[1][j] + r[2] * B[2][j] + r[3] * B[3][j])),
    fromR: (R, p) => [[R[0][0], R[0][1], R[0][2], p[0]], [R[1][0], R[1][1], R[1][2], p[1]], [R[2][0], R[2][1], R[2][2], p[2]], [0, 0, 0, 1]],
    pt: (T, p) => [0, 1, 2].map((i) => T[i][0] * p[0] + T[i][1] * p[1] + T[i][2] * p[2] + T[i][3]),
    col: (T, j) => [T[0][j], T[1][j], T[2][j]],
  };
  function makeView(az, el, scale, cx, cy) {
    const v = { az, el, scale, cx, cy, az0: az, el0: el };
    v.proj = (p) => {
      const ca = Math.cos(v.az), sa = Math.sin(v.az), ce = Math.cos(v.el), se = Math.sin(v.el);
      const sx = -sa * p[0] + ca * p[1];
      const sy = -se * ca * p[0] - se * sa * p[1] + ce * p[2];
      const depth = ce * ca * p[0] + ce * sa * p[1] + se * p[2];
      return [v.cx + v.scale * sx, v.cy - v.scale * sy, depth];
    };
    return v;
  }
  function orbit(svg, view, redraw, extraPick) {
    let last = null, mode = null;
    svg.addEventListener('pointerdown', (ev) => {
      const p = svgPoint(svg, ev);
      mode = extraPick ? extraPick(p.x, p.y) : null;
      last = [ev.clientX, ev.clientY];
      svg.setPointerCapture(ev.pointerId);
      ev.preventDefault();
    });
    svg.addEventListener('pointermove', (ev) => {
      if (!last) return;
      if (mode) { const p = svgPoint(svg, ev); mode(p.x, p.y); return; }
      view.az -= (ev.clientX - last[0]) * 0.01;
      view.el = Math.max(-1.45, Math.min(1.45, view.el + (ev.clientY - last[1]) * 0.01));
      last = [ev.clientX, ev.clientY];
      redraw();
    });
    const end = () => { last = null; mode = null; };
    svg.addEventListener('pointerup', end); svg.addEventListener('pointercancel', end);
  }
  function axes3(g, view, T, size, opts) {
    opts = opts || {};
    const o = m4.pt(T, [0, 0, 0]);
    const names = ['x', 'y', 'z'];
    [0, 1, 2].forEach((j) => {
      const e = [0, 0, 0]; e[j] = size;
      const tip = m4.pt(T, e);
      const a = view.proj(o), b = view.proj(tip);
      line(g, a, b, 's-' + names[j], { 'stroke-width': opts.w || 2.5, 'stroke-opacity': opts.op == null ? 1 : opts.op });
      if (opts.label) text(g, [b[0] + 3, b[1] - 3], names[j] + opts.label, 't-' + names[j], { 'fill-opacity': opts.op == null ? 1 : opts.op });
    });
    return view.proj(o);
  }
  function matText(M, n, w) {
    return M.map((r) => r.map((x) => fs(x, n).padStart(w || 7)).join(' ')).join('\n');
  }

  // ---------- 1. law of cosines ----------
  function demoCos(fig) {
    const body = frame(fig, '코사인 법칙: 삼각형을 끌어 보기', '꼭짓점이나 목표점을 끌거나, Tab으로 고른 뒤 화살표 키로 옮겨 보십시오');
    const W = 520, H = 360;
    const left = h('div', null, body);
    const svg = stage(left, W, H, '코사인 법칙 삼각형');
    const ctr = h('div', { class: 'controls' }, body);
    let mode = 'tri';
    seg(ctr, 'cos-mode', [['tri', '일반 삼각형'], ['arm', '2링크 팔 역기구학']], mode, (k) => { mode = k; draw(); });
    const out = h('pre', { class: 'readout' }, ctr);
    const status = h('div', { class: 'status info' }, ctr);
    const note = h('p', { class: 'demo-note' }, fig);
    const g = s('g', null, svg);
    const P = { A: [250, 80], B: [430, 290], C: [110, 290] };
    const O = [230, 250], SC = 300; // arm mode: shoulder pixel and px per metre
    let target = [0.5, 0.3];
    const toPx = (p) => [O[0] + SC * p[0], O[1] - SC * p[1]];
    draggable(svg, (x, y) => {
      if (mode === 'arm') return 'T';
      let best = null, bd = 30;
      for (const k in P) { const d = Math.hypot(P[k][0] - x, P[k][1] - y); if (d < bd) { bd = d; best = k; } }
      return best;
    }, moveTo);
    function moveTo(k, x, y) {
      x = Math.max(10, Math.min(W - 10, x)); y = Math.max(10, Math.min(H - 10, y));
      if (k === 'T') target = [(x - O[0]) / SC, (O[1] - y) / SC]; else P[k] = [x, y];
      draw();
    }
    const rings = keyHandles(svg, () => (mode === 'arm' ? [['T', '목표점', toPx(target), `x ${f(target[0], 2)} m, y ${f(target[1], 2)} m`]]
      : Object.keys(P).map((k) => [k, '꼭짓점 ' + k, P[k], `x ${Math.round(P[k][0])}, y ${Math.round(P[k][1])}`])), moveTo);
    function drawTri() {
      const { A, B, C } = P;
      const a = len(sub(B, C)) / 100, b = len(sub(A, C)) / 100, c = len(sub(A, B)) / 100;
      const gam = angAt(C, A, B);
      poly(g, [A, B, C], 'f-accsoft', { 'stroke-width': 2 }, true);
      const mid = angleArc(g, C, B, A, 30, 's-b');
      text(g, [C[0] + 44 * Math.cos(mid) - 4, C[1] - 44 * Math.sin(mid) + 4], 'γ', 't-b');
      const lab = (p, q, t) => { const m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; text(g, [m[0] + 6, m[1] - 6], t, 't-lab'); };
      lab(B, C, 'a'); lab(A, C, 'b'); lab(A, B, 'c');
      for (const k in P) { circ(g, P[k], 9, 'handle'); text(g, [P[k][0] + 12, P[k][1] - 10], k, 't-lab', { 'font-weight': 700 }); }
      const rhs = a * a + b * b - 2 * a * b * Math.cos(gam);
      out.textContent = `a = ${f(a, 2)}   b = ${f(b, 2)}   c = ${f(c, 2)}\nγ = ${deg(gam)}   cos γ = ${f(Math.cos(gam), 4)}\n\nc²                 = ${f(c * c, 4)}\na² + b² − 2ab cos γ = ${f(rhs, 4)}`;
      const right = Math.abs(gam * R2D - 90) < 1;
      status.className = 'status ' + (right ? 'ok' : 'info');
      status.textContent = right ? 'γ가 직각에 가깝습니다. cos γ ≈ 0이라 피타고라스 정리 c² = a² + b²가 됩니다.' :
        (gam > Math.PI / 2 ? 'γ가 둔각입니다. cos γ < 0이라 c²이 a² + b²보다 큽니다.' : 'γ가 예각입니다. cos γ > 0이라 c²이 a² + b²보다 작습니다.');
      note.textContent = '길이는 화면 100픽셀을 1로 잰 값입니다. 두 줄의 값은 꼭짓점을 어디로 옮기든 같습니다.';
    }
    function drawArm() {
      const [x, y] = target, r = Math.hypot(x, y);
      circ(g, O, SC * (L1 + L2), 's-ghost dashed', { 'stroke-width': 1.5 });
      circ(g, O, SC * (L1 - L2), 's-ghost dashed', { 'stroke-width': 1.5 });
      text(g, [O[0] + SC * 0.7 * 0.71 + 6, O[1] - SC * 0.7 * 0.71], 'r = L1 + L2 = 0.7', 't-sm');
      line(g, [0, O[1]], [W, O[1]], 's-ghost', { 'stroke-width': 1 });
      const c2 = (r * r - L1 * L1 - L2 * L2) / (2 * L1 * L2);
      const T = toPx(target);
      let msg, cls = 'info';
      if (Math.abs(c2) > 1) {
        line(g, O, T, 's-bad dashed');
        msg = c2 > 1 ? '목표가 r = 0.7 m 밖에 있습니다. cos θ₂ > 1이라 답이 없습니다.' : '목표가 r = 0.1 m 안쪽 구멍에 있습니다. cos θ₂ < −1이라 답이 없습니다.';
        cls = 'warn';
        out.textContent = `목표 (x, y) = (${f(x, 3)}, ${f(y, 3)})\nr = ${f(r, 4)} m\ncos θ₂ = (r² − L1² − L2²)/(2 L1 L2)\n       = ${f(c2, 4)}  (|값| > 1)`;
      } else {
        const sols = [1, -1].map((sgn) => {
          const t2 = sgn * Math.acos(c2);
          const t1 = Math.atan2(y, x) - Math.atan2(L2 * Math.sin(t2), L1 + L2 * Math.cos(t2));
          return { t1: wrap(t1), t2, E: [L1 * Math.cos(t1), L1 * Math.sin(t1)] };
        });
        const sb = sols[1], sa = sols[0];
        line(g, O, toPx(sb.E), 's-b dashed', { 'stroke-width': 4 }); line(g, toPx(sb.E), T, 's-b dashed', { 'stroke-width': 4 });
        const E = toPx(sa.E);
        poly(g, [O, E, T], 'f-asoft', null, true);
        line(g, O, T, 's-ink2 dashed', { 'stroke-width': 1.5 });
        line(g, O, E, 's-a', { 'stroke-width': 5 }); line(g, E, T, 's-a', { 'stroke-width': 5 });
        const mid = angleArc(g, E, O, T, 26, 's-acc');
        text(g, [E[0] + 40 * Math.cos(mid) - 4, E[1] - 40 * Math.sin(mid) + 4], 'γ', 't-lab', { 'font-weight': 700 });
        const lab = (p, q, t, cls2) => { const m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; text(g, [m[0] + 6, m[1] + 16], t, cls2); };
        lab(O, E, 'L1', 't-a'); lab(E, T, 'L2', 't-a'); lab(O, T, 'r', 't-lab');
        circ(g, O, 5, 'f-ink'); circ(g, E, 5, 'f-a');
        const gam = Math.PI - Math.abs(sa.t2);
        msg = Math.abs(c2) > 0.999 ? '두 답이 거의 하나로 겹칩니다. 팔을 다 펴거나 다 접은 자세 근처입니다.' : '답이 두 개입니다. 파란 실선이 θ₂ > 0, 주황 점선이 θ₂ < 0인 팔꿈치입니다.';
        out.textContent = `목표 (x, y) = (${f(x, 3)}, ${f(y, 3)})   r = ${f(r, 4)} m\n` +
          `r² = L1² + L2² − 2 L1 L2 cos γ\nγ (팔꿈치 안쪽 각) = ${deg(gam, 2)}\nθ₂ = 180° − γ = ±${deg(Math.abs(sa.t2), 2)}\ncos θ₂ = ${f(c2, 5)}\n\n` +
          `답 1 (θ₂ > 0): θ₁ = ${deg(sa.t1, 2)}, θ₂ = ${deg(sa.t2, 2)}\n답 2 (θ₂ < 0): θ₁ = ${deg(sb.t1, 2)}, θ₂ = ${deg(sb.t2, 2)}`;
      }
      circ(g, T, 9, 'handle');
      status.className = 'status ' + cls; status.textContent = msg;
      note.textContent = 'L1 = 0.4 m, L2 = 0.3 m (교재의 팔). 팔꿈치 관절각 θ₂는 위팔 연장선에서 꺾인 각이라 γ = 180° − θ₂입니다. 목표 (0.5, 0.3)에서 cos θ₂ = 0.375, θ₂ = ±67.98°입니다.';
    }
    function draw() { clear(g); if (mode === 'tri') drawTri(); else drawArm(); rings(); }
    draw();
  }

  // ---------- 2. law of sines ----------
  function demoSines(fig) {
    const body = frame(fig, '사인 법칙과 외접원', '꼭짓점을 끌거나, Tab으로 고른 뒤 화살표 키로 옮겨 보십시오');
    const W = 520, H = 400;
    const left = h('div', null, body);
    const svg = stage(left, W, H, '사인 법칙 삼각형과 외접원');
    const ctr = h('div', { class: 'controls' }, body);
    let showProof = true, showAmb = false;
    check(ctr, 'sin-proof', '지름 AD 작도 (증명 그림)', showProof, (v) => { showProof = v; draw(); });
    check(ctr, 'sin-amb', '모호한 경우: 같은 a, c, α로 만든 삼각형 ABC′', showAmb, (v) => { showAmb = v; draw(); });
    const out = h('pre', { class: 'readout' }, ctr);
    const status = h('div', { class: 'status info' }, ctr);
    const g = s('g', null, svg);
    const P = { A: [150, 300], B: [390, 300], C: [300, 120] };
    draggable(svg, (x, y) => {
      let best = null, bd = 30;
      for (const k in P) { const d = Math.hypot(P[k][0] - x, P[k][1] - y); if (d < bd) { bd = d; best = k; } }
      return best;
    }, moveTo);
    function moveTo(k, x, y) { P[k] = [Math.max(10, Math.min(W - 10, x)), Math.max(10, Math.min(H - 10, y))]; draw(); }
    const rings = keyHandles(svg, () => Object.keys(P).map((k) => [k, '꼭짓점 ' + k, P[k], `x ${Math.round(P[k][0])}, y ${Math.round(P[k][1])}`]), moveTo);
    function circumcenter(A, B, C) {
      const d = 2 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1]) + C[0] * (A[1] - B[1]));
      if (Math.abs(d) < 1e-6) return null;
      const a2 = A[0] * A[0] + A[1] * A[1], b2 = B[0] * B[0] + B[1] * B[1], c2 = C[0] * C[0] + C[1] * C[1];
      return [(a2 * (B[1] - C[1]) + b2 * (C[1] - A[1]) + c2 * (A[1] - B[1])) / d, (a2 * (C[0] - B[0]) + b2 * (A[0] - C[0]) + c2 * (B[0] - A[0])) / d];
    }
    function draw() { clear(g); drawAll(); rings(); }
    function drawAll() {
      const { A, B, C } = P;
      const O = circumcenter(A, B, C);
      if (!O) { out.textContent = '세 점이 한 직선 위에 있습니다.'; for (const k in P) circ(g, P[k], 9, 'handle'); return; }
      const R = len(sub(A, O));
      circ(g, O, R, 's-ghost', { 'stroke-width': 1.5 });
      circ(g, O, 3.5, 'f-ink'); text(g, [O[0] + 6, O[1] - 6], 'O', 't-sm');
      const a = len(sub(B, C)), b = len(sub(A, C)), c = len(sub(A, B));
      const al = angAt(A, B, C), be = angAt(B, A, C), ga = angAt(C, A, B);
      if (showAmb) {
        const u = sub(C, A).map((x) => x / b), w = sub(A, B);
        const pb = u[0] * w[0] + u[1] * w[1], qc = w[0] * w[0] + w[1] * w[1] - a * a;
        const disc = pb * pb - qc;
        let msg = '지금 a, c, α로는 삼각형이 하나만 만들어집니다. C를 움직여 a < c이고 α가 예각이 되게 해 보십시오.';
        if (disc > 0) {
          const ts = [-pb - Math.sqrt(disc), -pb + Math.sqrt(disc)];
          const tOther = Math.abs(ts[0] - b) < Math.abs(ts[1] - b) ? ts[1] : ts[0];
          if (tOther > 1) {
            const C2 = [A[0] + u[0] * tOther, A[1] + u[1] * tOther];
            poly(g, [A, B, C2], 'f-bsoft dashed', { 'stroke-width': 2 }, true);
            circ(g, B, a, 's-b dashed', { 'stroke-width': 1, 'stroke-opacity': 0.6 });
            text(g, [C2[0] + 10, C2[1] + 4], 'C′', 't-b');
            msg = `ABC와 ABC′ 모두 변 a = ${f(a / 100, 2)}, c = ${f(c / 100, 2)}, 각 α = ${deg(al)}를 가집니다. sin γ만으로는 γ = ${deg(ga)}와 ${deg(Math.PI - ga)}를 구별할 수 없습니다.`;
          }
        }
        status.textContent = msg;
      } else {
        status.textContent = '세 비율은 꼭짓점을 어디로 옮기든 모두 외접원의 지름 2R과 같습니다.';
      }
      poly(g, [A, B, C], 'f-accsoft', { 'stroke-width': 2 }, true);
      if (showProof) {
        const D = [2 * O[0] - A[0], 2 * O[1] - A[1]];
        line(g, A, D, 's-a dashed', { 'stroke-width': 1.5 });
        line(g, D, B, 's-a', { 'stroke-width': 1.5 });
        circ(g, D, 4, 'f-a'); text(g, [D[0] + 8, D[1] + 4], 'D', 't-a');
        const md = angleArc(g, D, A, B, 18, 's-a');
        text(g, [D[0] + 30 * Math.cos(md) - 4, D[1] - 30 * Math.sin(md) + 4], 'δ', 't-a');
      }
      const lab = (p, q, t) => { const m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; text(g, [m[0] + 6, m[1] - 6], t, 't-lab'); };
      lab(B, C, 'a'); lab(A, C, 'b'); lab(A, B, 'c');
      const angLab = (V, p, q, t) => { const md = angleArc(g, V, p, q, 22, 's-b'); text(g, [V[0] + 36 * Math.cos(md) - 4, V[1] - 36 * Math.sin(md) + 4], t, 't-b'); };
      angLab(A, B, C, 'α'); angLab(B, C, A, 'β'); angLab(C, A, B, 'γ');
      for (const k in P) { circ(g, P[k], 9, 'handle'); text(g, [P[k][0] + 12, P[k][1] - 10], k, 't-lab', { 'font-weight': 700 }); }
      out.textContent = `a / sin α = ${f(a / 100 / Math.sin(al), 4)}\nb / sin β = ${f(b / 100 / Math.sin(be), 4)}\nc / sin γ = ${f(c / 100 / Math.sin(ga), 4)}\n2R        = ${f(2 * R / 100, 4)}\n\nα + β + γ = ${deg(al + be + ga, 2)}` +
        (showProof ? `\nδ = ${deg(angAt([2 * O[0] - A[0], 2 * O[1] - A[1]], A, B), 2)}  (γ = ${deg(ga, 2)})` : '');
    }
    draw();
  }

  // ---------- 3. atan vs atan2 ----------
  function demoAtan2(fig) {
    const body = frame(fig, 'arctan(y/x)와 atan2(y, x)', '점 P를 끌거나, Tab으로 고른 뒤 화살표 키로 옮겨 보십시오');
    const W = 360, H = 360, C = [180, 180], RU = 120;
    const left = h('div', null, body);
    const svg = stage(left, W, H, '단위원 위의 arctan과 atan2');
    const ctr = h('div', { class: 'controls' }, body);
    let P = [-0.5, -0.3];
    buttons(ctr, [['(0.5, 0.3)', () => set(0.5, 0.3)], ['(−0.5, −0.3)', () => set(-0.5, -0.3)], ['(−0.5, 0.3)', () => set(-0.5, 0.3)], ['(0, 0.4)', () => set(0, 0.4)]]);
    const out = h('pre', { class: 'readout' }, ctr);
    const status = h('div', { class: 'status' }, ctr);
    h('p', { class: 'demo-note' }, ctr, '파란색: atan2가 돌려준 방향. 주황색: arctan(y/x)가 돌려준 방향. 단위원 반지름을 0.5로 그렸습니다.');
    const g = s('g', null, svg);
    const toPx = (p) => [C[0] + p[0] * RU / 0.5, C[1] - p[1] * RU / 0.5];
    function set(x, y) { P = [x, y]; draw(); }
    const moveTo = (k, x, y) => {
      P = [(Math.max(4, Math.min(W - 4, x)) - C[0]) * 0.5 / RU, (C[1] - Math.max(4, Math.min(H - 4, y))) * 0.5 / RU];
      draw();
    };
    draggable(svg, () => 'P', moveTo);
    const rings = keyHandles(svg, () => [['P', '점 P', toPx(P), `x ${f(P[0], 2)}, y ${f(P[1], 2)}`]], moveTo);
    function draw() {
      clear(g);
      line(g, [10, C[1]], [W - 10, C[1]], 's-ghost', { 'stroke-width': 1 });
      line(g, [C[0], 10], [C[0], H - 10], 's-ghost', { 'stroke-width': 1 });
      text(g, [W - 22, C[1] - 6], 'x', 't-sm'); text(g, [C[0] + 6, 20], 'y', 't-sm');
      circ(g, C, RU, 's-ghost', { 'stroke-width': 1.5 });
      // half-plane where arctan answers live (x > 0)
      poly(g, arcPath(C, RU, -Math.PI / 2, Math.PI / 2), 's-b', { 'stroke-width': 6, 'stroke-opacity': 0.18 });
      const [x, y] = P;
      const t2 = Math.atan2(y, x);
      const t1 = x === 0 ? null : Math.atan(y / x);
      const Pp = toPx(P);
      line(g, C, Pp, 's-ink2', { 'stroke-width': 1.5 });
      if (t1 != null) {
        poly(g, arcPath(C, 34, 0, t1), 's-b', { 'stroke-width': 3 });
        const q = [C[0] + RU * Math.cos(t1), C[1] - RU * Math.sin(t1)];
        line(g, C, q, 's-b', { 'stroke-width': 3 }); circ(g, q, 6, 'f-b');
      }
      poly(g, arcPath(C, 52, 0, t2), 's-a', { 'stroke-width': 3 });
      const q2 = [C[0] + RU * Math.cos(t2), C[1] - RU * Math.sin(t2)];
      line(g, C, q2, 's-a', { 'stroke-width': 3 }); circ(g, q2, 6, 'f-a');
      circ(g, Pp, 9, 'handle'); text(g, [Pp[0] + 12, Pp[1] - 10], 'P', 't-lab', { 'font-weight': 700 });
      out.textContent = `P = (x, y) = (${f(x, 3)}, ${f(y, 3)})\ny / x        = ${t1 == null ? '나눌 수 없음 (x = 0)' : f(y / x, 4)}\n\nnp.arctan(y / x)  → ${t1 == null ? 'ZeroDivision / inf' : deg(t1, 2)}\nnp.arctan2(y, x)  → ${deg(t2, 2)}`;
      if (t1 == null) { status.className = 'status warn'; status.textContent = 'x = 0이면 y/x를 계산할 수 없습니다. atan2는 ±90°를 돌려줍니다.'; }
      else if (Math.abs(wrap(t1 - t2)) > 1e-9) { status.className = 'status warn'; status.textContent = `x < 0이라 arctan은 반대쪽 방향을 가리킵니다. 두 값의 차이는 ${deg(Math.abs(t2 - t1), 0)}입니다.`; }
      else { status.className = 'status ok'; status.textContent = 'x > 0이면 두 함수의 답이 같습니다.'; }
      rings();
    }
    draw();
  }

  // ---------- 4. one DH row as four steps ----------
  function demoDH(fig) {
    const body = frame(fig, 'DH 한 줄을 네 단계로', '그림을 끌면 보는 방향이 바뀝니다');
    const W = 520, H = 400;
    const left = h('div', null, body);
    const svg = stage(left, W, H, 'DH 매개변수 네 단계');
    const ctr = h('div', { class: 'controls' }, body);
    let step = 4;
    const STEPS = [['0', '시작'], ['1', '1 θ: z 회전'], ['2', '2 d: z 이동'], ['3', '3 a: x 이동'], ['4', '4 α: x 회전']];
    seg(ctr, 'dh-step', STEPS, '4', (k) => { step = +k; draw(); });
    const sTh = slider(ctr, 'dh-theta', 'θ (z축 회전)', -180, 180, 1, 40, '°', draw);
    const sD = slider(ctr, 'dh-d', 'd (z축 이동)', 0, 0.4, 0.01, 0.2, ' m', draw);
    const sA = slider(ctr, 'dh-a', 'a 또는 r (x축 이동)', 0, 0.4, 0.01, 0.3, ' m', draw);
    const sAl = slider(ctr, 'dh-alpha', 'α (x축 회전)', -180, 180, 1, 60, '°', draw);
    buttons(ctr, [['보는 방향 처음으로', () => { view.az = view.az0; view.el = view.el0; draw(); }]]);
    const out = h('pre', { class: 'readout' }, fig);
    h('p', { class: 'demo-note' }, fig, '굵은 좌표축이 지금 단계까지 곱한 결과이고, 흐린 축은 앞 단계입니다. x는 빨강, y는 초록, z는 파랑입니다. 아래 행렬은 지금 단계까지의 곱입니다. 4단계 행렬은 본문의 DH 행렬과 같습니다.');
    const view = makeView(-0.9, 0.42, 680, 200, 300);
    const g = s('g', null, svg);
    orbit(svg, view, () => draw());
    function factors() {
      const th = sTh.v * D2R, d = sD.v, a = sA.v, al = sAl.v * D2R;
      const Rz = m4.fromR(m3.rz(th), [0, 0, 0]), Tz = m4.fromR(m3.rz(0), [0, 0, d]);
      const Tx = m4.fromR(m3.rz(0), [a, 0, 0]), Rx = m4.fromR(m3.rx(al), [0, 0, 0]);
      return [Rz, Tz, Tx, Rx];
    }
    function draw() {
      clear(g);
      // ground grid
      for (let i = -2; i <= 4; i++) {
        line(g, view.proj([i * 0.1, -0.2, 0]), view.proj([i * 0.1, 0.4, 0]), 's-ghost', { 'stroke-width': 0.6, 'stroke-opacity': 0.5 });
      }
      for (let j = -2; j <= 4; j++) {
        line(g, view.proj([-0.2, j * 0.1, 0]), view.proj([0.4, j * 0.1, 0]), 's-ghost', { 'stroke-width': 0.6, 'stroke-opacity': 0.5 });
      }
      // previous joint axis z_{i-1}
      line(g, view.proj([0, 0, -0.08]), view.proj([0, 0, 0.5]), 's-z dashed', { 'stroke-width': 1, 'stroke-opacity': 0.6 });
      text(g, view.proj([0, 0, 0.52]), '관절 축 i−1', 't-sm');
      const F = factors();
      let T = m4.id();
      const Ts = [T];
      F.forEach((M) => { T = m4.mul(T, M); Ts.push(T); });
      // path of the origin: along z by d, then along new x by a
      if (step >= 2) line(g, view.proj([0, 0, 0]), view.proj(m4.pt(Ts[2], [0, 0, 0])), 's-acc', { 'stroke-width': 3 });
      if (step >= 3) line(g, view.proj(m4.pt(Ts[2], [0, 0, 0])), view.proj(m4.pt(Ts[3], [0, 0, 0])), 's-acc', { 'stroke-width': 3 });
      if (step >= 1) { // the angle theta drawn on the base plane
        const pts = []; const n = 24;
        for (let i = 0; i <= n; i++) { const t = sTh.v * D2R * i / n; pts.push(view.proj([0.08 * Math.cos(t), 0.08 * Math.sin(t), 0])); }
        poly(g, pts, 's-b', { 'stroke-width': 2 });
        text(g, view.proj([0.11 * Math.cos(sTh.v * D2R / 2), 0.11 * Math.sin(sTh.v * D2R / 2), 0]), 'θ', 't-b');
      }
      if (step >= 4) { // new joint axis z_i
        const zA = m4.pt(Ts[4], [0, 0, -0.15]), zB = m4.pt(Ts[4], [0, 0, 0.3]);
        line(g, view.proj(zA), view.proj(zB), 's-z dashed', { 'stroke-width': 1, 'stroke-opacity': 0.6 });
        const low = view.proj(zA);  // the lower end: the label of z₁ is at the upper one
        text(g, [low[0] + 8, low[1] + 14], '관절 축 i', 't-sm');
        const pts = []; const n = 24;
        for (let i = 0; i <= n; i++) { const t = sAl.v * D2R * i / n; pts.push(view.proj(m4.pt(Ts[3], [0, -0.07 * Math.sin(t), 0.07 * Math.cos(t)]))); }
        poly(g, pts, 's-b', { 'stroke-width': 2 });
        const tm = sAl.v * D2R / 2;
        text(g, view.proj(m4.pt(Ts[3], [0, -0.1 * Math.sin(tm), 0.1 * Math.cos(tm)])), 'α', 't-b');
      }
      axes3(g, view, Ts[0], 0.13, { label: '₀', w: 2.5 });
      for (let k = 1; k < step; k++) axes3(g, view, Ts[k], 0.09, { op: 0.35, w: 1.5 });
      if (step > 0) axes3(g, view, Ts[step], 0.13, { label: step === 4 ? '₁' : '′', w: 3.5 });
      const names = ['Rot_z(θ)', 'Trans_z(d)', 'Trans_x(a)', 'Rot_x(α)'];
      const used = names.slice(0, step).join(' · ') || 'I';
      out.textContent = `지금까지 곱한 것: ${used}\n\n${matText(Ts[step], 3, 7)}`;
    }
    draw();
  }

  // ---------- 5. Rodrigues / Euler-Rodrigues ----------
  function demoRodrigues(fig) {
    const body = frame(fig, '축 둘레로 벡터 돌리기', '그림을 끌면 보는 방향이 바뀝니다');
    const W = 520, H = 400;
    const left = h('div', null, body);
    const svg = stage(left, W, H, '오일러-로드리게스 회전');
    const ctr = h('div', { class: 'controls' }, body);
    const sAz = slider(ctr, 'er-az', '축 k의 방위각', -180, 180, 1, 30, '°', draw);
    const sEl = slider(ctr, 'er-el', '축 k의 고도각', -90, 90, 1, 50, '°', draw);
    const sPhi = slider(ctr, 'er-phi', '회전각 φ', -360, 360, 1, 120, '°', draw);
    buttons(ctr, [['φ + 360°', () => { sPhi.v = Math.max(-360, Math.min(360, sPhi.v + 360 > 360 ? sPhi.v - 360 : sPhi.v + 360)); draw(); }], ['보는 방향 처음으로', () => { view.az = view.az0; view.el = view.el0; draw(); }]]);
    const out = h('pre', { class: 'readout' }, fig);
    h('p', { class: 'demo-note' }, fig, '검은 화살표가 처음 벡터 v, 파란 화살표가 돌린 벡터 v′입니다. 초록 선이 회전축 k이고, 점선 원은 v의 끝이 축 둘레로 그리는 원입니다. φ에 360°를 더하면 (a, b, c, d)의 부호가 모두 바뀌지만 v′은 같습니다.');
    const view = makeView(-0.6, 0.35, 190, 260, 220);
    const g = s('g', null, svg);
    orbit(svg, view, () => draw());
    const v = [0.9, -0.3, 0.2];
    function erMatrix(a, b, c, d) {
      return [[a * a + b * b - c * c - d * d, 2 * (b * c - a * d), 2 * (b * d + a * c)],
        [2 * (b * c + a * d), a * a + c * c - b * b - d * d, 2 * (c * d - a * b)],
        [2 * (b * d - a * c), 2 * (c * d + a * b), a * a + d * d - b * b - c * c]];
    }
    function arrow(p0, p1, cls, wdt) {
      const A = view.proj(p0), B = view.proj(p1);
      line(g, A, B, cls, { 'stroke-width': wdt });
      const dx = B[0] - A[0], dy = B[1] - A[1], L = Math.hypot(dx, dy) || 1;
      const ux = dx / L, uy = dy / L;
      poly(g, [[B[0], B[1]], [B[0] - 10 * ux + 5 * uy, B[1] - 10 * uy - 5 * ux], [B[0] - 10 * ux - 5 * uy, B[1] - 10 * uy + 5 * ux]], cls.replace('s-', 'f-'), null, true);
    }
    function draw() {
      clear(g);
      const O = [0, 0, 0];
      ['x', 'y', 'z'].forEach((n, j) => { const e = [0, 0, 0]; e[j] = 1.1; line(g, view.proj(O), view.proj(e), 's-' + n, { 'stroke-width': 1, 'stroke-opacity': 0.45 }); text(g, view.proj(e), n, 't-' + n); });
      const az = sAz.v * D2R, el = sEl.v * D2R, phi = sPhi.v * D2R;
      const k = [Math.cos(el) * Math.cos(az), Math.cos(el) * Math.sin(az), Math.sin(el)];
      const a = Math.cos(phi / 2), sn = Math.sin(phi / 2);
      const [b, c, d] = k.map((x) => x * sn);
      const R = erMatrix(a, b, c, d);
      line(g, view.proj(v3.mul(k, -1.2)), view.proj(v3.mul(k, 1.3)), 's-y', { 'stroke-width': 2.5 });
      text(g, view.proj(v3.mul(k, 1.35)), 'k', 't-y');
      const center = v3.mul(k, v3.dot(k, v));
      const circle = [], arc = [];
      for (let i = 0; i <= 72; i++) {
        const t = 2 * Math.PI * i / 72; const A2 = Math.cos(t / 2), S2 = Math.sin(t / 2);
        circle.push(view.proj(m3.vec(erMatrix(A2, k[0] * S2, k[1] * S2, k[2] * S2), v)));
      }
      const n = Math.max(2, Math.ceil(Math.abs(phi) / 0.05));
      for (let i = 0; i <= n; i++) {
        const t = phi * i / n; const A2 = Math.cos(t / 2), S2 = Math.sin(t / 2);
        arc.push(view.proj(m3.vec(erMatrix(A2, k[0] * S2, k[1] * S2, k[2] * S2), v)));
      }
      poly(g, circle, 's-ghost dashed', { 'stroke-width': 1.2 });
      poly(g, arc, 's-a', { 'stroke-width': 2.5 });
      const vr = m3.vec(R, v);
      line(g, view.proj(center), view.proj(v), 's-ghost', { 'stroke-width': 1 });
      line(g, view.proj(center), view.proj(vr), 's-ghost', { 'stroke-width': 1 });
      circ(g, view.proj(center), 3, 'f-ink');
      arrow(O, v, 's-ink', 2.5); text(g, view.proj(v3.mul(v, 1.08)), 'v', 't-lab', { 'font-weight': 700 });
      arrow(O, vr, 's-a', 3); text(g, view.proj(v3.mul(vr, 1.1)), 'v′', 't-a');
      out.textContent = `k = (${f(k[0])}, ${f(k[1])}, ${f(k[2])})   φ = ${sPhi.v}°\n` +
        `(a, b, c, d) = (${fs(a)}, ${fs(b)}, ${fs(c)}, ${fs(d)})   a²+b²+c²+d² = ${f(a * a + b * b + c * c + d * d, 6)}\n\n` +
        `R =\n${matText(R, 3, 7)}\n\nv  = (${fs(v[0])}, ${fs(v[1])}, ${fs(v[2])})   |v|  = ${f(v3.norm(v), 4)}\nv′ = (${fs(vr[0])}, ${fs(vr[1])}, ${fs(vr[2])})   |v′| = ${f(v3.norm(vr), 4)}`;
    }
    draw();
  }

  // ---------- 6. Jacobian as the best linear approximation ----------
  function demoJacobian(fig) {
    const body = frame(fig, '야코비안: 가장 좋은 선형 근사', '왼쪽 점을 끌고, 정사각형 크기를 줄여 보십시오', true);
    const MAPS = {
      polar: {
        name: '극좌표 (r, φ) → (x, y)', xr: [0.2, 2.2], yr: [-Math.PI, Math.PI], xl: 'r', yl: 'φ (rad)', p: [1.2, 0.8],
        f: (u) => [u[0] * Math.cos(u[1]), u[0] * Math.sin(u[1])],
        J: (u) => [[Math.cos(u[1]), -u[0] * Math.sin(u[1])], [Math.sin(u[1]), u[0] * Math.cos(u[1])]],
      },
      arm: {
        name: '2링크 팔 (θ₁, θ₂) → 손끝 (x, y)', xr: [-Math.PI, Math.PI], yr: [-Math.PI, Math.PI], xl: 'θ₁ (rad)', yl: 'θ₂ (rad)', p: [30 * D2R, 45 * D2R],
        f: (u) => [L1 * Math.cos(u[0]) + L2 * Math.cos(u[0] + u[1]), L1 * Math.sin(u[0]) + L2 * Math.sin(u[0] + u[1])],
        J: (u) => [[-L1 * Math.sin(u[0]) - L2 * Math.sin(u[0] + u[1]), -L2 * Math.sin(u[0] + u[1])], [L1 * Math.cos(u[0]) + L2 * Math.cos(u[0] + u[1]), L2 * Math.cos(u[0] + u[1])]],
      },
    };
    let key = 'arm', M = MAPS[key], p = M.p.slice();
    const ctr = h('div', { class: 'controls' }, body);
    seg(ctr, 'jac-map', [['arm', MAPS.arm.name], ['polar', MAPS.polar.name]], key, (k) => { key = k; M = MAPS[k]; p = M.p.slice(); draw(); });
    const sH = slider(ctr, 'jac-h', '정사각형 한 변 h (로그 눈금, 10^값)', -3, -0.3, 0.05, -0.7, '', draw);
    const twin = h('div', { class: 'twin' }, body);
    const c1 = h('div', null, twin), c2 = h('div', null, twin);
    const S = 260;
    const svgIn = stage(c1, S, S, '입력 공간');
    h('p', { class: 'cap' }, c1, '입력: 점 p와 한 변이 h인 정사각형. p는 끌거나, Tab으로 고른 뒤 화살표 키로 옮깁니다');
    const svgOut = stage(c2, S, S, '출력 공간 확대');
    const capOut = h('p', { class: 'cap' }, c2, '');
    const out = h('pre', { class: 'readout' }, body);
    const status = h('div', { class: 'status info' }, body);
    const gi = s('g', null, svgIn), go = s('g', null, svgOut);
    const pad = 22;
    const inPx = (u) => [pad + (u[0] - M.xr[0]) / (M.xr[1] - M.xr[0]) * (S - 2 * pad), S - pad - (u[1] - M.yr[0]) / (M.yr[1] - M.yr[0]) * (S - 2 * pad)];
    const inVal = (x, y) => [M.xr[0] + (x - pad) / (S - 2 * pad) * (M.xr[1] - M.xr[0]), M.yr[0] + (S - pad - y) / (S - 2 * pad) * (M.yr[1] - M.yr[0])];
    const moveTo = (k, x, y) => {
      const u = inVal(x, y);
      p = [Math.max(M.xr[0], Math.min(M.xr[1], u[0])), Math.max(M.yr[0], Math.min(M.yr[1], u[1]))];
      draw();
    };
    draggable(svgIn, () => 'p', moveTo);
    const rings = keyHandles(svgIn, () => [['p', '점 p', inPx(p), `${M.xl} ${f(p[0], 2)}, ${M.yl} ${f(p[1], 2)}`]], moveTo);
    const area = (pts) => { let A = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; A += a[0] * b[1] - b[0] * a[1]; } return A / 2; };
    function draw() {
      clear(gi); clear(go);
      const hh = Math.pow(10, sH.v);
      // input panel
      poly(gi, [inPx([M.xr[0], M.yr[0]]), inPx([M.xr[1], M.yr[0]]), inPx([M.xr[1], M.yr[1]]), inPx([M.xr[0], M.yr[1]])], 's-ghost', { 'stroke-width': 1 }, true);
      text(gi, [S - pad - 30, S - 6], M.xl, 't-sm'); text(gi, [4, pad - 8], M.yl, 't-sm');
      const sq = [[0, 0], [hh, 0], [hh, hh], [0, hh]].map((d) => [p[0] + d[0], p[1] + d[1]]);
      poly(gi, sq.map(inPx), 'f-bsoft', { 'stroke-width': 1.5 }, true);
      circ(gi, inPx(p), 6, 'handle');
      rings();
      // output: curved image of the square boundary vs linear approximation
      const N = 24, curved = [];
      const edges = [[[0, 0], [1, 0]], [[1, 0], [1, 1]], [[1, 1], [0, 1]], [[0, 1], [0, 0]]];
      edges.forEach(([a, b]) => { for (let i = 0; i < N; i++) { const t = i / N; curved.push(M.f([p[0] + hh * (a[0] + (b[0] - a[0]) * t), p[1] + hh * (a[1] + (b[1] - a[1]) * t)])); } });
      const fp = M.f(p), J = M.J(p);
      const lin = [[0, 0], [hh, 0], [hh, hh], [0, hh]].map((d) => [fp[0] + J[0][0] * d[0] + J[0][1] * d[1], fp[1] + J[1][0] * d[0] + J[1][1] * d[1]]);
      const all = curved.concat(lin);
      const xs = all.map((q) => q[0]), ys = all.map((q) => q[1]);
      const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys), 1e-9);
      const cx = (Math.max(...xs) + Math.min(...xs)) / 2, cy = (Math.max(...ys) + Math.min(...ys)) / 2;
      const k = (S - 70) / span;
      const outPx = (q) => [S / 2 + (q[0] - cx) * k, S / 2 - (q[1] - cy) * k];
      poly(go, lin.map(outPx), 'f-accsoft', { 'stroke-width': 1.5 }, true);
      poly(go, curved.map(outPx), 's-b', { 'stroke-width': 2.5 }, true);
      circ(go, outPx(fp), 4, 'f-ink');
      // scale bar
      const e10 = Math.pow(10, Math.floor(Math.log10(span * 0.5))), bar = [5, 2, 1].map((m) => m * e10).find((v) => v <= span * 0.5);
      line(go, [14, S - 14], [14 + bar * k, S - 14], 's-ink2', { 'stroke-width': 2 });
      text(go, [14, S - 20], bar.toPrecision(1), 't-sm');
      capOut.textContent = `출력: 상의 크기에 맞춰 확대한 그림입니다(왼쪽 아래 막대 길이 = ${bar.toPrecision(1)}). 주황 = 실제 상, 하늘색 = J로 만든 평행사변형`;
      let gap = 0;
      edges.forEach(([a, b], ei) => { for (let i = 0; i < N; i++) { const t = i / N; const d = [hh * (a[0] + (b[0] - a[0]) * t), hh * (a[1] + (b[1] - a[1]) * t)]; const L = [fp[0] + J[0][0] * d[0] + J[0][1] * d[1], fp[1] + J[1][0] * d[0] + J[1][1] * d[1]]; const q = curved[ei * N + i]; gap = Math.max(gap, Math.hypot(q[0] - L[0], q[1] - L[1])); } });
      const det = J[0][0] * J[1][1] - J[0][1] * J[1][0];
      const ratio = Math.abs(area(curved)) / (hh * hh);
      out.textContent = `p = (${f(p[0])}, ${f(p[1])})   h = ${hh.toPrecision(3)}\n\nJ(p) =\n${matText(J, 4, 8)}\ndet J = ${f(det, 5)}\n\n실제 넓이 / h²      = ${f(ratio, 5)}\n|det J|             = ${f(Math.abs(det), 5)}\n가장 큰 어긋남 / 상 크기 = ${(100 * gap / span).toFixed(3)} %`;
      if (Math.abs(det) < 0.02 * (key === 'arm' ? L1 * L2 : 1)) { status.className = 'status warn'; status.textContent = key === 'arm' ? 'det J ≈ 0: 팔을 거의 다 펴거나 접은 자세입니다. 평행사변형이 선분처럼 납작해져 손끝이 움직일 수 없는 방향이 생깁니다.' : 'det J = r ≈ 0: 원점 근처에서는 φ를 바꿔도 점이 거의 움직이지 않습니다.'; }
      else { status.className = 'status info'; status.textContent = 'h를 줄일수록 주황 곡선과 하늘색 평행사변형이 겹칩니다. 이것이 "가장 좋은 선형 근사"의 뜻입니다.'; }
    }
    draw();
  }

  // ---------- 7. composing 2D homogeneous transforms ----------
  function demoCompose(fig) {
    const body = frame(fig, '2차원 동차 변환 이어 곱하기', '2링크 팔을 변환 네 개의 곱으로');
    const W = 520, H = 360, O = [190, 300], SC = 330;
    const left = h('div', null, body);
    const svg = stage(left, W, H, '동차 변환의 합성');
    const ctr = h('div', { class: 'controls' }, body);
    let order = 'fwd';
    seg(ctr, 'cmp-order', [['fwd', 'R(θ₁) T(L1) R(θ₂) T(L2)'], ['rev', '거꾸로 곱하기']], order, (k) => { order = k; draw(); });
    const s1 = slider(ctr, 'cmp-t1', 'θ₁', -180, 180, 1, 30, '°', draw);
    const s2 = slider(ctr, 'cmp-t2', 'θ₂', -180, 180, 1, 45, '°', draw);
    const out = h('pre', { class: 'readout' }, ctr);
    const status = h('div', { class: 'status info' }, ctr);
    const g = s('g', null, svg);
    const R = (t) => [[Math.cos(t), -Math.sin(t), 0], [Math.sin(t), Math.cos(t), 0], [0, 0, 1]];
    const T = (x, y) => [[1, 0, x], [0, 1, y], [0, 0, 1]];
    const mul = (A, B) => A.map((r) => [0, 1, 2].map((j) => r[0] * B[0][j] + r[1] * B[1][j] + r[2] * B[2][j]));
    const toPx = (x, y) => [O[0] + SC * x, O[1] - SC * y];
    function frame2(M, size, op, lab) {
      const o = toPx(M[0][2], M[1][2]);
      const ex = toPx(M[0][2] + size * M[0][0], M[1][2] + size * M[1][0]);
      const ey = toPx(M[0][2] + size * M[0][1], M[1][2] + size * M[1][1]);
      line(g, o, ex, 's-x', { 'stroke-width': 2.5, 'stroke-opacity': op }); line(g, o, ey, 's-y', { 'stroke-width': 2.5, 'stroke-opacity': op });
      if (lab) text(g, [o[0] - 14, o[1] + 16], lab, 't-sm');
      return o;
    }
    function draw() {
      clear(g);
      line(g, [0, O[1]], [W, O[1]], 's-ghost', { 'stroke-width': 1 });
      line(g, [O[0], 0], [O[0], H], 's-ghost', { 'stroke-width': 1 });
      const t1 = s1.v * D2R, t2 = s2.v * D2R;
      const F = [['R(θ₁)', R(t1)], ['T(L1, 0)', T(L1, 0)], ['R(θ₂)', R(t2)], ['T(L2, 0)', T(L2, 0)]];
      const seq = order === 'fwd' ? F : F.slice().reverse();
      let M = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
      const pts = [frame2(M, 0.08, 1)];
      seq.forEach(([n, A], i) => { M = mul(M, A); pts.push(frame2(M, 0.07, i === 3 ? 1 : 0.55)); });
      // frames that share an origin (a rotation does not move it) get one label such as "0,1"
      const tags = [];
      pts.forEach((q, i) => { const t = tags.find((u) => Math.hypot(u.q[0] - q[0], u.q[1] - q[1]) < 4); if (t) t.s += ',' + i; else tags.push({ q, s: String(i) }); });
      tags.forEach((t) => text(g, [t.q[0] - 14, t.q[1] + 18], t.s, 't-sm'));
      poly(g, pts, order === 'fwd' ? 's-a' : 's-b', { 'stroke-width': 3, 'stroke-opacity': 0.7 });
      const tip = toPx(M[0][2], M[1][2]);
      circ(g, tip, 6, order === 'fwd' ? 'f-a' : 'f-b');
      const fk = [L1 * Math.cos(t1) + L2 * Math.cos(t1 + t2), L1 * Math.sin(t1) + L2 * Math.sin(t1 + t2)];
      circ(g, toPx(fk[0], fk[1]), 10, 's-ink2 dashed', { 'stroke-width': 1.5 });
      out.textContent = `곱: ${seq.map((x) => x[0]).join(' · ')}\n\n${matText(M, 4, 8)}\n\n마지막 열 (x, y) = (${f(M[0][2], 4)}, ${f(M[1][2], 4)})\n순기구학 식      = (${f(fk[0], 4)}, ${f(fk[1], 4)})`;
      const same = Math.hypot(M[0][2] - fk[0], M[1][2] - fk[1]) < 1e-9;
      status.className = 'status ' + (same ? 'ok' : 'warn');
      status.textContent = same ? '행렬 곱의 마지막 열이 순기구학 식 L1 c₁ + L2 c₁₂와 같습니다. 점선 원이 순기구학 답입니다.' :
        '순서를 뒤집으면 손끝이 점선 원(순기구학 답)에서 벗어납니다. 행렬 곱은 교환 법칙이 성립하지 않습니다.';
    }
    draw();
  }

  // ---------- 8. three-ring gimbal ----------
  function demoGimbal(fig) {
    const body = frame(fig, '세 고리 짐벌', '그림을 끌면 보는 방향이 바뀝니다');
    const W = 480, H = 420;
    const left = h('div', null, body);
    const svg = stage(left, W, H, '요, 피치, 롤 짐벌');
    const ctr = h('div', { class: 'controls' }, body);
    const sY = slider(ctr, 'gb-yaw', '요 ψ (바깥 고리, z축)', -180, 180, 1, 20, '°', draw);
    const sP = slider(ctr, 'gb-pitch', '피치 θ (가운데 고리, y축)', -90, 90, 1, 30, '°', draw);
    const sR = slider(ctr, 'gb-roll', '롤 φ (안쪽 고리, x축)', -180, 180, 1, 15, '°', draw);
    buttons(ctr, [['피치 90°로', () => { sP.v = 90; draw(); }], ['피치 −90°로', () => { sP.v = -90; draw(); }], ['처음으로', () => { sY.v = 20; sP.v = 30; sR.v = 15; view.az = view.az0; view.el = view.el0; draw(); }]]);
    const out = h('pre', { class: 'readout' }, ctr);
    const status = h('div', { class: 'status' }, ctr);
    h('p', { class: 'demo-note' }, fig, '자세는 교재 2장과 같은 순서 R = Rz(요) · Ry(피치) · Rx(롤)로 만듭니다. 파란 고리는 요 축(z), 초록 고리는 피치 축, 빨간 고리는 롤 축을 중심으로 돕니다. 피치를 ±90°로 두고 요와 롤을 번갈아 움직여 보십시오. 가운데 물체가 같은 방향으로 돕니다.');
    const view = makeView(-0.75, 0.3, 125, 240, 215);
    const g = s('g', null, svg);
    orbit(svg, view, () => draw());
    function ring(F, r, ua, ub, cls) { // circle in the plane spanned by columns ua, ub of F
      const a = m3.col(F, ua), b = m3.col(F, ub);
      const n = 72;
      for (let i = 0; i < n; i++) {
        const t0 = 2 * Math.PI * i / n, t1 = 2 * Math.PI * (i + 1) / n;
        const p0 = v3.add(v3.mul(a, r * Math.cos(t0)), v3.mul(b, r * Math.sin(t0)));
        const p1 = v3.add(v3.mul(a, r * Math.cos(t1)), v3.mul(b, r * Math.sin(t1)));
        const A = view.proj(p0), B = view.proj(p1);
        const depth = (A[2] + B[2]) / 2 / r;
        line(g, A, B, cls, { 'stroke-width': 5, 'stroke-opacity': (0.55 + 0.45 * depth).toFixed(2), 'stroke-linecap': 'round' });
      }
    }
    function axisLine(dir, r, cls) {
      line(g, view.proj(v3.mul(dir, -r)), view.proj(v3.mul(dir, r)), cls + ' dashed', { 'stroke-width': 1.5 });
    }
    function draw() {
      clear(g);
      const ps = sY.v * D2R, th = sP.v * D2R, ph = sR.v * D2R;
      const F1 = m3.rz(ps), F2 = m3.mul(F1, m3.ry(th)), F3 = m3.mul(F2, m3.rx(ph));
      // base stand
      line(g, view.proj([0, 0, -1.55]), view.proj([0, 0, -1.25]), 's-ink2', { 'stroke-width': 3 });
      const zAx = [0, 0, 1], pAx = m3.col(F1, 1), rAx = m3.col(F2, 0);
      axisLine(zAx, 1.45, 's-z'); axisLine(pAx, 1.3, 's-y'); axisLine(rAx, 1.15, 's-x');
      ring(F1, 1.25, 1, 2, 's-z');   // yaw gimbal: holds the pitch pivots (y1) and hangs on z
      ring(F2, 1.05, 0, 1, 's-y');   // pitch gimbal: pivots on y2 = y1, holds roll pivots (x2)
      ring(F3, 0.85, 0, 2, 's-x');   // roll gimbal: pivots on x3 = x2
      // body fixed to the inner ring: nose along x3, wings along y3, fin along z3
      const nose = m3.col(F3, 0), wing = m3.col(F3, 1), fin = m3.col(F3, 2);
      const P = (p) => view.proj(p);
      poly(g, [P(v3.mul(nose, 0.6)), P(v3.mul(wing, 0.45)), P(v3.mul(nose, -0.4)), P(v3.mul(wing, -0.45))], 'f-sheet', { 'stroke-width': 2 }, true);
      line(g, P(v3.mul(nose, -0.4)), P(v3.add(v3.mul(nose, -0.4), v3.mul(fin, 0.25))), 's-ink', { 'stroke-width': 2.5 });
      circ(g, P(v3.mul(nose, 0.6)), 4, 'f-ink');
      text(g, view.proj(v3.mul(zAx, 1.5)), '요 축', 't-z'); text(g, view.proj(v3.mul(pAx, 1.38)), '피치 축', 't-y'); text(g, view.proj(v3.mul(rAx, 1.22)), '롤 축', 't-x');
      const cosang = Math.abs(v3.dot(zAx, rAx));
      const between = Math.acos(Math.min(1, cosang)) * R2D;
      const det = v3.dot(zAx, v3.cross(pAx, rAx));
      out.textContent = `요 축과 롤 축 사이 각 = ${between.toFixed(1)}°\n세 축의 부피 |cos θ| = ${f(Math.abs(det), 3)}\n\nR = Rz(ψ) Ry(θ) Rx(φ) =\n${matText(F3, 3, 7)}`;
      if (Math.abs(det) < 0.02) {
        status.className = 'status warn';
        status.textContent = `짐벌 락: 요 축과 롤 축이 한 줄로 섰습니다. 세 고리 모두 돌 수 있지만 물체를 돌리는 방향은 두 개뿐입니다. 지금은 ${th > 0 ? '롤 − 요' : '롤 + 요'} 값만 자세를 바꿉니다.`;
      } else if (Math.abs(det) < 0.3) {
        status.className = 'status info';
        status.textContent = '짐벌 락 근처입니다. 물체를 조금 돌리려 해도 바깥 고리들이 크게 움직여야 합니다.';
      } else {
        status.className = 'status ok';
        status.textContent = '세 축이 서로 독립입니다. 어느 방향으로든 물체를 돌릴 수 있습니다.';
      }
    }
    draw();
  }

  const DEMOS = { cos: demoCos, sines: demoSines, atan2: demoAtan2, dh: demoDH, rodrigues: demoRodrigues, jacobian: demoJacobian, compose2d: demoCompose, gimbal: demoGimbal };
  function boot() {
    document.querySelectorAll('figure.demo[data-demo]').forEach((fig) => {
      const fn = DEMOS[fig.dataset.demo];
      if (!fn) { fig.textContent = '데모를 찾지 못했습니다: ' + fig.dataset.demo; return; }
      try { fn(fig); } catch (e) { fig.textContent = '데모를 그리지 못했습니다: ' + e.message; console.error(e); }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
  window.__wikiDemos = DEMOS;
})();
