/* Interactive widgets for the chapter-5 page (book chapter 5 "ROS 2 basics"). Each widget is a function(el) in REGISTRY.
   No widget runs ROS 2. Each one replays a small model from the notes' widget section, ported from the English code in
   R/en/05-ros2-basics: b01_one_program.py, extra/extra_calcs.py (executor_sim, queue_leftover, connects, p_control_error),
   pointbot.py with move_server.py, b16_sim_time.py, log_node.py and the three point-robot nodes.
   test_widgets.js checks the models against the verified numbers in notes.md and en/05-ros2-basics/outputs. */
(function () {
  'use strict';
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const alpha = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; };
  const pyFloat = (v) => (Number.isInteger(v) ? v.toFixed(1) : String(v));            // repr() of a Python float
  const pyList = (a) => '[' + a.map((s) => (typeof s === 'string' ? `'${s}'` : pyFloat(s))).join(', ') + ']';
  const sci = (v) => {                                                                // Python's f"{v:+.2e}"
    const [m, e] = v.toExponential(2).split('e');
    return (v >= 0 ? '+' : '') + m + 'e' + (e[0] === '-' ? '-' : '+') + e.replace(/^[+-]/, '').padStart(2, '0');
  };
  const dist = (a, b) => { const dx = a[0] - b[0], dy = a[1] - b[1]; return Math.sqrt(dx * dx + dy * dy); };   // np.linalg.norm(a - b)

  /* ---------- pure models (exported for the tests) ---------- */
  const MAX_SPEED = 0.5;
  // pointbot.move without slip: limit the speed (keep the direction), then go one period
  function move(p, v, period) {
    const mag = Math.sqrt(v[0] * v[0] + v[1] * v[1]);
    const lv = mag > MAX_SPEED ? [v[0] * (MAX_SPEED / mag), v[1] * (MAX_SPEED / mag)] : v;
    return [p[0] + lv[0] * period, p[1] + lv[1] * period];
  }
  const f32view = new DataView(new ArrayBuffer(8));
  const M = {
    move,
    // b01_one_program.py: the clock adds the camera time of each photo; photo number `bad` raises an error
    oneLoop(cam, bad) {
      let t = 0;
      const times = [];
      for (let photo = 1; photo < 100; photo++) {
        t += cam;
        if (photo === bad) break;
        times.push(Math.round(t * 100) / 100);
      }
      const gaps = times.slice(1).map((b, i) => Math.round((b - times[i]) * 100) / 100);
      return { stop: t, times, gaps };
    },
    // extra_calcs.float32_round_trip: Math.fround rounds to the nearest float32 like np.float32
    f32(v) {
      const f = Math.fround(v);
      f32view.setFloat32(0, v);
      const u32 = f32view.getUint32(0), bits = u32.toString(2).padStart(32, '0');
      f32view.setFloat64(0, v);
      const bits64 = f32view.getUint32(0).toString(2).padStart(32, '0') + f32view.getUint32(4).toString(2).padStart(32, '0');
      const exp = parseInt(bits.slice(1, 9), 2) - 127;
      return { f, err: f - v, u32, bits, bits64, exp, spacing: Math.pow(2, exp - 23) };
    },
    fromBits(u) { f32view.setUint32(0, u); return f32view.getFloat32(0); },
    // extra_calcs.connects (per policy) and queue_leftover; b12 for the late subscriber
    qos(o) {
      const relOk = o.pubRel === 'RELIABLE' || o.subRel === 'BEST_EFFORT';
      const durOk = o.pubDur === 'TRANSIENT_LOCAL' || o.subDur === 'VOLATILE';
      const sent = Array.from({ length: o.n }, (_, i) => (o.late ? `map v${i + 1}` : String(i)));
      const last = sent.slice(Math.max(0, o.n - o.depth)), connected = relOk && durOk;
      // burst: what the subscriber's queue holds; late: what the publisher holds for subscribers that join later
      const kept = o.late ? (o.pubDur === 'TRANSIENT_LOCAL' ? last : []) : (connected ? last : []);
      const received = !connected ? [] : (o.late ? (o.subDur === 'TRANSIENT_LOCAL' ? kept : []) : kept);
      return { relOk, durOk, connected, sent, kept, received };
    },
    // extra_calcs.executor_sim: 1 ms ticks, who holds the thread
    executor(threads, split, camProcess = 0.2, duration = 2.0, motorPeriod = 0.01, camPeriod = 0.5, tick = 0.001) {
      let nextMotor = motorPeriod, nextCam = camPeriod, camEnd = -1.0;
      const motor = [], cams = [];
      for (let i = 0; i <= Math.trunc(duration / tick); i++) {
        const t = Math.round(i * tick * 1e6) / 1e6;
        let camRunning = t < camEnd;
        if (t >= nextCam && !camRunning) {
          camEnd = t + camProcess;
          cams.push([t, camEnd]);
          nextCam += camPeriod;
          camRunning = true;
        }
        const blocked = camRunning && (threads === 1 || !split);
        if (t >= nextMotor && !blocked) {
          motor.push(t);
          while (nextMotor <= t) nextMotor += motorPeriod;
        }
      }
      let gap = 0, at = 0;
      for (let i = 1; i < motor.length; i++) if (motor[i] - motor[i - 1] > gap) { gap = motor[i] - motor[i - 1]; at = motor[i - 1]; }
      return { motor, cams, gap, at };
    },
    // move_server.py (class version): check_goal, then execute with pointbot.move; the server keeps its position.
    // The cancel is taken at the first step after the client has received `cancelAfter` feedback messages.
    action(pos, goal, tol = 0.01, cancelAfter = 0) {
      const d0 = dist(goal, pos);
      if (d0 > 5.0) return { accepted: false, d0, pos };
      let p = pos.slice(), remaining = d0, state = '', step;
      const fb = [], trace = [[0, d0]];
      for (step = 1; step <= 100; step++) {
        if (cancelAfter && fb.length >= cancelAfter) { state = 'canceled'; remaining = dist(goal, p); break; }
        p = move(p, [1.5 * (goal[0] - p[0]), 1.5 * (goal[1] - p[1])], 0.1);
        remaining = dist(goal, p);
        trace.push([step * 0.1, remaining]);
        if (step % 10 === 0) fb.push([step / 10, remaining]);
        if (remaining < tol) break;
      }
      if (!state) state = remaining < tol ? 'succeeded' : 'aborted';
      return { accepted: true, d0, pos: p, fb, trace, state, remaining, steps: Math.min(step, 100) };
    },
    // b16_sim_time.py: /clock in 0.1 s steps (integer nanoseconds), a 1 s timer on simulation time
    simTime(n) {
      const fires = [];
      for (let k = 1; k <= n; k++) if (k % 10 === 0) fires.push((k * 100000000) / 1e9);
      return { fires, end: (n * 100000000) / 1e9 };
    },
    // extra_calcs.p_control_error; with `limit`, the step is clipped to MAX_SPEED * T as in pointbot.move
    pControl(K, T, e0 = 1, n = 20, limit = false) {
      const out = [e0];
      for (let k = 0; k < n; k++) {
        const e = out[k], v = K * e;
        out.push(limit ? e - Math.max(-MAX_SPEED, Math.min(MAX_SPEED, v)) * T : e * (1 - K * T));
      }
      return out;
    },
    // extra_calcs.p_control_character, in Korean (English label from the script in brackets)
    character(K, T) {
      const kt = K * T;
      if (kt <= 0) return ['움직이지 않음', 'does not move'];
      if (kt < 1) return ['차분히 수렴', 'converges calmly'];
      if (kt === 1) return ['한 걸음에 도착', 'arrives in one step'];
      if (kt < 2) return ['넘치며 수렴', 'converges with overshoot'];
      if (kt === 2) return ['같은 크기로 계속 흔들림', 'oscillates at a constant amplitude'];
      return ['발산', 'diverges'];
    },
    // spread of the error around the goal from measurement noise sigma (notes 5.11): K T sigma / sqrt(1 - r^2)
    noiseSpread(K, T, sigma) { const r = 1 - K * T; return Math.abs(r) < 1 ? (K * T * sigma) / Math.sqrt(1 - r * r) : Infinity; },
    // simulator_node / sensor_node / judge_node in lockstep, noise 0 and slip 0; dup: the timer announces step 0 twice
    lockstepEvents(steps = 4, dup = false) {
      const goal = [2, 1], ev = [];
      let p = [0, 0];
      const cmdFor = (q) => [1.5 * (goal[0] - q[0]), 1.5 * (goal[1] - q[1])];
      for (let k = 0; k < steps; k++) {
        const s = Math.round(k * 0.1 * 1e9), extra = dup && k === 0;
        ev.push({ type: 'true', stamp: s, xy: p, note: k === 0 ? 'timer' : '' });
        if (extra) ev.push({ type: 'true', stamp: s, xy: p, note: 'again' });
        ev.push({ type: 'measured', stamp: s, xy: p });
        if (extra) ev.push({ type: 'measured', stamp: s, xy: p, note: 'again' });
        const v = cmdFor(p);
        ev.push({ type: 'cmd', stamp: s, v });
        p = move(p, v, 0.1);
        ev.push({ type: 'step', stamp: s, now: s, xy: p, next: Math.round((k + 1) * 0.1 * 1e9) });
        if (extra) { ev.push({ type: 'cmd', stamp: s, v, note: 'again' }); ev.push({ type: 'drop', stamp: s, now: Math.round(0.1 * 1e9) }); }
      }
      return ev;
    },
    // log_node.py: 20 readings every 0.2 s; the warning is throttled; level filters per logger
    logLines(level, throttle) {
      const rank = { DEBUG: 10, INFO: 20, WARN: 30, ERROR: 40 }, min = rank[level], wait = Math.round(throttle * 1000);
      const lines = [], events = [];
      let lastWarn = null, warnCalls = 0;
      for (let k = 0; k < 20; k++) {
        const ms = 200 * (k + 1), v = Math.round((12.6 - 0.08 * k) * 100) / 100;
        if (k === 0 && min <= 20) lines.push(['INFO', 'Battery monitoring started']);
        if (min <= 10) lines.push(['DEBUG', `reading ${k}: ${v.toFixed(2)}V`]);
        let kind = 'DEBUG', shown = min <= 10;
        if (v < 11.2) {
          kind = 'ERROR'; shown = min <= 40;
          if (shown) lines.push(['ERROR', `${v.toFixed(2)}V, shutting off soon. Must stop at once`]);
        } else if (v < 11.8) {
          kind = 'WARN'; warnCalls++;
          shown = min <= 30 && (lastWarn === null || ms - lastWarn >= wait);
          if (shown) { lines.push(['WARN', `${v.toFixed(2)}V, needs charging`]); lastWarn = ms; }
        }
        events.push({ t: ms / 1000, v, kind, shown });
      }
      return { lines, events, warnCalls };
    },
  };
  window.Ch5Models = M;

  /* ---------- drawing helpers ---------- */
  function canvasIn(box) {
    const cv = document.createElement('canvas');
    cv.setAttribute('aria-hidden', 'true');                 // the readout next to it says the same in text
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
  /* series: [{pts, color, width, dots, line, dash, hollow}], hlines: [{y, color, dash, label}] */
  function plot(ctx, W, H, o) {
    const L = 50, R = 10, T = 12, B = 34;
    ctx.clearRect(0, 0, W, H);
    const ink2 = css('--ink-2'), grid = css('--grid'), rule = css('--rule');
    const X = (x) => L + (x - o.x0) / (o.x1 - o.x0) * (W - L - R);
    const Y = (y) => T + (o.y1 - y) / (o.y1 - o.y0) * (H - T - B);
    ctx.font = '11px ' + css('--mono');
    ctx.lineWidth = 1;
    for (const ty of niceTicks(o.y0, o.y1, o.yticks || 5)) {
      ctx.strokeStyle = grid; ctx.beginPath(); ctx.moveTo(L, Y(ty)); ctx.lineTo(W - R, Y(ty)); ctx.stroke();
      ctx.fillStyle = ink2; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
      ctx.fillText(o.yfmt ? o.yfmt(ty) : String(ty), L - 6, Y(ty));
    }
    for (const tx of niceTicks(o.x0, o.x1, o.xticks || 5)) {
      ctx.strokeStyle = grid; ctx.beginPath(); ctx.moveTo(X(tx), T); ctx.lineTo(X(tx), H - B); ctx.stroke();
      ctx.fillStyle = ink2; ctx.textAlign = 'center'; ctx.textBaseline = 'top';
      ctx.fillText(String(tx), X(tx), H - B + 5);
    }
    ctx.strokeStyle = rule; ctx.strokeRect(L, T, W - L - R, H - T - B);
    ctx.fillStyle = ink2; ctx.textAlign = 'center'; ctx.textBaseline = 'bottom';
    ctx.font = '11px ' + css('--body');
    ctx.fillText(o.xlabel || '', L + (W - L - R) / 2, H - 1);
    ctx.save(); ctx.translate(11, T + (H - T - B) / 2); ctx.rotate(-Math.PI / 2); ctx.textBaseline = 'middle'; ctx.fillText(o.ylabel || '', 0, 0); ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.rect(L, T, W - L - R, H - T - B); ctx.clip();
    for (const hl of o.hlines || []) {
      ctx.strokeStyle = hl.color; ctx.lineWidth = 1.2; ctx.setLineDash(hl.dash || [5, 4]);
      ctx.beginPath(); ctx.moveTo(L, Y(hl.y)); ctx.lineTo(W - R, Y(hl.y)); ctx.stroke(); ctx.setLineDash([]);
      if (hl.label) {
        ctx.fillStyle = hl.color; ctx.font = '11px ' + css('--body'); ctx.textAlign = hl.left ? 'left' : 'right'; ctx.textBaseline = 'bottom';
        ctx.fillText(hl.label, hl.left ? L + 4 : W - R - 4, Y(hl.y) - 2);
      }
    }
    for (const s of o.series) {
      ctx.strokeStyle = s.color; ctx.fillStyle = s.color; ctx.lineWidth = s.width || 2; ctx.setLineDash(s.dash || []);
      if (s.line !== false && s.pts.length) { ctx.beginPath(); s.pts.forEach(([x, y], i) => (i ? ctx.lineTo(X(x), Y(y)) : ctx.moveTo(X(x), Y(y)))); ctx.stroke(); }
      ctx.setLineDash([]);
      if (s.dots) for (const [x, y] of s.pts) { ctx.beginPath(); ctx.arc(X(x), Y(y), s.dots, 0, 2 * Math.PI); if (s.hollow) { ctx.lineWidth = 1.4; ctx.stroke(); } else ctx.fill(); }
    }
    ctx.restore();
    return { X, Y, L, R, T, B };
  }
  /* time axis with labelled rows (lanes); returns X(t) and the centre Y(i) of row i */
  function timeline(ctx, W, H, o) {
    const L = o.left || 82, R = 12, T = 6, B = 32;
    ctx.clearRect(0, 0, W, H);
    const X = (t) => L + (t - o.t0) / (o.t1 - o.t0) * (W - L - R);
    const rowH = (H - T - B) / o.rows.length, Y = (i) => T + rowH * (i + 0.5);
    ctx.lineWidth = 1; ctx.font = '11px ' + css('--mono');
    for (const tx of niceTicks(o.t0, o.t1, o.ticks || 6)) {
      ctx.strokeStyle = css('--grid'); ctx.beginPath(); ctx.moveTo(X(tx), T); ctx.lineTo(X(tx), H - B); ctx.stroke();
      ctx.fillStyle = css('--ink-2'); ctx.textAlign = 'center'; ctx.textBaseline = 'top'; ctx.fillText(String(tx), X(tx), H - B + 5);
    }
    ctx.font = '11px ' + css('--body'); ctx.textBaseline = 'bottom';
    ctx.fillText(o.xlabel || '시간 (s)', L + (W - L - R) / 2, H - 1);
    ctx.font = '12px ' + css('--body'); ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
    o.rows.forEach((lab, i) => {
      ctx.fillStyle = css('--ink'); ctx.fillText(lab, L - 8, Y(i));
      ctx.strokeStyle = css('--rule'); ctx.beginPath(); ctx.moveTo(L, Y(i)); ctx.lineTo(W - R, Y(i)); ctx.stroke();
    });
    return { X, Y, rowH, L, R, T, B };
  }
  function arrow(ctx, x0, y0, x1, y1, color, width = 1.5, dash) {
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = width; ctx.setLineDash(dash || []);
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); ctx.setLineDash([]);
    const a = Math.atan2(y1 - y0, x1 - x0), s = 4 + 2 * width;
    ctx.beginPath(); ctx.moveTo(x1, y1);
    ctx.lineTo(x1 - s * Math.cos(a - 0.42), y1 - s * Math.sin(a - 0.42));
    ctx.lineTo(x1 - s * Math.cos(a + 0.42), y1 - s * Math.sin(a + 0.42));
    ctx.closePath(); ctx.fill();
  }
  function cross(ctx, x, y, s, color) {
    ctx.strokeStyle = color; ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.moveTo(x - s, y - s); ctx.lineTo(x + s, y + s); ctx.moveTo(x + s, y - s); ctx.lineTo(x - s, y + s); ctx.stroke();
  }
  function rbox(ctx, x, y, w, h, fill, stroke, lw = 1.2) {
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(x, y, w, h, 6); else ctx.rect(x, y, w, h);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }
  }
  function label(ctx, text, x, y, o = {}) {
    ctx.font = `${o.weight || ''} ${o.size || 11}px ${o.mono ? css('--mono') : css('--body')}`.trim();
    ctx.fillStyle = o.color || css('--ink'); ctx.textAlign = o.align || 'center'; ctx.textBaseline = o.base || 'middle';
    ctx.fillText(text, x, y);
  }
  function shell(el, title, sub, opts = {}) {
    el.innerHTML = `<div class="w-head"><b>${title}</b><span>${sub}</span></div>
      <div class="w-grid${opts.stack ? ' stack' : ''}"><div class="w-canvas ${opts.shape || 'wide'}"></div><div class="w-side"></div></div>
      ${opts.note ? `<p class="w-note">${opts.note}</p>` : ''}`;
    return { box: el.querySelector('.w-canvas'), side: el.querySelector('.w-side') };
  }
  let uid = 0;
  function slider(side, text, min, max, step, value, show) {
    const id = 'w' + (++uid);
    const row = document.createElement('div');
    row.className = 'ctl';
    row.innerHTML = `<label for="${id}">${text}</label><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${value}"><output for="${id}"></output>`;
    side.append(row);
    const input = row.querySelector('input'), out = row.querySelector('output');
    const sync = () => { out.textContent = show(+input.value); };
    input.addEventListener('input', sync);
    sync();
    return input;
  }
  function row(side) { const r = document.createElement('div'); r.className = 'row'; side.append(r); return r; }
  /* <label>text <select></label> appended to a row; options: [[value, text]] */
  function pick(r, text, options, value) {
    const lab = document.createElement('label');
    lab.innerHTML = `${text} <select id="w${++uid}">${options.map(([v, t]) => `<option value="${v}"${String(v) === String(value) ? ' selected' : ''}>${t}</option>`).join('')}</select>`;
    r.append(lab);
    return lab.querySelector('select');
  }
  function check(r, text, on) {
    const lab = document.createElement('label');
    lab.innerHTML = `<input type="checkbox" id="w${++uid}"${on ? ' checked' : ''}> ${text}`;
    r.append(lab);
    return lab.querySelector('input');
  }
  // <label>text <input type="number"></label> with a stable id (form values survive a republish)
  function numberIn(r, text, value, step) {
    const lab = document.createElement('label');
    lab.innerHTML = `${text} <input type="number" id="w${++uid}" step="${step}" value="${value}" inputmode="decimal">`;
    r.append(lab);
    return lab.querySelector('input');
  }
  function buttons(side, list) {                       // list: [[text, key, main]]
    const r = row(side);
    r.innerHTML = list.map(([t, key, main]) => `<button type="button" class="b${main ? ' main' : ''}" data-k="${key}">${t}</button>`).join('');
    return r;
  }
  function readout(side) { const d = document.createElement('div'); d.className = 'readout'; d.setAttribute('aria-live', 'polite'); side.append(d); return d; }
  function onResize(box, draw) {
    if (window.ResizeObserver) new ResizeObserver(() => draw()).observe(box);
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', draw);
    new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  }
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

  /* ---------- 19차시: one loop against two nodes (b01_one_program.py) ---------- */
  function loop(el) {
    const { box, side } = shell(el, '한 고리와 두 노드', '사진 처리와 모터 명령을 한 고리에 넣은 b01과, 두 노드로 나눈 경우를 같은 시간선에 놓습니다.',
      { shape: 'strip', stack: true,
        note: '맨 위 줄은 b01과 같은 계산입니다. 명령은 사진 처리가 끝나야 나가므로 \\(T_{\\text{명령}} = T_{\\text{카메라}}\\)이고, 깨진 사진 하나가 고리 전체를 멈춥니다(빨간 X). 아래 두 줄은 슬라이드 7, 8의 설명대로 노드를 나눈 모습을 그린 것이고 측정값이 아닙니다. 모터 노드는 자기 주기 0.01초로 돌고, 카메라 노드가 꺼져도 명령을 계속 보냅니다.' });
    const { ctx, fit } = canvasIn(box);
    const camIn = slider(side, '사진 처리', 1, 10, 1, 5, (i) => (i / 100).toFixed(2) + ' s');
    const badIn = slider(side, '깨진 사진', 1, 8, 1, 4, (v) => v + '번째');
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), cam = +camIn.value / 100, bad = +badIn.value, r = M.oneLoop(cam, bad);
      const t1 = Math.max(0.25, Math.ceil((r.stop + 0.05) * 20 - 1e-9) / 20);
      const g = timeline(ctx, W, H, { t0: 0, t1, rows: ['한 고리', '카메라 노드', '모터 노드'] });
      const h = Math.min(16, g.rowH * 0.34);
      const photos = (rowIdx) => {
        for (let i = 1; i <= bad; i++) {
          const x0 = g.X((i - 1) * cam), x1 = g.X(i * cam);
          ctx.fillStyle = i === bad ? alpha(css('--bad'), 0.3) : alpha(css('--sol-a'), i % 2 ? 0.3 : 0.16);
          ctx.fillRect(x0, g.Y(rowIdx) - h, x1 - x0, 2 * h);
        }
        const xs = g.X(r.stop);
        ctx.fillStyle = alpha(css('--ghost'), 0.28); ctx.fillRect(xs, g.Y(rowIdx) - h, g.X(t1) - xs, 2 * h);
        cross(ctx, xs, g.Y(rowIdx), 6, css('--bad'));
      };
      photos(0); photos(1);
      const tick = (x, y, len, color, w) => { ctx.strokeStyle = color; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x, y - len); ctx.lineTo(x, y + len); ctx.stroke(); };
      for (const t of r.times) tick(g.X(t), g.Y(0), h + 5, css('--good'), 2.5);
      for (let k = 1; k * 0.01 <= t1 + 1e-9; k++) tick(g.X(k * 0.01), g.Y(2), h, css('--good'), 1.4);
      const hz = (1 / cam).toFixed(Number.isInteger(+(1 / cam).toFixed(6)) ? 0 : 1);
      out.innerHTML = `<span class="hl">한 고리 (b01과 같은 계산)</span>\n` +
        `${r.stop.toFixed(2)} s: photo ${bad} is corrupted -> the whole program stopped\n` +
        `Times motor commands were sent: ${pyList(r.times)}\n` +
        `Gaps between commands: ${pyList(r.gaps)} (the required gap is 0.01 s)\n` +
        `명령 ${hz} Hz. 모터에 필요한 것은 100 Hz\n\n` +
        `<span class="hl">두 노드로 나누면</span>\n모터 노드는 0.01 s마다 명령을 보내고, ${r.stop.toFixed(2)} s에 카메라 노드가 꺼져도 계속 보냅니다.`;
    }
    [camIn, badIn].forEach((i) => i.addEventListener('input', draw));
    onResize(box, draw); draw();
  }

  /* ---------- 20차시: Float32 rounding ---------- */
  function float32(el) {
    const { box, side } = shell(el, 'Float32 반올림', 'std_msgs/Float32로 보낸 값이 받는 쪽에서 어떤 수가 되는지 계산합니다. ros2 topic echo가 찍는 값과 같습니다.',
      { shape: 'short', note: '그림은 입력값 근처의 float32 눈금입니다. 입력값(주황)은 가장 가까운 눈금(파랑)으로 반올림됩니다. 지수가 \\(e\\)인 구간의 눈금 간격은 \\(\\Delta = 2^{e-23}\\)이고 최대 오차는 \\(\\Delta/2\\)입니다. 계산은 자바스크립트의 Math.fround로 하며 extra_calcs.py의 np.float32와 같은 값을 냅니다.' });
    const { ctx, fit } = canvasIn(box);
    const inp = numberIn(row(side), '보낼 값', '12.4', 'any');
    const pre = buttons(side, [['12.4', '12.4'], ['12.1', '12.1'], ['12.0', '12'], ['12.5', '12.5'], ['0.1', '0.1']]);
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), v = parseFloat(inp.value);
      ctx.clearRect(0, 0, W, H);
      if (!isFinite(v) || v === 0 || Math.abs(v) < 1.1754943508222875e-38 || Math.abs(v) >= 3.4028234663852886e38) {
        out.textContent = '0이 아니고 크기가 1.2e-38보다 크고 3.4e38보다 작은 수를 넣어 주세요.'; return;
      }
      const r = M.f32(v), sgn = v < 0 ? -1 : 1, base = r.u32 & 0x7fffffff;
      const ticks = [-3, -2, -1, 0, 1, 2, 3].map((j) => sgn * M.fromBits(base + j)).sort((a, b) => a - b);
      const lo = ticks[0] - (ticks[1] - ticks[0]) * 0.6, hi = ticks[6] + (ticks[6] - ticks[5]) * 0.6;
      const L = 16, R = 16, X = (x) => L + (x - lo) / (hi - lo) * (W - L - R), y = H * 0.5;
      ctx.strokeStyle = css('--rule'); ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(L, y); ctx.lineTo(W - R, y); ctx.stroke();
      for (const t of ticks) {
        const on = t === r.f;
        ctx.strokeStyle = on ? css('--sol-a') : css('--ink-2'); ctx.lineWidth = on ? 2.5 : 1.2;
        ctx.beginPath(); ctx.moveTo(X(t), y - (on ? 16 : 9)); ctx.lineTo(X(t), y + (on ? 16 : 9)); ctx.stroke();
      }
      // Delta bracket between the chosen tick and its upper neighbour
      const i0 = ticks.indexOf(r.f), up = ticks[Math.min(6, i0 + 1)], yb = y + 28;
      ctx.strokeStyle = css('--ink-2'); ctx.lineWidth = 1; ctx.beginPath();
      ctx.moveTo(X(r.f), yb - 5); ctx.lineTo(X(r.f), yb); ctx.lineTo(X(up), yb); ctx.lineTo(X(up), yb - 5); ctx.stroke();
      label(ctx, 'Δ', (X(r.f) + X(up)) / 2, yb + 10, { color: css('--ink-2'), size: 12 });
      ctx.fillStyle = css('--sol-b'); ctx.beginPath(); ctx.arc(X(v), y, 5.5, 0, 2 * Math.PI); ctx.fill();
      if (v !== r.f) arrow(ctx, X(v), y - 22, X(r.f) + (X(v) > X(r.f) ? 3 : -3), y - 22, css('--sol-a'), 1.4);
      label(ctx, 'float32 값', X(r.f), y - 36, { color: css('--sol-a'), size: 11 });
      label(ctx, '입력', X(v), y + 56, { color: css('--sol-b'), size: 11 });
      const cut = r.bits64.slice(12 + 23), dir = r.f < v ? '아래 눈금으로 (내림)' : r.f > v ? '위 눈금으로 (올림)' : '그대로 (잘린 비트가 모두 0)';
      out.innerHTML = `입력 (float64)    ${esc(pyFloat(v))}\n` +
        `<span class="hl">Float32 왕복 값   ${esc(pyFloat(r.f))}</span>\n` +
        `오차              ${sci(r.err)}, ${dir}\n` +
        `지수 e = ${r.exp}, 눈금 간격 Δ = 2^${r.exp - 23} ≈ ${sci(r.spacing).slice(1)}\n` +
        `최대 오차 Δ/2 ≈ ${sci(r.spacing / 2).slice(1)}\n\n` +
        `부호 | 지수 8비트 | 가수 23비트\n${r.bits[0]} | ${r.bits.slice(1, 9)} | <span class="a">${r.bits.slice(9)}</span>\n` +
        `float64 가수 52비트 = 앞 23비트 | 잘린 29비트\n${r.bits64.slice(12, 35)} | <span class="b2">${cut}</span>`;
    }
    inp.addEventListener('input', draw);
    pre.addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; inp.value = b.dataset.k; draw(); });
    onResize(box, draw); draw();
  }

  /* ---------- 21차시: QoS between one publisher and one subscriber (b11, b12) ---------- */
  function qos(el) {
    const { box, side } = shell(el, 'QoS 짝짓기와 우편함', '발행자와 구독자의 신뢰성, 지속성, 깊이를 골라 연결되는지와 무엇을 받는지 봅니다.',
      { shape: 'short', note: '연결 규칙은 정책마다 발행의 약속 ≥ 구독의 요구입니다(BEST_EFFORT < RELIABLE, VOLATILE < TRANSIENT_LOCAL). 깊이 \\(N\\)인 큐에 \\(n\\)개를 몰아 넣으면 마지막 \\(\\min(N, n)\\)개가 남습니다. 늦게 온 구독자는 발행자와 구독자가 모두 TRANSIENT_LOCAL일 때만 발행자가 들고 있던 마지막 깊이만큼을 받습니다. 계산은 extra_calcs.py의 connects, queue_leftover와 b12의 두 실험을 따릅니다.' });
    const { ctx, fit } = canvasIn(box);
    const rel = [['RELIABLE', 'RELIABLE'], ['BEST_EFFORT', 'BEST_EFFORT']], dur = [['VOLATILE', 'VOLATILE'], ['TRANSIENT_LOCAL', 'TRANSIENT_LOCAL']];
    const r1 = row(side), pubRel = pick(r1, '발행 신뢰성', rel, 'RELIABLE'), subRel = pick(r1, '구독 신뢰성', rel, 'RELIABLE');
    const r2 = row(side), pubDur = pick(r2, '발행 지속성', dur, 'VOLATILE'), subDur = pick(r2, '구독 지속성', dur, 'VOLATILE');
    const depthIn = slider(side, '깊이 N', 1, 10, 1, 3, (v) => String(v));
    const nIn = slider(side, '보낸 수 n', 1, 12, 1, 10, (v) => String(v));
    const r3 = row(side), mode = pick(r3, '상황', [['burst', '바쁠 때 몰아 보냄 (b12 앞)'], ['late', '구독자가 늦게 옴 (b12 뒤)']], 'burst');
    const pre = buttons(side, [['b11 넷째 줄', 'b11'], ['b12 깊이 3', 'b12a'], ['b12 지도', 'b12b'], ['센서 구독', 'sensor']]);
    const out = readout(side);
    const PRESETS = {
      b11: ['BEST_EFFORT', 'RELIABLE', 'VOLATILE', 'VOLATILE', 10, 5, 'burst'],
      b12a: ['RELIABLE', 'RELIABLE', 'VOLATILE', 'VOLATILE', 3, 10, 'burst'],
      b12b: ['RELIABLE', 'RELIABLE', 'TRANSIENT_LOCAL', 'TRANSIENT_LOCAL', 1, 2, 'late'],
      sensor: ['BEST_EFFORT', 'BEST_EFFORT', 'VOLATILE', 'VOLATILE', 5, 10, 'burst'],
    };
    function draw() {
      const { W, H } = fit();
      const o = { pubRel: pubRel.value, subRel: subRel.value, pubDur: pubDur.value, subDur: subDur.value, depth: +depthIn.value, n: +nIn.value, late: mode.value === 'late' };
      const r = M.qos(o);
      ctx.clearRect(0, 0, W, H);
      const bw = Math.min(160, W * 0.38), bh = 56, y0 = 10;
      const node = (x, name, a, b, faint) => {
        rbox(ctx, x, y0, bw, bh, css('--sheet'), faint ? css('--ghost') : css('--ink-2'));
        label(ctx, name, x + bw / 2, y0 + 13, { weight: 600, size: 12 });
        label(ctx, a, x + bw / 2, y0 + 30, { mono: true, size: 10.5, color: css('--ink-2') });
        label(ctx, b, x + bw / 2, y0 + 44, { mono: true, size: 10.5, color: css('--ink-2') });
      };
      node(8, '발행자', o.pubRel, o.pubDur);
      node(W - 8 - bw, o.late ? '구독자 (늦게 옴)' : '구독자', o.subRel, o.subDur, o.late);
      const ly = y0 + bh / 2, lx0 = 8 + bw + 4, lx1 = W - 8 - bw - 4;
      if (r.connected) arrow(ctx, lx0, ly, lx1, ly, css('--good'), 2);
      else {
        ctx.strokeStyle = css('--bad'); ctx.lineWidth = 2; ctx.setLineDash([5, 4]);
        ctx.beginPath(); ctx.moveTo(lx0, ly); ctx.lineTo(lx1, ly); ctx.stroke(); ctx.setLineDash([]);
        cross(ctx, (lx0 + lx1) / 2, ly, 7, css('--bad'));
      }
      label(ctx, r.connected ? '연결 1개' : '연결 0개', (lx0 + lx1) / 2, ly - 14, { color: r.connected ? css('--good') : css('--bad'), weight: 600 });
      // the messages that were sent
      const n = o.n, gap = 4, cell = Math.max(14, Math.min(30, (W - 16 - gap * (n - 1)) / n)), total = n * cell + (n - 1) * gap;
      const sx = (W - total) / 2, sy = y0 + bh + 44;
      const kept = new Set(r.kept), got = new Set(r.received);
      r.sent.forEach((m, i) => {
        const x = sx + i * (cell + gap);
        const isGot = got.has(m), isKept = kept.has(m);
        rbox(ctx, x, sy, cell, cell, isGot ? alpha(css('--accent'), 0.85) : css('--sheet'), isKept ? css('--accent') : css('--ghost'), isKept ? 1.6 : 1);
        label(ctx, o.late ? 'v' + (i + 1) : String(i), x + cell / 2, sy + cell / 2, { mono: true, size: cell < 20 ? 9.5 : 11, color: isGot ? css('--sheet') : (isKept ? css('--ink') : css('--ghost')) });
        if (!isKept) { ctx.strokeStyle = css('--ghost'); ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(x + 3, sy + cell - 3); ctx.lineTo(x + cell - 3, sy + 3); ctx.stroke(); }
      });
      if (r.kept.length) {
        const first = r.sent.indexOf(r.kept[0]), bx0 = sx + first * (cell + gap), bx1 = sx + (n - 1) * (cell + gap) + cell, by = sy - 8;
        ctx.strokeStyle = css('--accent'); ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(bx0, by + 4); ctx.lineTo(bx0, by); ctx.lineTo(bx1, by); ctx.lineTo(bx1, by + 4); ctx.stroke();
        label(ctx, o.late ? `발행자가 들고 있음 (깊이 ${o.depth})` : `구독자 큐에 남음 (깊이 ${o.depth})`, (bx0 + bx1) / 2, by - 9, { color: css('--accent'), size: 11 });
      }
      label(ctx, o.late ? '구독자가 오기 전에 보낸 메시지' : '구독자가 바쁜 동안 몰아 보낸 메시지', W / 2, sy + cell + 16, { color: css('--ink-2'), size: 11 });
      const yes = (ok) => (ok ? '<span class="ok">예</span>' : '<span class="bad">아니오</span>');
      const bad = [!r.relOk && 'RELIABILITY', !r.durOk && 'DURABILITY'].filter(Boolean).join(', ');
      out.innerHTML = `신뢰성 발행 ${o.pubRel} ≥ 구독 ${o.subRel}? ${yes(r.relOk)}\n` +
        `지속성 발행 ${o.pubDur} ≥ 구독 ${o.subDur}? ${yes(r.durOk)}\n` +
        (r.connected ? '<span class="ok">연결 1개</span>\n' : `<span class="bad">연결 0개, 오류 없음 (맞지 않는 정책: ${bad})</span>\n`) +
        `<span class="hl">received ${esc(pyList(r.received))}</span>` +
        (o.late && r.connected && !r.received.length ? '\n연결은 됐지만 지나간 메시지를 요구하지 않아 받지 못합니다.' : '');
    }
    [pubRel, subRel, pubDur, subDur, mode].forEach((s) => s.addEventListener('change', draw));
    [depthIn, nIn].forEach((i) => i.addEventListener('input', draw));
    pre.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return;
      const p = PRESETS[b.dataset.k];
      [pubRel.value, subRel.value, pubDur.value, subDur.value] = p;
      depthIn.value = p[4]; nIn.value = p[5]; mode.value = p[6];
      [depthIn, nIn].forEach((i) => i.dispatchEvent(new Event('input')));
      draw();
    });
    onResize(box, draw); draw();
  }

  /* ---------- 21차시: topic, service and action side by side ---------- */
  function channels(el) {
    const { box, side } = shell(el, '토픽, 서비스, 액션의 시간선', '같은 일(로봇을 어딘가로 보내기)이 D초 걸릴 때, 부르는 쪽이 언제 무엇을 받는지 세 방식으로 나란히 봅니다.',
      { shape: 'chan', stack: true,
        note: '화살표는 메시지입니다. 회색 띠는 부르는 쪽이 아무 소식 없이 기다리는 시간, 파란 띠는 받는 쪽이 일하는 시간입니다. 서비스 클라이언트는 수업 판 motor_switch.py처럼 5초까지만 기다립니다. 액션은 move_server.py처럼 바로 수락하고 1초마다 피드백을 보냅니다. 시간 축은 설명용이며 메시지가 건너가는 시간은 과장해서 그렸습니다.' });
    const { ctx, fit } = canvasIn(box);
    const dIn = slider(side, '일에 걸리는 시간 D', 1, 9, 0.5, 6, (v) => v.toFixed(1) + ' s');
    const r1 = row(side), cancelIn = pick(r1, '액션 취소', [[0, '하지 않음'], [1, '피드백 1번 뒤'], [2, '피드백 2번 뒤'], [3, '피드백 3번 뒤']], 0);
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), D = +dIn.value, ca = +cancelIn.value, TIMEOUT = 5, tx = 0.12;
      const g = timeline(ctx, W, H, { t0: 0, t1: 10, rows: ['발행자', '구독자', '클라이언트', '서버', '클라이언트', '서버'], left: 74, ticks: 10 });
      // band titles and separators
      const band = (i, name) => {
        const yTop = g.Y(2 * i) - g.rowH / 2;
        if (i) { ctx.strokeStyle = css('--ink-2'); ctx.lineWidth = 1; ctx.setLineDash([2, 3]); ctx.beginPath(); ctx.moveTo(4, yTop); ctx.lineTo(W - g.R, yTop); ctx.stroke(); ctx.setLineDash([]); }
        label(ctx, name, 6, yTop + 9, { align: 'left', weight: 700, size: 11.5, color: css('--accent') });
      };
      band(0, '토픽'); band(1, '서비스'); band(2, '액션');
      const bar = (rowIdx, t0, t1, color) => { ctx.fillStyle = color; ctx.fillRect(g.X(t0), g.Y(rowIdx) - 5, Math.max(1, g.X(t1) - g.X(t0)), 10); };
      const msg = (fromRow, toRow, t, color, dash, w) => arrow(ctx, g.X(t), g.Y(fromRow), g.X(t + tx), g.Y(toRow) + (toRow > fromRow ? -2 : 2), color, w || 1.5, dash);
      const busy = alpha(css('--sol-a'), 0.35), idle = alpha(css('--ghost'), 0.45);
      // topic: a message every second, nobody answers
      for (let t = 0.3; t < 10; t += 1) msg(0, 1, t, css('--good'));
      // service: request, the server works D, the client waits (gives up at 5 s)
      const s0 = 0.3, sEnd = s0 + tx + D, gaveUp = D + tx > TIMEOUT;
      msg(2, 3, s0, css('--ink'));
      bar(3, s0 + tx, sEnd, busy);
      bar(2, s0, gaveUp ? s0 + TIMEOUT : sEnd + tx, idle);
      msg(3, 2, sEnd, gaveUp ? css('--ghost') : css('--ink'), gaveUp ? [3, 3] : null);
      if (gaveUp) { cross(ctx, g.X(s0 + TIMEOUT), g.Y(2), 5, css('--bad')); label(ctx, '5 s 시간 초과', g.X(s0 + TIMEOUT), g.Y(2) - 13, { color: css('--bad'), size: 10.5 }); }
      // action: goal, accept, feedback every second, result or cancel
      const a0 = 0.3, start = a0 + 2 * tx;
      msg(4, 5, a0, css('--ink'));
      msg(5, 4, a0 + tx, css('--good'));
      let end = start + D, fbs = [];
      for (let k = 1; k <= Math.floor(D + 1e-9); k++) fbs.push(start + k);
      let canceledAt = null;
      if (ca && fbs.length >= ca && fbs[ca - 1] + tx < end) { canceledAt = fbs[ca - 1] + 2 * tx; end = canceledAt + tx; fbs = fbs.slice(0, ca); }
      bar(5, start, end, busy);
      fbs.forEach((t) => msg(5, 4, t, css('--sol-b')));
      if (canceledAt !== null) { msg(4, 5, canceledAt - tx, css('--bad')); msg(5, 4, end, css('--bad')); }
      else msg(5, 4, end, css('--ink'), null, 2.2);
      // gaps without news for the action client, measured between the server's messages (accept, feedback, result)
      const news = [start, ...fbs, end];
      let longest = 0;
      for (let i = 1; i < news.length; i++) longest = Math.max(longest, news[i] - news[i - 1]);
      const legend = `<span class="dim">화살표: 초록 = 토픽 메시지 또는 수락, 주황 = 피드백, 빨강 = 취소</span>`;
      out.innerHTML = `<span class="hl">토픽</span>: 발행자는 기다리지 않고 답도 받지 않습니다. 구독자는 1 s마다 받습니다.\n` +
        `<span class="hl">서비스</span>: 클라이언트가 ${gaveUp ? `<span class="bad">5.0 s 동안 소식 없이 기다리다 포기합니다</span> (일은 ${D.toFixed(1)} s 걸림)` : `${D.toFixed(1)} s 동안 소식 없이 기다린 뒤 응답을 받습니다`}.\n` +
        `<span class="hl">액션</span>: 바로 수락, 피드백 ${fbs.length}번, ${canceledAt !== null ? '<span class="bad">취소 요청 → 그 자리에 섬</span>' : `${D.toFixed(1)} s 뒤 결과`}. 소식 없는 가장 긴 시간 ${longest.toFixed(1)} s\n` + legend;
    }
    dIn.addEventListener('input', draw); cancelIn.addEventListener('change', draw);
    onResize(box, draw); draw();
  }

  /* ---------- 22차시: executor threads and callback groups (b15_executor.py, extra_calcs.executor_sim) ---------- */
  function executor(el) {
    const { box, side } = shell(el, '실행기와 콜백 그룹', 'b15처럼 한 노드에 모터 타이머(0.01초)와 카메라 타이머(0.5초마다)를 넣고, 2초 동안 모터 콜백이 불린 시각을 그립니다.',
      { shape: 'strip', stack: true,
        note: 'extra_calcs.py의 executor_sim을 그대로 옮겼습니다. 1ms 칸마다 누가 스레드를 잡고 있는지만 따라가는 단순 모델입니다. 같은 콜백 그룹(그룹을 주지 않으면 노드의 기본 그룹 하나)의 콜백은 한 번에 하나만 돕니다. 슬라이드 70의 실측은 스레드 하나일 때 모터 호출 143번, 스레드 둘에 그룹을 나눴을 때 198번과 가장 긴 간격 0.017초입니다.' });
    const { ctx, fit } = canvasIn(box);
    const r1 = row(side);
    const thIn = pick(r1, '스레드', [[1, '1개 (SingleThreaded)'], [2, '2개 (MultiThreaded)']], 1);
    const splitIn = check(r1, '콜백 그룹 나누기', false);
    const camIn = slider(side, '카메라 처리', 1, 9, 1, 4, (i) => (i * 0.05).toFixed(2) + ' s');
    const pre = buttons(side, [['스레드 1', '1,0'], ['스레드 2, 그룹 하나', '2,0'], ['스레드 2, 그룹 둘', '2,1']]);
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), th = +thIn.value, split = splitIn.checked, cam = +camIn.value * 0.05;
      const r = M.executor(th, split, Math.round(cam * 100) / 100);
      const g = timeline(ctx, W, H, { t0: 0, t1: 2, rows: ['카메라 콜백', '모터 콜백'], ticks: W < 560 ? 4 : 10, left: 84 });
      for (const [a, b] of r.cams) { ctx.fillStyle = alpha(css('--sol-b'), 0.55); ctx.fillRect(g.X(a), g.Y(0) - 9, g.X(b) - g.X(a), 18); }
      ctx.strokeStyle = css('--good'); ctx.lineWidth = 1.2;
      for (const t of r.motor) { ctx.beginPath(); ctx.moveTo(g.X(t), g.Y(1) - 10); ctx.lineTo(g.X(t), g.Y(1) + 10); ctx.stroke(); }
      const x0 = g.X(r.at), x1 = g.X(r.at + r.gap), yb = g.Y(1) + 16;
      ctx.strokeStyle = css('--bad'); ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(x0, yb - 4); ctx.lineTo(x0, yb); ctx.lineTo(x1, yb); ctx.lineTo(x1, yb - 4); ctx.stroke();
      label(ctx, r.gap.toFixed(2) + ' s', (x0 + x1) / 2, yb + 9, { color: css('--bad'), size: 11, mono: true });
      const together = th === 1 ? '<span class="bad">안 됨</span> (스레드가 하나)' : (split ? '<span class="ok">됨</span> (서로 다른 그룹)' : '<span class="bad">안 됨</span> (같은 기본 그룹)');
      out.innerHTML = `${th === 1 ? 'SingleThreadedExecutor' : 'MultiThreadedExecutor(num_threads=2)'}, 그룹 ${split ? '나눔' : '안 나눔'}\n` +
        `카메라와 모터가 동시에: ${together}\n` +
        `모터 콜백 ${r.motor.length}번 (막힘이 없으면 약 200번)\n` +
        `<span class="hl">## Executor ${th} thread(s), groups ${split ? 'split' : 'not split'}: longest motor gap ${r.gap.toFixed(2)} s</span>` +
        (th === 1 && split ? '\n스레드가 하나면 그룹을 나눠도 차례로 돕니다.' : '');
    }
    thIn.addEventListener('change', draw); splitIn.addEventListener('change', draw); camIn.addEventListener('input', draw);
    pre.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return;
      const [t, s] = b.dataset.k.split(','); thIn.value = t; splitIn.checked = s === '1'; camIn.value = 4; camIn.dispatchEvent(new Event('input'));
      draw();
    });
    onResize(box, draw); draw();
  }

  /* ---------- 22차시: simulation time and the wall clock (b16_sim_time.py) ---------- */
  function simtime(el) {
    const { box, side } = shell(el, '시뮬레이션 시간과 벽시계', '/clock이 0.1초씩 늘어나는 시각을 보낼 때, 1초 타이머가 언제 불리는지 노드의 시계로 봅니다.',
      { shape: 'short', note: 'use_sim_time을 켠 노드의 시계는 /clock이 알려 준 시각입니다(파란 계단). /clock이 멈추면 시계도 멈추고 타이머도 불리지 않습니다. 끄면 벽시계(회색 선)를 따릅니다. 실제 벽시계 값은 1970년부터 센 초인데, 그림에서는 시작을 0으로 맞췄습니다. 수 35는 b16과 같은 조건이고 출력도 원고와 같습니다.' });
    const { ctx, fit } = canvasIn(box);
    const nIn = slider(side, '/clock 수', 0, 50, 1, 35, (v) => v + '번');
    const r1 = row(side);
    const rtfIn = pick(r1, '보내는 빠르기', [[0.5, '실시간의 0.5배'], [1, '실시간'], [2, '2배'], [5, '5배']], 1);
    const simIn = check(r1, 'use_sim_time', true);
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), n = +nIn.value, rtf = +rtfIn.value, sim = simIn.checked, r = M.simTime(n);
      const per = 0.1 / rtf, tw = Math.max(n * per, 0.5) + 1.0;
      const stairs = [[0, 0]];
      for (let k = 1; k <= n; k++) { stairs.push([k * per, (k - 1) / 10]); stairs.push([k * per, k / 10]); }
      stairs.push([tw, n / 10]);
      const wall = [[0, 0], [tw, tw]];
      const ymax = Math.max(n / 10, tw) * 1.05 + 0.1;
      const simFires = r.fires.map((s) => [Math.round(s * 10) * per, s]);
      const wallFires = []; for (let t = 1; t <= tw + 1e-9; t++) wallFires.push([t, t]);
      plot(ctx, W, H, { x0: 0, x1: tw, y0: 0, y1: ymax, xlabel: '벽시계로 흐른 시간 (s)', ylabel: '노드의 시계 (s)',
        series: [
          { pts: wall, color: sim ? css('--ghost') : css('--ink-2'), width: sim ? 1.2 : 2.2, dash: sim ? [4, 4] : null },
          { pts: stairs, color: css('--sol-a'), width: sim ? 2.2 : 1.2, dash: sim ? null : [4, 4] },
          { pts: sim ? simFires : wallFires, color: css('--sol-b'), dots: 4.5, line: false },
        ] });
      if (sim) {
        const lines = r.fires.map((s) => `timer: simulation time ${s.toFixed(1)} s`);
        out.innerHTML = esc(lines.join('\n')) + (lines.length ? '\n' : '') + `Control node time: ${pyFloat(r.end)} s\n` +
          (n === 0 ? '<span class="bad">/clock을 보내는 노드가 없어 시계가 0에 멈춰 있습니다. 타이머가 한 번도 불리지 않습니다.</span>'
            : `<span class="hl">벽시계로 ${(n * per).toFixed(2)} s 동안 /clock ${n}번, 타이머 ${r.fires.length}번</span>`);
      } else {
        out.innerHTML = `use_sim_time을 끈 노드는 벽시계를 따릅니다.\n<span class="hl">타이머 ${wallFires.length}번 (벽시계로 1 s마다)</span>\n` +
          '/clock은 무시합니다. 찍히는 시각은 1970년부터 센 초입니다.';
      }
    }
    nIn.addEventListener('input', draw); rtfIn.addEventListener('change', draw); simIn.addEventListener('change', draw);
    onResize(box, draw); draw();
  }

  /* ---------- 22차시: the move action (move_server.py class version, move_client.py) ---------- */
  function action(el) {
    const { box, side } = shell(el, '이동 액션 서버', '목표를 보내면 move_server.py와 같은 계산으로 1초마다 피드백과 최종 결과를 냅니다. 서버는 위치를 기억합니다.',
      { shape: 'short', note: '거리가 5 m를 넘는 목표는 거절합니다. 남은 거리가 \\(v_{\\max}/K = 0.333\\) m보다 크면 한 걸음에 0.05 m씩, 작으면 \\(e_{k+1} = 0.85\\,e_k\\)로 줄어듭니다. 100걸음(10초) 안에 허용 오차 안으로 들어오면 성공, 아니면 수업 판처럼 실패(abort)입니다. 취소는 k번째 피드백 바로 다음 걸음에서 처리된다고 가정했습니다. 실제로는 요청이 도착하는 때에 따라 몇 걸음 더 갈 수 있습니다.' });
    const { ctx, fit } = canvasIn(box);
    const r1 = row(side), xIn = numberIn(r1, 'x', '2.0', '0.1'), yIn = numberIn(r1, 'y', '1.0', '0.1');
    const r2 = row(side);
    const tolIn = pick(r2, '허용 오차', [[0.01, '0.01 m'], [0.2, '0.2 m']], 0.01);
    const cancelIn = pick(r2, '취소', [[0, '안 함'], [1, '피드백 1번 뒤'], [2, '피드백 2번 뒤'], [3, '피드백 3번 뒤']], 0);
    const go = buttons(side, [['목표 보내기', 'send', true], ['서버를 (0, 0)으로', 'reset']]);
    const pre = buttons(side, [['슬라이드 85 순서', 'book'], ['직접 실행 2번', 'run2']]);
    const out = readout(side);
    let pos = [0, 0], log = [], last = null;
    function send(x, y, tol, cancelAfter) {
      const r = M.action(pos, [x, y], tol, cancelAfter);
      log.push(`goal (${pyFloat(x)}, ${pyFloat(y)}) -> ${r.accepted ? 'accepted' : 'rejected'}`);
      if (r.accepted) {
        r.fb.forEach(([, d], i) => {
          log.push(`  feedback: distance left ${d.toFixed(3)}m`);
          if (cancelAfter && i + 1 === cancelAfter) log.push('  requesting cancel');
        });
        if (r.state === 'succeeded') log.push(`  succeeded: distance left ${r.remaining.toFixed(3)}m`);
        else if (r.state === 'aborted') log.push(`  failed: did not reach it in time, distance left ${r.remaining.toFixed(3)}m`);
        else log.push('  canceled: stopped where it was');
        pos = r.pos;
      }
      last = { r, goal: [x, y], tol };
    }
    function draw() {
      const { W, H } = fit();
      if (!last || !last.r.accepted) {
        ctx.clearRect(0, 0, W, H);
        label(ctx, last ? `거절: 남은 거리 ${last.r.d0.toFixed(3)} m > 5 m` : '"목표 보내기"나 "슬라이드 85 순서"를 눌러 보세요', W / 2, H / 2, { color: last ? css('--bad') : css('--ink-2'), size: 13 });
      } else {
        const r = last.r, top = Math.max(0.5, r.d0) * 1.1;
        const g = plot(ctx, W, H, { x0: 0, x1: 10, y0: 0, y1: top, xlabel: '시간 (s), 0.1 s 걸음 100번까지', ylabel: '남은 거리 (m)', xticks: 10,
          hlines: [{ y: 0.5 / 1.5, color: css('--ghost'), label: '0.333 m', left: true }, { y: last.tol, color: css('--good'), label: '허용 오차' }],
          series: [{ pts: r.trace, color: css('--sol-a'), width: 1.6 }, { pts: r.fb, color: css('--sol-b'), dots: 4, line: false }] });
        const placed = [];                                     // label the feedback values from the last one back, skipping overlaps
        for (let i = r.fb.length - 1; i >= 0; i--) {
          const [t, d] = r.fb[i], x = g.X(t), y = g.Y(d) - 11;
          if (placed.every(([px, py]) => Math.abs(px - x) > 34 || Math.abs(py - y) > 12)) {
            label(ctx, d.toFixed(3), x, y, { mono: true, size: 10, color: css('--sol-b') });
            placed.push([x, y]);
          }
        }
        const [te, de] = r.trace[r.trace.length - 1];
        const col = r.state === 'succeeded' ? css('--good') : css('--bad');
        ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(g.X(te), g.Y(de), 6, 0, 2 * Math.PI); ctx.stroke();
      }
      const shown = log.slice(-14);
      out.innerHTML = (log.length > 14 ? '...\n' : '') + esc(shown.join('\n')) + (log.length ? '\n' : '') +
        `<span class="hl">서버 위치 (${pos[0].toFixed(3)}, ${pos[1].toFixed(3)})</span>` +
        (last && last.r.accepted ? `, ${last.r.state.toUpperCase()}, ${last.r.steps}걸음` : '');
    }
    go.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return;
      if (b.dataset.k === 'reset') { pos = [0, 0]; log = []; last = null; }
      else {
        const x = parseFloat(xIn.value), y = parseFloat(yIn.value);
        if (!isFinite(x) || !isFinite(y)) return;
        send(x, y, +tolIn.value, +cancelIn.value);
      }
      draw();
    });
    pre.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return;
      pos = [0, 0]; log = []; last = null;
      const tol = +tolIn.value;
      if (b.dataset.k === 'book') { send(2.0, 1.0, tol, 0); send(9.0, 9.0, tol, 0); send(0.0, 0.0, tol, 2); }
      else { send(4.0, 3.1, tol, 0); send(4.0, 3.0, tol, 0); send(4.0, 3.1, tol, 0); }
      draw();
    });
    send(2.0, 1.0, 0.01, 0);           // open on the first goal of the manuscript run (slide 85)
    onResize(box, draw); draw();
  }

  /* ---------- 23차시: lockstep messages of the three point-robot nodes ---------- */
  function lockstep(el) {
    const { box, side } = shell(el, '록스텝 한 걸음씩', '시뮬레이터, 센서, 판단 노드 사이에 오가는 메시지를 하나씩 넘겨 봅니다. 잡음과 미끄러짐은 0, 이득 1.5입니다.',
      { shape: 'short', note: '시뮬레이터는 stamp가 지금 시각 \\(t_k = k \\cdot T\\)와 같은 명령만 받아 한 걸음 갑니다. "재알림이 겹친 경우"는 0.5초 타이머가 같은 걸음을 한 번 더 알린 상황을 꾸민 것입니다. 두 번째 명령은 stamp가 지난 걸음의 것이라 버려집니다. 잡음도 stamp로 씨앗을 정하니 같은 값이 나와서 결과는 그대로입니다. 메시지가 도착하는 순서는 한 가지 예입니다.' });
    const { ctx, fit } = canvasIn(box);
    const nav = buttons(side, [['다음 메시지', 'next', true], ['처음으로', 'reset']]);
    const r1 = row(side), dupIn = check(r1, '재알림이 겹친 경우', false);
    const out = readout(side);
    let ev = [], at = 0;
    const NODES = { simulator: [0.2, 0.72], position_sensor: [0.5, 0.2], judge: [0.8, 0.72] };
    const sec = (ns) => (ns / 1e9).toFixed(1);
    const xy = (p) => `(${p[0].toFixed(3)}, ${p[1].toFixed(3)})`;
    function text(e, i) {
      const tag = String(i + 1).padStart(2, ' ') + '. ';
      if (e.type === 'true') return tag + `simulator → true_position   stamp ${sec(e.stamp)} s ${xy(e.xy)}` + (e.note === 'timer' ? ' (첫 알림, 타이머)' : e.note === 'again' ? ' (재알림)' : '');
      if (e.type === 'measured') return tag + `position_sensor → measured_position   stamp ${sec(e.stamp)} s ${xy(e.xy)}`;
      if (e.type === 'cmd') return tag + `judge → cmd_vel   stamp ${sec(e.stamp)} s v = ${xy(e.v)}` + (e.note === 'again' ? ' (두 번째)' : '');
      if (e.type === 'step') return tag + `simulator: stamp ${sec(e.stamp)} s = now ${sec(e.now)} s → 받음, 한 걸음 ${xy(e.xy)}, now ${sec(e.next)} s`;
      return tag + `simulator: stamp ${sec(e.stamp)} s ≠ now ${sec(e.now)} s → 버림`;
    }
    function reset() { ev = M.lockstepEvents(4, dupIn.checked); at = 0; }
    function draw() {
      const { W, H } = fit(), e = ev[at];
      ctx.clearRect(0, 0, W, H);
      const P = (name) => [NODES[name][0] * W, NODES[name][1] * H];
      const bw = Math.min(124, W * 0.3), bh = 30;
      const edges = [['simulator', 'position_sensor', 'true_position', 'true'], ['position_sensor', 'judge', 'measured_position', 'measured'], ['judge', 'simulator', 'cmd_vel', 'cmd']];
      const cx = 0.5 * W, cy = (0.72 + 0.2 + 0.72) / 3 * H;  // centre of the triangle: labels go outside each edge
      for (const [a, b, topic, type] of edges) {
        const [x0, y0] = P(a), [x1, y1] = P(b), on = e.type === type;
        const k0 = 0.3, k1 = 0.7;
        arrow(ctx, x0 + (x1 - x0) * k0, y0 + (y1 - y0) * k0, x0 + (x1 - x0) * k1, y0 + (y1 - y0) * k1, on ? css('--accent') : css('--ghost'), on ? 2.6 : 1.2);
        const mx = (x0 + x1) / 2, my = (y0 + y1) / 2, len = Math.hypot(x1 - x0, y1 - y0);
        let nx = -(y1 - y0) / len, ny = (x1 - x0) / len;
        if (nx * (mx - cx) + ny * (my - cy) < 0) { nx = -nx; ny = -ny; }
        label(ctx, topic, mx + 12 * nx, my + 12 * ny + (Math.abs(nx) < 0.3 ? 4 : 0), { mono: true, size: 10.5, color: on ? css('--accent') : css('--ink-2'),
          align: nx > 0.3 ? 'left' : nx < -0.3 ? 'right' : 'center' });
      }
      for (const name of Object.keys(NODES)) {
        const [x, y] = P(name);
        const hit = name === 'simulator' && (e.type === 'step' || e.type === 'drop');
        const col = hit ? (e.type === 'step' ? css('--good') : css('--bad')) : css('--ink-2');
        rbox(ctx, x - bw / 2, y - bh / 2, bw, bh, hit ? alpha(col, 0.18) : css('--sheet'), col, hit ? 2 : 1.2);
        label(ctx, name, x, y, { mono: true, size: 11, weight: 500 });
      }
      const [sx, sy] = P('simulator');
      const now = e.type === 'step' ? e.next : e.type === 'drop' ? e.now : ev.slice(0, at + 1).filter((q) => q.type === 'step').reduce((s, q) => q.next, 0);
      label(ctx, `now = ${sec(now)} s`, sx, sy + bh / 2 + 12, { mono: true, size: 10.5, color: css('--ink-2') });
      if (e.type === 'step' || e.type === 'drop') label(ctx, e.type === 'step' ? '받음, 한 걸음' : 'stamp가 달라 버림', sx, sy - bh / 2 - 10, { color: e.type === 'step' ? css('--good') : css('--bad'), weight: 600, size: 11 });
      const from = Math.max(0, at - 6);
      out.innerHTML = ev.slice(from, at + 1).map((q, i) => {
        const t = esc(text(q, from + i));
        return from + i === at ? `<span class="${q.type === 'drop' ? 'bad' : 'hl'}">${t}</span>` : `<span class="dim">${t}</span>`;
      }).join('\n') + `\n(${at + 1} / ${ev.length})`;
    }
    nav.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return;
      if (b.dataset.k === 'reset') at = 0; else at = Math.min(ev.length - 1, at + 1);
      draw();
    });
    dupIn.addEventListener('change', () => { reset(); draw(); });
    reset(); onResize(box, draw); draw();
  }

  /* ---------- 23차시: gain and the common ratio r = 1 - KT (extra_calcs.p_control_error) ---------- */
  function gain(el) {
    const { box, side } = shell(el, '이득과 공비', '비례 제어의 오차는 걸음마다 \\(r = 1 - KT\\)배가 됩니다. 이득 K를 바꾸며 오차 수열을 봅니다.',
      { shape: 'short', note: '파란 점은 \\(e_k = r^k e_0\\) (\\(e_0 = 1\\) m, \\(T = 0.1\\) s)입니다. 수렴하려면 \\(|r| < 1\\), 곧 \\(0 < KT < 2\\)입니다. 속도 제한을 켜면 한 걸음이 0.05 m를 넘지 못해서(pointbot.move) K = 21이어도 끝없이 멀어지지는 않습니다. 떨림 크기 \\(\\sigma_e = KT\\sigma/\\sqrt{1 - r^2}\\)는 잡음만 있을 때의 식입니다. 마지막 줄은 노트의 직접 실행 표(록스텝 재현, 잡음 0.02, 미끄러짐 0.2)입니다.' });
    const { ctx, fit } = canvasIn(box);
    const KS = [0.5, 1, 1.5, 2, 2.5, 3, 4, 6, 8, 10, 12, 16, 19, 20, 21];
    const TABLE = { 0.5: 0.146, 1: 0.033, 1.5: 0.013, 2: 0.009, 2.5: 0.009, 3: 0.010, 4: 0.011, 6: 0.013, 8: 0.017, 10: 0.020, 12: 0.023, 16: 0.025, 19: 0.026 };
    const kIn = slider(side, '이득 K', 0, KS.length - 1, 1, 2, (i) => String(KS[i]));
    const r1 = row(side), limIn = check(r1, '속도 제한 0.5 m/s', false);
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), K = KS[+kIn.value], T = 0.1, e = M.pControl(K, T), lim = limIn.checked ? M.pControl(K, T, 1, 20, true) : null;
      const big = Math.max(1.05, ...e.map(Math.abs), ...(lim || []).map(Math.abs));
      const series = [{ pts: e.map((v, k) => [k, v]), color: css('--sol-a'), width: 1.4, dots: 3.2 }];
      if (lim) series.push({ pts: lim.map((v, k) => [k, v]), color: css('--sol-b'), width: 1.4, dots: 3.2, dash: [4, 3] });
      plot(ctx, W, H, { x0: 0, x1: 20, y0: -big, y1: big, xlabel: '걸음 k', ylabel: '오차 e (m)', hlines: [{ y: 0, color: css('--ink-2'), dash: [2, 3] }], series });
      const r = 1 - K * T, [ko, en] = M.character(K, T), s = M.noiseSpread(K, T, 0.02);
      out.innerHTML = `K = ${K}, T = 0.1 s → KT = ${(K * T).toFixed(2)}\n` +
        `<span class="hl">공비 r = 1 − KT = ${(+r.toFixed(2)).toString()}</span>: ${ko} (${en})\n` +
        `e_10 = ${e[10].toFixed(3)} m, e_20 = ${e[20].toFixed(3)} m` + (lim ? `\n속도 제한을 켜면 e_20 = ${lim[20].toFixed(3)} m` : '') + '\n' +
        (isFinite(s) ? `잡음 σ = 0.02 m의 떨림 σ_e ≈ ${s.toFixed(4)} m` : '떨림 식은 |r| < 1일 때만 씁니다') + '\n' +
        (TABLE[K] !== undefined ? `직접 실행: 마지막 2초 평균 ${TABLE[K].toFixed(3)} m` : '직접 실행 표에는 이 이득이 없습니다');
    }
    kIn.addEventListener('input', draw); limIn.addEventListener('change', draw);
    onResize(box, draw); draw();
  }

  /* ---------- 23차시: log levels and throttle (log_node.py) ---------- */
  function throttle(el) {
    const { box, side } = shell(el, '로그 수준과 throttle', 'log_node.py처럼 0.2초마다 전압을 재며 네 수준으로 로그를 남길 때, 무엇이 찍히는지 봅니다.',
      { shape: 'short', note: '채운 점은 찍힌 줄, 빈 점은 수준에 걸리거나 throttle로 버려진 호출입니다. 경고(11.8 V 아래)는 마지막으로 찍힌 때부터 제한 시간이 지나야 다시 찍힙니다. \\(k = 10\\)은 정확히 11.80 V라 경고가 아닙니다. 슬라이드처럼 시각 칸은 뺐습니다.' });
    const { ctx, fit } = canvasIn(box);
    const r1 = row(side), lvIn = pick(r1, 'battery_logger 수준', [['DEBUG', 'DEBUG'], ['INFO', 'INFO (기본)'], ['WARN', 'WARN'], ['ERROR', 'ERROR']], 'INFO');
    const TH = [0, 0.1, 0.3, 0.5, 0.7, 0.9, 1.1, 1.3];
    const thIn = slider(side, '경고 제한', 0, TH.length - 1, 1, 3, (i) => (TH[i] ? TH[i].toFixed(1) + ' s' : '없음'));
    const out = readout(side);
    function draw() {
      const { W, H } = fit(), r = M.logLines(lvIn.value, TH[+thIn.value]);
      const pick2 = (kind, shown) => r.events.filter((q) => q.kind === kind && q.shown === shown).map((q) => [q.t, q.v]);
      const color = { DEBUG: css('--ink-2'), WARN: css('--sol-b'), ERROR: css('--bad') };
      const series = [];
      for (const kind of ['DEBUG', 'WARN', 'ERROR']) {
        series.push({ pts: pick2(kind, true), color: color[kind], dots: 4.5, line: false });
        series.push({ pts: pick2(kind, false), color: color[kind], dots: 4, line: false, hollow: true });
      }
      plot(ctx, W, H, { x0: 0, x1: 4.2, y0: 10.9, y1: 12.75, xlabel: '시각 (s)', ylabel: '전압 (V)', xticks: 8,
        hlines: [{ y: 11.8, color: css('--sol-b'), label: '11.8 V 경고', left: true }, { y: 11.2, color: css('--bad'), label: '11.2 V 오류', left: true }], series });
      const warnShown = r.lines.filter(([lv]) => lv === 'WARN').length;
      const head = `경고 분기 ${r.warnCalls}번 불림, 찍힌 경고 ${warnShown}줄, 전체 ${r.lines.length}줄\n`;
      // long runs of DEBUG lines are folded so the WARN and ERROR lines stay in view
      const shown = [];
      for (let i = 0; i < r.lines.length; i++) {
        const [lv, msg] = r.lines[i];
        let run = 0;
        while (i + run < r.lines.length && r.lines[i + run][0] === 'DEBUG') run++;
        if (run > 3) { shown.push(r.lines[i], r.lines[i + 1], ['FOLD', `... DEBUG ${run - 2}줄 생략`]); i += run - 1; continue; }
        shown.push([lv, msg]);
      }
      const body = shown.map(([lv, msg]) => {
        if (lv === 'FOLD') return `<span class="dim">${esc(msg)}</span>`;
        const t = esc(`[${lv}] [battery_logger]: ${msg}`);
        return lv === 'ERROR' ? `<span class="bad">${t}</span>` : lv === 'WARN' ? `<span class="b2">${t}</span>` : t;
      }).join('\n');
      out.innerHTML = `<span class="hl">${head}</span>` + (r.lines.length ? body : '(찍힌 줄 없음)');
    }
    lvIn.addEventListener('change', draw); thIn.addEventListener('input', draw);
    onResize(box, draw); draw();
  }

  const REGISTRY = { loop: loop, float32: float32, qos: qos, channels: channels, executor: executor, simtime: simtime, action: action, lockstep: lockstep, gain: gain, throttle: throttle };
  window.initWidgets = function () {
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (make) make(el);
    });
    // formulas in the widget heads and notes are added after MathJax's first pass: typeset them once MathJax is ready
    let tries = 0;
    const typeset = () => {
      if (window.MathJax && MathJax.startup && MathJax.startup.promise && MathJax.typesetPromise) {
        MathJax.startup.promise.then(() => MathJax.typesetPromise([...document.querySelectorAll('.widget .w-note, .widget .w-head')])).catch(() => {});
      } else if (++tries < 50) setTimeout(typeset, 200);
    };
    typeset();
  };
})();
