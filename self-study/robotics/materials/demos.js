/* Interactive demos for the materials page. Vanilla JS + inline SVG.
   The helper block (h, s, frame, stage, slider, seg, buttons, line, circ, text, poly, ...) is copied
   from ../wiki/demos.js at build time. Every <figure class="demo" data-demo="NAME"> is filled by DEMOS[NAME]. */
(function () {
  'use strict';
/*{{WIKI_HELPERS}}*/
  const L3 = 0.2; // third link of the textbook's 3-link planar arm (m)

  // planar homogeneous transform as {c, s, x, y}: rotation about z by angle, then position
  const P = {
    id: () => ({ a: 0, x: 0, y: 0 }),
    rot: (a) => ({ a, x: 0, y: 0 }),
    tr: (x, y) => ({ a: 0, x, y }),
    mul: (A, B) => ({ a: A.a + B.a, x: A.x + Math.cos(A.a) * B.x - Math.sin(A.a) * B.y, y: A.y + Math.sin(A.a) * B.x + Math.cos(A.a) * B.y }),
    pt: (A, p) => [A.x + Math.cos(A.a) * p[0] - Math.sin(A.a) * p[1], A.y + Math.sin(A.a) * p[0] + Math.cos(A.a) * p[1]],
  };
  function axes2(g, toScr, T, size, opts) {
    opts = opts || {};
    const o = toScr(P.pt(T, [0, 0])), ex = toScr(P.pt(T, [size, 0])), ey = toScr(P.pt(T, [0, size]));
    const w = opts.w || 2.5, op = opts.op == null ? 1 : opts.op;
    line(g, o, ex, 's-x', { 'stroke-width': w, 'stroke-opacity': op });
    line(g, o, ey, 's-y', { 'stroke-width': w, 'stroke-opacity': op });
    circ(g, o, opts.r || 4, 'f-sheet', { 'stroke-opacity': op });
    if (opts.label) text(g, [o[0] + 7, o[1] + 16], opts.label, opts.lcls || 't-sm', { 'fill-opacity': op });
    return o;
  }
  function mat4Text(T) { // planar transform written as the 4x4 matrix (z out of the page)
    const c = Math.cos(T.a), sn = Math.sin(T.a);
    return matText([[c, -sn, 0, T.x], [sn, c, 0, T.y], [0, 0, 1, 0], [0, 0, 0, 1]], 3, 7);
  }

  // ---------- 1. standard vs modified DH on the 3-link planar arm ----------
  function demoDHCompare(fig) {
    const body = frame(fig, '표준 DH와 수정 DH, 같은 3링크 팔', '단계를 올리며 좌표계가 어떻게 옮겨 가는지 보십시오');
    const W = 520, H = 400, O = [260, 210], SC = 215;
    const toScr = (p) => [O[0] + SC * p[0], O[1] - SC * p[1]];
    const left = h('div', null, body);
    const svg = stage(left, W, H, '3링크 평면 팔의 DH 좌표계');
    const g = s('g', null, svg);
    const leg = h('div', { class: 'legend-row' }, left);
    h('span', { class: 'lx' }, leg, 'x축'); h('span', { class: 'ly' }, leg, 'y축');
    h('span', { class: 'lg' }, leg, '팔(목표 자세)');
    h('span', null, leg, 'z축은 화면 밖을 향합니다(원 표시)');
    const ctl = h('div', { class: 'controls' }, body);
    let conv = 'std';
    seg(ctl, 'dhc-conv', [['std', '표준 DH (교재, MEAM 520)'], ['mod', '수정 DH (Modern Robotics)']], conv, (k) => { conv = k; step.el.max = ops().length; step.v = Math.min(step.v, ops().length); draw(); });
    const t1 = slider(ctl, 'dhc-t1', 'θ₁ (어깨)', -180, 180, 1, 30, '°', draw);
    const t2 = slider(ctl, 'dhc-t2', 'θ₂ (팔꿈치)', -180, 180, 1, 45, '°', draw);
    const t3 = slider(ctl, 'dhc-t3', 'θ₃ (손목)', -180, 180, 1, -60, '°', draw);
    const step = slider(ctl, 'dhc-step', '적용한 단계 수', 0, 12, 1, 12, '', draw);
    buttons(ctl, [['처음', () => { step.v = 0; draw(); }], ['한 단계 뒤로', () => { step.v = Math.max(0, step.v - 1); draw(); }],
      ['한 단계 앞으로', () => { step.v = Math.min(ops().length, step.v + 1); draw(); }], ['끝', () => { step.v = ops().length; draw(); }]]);
    const list = h('div', { class: 'steps', 'aria-live': 'polite' }, ctl);
    const status = h('p', { class: 'status info' }, ctl);
    const read = h('pre', { class: 'matgrid' }, ctl);

    function ops() {
      const th = [t1.v, t2.v, t3.v].map((d) => d * D2R), L = [L1, L2, L3];
      const out = [];
      if (conv === 'std') {
        for (let i = 0; i < 3; i++) {
          const n = i + 1;
          out.push({ T: P.rot(th[i]), txt: `${n}행  Rot(z, θ${n} = ${f(th[i] * R2D, 0)}°)`, row: n });
          out.push({ T: P.id(), txt: `${n}행  Trans(z, d${n} = 0)  변화 없음`, row: n });
          out.push({ T: P.tr(L[i], 0), txt: `${n}행  Trans(x, a${n} = ${L[i]})`, row: n });
          out.push({ T: P.id(), txt: `${n}행  Rot(x, α${n} = 0)  변화 없음 → 좌표계 {${n}}`, row: n, frame: n });
        }
      } else {
        const a = [0, L1, L2, L3], t = [th[0], th[1], th[2], 0];
        for (let i = 0; i < 4; i++) {
          const n = i + 1;
          out.push({ T: P.id(), txt: `${n}행  Rot(x, α${n - 1} = 0)  변화 없음`, row: n });
          out.push(a[i] ? { T: P.tr(a[i], 0), txt: `${n}행  Trans(x, a${n - 1} = ${a[i]})`, row: n } : { T: P.id(), txt: `${n}행  Trans(x, a${n - 1} = 0)  변화 없음`, row: n });
          out.push({ T: P.id(), txt: `${n}행  Trans(z, d${n} = 0)  변화 없음`, row: n });
          out.push({ T: P.rot(t[i]), txt: `${n}행  Rot(z, θ${n} = ${f(t[i] * R2D, 0)}°)${n === 4 ? '  (손끝용 고정 행)' : ''} → 좌표계 {${n}}`, row: n, frame: n });
        }
      }
      return out;
    }
    function draw() {
      const list0 = ops();
      step.el.max = list0.length;
      if (step.v > list0.length) step.v = list0.length;
      const k = step.v;
      clear(g);
      // ghost arm in its target pose (same for both conventions)
      const th = [t1.v, t2.v, t3.v].map((d) => d * D2R);
      let A = P.id(); const pts = [toScr([0, 0])];
      [L1, L2, L3].forEach((Li, i) => { A = P.mul(A, P.mul(P.rot(th[i]), P.tr(Li, 0))); pts.push(toScr([A.x, A.y])); });
      poly(g, pts, 's-ghost', { 'stroke-width': 10, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-opacity': 0.5 });
      pts.forEach((p) => circ(g, p, 5, 'f-sheet'));
      axes2(g, toScr, P.id(), 0.12, { label: '{0}', w: 2 });
      let T = P.id(); const done = [];
      list0.forEach((op, i) => {
        if (i >= k) return;
        T = P.mul(T, op.T);
        if (op.frame) done.push({ T, n: op.frame });
      });
      done.forEach((d) => axes2(g, toScr, d.T, 0.1, { label: `{${d.n}}`, w: 2, op: 0.75 }));
      const o = axes2(g, toScr, T, 0.14, { w: 3.5, r: 5 });
      circ(g, o, 9, 's-acc', { 'stroke-width': 2 });
      clear(list);
      list0.forEach((op, i) => h('div', { class: i < k - 1 ? 'done' : i === k - 1 ? 'cur' : '' }, list, (i < k ? '✓ ' : '  ') + op.txt));
      const tip = [A.x, A.y];
      const where = conv === 'std'
        ? '표준 DH: 좌표계 {i}는 링크 i의 끝(다음 관절)에 붙습니다. {1}은 팔꿈치, {3}은 손끝입니다.'
        : '수정 DH: 좌표계 {i}는 관절 i 위에 붙습니다. {1}은 어깨, {3}은 손목이고, 손끝에는 고정 행 하나로 {4}를 둡니다.';
      status.textContent = where + ` 손끝 위치는 두 관례 모두 (${f(tip[0])}, ${f(tip[1])}) m입니다.`;
      read.textContent = `지금까지 곱한 변환 (${k}/${list0.length}단계)\n` + mat4Text(T);
    }
    step.el.max = ops().length; step.v = ops().length;
    draw();
  }

  // ---------- 2. moving a frame: multiply on the left ({s}) or on the right ({b}) ----------
  function demoDisplace(fig) {
    const body = frame(fig, '왼쪽 곱과 오른쪽 곱', '같은 Rot와 Trans를 어느 쪽에 곱하느냐에 따라 결과가 다릅니다');
    const W = 520, H = 380, O = [250, 300], SC = 60;
    const toScr = (p) => [O[0] + SC * p[0], O[1] - SC * p[1]];
    const left = h('div', null, body);
    const svg = stage(left, W, H, '좌표계 변위: 왼쪽 곱과 오른쪽 곱');
    const g = s('g', null, svg);
    const leg = h('div', { class: 'legend-row' }, left);
    h('span', { class: 'lg' }, leg, '처음 {b}'); h('span', { class: 'la' }, leg, "{b′} 왼쪽 곱 ({s} 기준)"); h('span', { class: 'lb' }, leg, '{b″} 오른쪽 곱 ({b} 기준)');
    const ctl = h('div', { class: 'controls' }, body);
    let order = 'rt';
    seg(ctl, 'dsp-order', [['rt', 'T(R,p) = Trans·Rot'], ['tr', 'Rot·Trans']], order, (k) => { order = k; draw(); });
    const th = slider(ctl, 'dsp-th', 'θ (z축 둘레 회전)', -180, 180, 5, 90, '°', draw);
    const px = slider(ctl, 'dsp-px', 'p의 x', -3, 3, 0.1, 0, '', draw);
    const py = slider(ctl, 'dsp-py', 'p의 y', -3, 3, 0.1, 2, '', draw);
    const ba = slider(ctl, 'dsp-ba', '처음 {b}의 방향', -180, 180, 5, 30, '°', draw);
    const read = h('pre', { class: 'matgrid' }, ctl);
    const note = h('p', { class: 'demo-note' }, ctl);
    const b0 = [1.5, 0.5];
    function draw() {
      clear(g);
      // grid ticks on the s axes
      for (let i = -4; i <= 4; i++) { const a = toScr([i, 0]); line(g, [a[0], a[1] - 3], [a[0], a[1] + 3], 's-ink2', { 'stroke-width': 1 }); }
      for (let j = -1; j <= 5; j++) { const a = toScr([0, j]); line(g, [a[0] - 3, a[1]], [a[0] + 3, a[1]], 's-ink2', { 'stroke-width': 1 }); }
      const Tsb = P.mul(P.tr(b0[0], b0[1]), P.rot(ba.v * D2R));
      const Rt = P.rot(th.v * D2R), Tr = P.tr(px.v, py.v);
      const D = order === 'rt' ? P.mul(Tr, Rt) : P.mul(Rt, Tr);
      const Lft = P.mul(D, Tsb), Rgt = P.mul(Tsb, D);
      axes2(g, toScr, P.id(), 0.9, { label: '{s}', w: 2.5 });
      axes2(g, toScr, Tsb, 0.8, { label: '{b}', w: 2, op: 0.55 });
      const a = axes2(g, toScr, Lft, 0.8, { w: 3 });
      text(g, [a[0] + 8, a[1] + 18], "{b′}", 't-a');
      const b = axes2(g, toScr, Rgt, 0.8, { w: 3 });
      text(g, [b[0] + 8, b[1] + 18], '{b″}', 't-b');
      circ(g, a, 8, 's-a', { 'stroke-width': 2 }); circ(g, b, 8, 's-b', { 'stroke-width': 2 });
      const op = order === 'rt' ? 'Trans(p) Rot(θ)' : 'Rot(θ) Trans(p)';
      read.textContent = `{b′} = ${op} · T_sb\n  원점 (${f(Lft.x, 2)}, ${f(Lft.y, 2)}), 방향 ${f(wrap(Lft.a) * R2D, 0)}°\n` +
        `{b″} = T_sb · ${op}\n  원점 (${f(Rgt.x, 2)}, ${f(Rgt.y, 2)}), 방향 ${f(wrap(Rgt.a) * R2D, 0)}°`;
      note.textContent = order === 'rt'
        ? '왼쪽 곱: T_sb에 가까운 Rot가 먼저입니다. {b}가 {s}의 원점을 중심으로 돌고 나서 {s}의 축 방향으로 p만큼 옮겨집니다. 오른쪽 곱: 가까운 Trans가 먼저입니다. {b} 자신의 축 방향으로 옮긴 뒤 그 자리에서 돕니다.'
        : '순서를 바꾸면 왼쪽 곱은 먼저 {s} 축 방향으로 옮긴 뒤 {s}의 원점을 중심으로 돌고, 오른쪽 곱은 먼저 그 자리에서 돈 뒤 돌아간 자기 축 방향으로 옮깁니다.';
    }
    draw();
  }

  // ---------- 3. 2-D projective map in the notebook's row-vector layout ----------
  function demoPersp(fig) {
    const body = frame(fig, '행벡터 원근 변환', '(x, y, 1) · t 를 계산하고 마지막 성분으로 나눕니다');
    const W = 560, H = 360, O = [190, 300], SC = 72;
    const toScr = (p) => [O[0] + SC * p[0], O[1] - SC * p[1]];
    const left = h('div', null, body);
    const svg = stage(left, W, H, '원근 변환 전후의 격자와 삼각형');
    const g = s('g', null, svg);
    const leg = h('div', { class: 'legend-row' }, left);
    h('span', { class: 'lg' }, leg, '원래 격자와 삼각형'); h('span', { class: 'la' }, leg, '변환된 격자와 삼각형');
    const ctl = h('div', { class: 'controls' }, body);
    let t = [[-1, 0, 0], [1, 1, 0], [0.6, 0.8, 0.5]]; // opens on the notebook's own example
    const sl = {};
    function setT(nt) { t = nt.map((r) => r.slice()); sl.l.v = t[2][0]; sl.m.v = t[2][1]; sl.p.v = t[0][2]; sl.q.v = t[1][2]; sl.s.v = t[2][2]; draw(); }
    buttons(ctl, [['원래대로', () => setT([[1, 0, 0], [0, 1, 0], [0, 0, 1]])], ['s 효과', () => setT([[1, 0, 0], [0, 1, 0], [0, 0, 0.5]])],
      ['l 효과', () => setT([[1, 0, 0], [0, 1, 0], [1, 0, 1]])], ['p 효과', () => setT([[1, 0, 1], [0, 1, 0], [0, 0, 1]])],
      ['적용 예', () => setT([[-1, 0, 0], [1, 1, 0], [0.6, 0.8, 0.5]])]]);
    const upd = (r, c) => () => { t[r][c] = sl[{ '2,0': 'l', '2,1': 'm', '0,2': 'p', '1,2': 'q', '2,2': 's' }[r + ',' + c]].v; draw(); };
    sl.l = slider(ctl, 'psp-l', 'l (x 이동)', -2, 2, 0.1, 0.6, '', upd(2, 0));
    sl.m = slider(ctl, 'psp-m', 'm (y 이동)', -2, 2, 0.1, 0.8, '', upd(2, 1));
    sl.p = slider(ctl, 'psp-p', 'p (x 원근)', -0.6, 1.5, 0.05, 0, '', upd(0, 2));
    sl.q = slider(ctl, 'psp-q', 'q (y 원근)', -0.6, 1.5, 0.05, 0, '', upd(1, 2));
    sl.s = slider(ctl, 'psp-s', 's (크기)', 0.3, 2, 0.05, 0.5, '', upd(2, 2));
    const read = h('pre', { class: 'matgrid' }, ctl);
    const status = h('p', { class: 'status ok' }, ctl);
    function map(pt) {
      const x = pt[0], y = pt[1];
      const u = x * t[0][0] + y * t[1][0] + t[2][0], v = x * t[0][1] + y * t[1][1] + t[2][1], w = x * t[0][2] + y * t[1][2] + t[2][2];
      return w > 0.02 ? [u / w, v / w] : null;
    }
    function pathOf(a, b, n, cls, extra) {
      let seg0 = [], worst = 0; const pts = [];
      for (let i = 0; i <= n; i++) { const m = map([a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]); if (m) pts.push(m); }
      if (pts.length > 2) { // straightness: largest distance from the chord
        const A = pts[0], B = pts[pts.length - 1], d = [B[0] - A[0], B[1] - A[1]], L = Math.hypot(d[0], d[1]) || 1;
        pts.forEach((p) => { worst = Math.max(worst, Math.abs((p[0] - A[0]) * d[1] - (p[1] - A[1]) * d[0]) / L); });
      }
      seg0 = pts.map(toScr);
      if (seg0.length > 1) poly(g, seg0, cls, extra);
      return { worst, ok: pts.length === n + 1 };
    }
    function draw() {
      clear(g);
      line(g, toScr([-3, 0]), toScr([6.5, 0]), 's-ink2', { 'stroke-width': 1 });
      line(g, toScr([0, -1.2]), toScr([0, 4.8]), 's-ink2', { 'stroke-width': 1 });
      for (let i = -2; i <= 6; i++) { const a = toScr([i, 0]); line(g, [a[0], a[1] - 3], [a[0], a[1] + 3], 's-ink2', { 'stroke-width': 1 }); if (i) text(g, [a[0] - 3, a[1] + 15], String(i), 't-sm'); }
      for (let j = 1; j <= 4; j++) { const a = toScr([0, j]); line(g, [a[0] - 3, a[1]], [a[0] + 3, a[1]], 's-ink2', { 'stroke-width': 1 }); text(g, [a[0] - 14, a[1] + 4], String(j), 't-sm'); }
      const N = 4; let worst = 0, cut = false;
      for (let i = 0; i <= N; i++) {
        const c = i / N;
        poly(g, [toScr([c, 0]), toScr([c, 1])], 's-ghost', { 'stroke-width': 1 });
        poly(g, [toScr([0, c]), toScr([1, c])], 's-ghost', { 'stroke-width': 1 });
        const r1 = pathOf([c, 0], [c, 1], 24, 's-a', { 'stroke-width': 1.2, 'stroke-opacity': 0.6 });
        const r2 = pathOf([0, c], [1, c], 24, 's-a', { 'stroke-width': 1.2, 'stroke-opacity': 0.6 });
        worst = Math.max(worst, r1.worst, r2.worst); cut = cut || !r1.ok || !r2.ok;
      }
      const tri = [[0, 0], [0, 1], [1, 0]];
      poly(g, tri.map(toScr), 'f-ghostsoft', { 'stroke-width': 1.5 }, true);
      const nt = tri.map(map);
      if (nt.every(Boolean)) poly(g, nt.map(toScr), 'f-asoft', { style: 'stroke:var(--sol-a);stroke-width:2.5' }, true);
      const fmt = (r) => r.map((x) => fs(x, 2).padStart(6)).join(' ');
      read.textContent = 't (노트북 모양, 행벡터)\n' + [0, 1, 2].map((i) => fmt(t[i])).join('\n') +
        '\nt^T (교재 모양, 열벡터)\n' + [0, 1, 2].map((i) => fmt([t[0][i], t[1][i], t[2][i]])).join('\n') +
        '\nNewPoints\n' + nt.map((p) => (p ? `(${f(p[0], 2)}, ${f(p[1], 2)})` : '(무한히 먼 점)')).join('\n');
      if (cut) { status.className = 'status warn'; status.textContent = '격자 일부가 w ≤ 0인 곳(지평선 너머)으로 넘어가 잘렸습니다. p, q를 줄여 보십시오.'; }
      else { status.className = 'status ok'; status.textContent = `변환된 격자선이 직선에서 벗어난 최대 거리: ${worst.toExponential(1)}. 선은 직선으로 남고 간격만 바뀝니다.`; }
    }
    draw();
  }

  const DEMOS = { dhcompare: demoDHCompare, displace: demoDisplace, persp: demoPersp };
  function boot() {
    document.querySelectorAll('figure.demo[data-demo]').forEach((fig) => {
      const fn = DEMOS[fig.dataset.demo];
      if (!fn) { fig.textContent = '데모를 찾지 못했습니다: ' + fig.dataset.demo; return; }
      try { fn(fig); } catch (e) { fig.textContent = '데모를 그리지 못했습니다: ' + e.message; console.error(e); }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
