/* Interactive widgets for the chapter-4 page. Each widget is a function(el) registered in REGISTRY.
   The widgets do not run MuJoCo: they integrate the simple models from the notes in JavaScript
   with the same semi-implicit Euler step MuJoCo's default integrator uses (v += h*a, then x += h*v).
   Expected values (from the verified runs) are listed in the notes' widget section and checked in test_widgets.js. */
(function () {
  'use strict';
  const G = 9.81;
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const fmt = (v, d) => (Math.abs(v) >= 1e4 ? v.toExponential(3) : v.toFixed(d));

  /* ---------- pure models (exported for the tests) ---------- */
  const M = {
    // free fall from z0 with step h for time t: returns {n, z, exact, err}
    fall(h, t, z0 = 10) {
      const n = Math.round(t / h);
      let z = z0, v = 0;
      for (let i = 0; i < n; i++) { v -= G * h; z += h * v; }
      const tn = n * h, exact = z0 - 0.5 * G * tn * tn;
      return { n, z, exact, err: z - exact, predicted: -0.5 * G * h * tn };
    },
    // ball of radius 0.1 dropped from centre height z0 onto a spring-damper floor (per unit mass, force >= 0)
    bounce(k, b, z0 = 1.0, T = 2.5, h = 0.002) {
      const r = 0.1, pts = [];
      let z = z0, v = 0, deepest = 0;
      for (let i = 0; i <= Math.round(T / h); i++) {
        pts.push([i * h, z]);
        const p = r - z;                                     // penetration depth
        const contact = p > 0 ? Math.max(0, k * p - b * v) : 0;   // a floor can push, never pull
        if (p > 0) deepest = Math.max(deepest, p);
        v += h * (-G + contact);
        z += h * v;
      }
      const zeta = b / (2 * Math.sqrt(k));
      const e = zeta < 1 ? Math.exp(-zeta * Math.PI / Math.sqrt(1 - zeta * zeta)) : 0;
      return { pts, deepest, zeta, e, predicted: (z0 - r) * e * e, rebound: M.firstRebound(pts, r) };
    },
    // highest centre height between the end of the first contact and the next contact, minus the radius
    firstRebound(pts, r) {
      let i = 0;
      while (i < pts.length && pts[i][1] >= r) i++;          // falling
      while (i < pts.length && pts[i][1] < r) i++;           // first contact
      if (i >= pts.length) return 0;
      let top = r;
      while (i < pts.length && pts[i][1] >= r) { top = Math.max(top, pts[i][1]); i++; }
      return top - r;
    },
    // hanging pendulum of b15 driven by a position actuator: I th'' = kp (target - th) - kv th' - Gt sin th
    servo(kp, dampratio, targetDeg, T = 3, h = 0.002) {
      const I = 0.25064 + 0.01 * 0.5 * 0.5 / 3, Gt = G * (1 * 0.5 + 0.01 * 0.25);
      const kv = dampratio * 2 * Math.sqrt(kp * I), target = targetDeg * Math.PI / 180;
      let th = 0, w = 0, max = 0;
      const pts = [[0, 0]];
      for (let i = 1; i <= Math.round(T / h); i++) {
        const tau = kp * (target - th) - kv * w - Gt * Math.sin(th);
        w += h * tau / I;
        th += h * w;
        max = Math.max(max, th);
        if (i % 2 === 0) pts.push([i * h, th * 180 / Math.PI]);
      }
      let eq = target;                                       // kp (target - th) = Gt sin th, Newton steps
      for (let i = 0; i < 50; i++) eq -= (kp * (target - eq) - Gt * Math.sin(eq)) / (-kp - Gt * Math.cos(eq));
      return { pts, end: th * 180 / Math.PI, max: max * 180 / Math.PI, eq: eq * 180 / Math.PI, kv, I };
    },
    // 1 kg ball on a k N/m spring, pulled 0.1 m and released, for T seconds
    spring(h, k = 10000, T = 0.5, x0 = 0.1) {
      const w2 = k, pts = [[0, x0]];
      let x = x0, v = 0, far = Math.abs(x0);
      for (let i = 1; (i - 1) * h < T - 1e-12; i++) {         // like b19: step while the time is below T
        v -= h * w2 * x;
        x += h * v;
        far = Math.max(far, Math.abs(x));
        pts.push([i * h, x]);
      }
      const hw = h * Math.sqrt(w2), tr = 2 - hw * hw, disc = tr * tr - 4;
      const lam = disc > 0 ? Math.max(Math.abs((tr + Math.sqrt(disc)) / 2), Math.abs((tr - Math.sqrt(disc)) / 2)) : 1;
      const lamSigned = disc > 0 ? (tr - Math.sqrt(disc)) / 2 : null;
      return { pts, far, hw, lam, lamSigned, bound: hw < 2 ? x0 / Math.sqrt(1 - hw * hw / 4) : Infinity };
    },
  };
  window.Ch4Models = M;

  /* ---------- drawing helpers ---------- */
  function canvasIn(box) {
    const cv = document.createElement('canvas');
    box.append(cv);
    const ctx = cv.getContext('2d');
    const fit = () => {
      const r = box.getBoundingClientRect(), d = window.devicePixelRatio || 1;
      cv.width = Math.max(1, Math.round(r.width * d)); cv.height = Math.max(1, Math.round(r.height * d));
      ctx.setTransform(d, 0, 0, d, 0, 0);
      return { W: r.width, H: r.height };
    };
    return { cv, ctx, fit };
  }
  function niceTicks(lo, hi, n = 5) {
    const span = hi - lo || 1, raw = span / n, p = Math.pow(10, Math.floor(Math.log10(raw)));
    const step = [1, 2, 5, 10].map((m) => m * p).find((s) => span / s <= n) || 10 * p;
    const out = [];
    for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-9; v += step) out.push(+v.toPrecision(12));
    return out;
  }
  /* series: [{pts, color, width, dots, dash}], hlines: [{y, color, dash, label}] */
  function plot(ctx, W, H, o) {
    const L = 52, R = 10, T = 12, B = 34;
    ctx.clearRect(0, 0, W, H);
    const ink2 = css('--ink-2'), grid = css('--grid'), rule = css('--rule');
    const X = (x) => L + (x - o.x0) / (o.x1 - o.x0) * (W - L - R);
    const Y = (y) => T + (o.y1 - y) / (o.y1 - o.y0) * (H - T - B);
    ctx.font = '11px ' + css('--mono');
    ctx.lineWidth = 1;
    for (const ty of niceTicks(o.y0, o.y1)) {
      ctx.strokeStyle = grid; ctx.beginPath(); ctx.moveTo(L, Y(ty)); ctx.lineTo(W - R, Y(ty)); ctx.stroke();
      ctx.fillStyle = ink2; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
      ctx.fillText(o.yfmt ? o.yfmt(ty) : String(ty), L - 6, Y(ty));
    }
    for (const tx of niceTicks(o.x0, o.x1)) {
      ctx.strokeStyle = grid; ctx.beginPath(); ctx.moveTo(X(tx), T); ctx.lineTo(X(tx), H - B); ctx.stroke();
      ctx.fillStyle = ink2; ctx.textAlign = 'center'; ctx.textBaseline = 'top';
      ctx.fillText(String(tx), X(tx), H - B + 5);
    }
    ctx.strokeStyle = rule; ctx.strokeRect(L, T, W - L - R, H - T - B);
    ctx.fillStyle = ink2; ctx.textAlign = 'center'; ctx.textBaseline = 'bottom';
    ctx.fillText(o.xlabel || '', L + (W - L - R) / 2, H - 1);
    ctx.save(); ctx.translate(11, T + (H - T - B) / 2); ctx.rotate(-Math.PI / 2); ctx.textBaseline = 'middle'; ctx.fillText(o.ylabel || '', 0, 0); ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.rect(L, T, W - L - R, H - T - B); ctx.clip();
    for (const hl of o.hlines || []) {
      ctx.strokeStyle = hl.color; ctx.setLineDash(hl.dash || [5, 4]); ctx.beginPath(); ctx.moveTo(L, Y(hl.y)); ctx.lineTo(W - R, Y(hl.y)); ctx.stroke(); ctx.setLineDash([]);
    }
    for (const s of o.series) {
      ctx.strokeStyle = s.color; ctx.fillStyle = s.color; ctx.lineWidth = s.width || 2; ctx.setLineDash(s.dash || []);
      if (s.line !== false) { ctx.beginPath(); s.pts.forEach(([x, y], i) => (i ? ctx.lineTo(X(x), Y(y)) : ctx.moveTo(X(x), Y(y)))); ctx.stroke(); }
      ctx.setLineDash([]);
      if (s.dots) for (const [x, y] of s.pts) { ctx.beginPath(); ctx.arc(X(x), Y(y), s.dots, 0, 2 * Math.PI); ctx.fill(); }
    }
    ctx.restore();
    return { X, Y };
  }
  function shell(el, title, sub, opts = {}) {
    el.innerHTML = `<div class="w-head"><b>${title}</b><span>${sub}</span></div>
      <div class="w-grid"><div class="w-canvas ${opts.shape || 'wide'}"></div><div class="w-side"></div></div>
      ${opts.note ? `<p class="w-note">${opts.note}</p>` : ''}`;
    return { box: el.querySelector('.w-canvas'), side: el.querySelector('.w-side') };
  }
  let uid = 0;
  function slider(side, label, min, max, step, value, show) {
    const id = 'w' + (++uid);
    const row = document.createElement('div');
    row.className = 'ctl';
    row.innerHTML = `<label for="${id}">${label}</label><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${value}"><output for="${id}"></output>`;
    side.append(row);
    const input = row.querySelector('input'), out = row.querySelector('output');
    const sync = () => { out.textContent = show(+input.value); };
    input.addEventListener('input', sync);
    sync();
    return input;
  }
  function readout(side) { const d = document.createElement('div'); d.className = 'readout'; d.setAttribute('aria-live', 'polite'); side.append(d); return d; }
  function onResize(box, draw) {
    if (window.ResizeObserver) new ResizeObserver(() => draw()).observe(box);
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', draw);
    new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  }

  /* ---------- 15차시: free fall scored against the formula ---------- */
  const STEPS = [0.0005, 0.001, 0.002, 0.004, 0.01, 0.02, 0.05, 0.1, 0.2];
  function fall(el) {
    const { box, side } = shell(el, '자유 낙하 채점기', '10 m 높이에서 놓은 공을 걸음 간격 h로 진행하고 식과 비교합니다.',
      { note: '점은 반암시적 오일러(semi-implicit Euler)로 한 걸음씩 진행한 높이, 선은 정확한 식 \\(z = z_0 - \\tfrac12 g t^2\\)입니다. 차이는 \\(-\\tfrac12 g h t\\)로 h에 비례합니다.' });
    const { ctx, fit } = canvasIn(box);
    const hIn = slider(side, '걸음 h (s)', 0, STEPS.length - 1, 1, 2, (i) => String(STEPS[i]));
    const tIn = slider(side, '시간 t (s)', 0.2, 2, 0.1, 1, (v) => v.toFixed(1));
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), h = STEPS[+hIn.value], t = +tIn.value, r = M.fall(h, t);
      const exact = [], steps = [];
      for (let i = 0; i <= 100; i++) { const s = t * i / 100; exact.push([s, 10 - 0.5 * G * s * s]); }
      let z = 10, v = 0;
      const every = Math.max(1, Math.ceil(r.n / 60));
      steps.push([0, 10]);
      for (let i = 1; i <= r.n; i++) { v -= G * h; z += h * v; if (i % every === 0 || i === r.n) steps.push([i * h, z]); }
      plot(ctx, W, H, { x0: 0, x1: t, y0: Math.min(r.z, r.exact) - 0.3, y1: 10.2, xlabel: '시간 (s)', ylabel: '높이 (m)',
        series: [{ pts: exact, color: css('--ink-2'), width: 1.5 }, { pts: steps, color: css('--sol-b'), dots: 2.6, line: false }] });
      out.innerHTML = `걸음 수 n      = ${r.n}\n시뮬레이션 z  = ${r.z.toFixed(5)} m\n정확한 식 z   = ${r.exact.toFixed(5)} m\n` +
        `<span class="hl">차이          = ${(r.err * 1000).toFixed(3)} mm</span>\n예측 −½ g h t = ${(r.predicted * 1000).toFixed(3)} mm`;
    }
    [hIn, tIn].forEach((i) => i.addEventListener('input', draw));
    onResize(box, draw); draw();
  }

  /* ---------- 15차시: bouncing ball on a soft floor ---------- */
  function bounce(el) {
    const { box, side } = shell(el, '튀는 공과 부드러운 접촉', '바닥을 용수철과 댐퍼로 보고 강성 k와 감쇠 b를 바꿉니다. 음수 solref "−k −b"와 같은 뜻입니다.',
      { note: '공(반지름 0.1 m)을 중심 높이 1 m에서 떨어뜨립니다. 감쇠비 \\(\\zeta = b/(2\\sqrt{k})\\), 반발 계수 \\(e = \\exp(-\\zeta\\pi/\\sqrt{1-\\zeta^2})\\), 예상 튀는 높이 \\(0.9e^2\\). 위젯은 질량으로 나눈 단순 용수철이라 MuJoCo의 부드러운 접촉(임피던스 포함)과 조금 다릅니다. 기본값 solref "0.02 1"처럼 시간 상수로 적는 형식은 이 단순 식과 맞지 않습니다(노트 참고).' });
    const { ctx, fit } = canvasIn(box);
    const kIn = slider(side, '강성 k', 1000, 40000, 500, 10000, (v) => String(v));
    const bIn = slider(side, '감쇠 b', 0, 400, 1, 10, (v) => String(v));
    const row = document.createElement('div'); row.className = 'row';
    row.innerHTML = '<button type="button" class="b" data-k="10000" data-b="10">b10의 "−10000 −10"</button><button type="button" class="b" data-k="10000" data-b="200">ζ = 1 (튀지 않음)</button>';
    side.append(row);
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), r = M.bounce(+kIn.value, +bIn.value);
      plot(ctx, W, H, { x0: 0, x1: 2.5, y0: 0, y1: 1.05, xlabel: '시간 (s)', ylabel: '공 중심 높이 (m)',
        hlines: [{ y: 0.1, color: css('--ghost'), label: '닿는 높이' }], series: [{ pts: r.pts, color: css('--sol-a') }] });
      const ref = +kIn.value === 10000 && +bIn.value === 10 ? '\nMuJoCo(b10)     : 가장 깊이 0.039 m, 튀는 높이 0.650 m' : '';
      out.innerHTML = `감쇠비 ζ        = ${r.zeta.toFixed(3)}\n반발 계수 e     = ${r.e.toFixed(3)}  (e² = ${(r.e * r.e).toFixed(3)})\n` +
        `<span class="hl">예상 튀는 높이  = ${r.predicted.toFixed(3)} m</span>\n위젯 계산       : 가장 깊이 ${r.deepest.toFixed(3)} m, 튀는 높이 ${r.rebound.toFixed(3)} m${ref}`;
    }
    row.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return;
      kIn.value = b.dataset.k; bIn.value = b.dataset.b;
      kIn.dispatchEvent(new Event('input')); bIn.dispatchEvent(new Event('input'));
    });
    [kIn, bIn].forEach((i) => i.addEventListener('input', draw));
    onResize(box, draw); draw();
  }

  /* ---------- 16차시: position actuator on a hanging pendulum (kp, dampratio) ---------- */
  function servo(el) {
    const { box, side } = shell(el, '진자 서보: kp와 dampratio', 'b15의 매달린 진자(0.5 m 막대 끝 1 kg)에 목표 각도를 주고 3초 동안 봅니다.',
      { note: '식: \\(I\\ddot\\theta = k_p(\\theta^{*}-\\theta) - k_v\\dot\\theta - 4.93\\sin\\theta\\), \\(k_v = 2\\zeta\\sqrt{k_p I}\\), \\(I \\approx 0.2515\\,\\mathrm{kg\\,m^2}\\). 중력 때문에 목표보다 덜 올라간 곳(평형점, 점선)에서 멈춥니다. kp가 클수록 처짐이 줄어듭니다. 슬라이드 37 표의 숫자는 kp 5, 20, 100의 결과입니다.' });
    const { ctx, fit } = canvasIn(box);
    const KPS = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000];
    const kpIn = slider(side, 'kp', 0, KPS.length - 1, 1, 2, (i) => String(KPS[i]));
    const zIn = slider(side, 'dampratio', 0, 2, 0.1, 0, (v) => v.toFixed(1));
    const tIn = slider(side, '목표', 10, 120, 5, 60, (v) => v + '°');
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), kp = KPS[+kpIn.value], target = +tIn.value, r = M.servo(kp, +zIn.value, target);
      plot(ctx, W, H, { x0: 0, x1: 3, y0: 0, y1: Math.max(125, r.max + 5), xlabel: '시간 (s)', ylabel: '관절 각도 (도)',
        hlines: [{ y: target, color: css('--ink-2') }, { y: r.eq, color: css('--bad'), dash: [2, 3] }],
        series: [{ pts: r.pts, color: css('--sol-a') }] });
      out.innerHTML = `kv = 2ζ√(kp·I) = ${r.kv.toFixed(3)}\n최대 각도      = ${r.max.toFixed(1)}°\n` +
        `<span class="hl">3초 뒤 각도    = ${r.end.toFixed(1)}°</span>\n평형점         = ${r.eq.toFixed(1)}° (처짐 ${(target - r.eq).toFixed(1)}°)`;
    }
    [kpIn, zIn, tIn].forEach((i) => i.addEventListener('input', draw));
    onResize(box, draw); draw();
  }

  /* ---------- 17차시: timestep explosion of a stiff spring ---------- */
  function timestep(el) {
    const { box, side } = shell(el, 'timestep 폭발 관찰기', '1 kg 공을 k = 10000 N/m 용수철에 달고 0.1 m 당겼다 놓습니다. 0.5초 동안의 걸음을 점으로 찍습니다.',
      { note: '한 걸음은 \\(\\begin{bmatrix}x\\\\v\\end{bmatrix}_{n+1} = \\begin{bmatrix}1-h^2\\omega^2 & h\\\\ -h\\omega^2 & 1\\end{bmatrix}\\begin{bmatrix}x\\\\v\\end{bmatrix}_n\\)입니다. \\(h\\omega < 2\\)이면 고윳값의 크기가 1이라 진폭이 \\(x_0/\\sqrt{1-(h\\omega)^2/4}\\) 안에 머물고, 넘으면 크기가 1보다 큰 고윳값 때문에 걸음마다 커집니다. \\(h\\omega = 2\\)이면 고윳값이 \\(-1\\) 하나로 겹쳐 진폭이 걸음마다 \\(2x_0\\)씩 늘어납니다. 여기서 \\(\\omega = 100\\)이라 경계는 h = 0.02 s이고, 0.02 s 그대로는 버티지 못합니다.' });
    const { ctx, fit } = canvasIn(box);
    const hIn = slider(side, '걸음 h (s)', 0.001, 0.025, 0.0005, 0.002, (v) => v.toFixed(4));
    const out = readout(side);
    const status = document.createElement('div'); status.className = 'status'; side.append(status);
    function draw() {
      const { W, H } = fit(), h = +hIn.value, r = M.spring(h);
      const lim = Math.max(0.12, Math.min(r.far, 1e9) * 1.08);
      plot(ctx, W, H, { x0: 0, x1: 0.52, y0: -lim, y1: lim, xlabel: '시간 (s)', ylabel: '위치 (m)', yfmt: (v) => (Math.abs(v) >= 1000 ? v.toExponential(0) : String(v)),
        series: [{ pts: r.pts, color: css('--sol-a'), width: 1.4, dots: r.pts.length > 300 ? 0 : 2.2 }] });
      out.innerHTML = `hω              = ${r.hw.toFixed(3)}\n가장 큰 |고윳값| = ${r.lam.toFixed(3)}${r.lamSigned !== null ? ` (고윳값 ${r.lamSigned.toFixed(3)})` : ''}\n` +
        `<span class="hl">0.5초 안 최대 |x| = ${fmt(r.far, 4)} m</span>\n식의 진폭 한계    = ${isFinite(r.bound) ? r.bound.toFixed(4) + ' m' : '없음 (폭발)'}`;
      status.className = 'status ' + (r.hw < 2 ? 'ok' : 'no');
      status.textContent = r.hw < 2 ? '안정: hω < 2' : '불안정: hω ≥ 2, 걸음마다 커집니다';
    }
    hIn.addEventListener('input', draw);
    onResize(box, draw); draw();
  }

  /* ---------- 18차시: the arm pushes the box (frames from b24) ---------- */
  const SNAP = [0.0, 0.4, 0.9, 1.2, 1.5, 2.5];
  const TILE = { xs: [30, 540, 1050], ys: [65, 488], w: 480, h: 360 };
  const PHASES = [
    [0, '팔이 오른쪽(+x)으로 뻗은 처음 자세입니다. 어깨 명령이 0°에서 시작해 2초 동안 100°까지 늘어납니다.'],
    [0.304, '팔이 상자에 처음 닿았습니다(0.304초). 이제 팔이 상자를 옆으로 밉니다.'],
    [0.9, '상자가 팔에 밀려 탁자 가장자리로 갑니다.'],
    [1.2, '상자가 탁자 끝을 넘어 떨어지기 시작합니다.'],
    [1.362, '상자가 바닥에 처음 닿았습니다(1.362초).'],
    [2.0, '어깨 명령이 100°에 도착했습니다. 상자는 바닥 (0.194, 0.461, 0.03)에 멈춥니다.'],
  ];
  function push(el) {
    const { box, side } = shell(el, '상자 밀기 장면 넘겨 보기', 'b24를 MuJoCo로 실행해 찍은 여섯 장면을 시간 막대로 넘겨 봅니다.',
      { shape: 'wide', note: '왼쪽 그림은 MuJoCo가 그린 실제 장면(b24의 snapshot_times 0.0, 0.4, 0.9, 1.2, 1.5, 2.5초)이고, 시간 막대 위치보다 앞선 가장 가까운 장면을 보여 줍니다. 어깨 명령은 b24 코드의 ctrl = 100° × (t / 2)입니다. 사건 시각은 검증된 실행 결과입니다.' });
    const { ctx, fit } = canvasIn(box);
    const img = new Image();
    img.src = 'img/arm_push_frames.png';
    const tIn = slider(side, '시간 (s)', 0, 2.5, 0.01, 0, (v) => v.toFixed(2));
    const row = document.createElement('div'); row.className = 'row';
    row.innerHTML = '<button type="button" class="b main">재생</button><span class="legend">사건: 0.304 s 첫 접촉 · 1.362 s 바닥 도착</span>';
    side.append(row);
    const out = readout(side);
    const tbl = document.createElement('div'); tbl.className = 'tbl';
    tbl.innerHTML = '<table><thead><tr><th>모드</th><th>팔이 상자에 닿음</th><th>상자가 바닥에 닿음</th><th>상자 최종 위치 (m)</th></tr></thead><tbody>' +
      '<tr><td>천천히 (2초에 걸쳐 명령)</td><td>0.304 s</td><td>1.362 s</td><td>(0.194, 0.461, 0.03)</td></tr>' +
      '<tr><td>한 번에 (처음부터 100°)</td><td>0.022 s</td><td>0.418 s</td><td>(−0.069, 1.571, 0.03)</td></tr></tbody></table>';
    side.append(tbl);
    let playing = null;
    function draw() {
      const { W, H } = fit(), t = +tIn.value;
      let k = 0; SNAP.forEach((s, i) => { if (t >= s - 1e-9) k = i; });
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = css('--paper'); ctx.fillRect(0, 0, W, H);
      const barH = 34, ih = H - barH - 6, iw = Math.min(W, ih * TILE.w / TILE.h), ix = (W - iw) / 2;
      if (img.complete && img.naturalWidth) {
        ctx.drawImage(img, TILE.xs[k % 3], TILE.ys[Math.floor(k / 3)], TILE.w, TILE.h, ix, 0, iw, iw * TILE.h / TILE.w);
      }
      ctx.font = '12px ' + css('--mono'); ctx.fillStyle = '#14202A'; ctx.textAlign = 'left'; ctx.textBaseline = 'top';
      ctx.fillText(`MuJoCo 장면 ${SNAP[k].toFixed(1)} s`, ix + 8, 6);
      // time bar with snapshot ticks and the two events
      const y = H - barH + 10, x0 = 12, x1 = W - 12, X = (s) => x0 + (x1 - x0) * s / 2.5;
      ctx.strokeStyle = css('--rule'); ctx.lineWidth = 4; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
      ctx.strokeStyle = css('--accent'); ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(X(t), y); ctx.stroke();
      ctx.lineWidth = 1;
      for (const s of SNAP) { ctx.fillStyle = css('--ink-2'); ctx.fillRect(X(s) - 0.5, y - 7, 1, 14); }
      for (const [s, c] of [[0.304, css('--sol-b')], [1.362, css('--bad')]]) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(X(s), y, 5, 0, 2 * Math.PI); ctx.fill(); }
      ctx.fillStyle = css('--ink'); ctx.beginPath(); ctx.arc(X(t), y, 6, 0, 2 * Math.PI); ctx.fill();
      ctx.fillStyle = css('--ink-2'); ctx.textAlign = 'center'; ctx.fillText('0 s', x0 + 8, y + 9); ctx.fillText('2.5 s', x1 - 14, y + 9);
      let phase = PHASES[0][1]; for (const [s, txt] of PHASES) if (t >= s) phase = txt;
      out.innerHTML = `<span class="hl">어깨 명령 = ${(100 * Math.min(t / 2, 1)).toFixed(0)}°</span>   팔꿈치 명령 = 0°\n${phase}`;
    }
    img.addEventListener('load', draw);
    const btn = row.querySelector('button');
    btn.addEventListener('click', () => {
      if (playing) { cancelAnimationFrame(playing); playing = null; btn.textContent = '재생'; return; }
      if (+tIn.value >= 2.5) tIn.value = 0;
      let last = performance.now();
      btn.textContent = '멈춤';
      const tick = (now) => {
        const nt = Math.min(2.5, +tIn.value + (now - last) / 1000); last = now;
        tIn.value = nt; tIn.dispatchEvent(new Event('input'));
        if (nt < 2.5) playing = requestAnimationFrame(tick); else { playing = null; btn.textContent = '재생'; }
      };
      playing = requestAnimationFrame(tick);
    });
    tIn.addEventListener('input', draw);
    onResize(box, draw); draw();
  }

  /* ---------- 15차시: box on a slope with friction ---------- */
  M.slope = function (deg, mu, t = 1) {
    const th = deg * Math.PI / 180, a = G * (Math.sin(th) - mu * Math.cos(th));
    return { tan: Math.tan(th), a: Math.max(0, a), d: a > 0 ? 0.5 * a * t * t : 0 };
  };
  const SLOPE_REF = { 0.1: 1.219, 0.2: 0.757, 0.3: 0.297, 0.35: 0.074, 0.37: 0.020, 0.4: 0.004, 0.6: 0.002 };
  function slope(el) {
    const { box, side } = shell(el, '비탈 위 상자', '경사각과 마찰 계수를 바꾸고 1초 동안 미끄러진 거리를 식으로 계산합니다.',
      { note: '\\(\\mu < \\tan\\theta\\)이면 \\(a = g(\\sin\\theta - \\mu\\cos\\theta)\\)로 미끄러지고 1초 뒤 거리는 \\(\\tfrac12 a t^2\\)입니다. 넘으면 식은 0이지만 MuJoCo의 기본 피라미드 마찰(pyramidal cone)은 조금씩 기어 내려갑니다(20°에서 μ 0.4 → 0.004 m). <code>cone="elliptic"</code>과 <code>impratio="10"</code>이면 0.0002 m로 줄어듭니다.' });
    const { ctx, fit } = canvasIn(box);
    const aIn = slider(side, '경사각 (도)', 5, 45, 1, 20, (v) => String(v));
    const mIn = slider(side, '마찰 계수 μ', 0, 1, 0.01, 0.1, (v) => v.toFixed(2));
    const out = readout(side);
    const status = document.createElement('div'); status.className = 'status'; side.append(status);
    function arrow(x, y, dx, dy, color, label) {
      ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + dx, y + dy); ctx.stroke();
      const L = Math.hypot(dx, dy); if (L < 2) return;
      const ux = dx / L, uy = dy / L;
      ctx.beginPath(); ctx.moveTo(x + dx, y + dy); ctx.lineTo(x + dx - 8 * ux - 4 * uy, y + dy - 8 * uy + 4 * ux); ctx.lineTo(x + dx - 8 * ux + 4 * uy, y + dy - 8 * uy - 4 * ux); ctx.fill();
      ctx.font = '12px ' + css('--body'); ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      ctx.fillText(label, x + dx + 6 * Math.sign(dx || 1), y + dy + (dy > 0 ? 10 : -8));
    }
    function draw() {
      const { W, H } = fit(), deg = +aIn.value, mu = +mIn.value, r = M.slope(deg, mu), th = deg * Math.PI / 180;
      ctx.clearRect(0, 0, W, H);
      const x0 = 30, y0 = H - 30, len = Math.min(W - 60, (H - 60) / Math.sin(th) * 0.95);
      const x1 = x0 + len * Math.cos(th), y1 = y0 - len * Math.sin(th);
      ctx.fillStyle = css('--grid'); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.lineTo(x1, y0); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = css('--ink-2'); ctx.lineWidth = 1.5; ctx.stroke();
      // box half way up, drawn in the slope frame
      const cx = x0 + 0.55 * len * Math.cos(th), cy = y0 - 0.55 * len * Math.sin(th), s = 34;
      ctx.save(); ctx.translate(cx, cy); ctx.rotate(-th);
      ctx.fillStyle = css('--accent-soft'); ctx.strokeStyle = css('--accent'); ctx.lineWidth = 1.5;
      ctx.fillRect(-s / 2, -s, s, s); ctx.strokeRect(-s / 2, -s, s, s); ctx.restore();
      const bx = cx - s / 2 * Math.sin(th), by = cy - s / 2 * Math.cos(th);     // box centre
      const k = Math.max(70, Math.min(W, H) * 0.42);                             // arrow length for a force of mg
      const down = Math.sin(th), fr = Math.min(mu * Math.cos(th), Math.sin(th));
      arrow(bx, by, -k * down * Math.cos(th), k * down * Math.sin(th), css('--sol-b'), 'mg sinθ');
      arrow(bx, by, k * fr * Math.cos(th), -k * fr * Math.sin(th), css('--good'), 'μN');
      arrow(bx, by, -k * Math.cos(th) * Math.sin(th), -k * Math.cos(th) * Math.cos(th), css('--sol-a'), 'N');
      ctx.fillStyle = css('--ink-2'); ctx.font = '12px ' + css('--mono'); ctx.textAlign = 'left'; ctx.textBaseline = 'bottom';
      ctx.fillText(deg + '°', x0 + 40, y0 - 4);
      const ref = deg === 20 && SLOPE_REF[mu] !== undefined ? `\nMuJoCo(b09, 20°)  = ${SLOPE_REF[mu].toFixed(3)} m` : '';
      out.innerHTML = `tan θ           = ${r.tan.toFixed(3)}\n가속도 a        = ${r.a.toFixed(3)} m/s²\n<span class="hl">1초 뒤 거리(식) = ${r.d.toFixed(3)} m</span>${ref}`;
      status.className = 'status ' + (mu < r.tan ? 'no' : 'ok');
      status.textContent = mu < r.tan ? '미끄러집니다: μ < tan θ' : '식으로는 멈춰 있습니다: μ ≥ tan θ';
    }
    [aIn, mIn].forEach((i) => i.addEventListener('input', draw));
    onResize(box, draw); draw();
  }

  /* ---------- 17차시: integrators with strong damping (b20) ---------- */
  // 1 kg ball held at u = 0.1 m by a position actuator (kp = 100, damping kv), no gravity. Returns {pts, end, blew}
  M.integrate = function (kind, kv, h, T = 2, kp = 100, u = 0.1) {
    let x = 0, v = 0, blew = null;
    const acc = (x, v) => kp * (u - x) - kv * v;
    const pts = [[0, 0]];
    for (let i = 0; i * h < T - 1e-12; i++) {
      const a = acc(x, v);
      if (!isFinite(a) || Math.abs(a) > 1e10) { blew = +(i * h).toFixed(4); break; }   // MuJoCo warns and resets
      if (kind === 'Euler') { v += h * a; x += h * v; }
      else if (kind === 'implicitfast') { v += h * a / (1 + h * kv); x += h * v; }
      else {                                               // RK4
        const k1x = v, k1v = a;
        const k2x = v + h / 2 * k1v, k2v = acc(x + h / 2 * k1x, v + h / 2 * k1v);
        const k3x = v + h / 2 * k2v, k3v = acc(x + h / 2 * k2x, v + h / 2 * k2v);
        const k4x = v + h * k3v, k4v = acc(x + h * k3x, v + h * k3v);
        x += h / 6 * (k1x + 2 * k2x + 2 * k3x + k4x); v += h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v);
      }
      pts.push([(i + 1) * h, x]);
    }
    return { pts, end: x, blew };
  };
  function integrator(el) {
    const { box, side } = shell(el, '적분기와 감쇠', 'b20의 장면: 1 kg 공을 position 액추에이터(kp = 100)로 0.1 m에 세웁니다. 세 적분기를 한꺼번에 비교합니다.',
      { note: '감쇠만 보면 한 걸음에 속도에 곱해지는 수가 Euler는 \\(1 - hk_v/m\\), implicitfast는 \\(1/(1 + hk_v/m)\\)입니다. \\(hk_v/m > 2\\)이면 Euler의 수가 −1보다 작아져 걸음마다 부호를 바꾸며 커집니다. RK4도 \\(hk_v/m \\approx 2.79\\)를 넘으면 폭발합니다. MuJoCo는 폭발하면 경고를 내고 처음 상태로 되돌리므로 b20은 0.0000 m를 찍습니다.' });
    const { ctx, fit } = canvasIn(box);
    const kvIn = slider(side, 'kv', 0, 400, 5, 300, (v) => String(v));
    const HS = [0.001, 0.002, 0.005, 0.01, 0.02];
    const hIn = slider(side, '걸음 h (s)', 0, HS.length - 1, 1, 3, (i) => String(HS[i]));
    const out = readout(side);
    const legend = document.createElement('div'); legend.className = 'legend'; side.append(legend);
    function draw() {
      const { W, H } = fit(), kv = +kvIn.value, h = HS[+hIn.value];
      const runs = [['Euler', css('--sol-b')], ['implicitfast', css('--sol-a')], ['RK4', css('--good')]].map(([k, c]) => ({ k, c, r: M.integrate(k, kv, h) }));
      const clip = (pts) => pts.filter(([, x]) => Math.abs(x) < 1).map(([t, x]) => [t, Math.max(-0.05, Math.min(0.2, x))]);
      plot(ctx, W, H, { x0: 0, x1: 2, y0: -0.05, y1: 0.2, xlabel: '시간 (s)', ylabel: '위치 (m)', hlines: [{ y: 0.1, color: css('--ink-2') }],
        series: runs.map(({ c, r }) => ({ pts: clip(r.pts), color: c, width: 2 })) });
      legend.innerHTML = runs.map(({ k, c }) => `<span><i style="background:${c}"></i>${k}</span>`).join('');
      out.innerHTML = `h·kv/m = ${(h * kv).toFixed(2)}\n` + runs.map(({ k, r }) =>
        `${(k + '            ').slice(0, 12)}: ${r.blew !== null ? `<span class="bad">폭발 (${r.blew.toFixed(2)} s)</span>` : `2초 뒤 ${r.end.toFixed(4)} m`}`).join('\n');
    }
    [kvIn, hIn].forEach((i) => i.addEventListener('input', draw));
    onResize(box, draw); draw();
  }

  const REGISTRY = { fall: fall, bounce: bounce, servo: servo, timestep: timestep, push: push, slope: slope, integrator: integrator };
  window.initWidgets = function () {
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (make) make(el);
    });
    // formulas in the widget notes may be added after MathJax's first pass: typeset them once MathJax is ready
    let tries = 0;
    const typeset = () => {
      if (window.MathJax && MathJax.startup && MathJax.startup.promise && MathJax.typesetPromise) {
        MathJax.startup.promise.then(() => MathJax.typesetPromise([...document.querySelectorAll('.widget .w-note')])).catch(() => {});
      } else if (++tries < 50) setTimeout(typeset, 200);
    };
    typeset();
  };
})();
