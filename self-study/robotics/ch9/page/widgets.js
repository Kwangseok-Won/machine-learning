/* Interactive widgets for the chapter-9 page (book chapter 9 "Robot vision: measuring the world with a camera").
   build.py inlines this file into vision.html. The page has an empty <div class="widget" data-widget="..."> at each
   place (data-mode picks a start mode), and a place with no widget here stays empty and hidden. Each widget is a
   function(el) in REGISTRY. No widget renders a MuJoCo scene: the models port the arithmetic of the English code in
   R/en/09-robot-vision (b02, b03 and vision_scene.make_K for the projector, checkerboard.py, b06 and b07 for the lens,
   b10 and b16 for the distance error, b11 for the holes, color_finder.py and b12 for HSV) and the widget section of
   R/ch9/notes.md. test_widgets.js checks the models against the verified outputs and the notes. */
(function () {
  'use strict';
  const M = {};

  /* ---------- 6차시: the pinhole camera (vision_scene.make_K, b02, b03) ---------- */
  M.W = 640; M.H = 480; M.CX = (M.W - 1) / 2; M.CY = (M.H - 1) / 2;       // principal point (319.5, 239.5)
  M.focal = (fovyDeg, height = M.H) => (height / 2) / Math.tan(fovyDeg * Math.PI / 360);
  M.hfov = (f, width = M.W) => 2 * Math.atan((width / 2) / f) * 180 / Math.PI;   // the notes use W/2 = 320
  M.project = (X, Y, Z, f) => {
    const u = f * X / Z + M.CX, v = f * Y / Z + M.CY;
    return { u, v, x: X / Z, y: Y / Z, inside: Z > 0 && u >= -0.5 && u <= M.W - 0.5 && v >= -0.5 && v <= M.H - 0.5 };
  };
  M.straight = (X, Y, Z) => Math.hypot(X, Y, Z);
  // b08: the straight distance of the point that a pixel's ray reaches at z component Z
  M.straightFromPixel = (u, v, Z, f) => Z * Math.sqrt(1 + ((u - M.CX) / f) ** 2 + ((v - M.CY) / f) ** 2);

  /* ---------- 6차시: lens distortion and the corner of a fitted model (checkerboard.py, b06, b07) ---------- */
  M.TRUE_LENS = [-0.28, 0.08, 0];                         // DIST_TRUE: k1, k2 (p1 = p2 = k3 = 0)
  M.F50 = M.focal(50);                                    // K_TRUE: vertical field of view 50 degrees, f = 514.7
  M.CORNER = Math.hypot(M.CX, M.CY);                      // pixel (0, 0) is 399.3 px from the principal point
  M.scale = (r, k1, k2, k3 = 0) => { const r2 = r * r; return 1 + k1 * r2 + k2 * r2 * r2 + k3 * r2 * r2 * r2; };
  // b06: a ray that the ideal camera puts rho px from the centre lands rho * scale px out; the shift is toward the centre
  M.shift = (rho, f, k1, k2, k3 = 0) => rho * (1 - M.scale(rho / f, k1, k2, k3));
  // cv2.undistortPoints for a radial-only lens: five fixed-point steps from the distorted radius (OpenCV's default);
  // b07 takes the direction of the light that reaches each pixel from it
  M.undistortCV = (rd, k1, k2, k3 = 0, steps = 5) => { let r = rd; for (let i = 0; i < steps; i++) r = rd / M.scale(r, k1, k2, k3); return r; };
  M.RU_CORNER = M.undistortCV(M.CORNER / M.F50, ...M.TRUE_LENS);
  // b07's "largest difference": the corner light through a fitted model lands at land px (negative: the far side)
  M.corner = (k1, k2, k3, f = M.F50, ru = M.RU_CORNER) => {
    const s = M.scale(ru, k1, k2, k3), land = s * ru * f;
    return { ru, s, land, diff: Math.abs(M.CORNER - land) };
  };

  /* ---------- 7, 8차시: the distance error grows with the square of the distance (b10, b16) ---------- */
  // a length L (stereo baseline or marker side) seen at distance Z is f L / Z pixels; reading it delta px too small
  // puts the point at f L / (size - delta)
  M.zsq = (f, len, Z, delta) => {
    const size = f * len / Z;
    return { size, exact: size > delta ? f * len / (size - delta) - Z : Infinity, approx: Z * Z * delta / (f * len) };
  };
  M.B16_MEASURED = { 0.3: 0.10, 0.6: 0.75, 0.9: 1.98, 1.2: 3.23, 1.5: 6.38 };   // b16_aruco_distance.txt, cm

  /* ---------- 7차시: depth with holes (b11) ---------- */
  M.holes = (p, Z, n) => ({
    oneBias: -p * Z, oneSd: Z * Math.sqrt(p * (1 - p)), meanBias: -p * Z, meanSd: Z * Math.sqrt(p * (1 - p) / n),
    quantile: p < 0.5 ? (0.5 - p) / (1 - p) : 0,
  });

  /* ---------- 7차시: OpenCV's 8-bit RGB -> HSV (cv2.cvtColor COLOR_RGB2HSV) and color_finder.COLOR_RANGES ---------- */
  const SHIFT = 12;
  const SDIV = Array.from({ length: 256 }, (_, i) => (i ? Math.round((255 << SHIFT) / i) : 0));
  const HDIV = Array.from({ length: 256 }, (_, i) => (i ? Math.round((180 << SHIFT) / (6 * i)) : 0));
  M.rgb2hsv = (r, g, b) => {                              // the integer tables of OpenCV's RGB2HSV_b
    const v = Math.max(r, g, b), diff = v - Math.min(r, g, b), vr = v === r ? -1 : 0, vg = v === g ? -1 : 0;
    const s = (diff * SDIV[v] + (1 << (SHIFT - 1))) >> SHIFT;
    let h = (vr & (g - b)) + (~vr & ((vg & (b - r + 2 * diff)) + (~vg & (r - g + 4 * diff))));
    h = (h * HDIV[diff] + (1 << (SHIFT - 1))) >> SHIFT;
    return [h < 0 ? h + 180 : h, s, v];
  };
  M.COLOR_RANGES = {
    red: [[[0, 120, 40], [8, 255, 255]], [[172, 120, 40], [179, 255, 255]]],
    green: [[[45, 120, 40], [85, 255, 255]]],
    blue: [[[100, 120, 40], [130, 255, 255]]],
    yellow: [[[20, 120, 40], [35, 255, 255]]],
  };
  M.colorsOf = (hsv) => Object.keys(M.COLOR_RANGES).filter((name) =>
    M.COLOR_RANGES[name].some(([lo, hi]) => hsv.every((x, i) => x >= lo[i] && x <= hi[i])));

  window.Ch9Models = M;
  if (typeof document === 'undefined' || !document.createElement) return;      // loaded by test_widgets.js

  /* ---------- page helpers (copied from the chapter-7 widgets) ---------- */
  const redraws = [];
  let serial = 0;
  function colors() {
    const s = getComputedStyle(document.documentElement), g = (n) => s.getPropertyValue('--' + n).trim();
    return { ink: g('ink'), ink2: g('ink-2'), rule: g('rule'), grid: g('grid'), accent: g('accent'), a: g('sol-a'), b: g('sol-b'),
      ghost: g('ghost'), bad: g('bad'), good: g('good'), soft: g('accent-soft'), paper: g('paper'), sheet: g('sheet'),
      x: g('ax-x'), y: g('ax-y'), z: g('ax-z') };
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
  function shell(root, title, sub) { root.append(h('div', { class: 'w-head' }, h('b', {}, title), sub ? h('span', {}, sub) : null)); }
  function slider(id, label, min, max, step, value, unit, onInput, digits) {
    const input = h('input', { type: 'range', id, min, max, step, value });
    const out = h('output', { for: id });
    const d = digits != null ? digits : (String(step).split('.')[1] || '').length;
    const show = () => { out.textContent = Number(input.value).toFixed(d) + unit; };
    input.addEventListener('input', () => { show(); onInput(); });
    show();
    return { el: h('div', { class: 'ctl' }, h('label', { for: id }, label), input, out), input,
      get: () => Number(input.value), set: (v) => { input.value = v; show(); },
      range: (min2, max2, step2) => { input.min = min2; input.max = max2; input.step = step2; show(); } };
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
  const readout = () => h('div', { class: 'readout', 'aria-live': 'polite' });
  const legend = (items) => h('div', { class: 'legend' }, items.map(([color, label, dash]) =>
    h('span', {}, h('i', { style: `background:${dash ? 'none' : color};${dash ? `border-top:2px dashed ${color};height:0` : ''}` }), label)));
  const note = (text) => h('p', { class: 'w-note' }, text);

  /* a canvas that redraws on resize and theme change; draw(c, ctx, w, h) paints it in CSS pixels */
  function surface(box, draw) {
    const canvas = h('canvas', {});
    box.append(canvas);
    const ctx = canvas.getContext('2d');
    const S = { ctx, draw, w: 0, h: 0 };
    S.render = () => {
      const dpr = window.devicePixelRatio || 1, w = box.clientWidth, hh = box.clientHeight;
      if (!w || !hh || !S.draw) return;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(hh * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      S.w = w; S.h = hh; ctx.clearRect(0, 0, w, hh);
      S.draw(colors(), ctx, w, hh);
    };
    new ResizeObserver(() => S.render()).observe(box);
    redraws.push(S.render);
    return S;
  }
  /* a rectangle of a canvas with data coordinates: X(x), Y(y) map x0..x1, y0..y1 into it (y up) */
  function frame(ctx, rect, x0, x1, y0, y1) {
    const F = { ctx, rect, x0, x1, y0, y1 };
    F.X = (x) => rect.x + (x - x0) / (x1 - x0) * rect.w;
    F.Y = (y) => rect.y + rect.h - (y - y0) / (y1 - y0) * rect.h;
    F.text = (s, X, Y, color, align = 'left', size = 11, bold = false, base = 'middle') => {
      ctx.save(); ctx.fillStyle = color; ctx.font = `${bold ? '600 ' : ''}${size}px "IBM Plex Sans KR", "Malgun Gothic", sans-serif`;
      ctx.textAlign = align; ctx.textBaseline = base; ctx.fillText(s, X, Y); ctx.restore();
    };
    F.line = (pts, color, width = 1.6, dash = null, alpha = 1) => {
      ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath(); pts.forEach(([x, y], i) => { if (i) ctx.lineTo(F.X(x), F.Y(y)); else ctx.moveTo(F.X(x), F.Y(y)); }); ctx.stroke(); ctx.restore();
    };
    F.dot = (x, y, r, color, hollow = false) => {
      ctx.save(); ctx.beginPath(); ctx.arc(F.X(x), F.Y(y), r, 0, 2 * Math.PI);
      if (hollow) { ctx.strokeStyle = color; ctx.lineWidth = 1.6; ctx.stroke(); } else { ctx.fillStyle = color; ctx.fill(); }
      ctx.restore();
    };
    F.box = (color, fill) => { ctx.save(); if (fill) { ctx.fillStyle = fill; ctx.fillRect(rect.x, rect.y, rect.w, rect.h); } ctx.strokeStyle = color; ctx.lineWidth = 1; ctx.strokeRect(rect.x + 0.5, rect.y + 0.5, rect.w - 1, rect.h - 1); ctx.restore(); };
    F.clip = (fn) => { ctx.save(); ctx.beginPath(); ctx.rect(rect.x, rect.y, rect.w, rect.h); ctx.clip(); fn(); ctx.restore(); };
    return F;
  }
  const ticks = (a, b, step) => { const out = []; for (let v = Math.ceil(a / step - 1e-9) * step; v <= b + 1e-9; v += step) out.push(+v.toFixed(6)); return out; };
  function axes(F, c, xs, ys, fx, fy) {
    const { ctx, rect } = F;
    ctx.save(); ctx.strokeStyle = c.grid; ctx.lineWidth = 1;
    for (const x of xs) { ctx.beginPath(); ctx.moveTo(F.X(x), rect.y); ctx.lineTo(F.X(x), rect.y + rect.h); ctx.stroke(); }
    for (const y of ys) { ctx.beginPath(); ctx.moveTo(rect.x, F.Y(y)); ctx.lineTo(rect.x + rect.w, F.Y(y)); ctx.stroke(); }
    ctx.restore();
    if (fx) xs.forEach((x, i) => F.text(fx(x), F.X(x), rect.y + rect.h + 11, c.ink2, i === 0 && F.X(x) - rect.x < 8 ? 'left' : (i === xs.length - 1 && rect.x + rect.w - F.X(x) < 8 ? 'right' : 'center'), 10));
    if (fy) ys.forEach((y) => F.text(fy(y), rect.x - 4, F.Y(y), c.ink2, 'right', 10));
  }

  /* ======================= 6차시 9.2: the projector ======================= */
  function wProj(root) {
    const k = ++serial;
    shell(root, '투영기: 점 하나가 찍히는 픽셀', '광선을 위에서 본 그림(왼쪽)과 640 × 480 사진(오른쪽)');
    const box = canvasBox('short'), ro = readout();
    const fov = slider(`w9p${k}-fovy`, '세로 시야각', 30, 120, 1, 60, '°', upd, 0);
    const X = slider(`w9p${k}-x`, 'X 오른쪽', -1, 1, 0.01, 0.1, 'm', upd, 2);
    const Y = slider(`w9p${k}-y`, 'Y 아래', -0.6, 0.6, 0.01, 0, 'm', upd, 2);
    const Z = slider(`w9p${k}-z`, 'Z 앞', 0.2, 4, 0.05, 1, 'm', upd, 2);
    const pts = [[0.1, 0, 1], [0.2, 0, 2], [0.4, 0, 4], [0.1, -0.05, 0.5], [0.1, 0.05, 0.5]];
    const pick = h('div', { class: 'row' }, h('span', {}, 'b02의 점:'), pts.map((p) => button(`[${p.join(', ')}]`, () => { X.set(p[0]); Y.set(p[1]); Z.set(p[2]); upd(); })));
    root.append(h('div', { class: 'w-grid stack' }, box, h('div', { class: 'w-side' }, fov.el, X.el, Y.el, Z.el, pick, ro)),
      legend([['var(--accent)', '광선과 그 위의 점'], ['var(--ghost)', '시야 끝']]),
      note('식은 vision_scene.make_K와 b02_pinhole.py의 project입니다. f = (H/2) / tan(fovy/2), u = f X / Z + 319.5, v = f Y / Z + 239.5. 왼쪽 그림의 세로 눈금은 X이고, 가는 세로선은 Z = 1m인 면입니다. 광선이 그 면을 지나는 높이가 정규화한 좌표 x = X/Z입니다.'));
    let S;
    const view = surface(box, (c, ctx, w, hh) => {
      if (!S) return;
      const gap = 14, pw = (w - gap - 8) / 2;
      // left: top view, Z forward to the right, X up
      const L = frame(ctx, { x: 30, y: 8, w: pw - 26, h: hh - 30 }, 0, 4.2, -1.2, 1.2);
      axes(L, c, ticks(0, 4, 1), ticks(-1, 1, 0.5), (v) => v + 'm', (v) => f(v, 1));
      L.clip(() => {
        const t = M.CX / S.f;                                   // tan of half the horizontal view
        L.line([[0, 0], [4.2, 4.2 * t]], c.ghost, 1.2, [4, 3]); L.line([[0, 0], [4.2, -4.2 * t]], c.ghost, 1.2, [4, 3]);
        L.line([[1, -1.2], [1, 1.2]], c.rule, 1);
        if (S.Z > 0) {
          L.line([[0, 0], [4.2, 4.2 * S.p.x]], c.accent, 1.8);
          for (const z of [0.5, 1, 2, 4]) L.dot(z, z * S.p.x, 3.2, c.accent, true);
          L.dot(S.Z, S.X, 4.5, c.b);
        }
      });
      L.dot(0, 0, 3.5, c.ink);
      L.text('카메라', L.X(0) + 4, L.Y(0) + 10, c.ink2, 'left', 10);
      // right: the photo
      const sc = Math.min(pw / M.W, (hh - 30) / M.H), iw = M.W * sc, ih = M.H * sc;
      const R = frame(ctx, { x: 8 + pw + gap + (pw - iw) / 2, y: 8 + (hh - 30 - ih) / 2, w: iw, h: ih }, -0.5, M.W - 0.5, M.H - 0.5, -0.5);
      R.box(c.ink2, c.sheet);
      R.line([[M.CX - 18, M.CY], [M.CX + 18, M.CY]], c.ghost, 1); R.line([[M.CX, M.CY - 18], [M.CX, M.CY + 18]], c.ghost, 1);
      if (S.p.inside) {
        R.dot(S.p.u, S.p.v, 4.5, c.b);
        const right = S.p.u > M.W * 0.6;
        R.text(`(${f(S.p.u, 1)}, ${f(S.p.v, 1)})`, R.X(S.p.u) + (right ? -7 : 7), R.Y(S.p.v) - 9, c.ink, right ? 'right' : 'left', 10.5, true);
      } else R.text('사진 밖', R.X(M.CX), R.Y(M.CY) + 14, c.bad, 'center', 11, true);
      R.text('u →', R.X(M.W - 0.5), R.rect.y + ih + 11, c.ink2, 'right', 10);
      R.text('v ↓', R.rect.x - 3, R.Y(M.H - 0.5) - 6, c.ink2, 'right', 10);
    });
    function upd() {
      const fy = M.focal(fov.get()), p = M.project(X.get(), Y.get(), Z.get(), fy);
      S = { f: fy, X: X.get(), Y: Y.get(), Z: Z.get(), p };
      const l = M.straight(S.X, S.Y, S.Z);
      const same = [0.5, 2].map((z) => `[${f(p.x * z, 3)}, ${f(p.y * z, 3)}, ${f(z, 1)}]`).join(', ');
      ro.innerHTML = esc(`f = 240 / tan(${fov.get() / 2}°) = `) + span('hl', `${f(fy, 1)}px`) + esc(`, 가로 시야각 ${f(M.hfov(fy), 1)}°\n`) +
        esc(`x = X/Z = ${f(p.x, 4)}, y = Y/Z = ${f(p.y, 4)}\n`) +
        esc(`u = ${f(fy, 1)} × ${f(p.x, 4)} + 319.5 = `) + span('hl', f(p.u, 1)) + esc(`, v = ${f(fy, 1)} × ${f(p.y, 4)} + 239.5 = `) + span('hl', f(p.v, 1)) +
        (p.inside ? '' : '  ' + span('bad', '사진 밖')) +
        esc(`\n같은 픽셀에 찍히는 점: ${same} (같은 광선)\n카메라에서 곧은 거리 ${f(l, 3)}m, z 성분 ${f(S.Z, 3)}m (곧은 거리가 ${f((l / S.Z - 1) * 100, 1)}% 김)`);
      view.render();
    }
    upd();
  }

  /* ======================= 6차시 9.3: distortion and the corner of a fitted model ======================= */
  function wDist(root) {
    const k = ++serial;
    shell(root, '렌즈 왜곡과 보정 모형의 구석', '왼쪽: 곧은 격자가 찍히는 모양 / 오른쪽: 들어온 빛의 방향 r(가로)과 그 빛이 찍히는 자리(세로, 가운데서 px)');
    const box = canvasBox('short'), ro = readout();
    const k1 = slider(`w9d${k}-k1`, 'k1', -0.5, 0.5, 0.001, -0.28, '', upd, 3);
    const k2 = slider(`w9d${k}-k2`, 'k2', -0.5, 1.5, 0.001, 0.08, '', upd, 3);
    const k3 = slider(`w9d${k}-k3`, 'k3', -6, 2, 0.001, 0, '', upd, 3);
    const PRESETS = {
      true: [-0.28, 0.08, 0], all15: [-0.337, 0.990, -4.493], k3fix15: [-0.306, 0.267, 0], all16: [-0.282, 0.087, -0.007],
    };
    const pick = choice([['true', '참값'], ['all15', '가운데만 15장, 계수 다섯'], ['k3fix15', '가운데만 15장, k3=0'], ['all16', '구석까지 16장, 계수 다섯']], 'true',
      (key) => { const [a, b, cc] = PRESETS[key]; k1.set(a); k2.set(b); k3.set(cc); upd(true); });
    root.append(h('div', { class: 'w-grid stack' }, box, h('div', { class: 'w-side' }, pick.el, k1.el, k2.el, k3.el, ro)),
      legend([['var(--accent)', '지금 계수'], ['var(--ghost)', '참값 렌즈 (k1 -0.28, k2 0.08)', true], ['var(--sol-b)', '구석 픽셀 (0, 0)']]),
      note('식은 checkerboard.py의 왜곡 모형(방사 항만), b06_distortion_look.py의 밀림, b07_calibrate.py의 "가장 큰 차이"입니다. f = 514.7(세로 시야각 50도). 프리셋의 계수는 원고와 교안 13쪽 표의 값입니다. 구석 픽셀로 들어오는 빛의 방향은 b07처럼 cv2.undistortPoints의 기본 반복(5번)으로 구한 r = 0.9566입니다.'));
    let S;
    const view = surface(box, (c, ctx, w, hh) => {
      if (!S) return;
      const gap = 14, pw = (w - gap - 8) / 2;
      // left: an ideal grid through the lens (pixel coordinates, the photo frame drawn)
      const sc = Math.min(pw / M.W, (hh - 16) / M.H), iw = M.W * sc, ih = M.H * sc;
      const L = frame(ctx, { x: 8 + (pw - iw) / 2, y: 8 + (hh - 16 - ih) / 2, w: iw, h: ih }, -0.5, M.W - 0.5, M.H - 0.5, -0.5);
      L.box(c.ink2, c.sheet);
      // an ideal pixel (where the pinhole camera would put a ray) -> where this lens puts it; rays beyond r = 1 are
      // left out (the true lens shows rays up to r = 0.957 in its corners)
      const warp = (u, v) => {
        const x = (u - M.CX) / M.F50, y = (v - M.CY) / M.F50, r = Math.hypot(x, y);
        if (r > 1) return null;
        const s = M.scale(r, S.k1, S.k2, S.k3);
        return [M.CX + M.F50 * x * s, M.CY + M.F50 * y * s];
      };
      const run = (pts) => { let seg = []; for (const p of pts) { if (p) seg.push(p); else { if (seg.length > 1) L.line(seg, c.accent, 1.1); seg = []; } } if (seg.length > 1) L.line(seg, c.accent, 1.1); };
      L.clip(() => {
        for (let u = -0.5 - 64 * 3; u <= M.W + 64 * 3; u += 64) { const a = []; for (let v = -260; v <= 740; v += 6) a.push(warp(u, v)); run(a); }
        for (let v = -0.5 - 60 * 3; v <= M.H + 60 * 3; v += 60) { const a = []; for (let u = -340; u <= 980; u += 6) a.push(warp(u, v)); run(a); }
      });
      L.dot(0, 0, 3.5, c.b);
      // right: where light from direction r lands, in px from the centre
      const rx = 8 + pw + gap + 30, R = frame(ctx, { x: rx, y: 8, w: pw - 34, h: hh - 30 }, 0, 1.0, -600, 700);
      axes(R, c, ticks(0, 1, R.rect.w < 220 ? 0.5 : 0.25), ticks(-600, 600, 300), (v) => 'r ' + f(v, R.rect.w < 220 ? 1 : 2), (v) => v + '');
      R.clip(() => {
        const curve = (kk) => { const p = []; for (let r = 0; r <= 1.0001; r += 0.01) p.push([r, M.scale(r, ...kk) * r * M.F50]); return p; };
        R.line(curve(M.TRUE_LENS), c.ghost, 1.6, [5, 4]);
        R.line(curve([S.k1, S.k2, S.k3]), c.accent, 1.9);
        R.line([[0, M.CORNER], [1, M.CORNER]], c.b, 1, [2, 3]);
        R.line([[M.RU_CORNER, -600], [M.RU_CORNER, 700]], c.b, 1, [2, 3]);
        R.dot(M.RU_CORNER, Math.max(-585, Math.min(685, S.c.land)), 4.5, c.b);
      });
      R.text('399.3px', R.X(0.02), R.Y(M.CORNER) - 8, c.b, 'left', 10);
      const ly = Math.max(-585, Math.min(685, S.c.land));
      R.text(`${f(S.c.land, 0)}px`, R.X(M.RU_CORNER) - 7, R.Y(ly) + (ly > 600 ? 10 : -10), c.b, 'right', 10.5, true);
    });
    function upd(fromPreset) {
      if (fromPreset !== true) pick.set('');
      S = { k1: k1.get(), k2: k2.get(), k3: k3.get() };
      S.c = M.corner(S.k1, S.k2, S.k3);
      const sh = [100, 200, 300, 390].map((rho) => `${rho}px → ${f(M.shift(rho, M.F50, S.k1, S.k2, S.k3), 2)}px`).join(', ');
      ro.innerHTML = esc(`가운데서 거리별 밀림(+는 안쪽): ${sh}\n구석 픽셀 (0, 0)은 가운데서 399.3px. 그 픽셀로 오는 빛 r = ${f(S.c.ru, 4)}\n`) +
        esc(`모형의 배율 1 + k1 r² + k2 r⁴ + k3 r⁶ = `) + span(S.c.s < 0 ? 'bad' : 'hl', f(S.c.s, 3)) +
        esc(` → 찍는 자리 ${f(S.c.land, 1)}px${S.c.land < 0 ? ' (가운데 건너편)' : ''}\n가장 큰 차이(구석) = |399.3 - ${f(S.c.land, 1)}| = `) + span(S.c.diff > 5 ? 'bad' : 'hl', `${f(S.c.diff, 1)}px`);
      view.render();
    }
    upd(true);
  }

  /* ======================= 7차시 9.4 and 8차시 9.6: error ~ Z^2 ======================= */
  function wZsq(root) {
    const k = ++serial;
    let mode = root.dataset.mode === 'marker' ? 'marker' : 'stereo';
    const MODES = {
      stereo: { len: [0.02, 0.3, 0.01, 0.06], delta: 0.5, zs: [0.5, 1, 2, 4], zmax: 4.2, lenName: '기준선 B_s', dName: '시차 오차 Δd', size: '시차' },
      marker: { len: [0.04, 0.3, 0.01, 0.08], delta: 1, zs: [0.3, 0.6, 0.9, 1.2, 1.5], zmax: 1.6, lenName: '표식 변 L', dName: '꼭짓점 오차 δ', size: '찍힌 크기' },
    };
    shell(root, '거리 오차는 거리의 제곱으로', '스테레오의 기준선과 표식의 변은 같은 자리에 있습니다');
    const box = canvasBox('short'), ro = readout();
    const fy = M.focal(60);
    const len = slider(`w9z${k}-len`, '길이', 0.02, 0.3, 0.01, 0.06, 'm', upd, 2);
    const dpx = slider(`w9z${k}-d`, '픽셀 오차', 0.1, 3, 0.1, 0.5, 'px', upd, 1);
    const leg = h('div', {});
    const pickM = choice([['stereo', '스테레오 (b10)'], ['marker', 'ArUco 표식 (b16)']], mode, (m) => { mode = m; reset(); });
    root.append(h('div', { class: 'w-grid stack' }, box, h('div', { class: 'w-side' }, pickM.el, len.el, dpx.el, ro)),
      leg,
      note('머리 카메라 f = 415.7px(세로 시야각 60도). 길이 L(스테레오의 기준선, 표식의 변)이 거리 Z에서 fL/Z 픽셀로 찍히는데, 그 크기를 오차만큼 작게 읽으면 거리가 fL/(fL/Z - 오차)로 멀어집니다. b10_stereo.py의 표는 오차 0.5px의 정확한 식입니다.'));
    let S;
    const view = surface(box, (c, ctx, w, hh) => {
      if (!S) return;
      const md = MODES[S.mode], unit = S.mode === 'stereo' ? 1 : 100;   // m for stereo, cm for markers
      const top = Math.max(...md.zs.map((z) => M.zsq(fy, S.len, z, S.d).exact).filter(Number.isFinite), 1e-6) * unit;
      const ymax = top * 1.15, step = niceStep(ymax);
      const F = frame(ctx, { x: 44, y: 10, w: w - 56, h: hh - 34 }, 0, md.zmax, 0, ymax);
      axes(F, c, ticks(0, md.zmax, md.zmax > 2 ? 1 : 0.3), ticks(0, ymax, step), (v) => f(v, md.zmax > 2 ? 0 : 1) + 'm', (v) => f(v, step < 0.01 ? 3 : step < 0.1 ? 2 : step < 1 ? 1 : 0) + (S.mode === 'stereo' ? 'm' : 'cm'));
      F.clip(() => {
        const ex = [], ap = [];
        for (let z = 0.05; z <= md.zmax + 1e-9; z += md.zmax / 200) { const r = M.zsq(fy, S.len, z, S.d); if (Number.isFinite(r.exact)) ex.push([z, r.exact * unit]); ap.push([z, r.approx * unit]); }
        F.line(ap, c.accent, 1.5, [5, 4]); F.line(ex, c.accent, 2);
        for (const z of md.zs) { const r = M.zsq(fy, S.len, z, S.d); if (Number.isFinite(r.exact)) F.dot(z, r.exact * unit, 3.5, c.accent); }
        if (S.mode === 'marker' && Math.abs(S.len - 0.08) < 1e-9) for (const z of md.zs) F.dot(z, M.B16_MEASURED[z], 4, c.b, true);
      });
    });
    function niceStep(span) { const raw = span / 4, p = 10 ** Math.floor(Math.log10(raw)), m = raw / p; return (m < 1.5 ? 1 : m < 3 ? 2 : m < 7 ? 5 : 10) * p; }
    function reset() {
      const md = MODES[mode];
      len.range(md.len[0], md.len[1], md.len[2]); len.set(md.len[3]); dpx.set(md.delta);
      len.el.querySelector('label').textContent = md.lenName; dpx.el.querySelector('label').textContent = md.dName;
      const items = [['var(--accent)', '정확한 식 fL/(크기 - 오차) - Z'], ['var(--accent)', '근사식 Z² × 오차 / (fL)', true]];
      if (mode === 'marker') items.push(['var(--sol-b)', 'b16 실행에서 잰 위치 오차 (L 0.08m일 때)']);
      leg.replaceChildren(legend(items));
      upd();
    }
    function upd() {
      const md = MODES[mode];
      S = { mode, len: len.get(), d: dpx.get() };
      const unit = mode === 'stereo' ? ['m', 1, 3] : ['cm', 100, 2];
      const b16 = mode === 'marker' && Math.abs(S.len - 0.08) < 1e-9;
      const head = `<tr><th>Z</th><th>${md.size}</th><th>오차</th><th>근사</th>${b16 ? '<th>b16</th>' : ''}</tr>`;
      const rows = md.zs.map((z) => {
        const r = M.zsq(fy, S.len, z, S.d);
        return `<tr><td>${f(z, 1)}m</td><td>${f(r.size, 1)}px</td><td>${span('hl', (Number.isFinite(r.exact) ? f(r.exact * unit[1], unit[2]) : '∞') + unit[0])}</td>` +
          `<td>${f(r.approx * unit[1], unit[2])}${unit[0]}</td>${b16 ? `<td>${f(M.B16_MEASURED[z], 2)}cm</td>` : ''}</tr>`;
      });
      const fl = fy * S.len;
      let extra;
      if (mode === 'stereo') {
        const half = M.zsq(fy, S.len * 2, 4, S.d).exact, now = M.zsq(fy, S.len, 4, S.d).exact;
        extra = `컵 시차 42.97px이면 Z = fB/d = ${f(fl / 42.97, 3)}m\n기준선을 두 배로 하면 4m 오차 ${f(now, 3)} → ${f(half, 3)}m (비 ${f(half / now, 3)})`;
      } else {
        const r = M.zsq(fy, S.len, 0.671, S.d);
        extra = `b15의 0.671m: 마주 볼 때 ${f(r.size, 1)}px, 오차 근사 ${f(r.approx * 100, 2)}cm`;
      }
      ro.innerHTML = esc(`f = ${f(fy, 1)}px, L = ${f(S.len, 2)}m, fL = ${f(fl, 2)}\n`) + `<table class="w9-tab"><thead>${head}</thead><tbody>${rows.join('')}</tbody></table>` + esc(extra);
      view.render();
    }
    reset();
  }

  /* ======================= 7차시 9.4: holes in the depth image ======================= */
  function wHoles(root) {
    const k = ++serial;
    shell(root, '구멍(0)이 섞인 깊이 읽기', '픽셀 하나, 평균, 중앙값, 0을 뺀 중앙값');
    const box = canvasBox('short'), ro = readout();
    const p = slider(`w9h${k}-p`, '구멍 비율', 0, 0.45, 0.01, 0.05, '', upd, 2);
    const Z = slider(`w9h${k}-z`, '참 깊이', 300, 2000, 0.5, 571.5, 'mm', upd, 1);
    const n = slider(`w9h${k}-n`, '픽셀 수', 100, 10000, 1, 3237, '', upd, 0);
    root.append(h('div', { class: 'w-grid stack' }, box, h('div', { class: 'w-side' }, p.el, Z.el, n.el, ro)),
      legend([['var(--ghost)', '읽은 값의 몫(0과 참 깊이 근처)'], ['var(--sol-b)', '평균'], ['var(--sol-a)', '중앙값'], ['var(--ink)', '참 깊이', true]]),
      note('식은 노트 7차시의 계산입니다. 구멍 비율 p로 0을 읽고 나머지는 참 깊이 Z 근처(잡음 σ = 0.01 Z², 컵에서 약 3mm)입니다. 평균은 pZ만큼 끌려 내려가고, 중앙값은 0이 아닌 값들 가운데 (0.5 - p)/(1 - p) 자리로 조금만 내려갑니다. 처음 값은 b11_depth_noise.py의 컵입니다. 그 실행의 가운데 픽셀은 컵 옆면에 있어서 깊이가 553.3mm입니다. 참 깊이를 553.5mm로 옮기면 픽셀 하나의 흔들림이 120.6mm로 실행 값 120.68mm와 맞습니다. 실행의 치우침 -45.65mm에는 구멍의 몫 -27.7mm에 더해, 그 자리가 기준(컵 중앙값 571.5mm)보다 18mm쯤 가까운 몫이 들어 있습니다.'));
    let S;
    const view = surface(box, (c, ctx, w, hh) => {
      if (!S) return;
      const zmax = S.Z * 1.18, F = frame(ctx, { x: 40, y: 12, w: w - 52, h: hh - 36 }, -zmax * 0.04, zmax, 0, 1.05);
      axes(F, c, ticks(0, zmax, S.Z > 1000 ? 500 : 200), ticks(0, 1, 0.25), (v) => v + 'mm', (v) => f(v * 100, 0) + '%');
      const bw = zmax * 0.035;
      const bar = (x, y, color) => { ctx.save(); ctx.fillStyle = color; ctx.globalAlpha = 0.55; ctx.fillRect(F.X(x - bw / 2), F.Y(y), F.X(x + bw / 2) - F.X(x - bw / 2), F.Y(0) - F.Y(y)); ctx.restore(); };
      bar(0, S.p, c.ghost); bar(S.Z, 1 - S.p, c.ghost);
      const mean = (1 - S.p) * S.Z, median = S.p < 0.5 ? S.Z : 0;
      F.line([[S.Z, 0], [S.Z, 1.05]], c.ink, 1.2, [4, 3]);
      F.line([[mean, 0], [mean, 1.05]], c.b, 2.2);
      F.line([[median, 0], [median, 0.92]], c.a, 2.2);
      F.text('평균', F.X(mean) - 4, F.Y(0.98), c.b, 'right', 11, true);
      F.text('중앙값', F.X(median) + 4, F.Y(0.86), c.a, median > zmax * 0.8 ? 'right' : 'left', 11, true);
    });
    function upd() {
      S = { p: p.get(), Z: Z.get(), n: n.get() };
      const r = M.holes(S.p, S.Z, S.n);
      ro.innerHTML = esc(`가운데 픽셀 하나: 치우침 기댓값 ${f(r.oneBias, 1)}mm, 흔들림 ${f(r.oneSd, 1)}mm\n`) +
        esc('픽셀 평균      : 치우침 ') + span('b2', `${f(r.meanBias, 1)}mm`) + esc(`, 흔들림 ${f(r.meanSd, 1)}mm\n`) +
        esc('픽셀 중앙값    : ') + (r.quantile > 0 ? esc('0이 아닌 값들의 ') + span('a', `${f(r.quantile * 100, 1)}%`) + esc(' 자리 (조금 낮음)') : span('bad', '절반 넘게 0이라 중앙값이 0')) +
        esc('\n0을 뺀 중앙값  : 0이 아닌 값들의 50% 자리, 치우침 거의 0') +
        (Math.abs(S.Z - 571.5) < 1e-9 && S.n === 3237 && (S.p === 0.05 || S.p === 0.2)
          ? esc(S.p === 0.05 ? '\nb11 실행(200번): 픽셀 하나 흔들림 120.68mm, 평균 -26.75mm(2.15), 중앙값 -1.10mm, 0을 뺀 중앙값 +0.28mm'
            : '\n직접 실행 2(구멍 0.20): 픽셀 하나 흔들림 227.42mm, 평균 -112.58mm(4.09), 중앙값 -6.18mm, 0을 뺀 중앙값 +0.25mm') : '');
      view.render();
    }
    upd();
  }

  /* ======================= 7차시 9.5: HSV ======================= */
  function wHsv(root) {
    const k = ++serial;
    shell(root, 'HSV 변환기', 'cv2.cvtColor(COLOR_RGB2HSV)의 8비트 값과 color_finder.py의 색 범위');
    const box = canvasBox('hue'), ro = readout();
    const r = slider(`w9s${k}-r`, 'R', 0, 255, 1, 255, '', upd, 0);
    const g = slider(`w9s${k}-g`, 'G', 0, 255, 1, 33, '', upd, 0);
    const b = slider(`w9s${k}-b`, 'B', 0, 255, 1, 33, '', upd, 0);
    const bgr = check(`w9s${k}-bgr`, ' BGR로 착각(RGB 사진에 COLOR_BGR2HSV)', false, upd);
    const swatch = h('div', { class: 'w9-swatch' });
    const PRE = [['빨강 윗면', [255, 33, 33]], ['빨강 옆면', [143, 17, 17]], ['공 그림자', [138, 138, 133]], ['탁자', [248, 248, 239]], ['초록', [40, 200, 40]]];
    const pick = h('div', { class: 'row' }, PRE.map(([name, rgb]) => button(name, () => { r.set(rgb[0]); g.set(rgb[1]); b.set(rgb[2]); upd(); })));
    root.append(h('div', { class: 'w-grid stack' }, box, h('div', { class: 'w-side' }, h('div', { class: 'row' }, swatch, bgr.el), pick, r.el, g.el, b.el, ro)),
      note('변환은 OpenCV의 8비트 정수 계산 그대로입니다(V = 최댓값, S = 255 × (V - 최솟값)/V, H = 각도 / 2). 색 범위는 색찾기 모듈의 COLOR_RANGES이고, 세 값이 모두 범위 안이어야 그 색입니다. 위 띠는 H 0~179와 네 색의 H 범위입니다.'));
    let S;
    const NAME = { red: '빨강', green: '초록', blue: '파랑', yellow: '노랑' };
    const view = surface(box, (c, ctx, w, hh) => {
      if (!S) return;
      const F = frame(ctx, { x: 10, y: 10, w: w - 20, h: hh - 34 }, 0, 180, 0, 1);
      for (let x = 0; x < 180; x++) { ctx.fillStyle = `hsl(${x * 2},85%,55%)`; ctx.fillRect(F.X(x), F.Y(1), F.X(x + 1) - F.X(x) + 0.6, F.Y(0.55) - F.Y(1)); }
      ctx.save(); ctx.font = '600 10px "IBM Plex Sans KR", "Malgun Gothic", sans-serif';
      const tw = ctx.measureText('빨강').width; ctx.restore();
      Object.entries(M.COLOR_RANGES).forEach(([name, ranges]) => ranges.forEach(([lo, hi]) => {
        const a = F.X(lo[0]), b = F.X(hi[0] + 1);
        ctx.save(); ctx.strokeStyle = c.ink; ctx.lineWidth = 1.5;
        ctx.strokeRect(a, F.Y(0.5), b - a, F.Y(0.08) - F.Y(0.5)); ctx.restore();
        // a box too narrow for its name (red at both ends) gets the name beside it, on the side toward the middle
        if (b - a >= tw + 4) F.text(NAME[name], (a + b) / 2, F.Y(0.29), c.ink, 'center', 10, true);
        else if (lo[0] < 90) F.text(NAME[name], b + 3, F.Y(0.29), c.ink, 'left', 10, true);
        else F.text(NAME[name], a - 3, F.Y(0.29), c.ink, 'right', 10, true);
      }));
      ticks(0, 179, 30).forEach((t) => F.text(String(t), F.X(t), F.Y(0) + 11, c.ink2, 'center', 9.5));
      // the hue of the colour: a line through the band and the boxes, its value on a label at the top of the band
      const x = S.hsv[0] + 0.5, label = `H ${S.hsv[0]}`, right = S.hsv[0] > 140;
      F.line([[x, 0.04], [x, 1]], c.ink, 2.2);
      ctx.save(); ctx.font = '600 11px "IBM Plex Sans KR", "Malgun Gothic", sans-serif';
      const lw = ctx.measureText(label).width + 8, lx = right ? F.X(x) - 4 - lw : F.X(x) + 4;
      ctx.fillStyle = c.sheet; ctx.fillRect(lx, F.Y(1) + 2, lw, 16); ctx.restore();
      F.text(label, lx + 4, F.Y(1) + 10, c.ink, 'left', 11, true);
    });
    function upd() {
      const rgb = [r.get(), g.get(), b.get()], seen = bgr.get() ? [rgb[2], rgb[1], rgb[0]] : rgb;
      const hsv = M.rgb2hsv(...seen), names = M.colorsOf(hsv);
      S = { hsv };
      swatch.style.background = `rgb(${rgb.join(',')})`;
      const why = [];
      if (hsv[1] < 120) why.push(`S ${hsv[1]} < 120이라 회색 쪽으로 걸러짐`);
      if (hsv[2] < 40) why.push(`V ${hsv[2]} < 40이라 너무 어두움`);
      ro.innerHTML = esc(`RGB (${rgb.join(', ')})${bgr.get() ? ` 를 BGR로 읽으면 R, B가 바뀌어 (${seen.join(', ')})` : ''}\n`) +
        esc('HSV = ') + span('hl', `(${hsv.join(', ')})`) + esc(`  (H 각도 ${hsv[0] * 2}° 근처)\n든 범위: `) +
        (names.length ? span('ok', names.map((nm) => NAME[nm]).join(', ')) : span('bad', '없음')) + (why.length ? esc(`  (${why.join(', ')})`) : '');
      view.render();
    }
    upd();
  }

  const REGISTRY = { proj: wProj, dist: wDist, zsq: wZsq, holes: wHoles, hsv: wHsv };
  window.initWidgets = function () {
    let made = 0;
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (make && !el.children.length) { make(el); made++; }
    });
    const n = document.getElementById('widget-note');
    if (n && made) {
      n.textContent = `위젯 ${made}개(투영기, 렌즈 왜곡과 보정 모형의 구석, 거리 오차 두 곳, 구멍이 섞인 깊이, HSV 변환기)는 영문판 코드와 노트의 식을 자바스크립트로 옮긴 것입니다. 처음 값에서 위젯이 내는 숫자는 검증한 출력과 같은지 확인해 두었습니다.`;
    }
    const again = () => redraws.forEach((fn) => fn());
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again);
    new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  };
})();
