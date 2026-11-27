/* Interactive widgets for the chapter-7 page (book chapter 7 "Hardware: servos, sensors, serial communication").
   Published next to hardware.html as a supporting file: the page has an empty <div class="widget" data-widget="..."> at
   each place, and a place with no widget here stays empty and hidden. Each widget is a function(el) in REGISTRY.
   No widget talks to hardware. The models port the calculations of the English code in R/en/07-hardware (b01-b04,
   b06-b08, b11, b12, b14, b15, b16, b17, b18, b19, b21 with feetech.py, fake_servo.py, virtual_arm.py, trajectory.py,
   mycobot_protocol.py) and the widget section of R/ch7/notes.md. test_widgets.js checks them against the verified
   outputs. The watchdog widget also needs the cycles whose reads failed in b21 (seed 7); probe/probe_watchdog.py
   recorded them from a run of the English code in WSL on 2026-11-26 (probe/watchdog.json). */
(function () {
  'use strict';
  const M = {};
  const TPD = 4096 / 360;                                   // ticks per degree
  const clip = (v, lo, hi) => Math.min(Math.max(v, lo), hi);

  /* ---------- Python arithmetic the examples rely on ---------- */
  // round() of Python and NumPy: halves go to the even neighbour
  M.pyRound = (x) => { const f = Math.floor(x), d = x - f; if (d > 0.5) return f + 1; if (d < 0.5) return f; return f % 2 === 0 ? f : f + 1; };
  M.mod = (a, n) => ((a % n) + n) % n;                    // Python's % for a positive n
  M.hex = (bytes) => bytes.map((b) => b.toString(16).padStart(2, '0')).join(' ');

  /* ---------- feetech.py ---------- */
  M.checksum = (body) => ~body.reduce((s, b) => s + b, 0) & 0xFF;
  M.instruction = (id, ins, params = []) => { const body = [id, params.length + 2, ins, ...params]; return [0xFF, 0xFF, ...body, M.checksum(body)]; };
  M.encode = (value, signBit, size = 2) => {                // encode_value: sign-magnitude, low byte first
    const v = signBit != null && value < 0 ? -value | (1 << signBit) : value;
    return Array.from({ length: size }, (_, i) => Math.floor(v / 256 ** i) % 256);
  };
  M.decode = (data, signBit) => {                           // decode_value
    let v = data.reduce((s, b, i) => s + b * 256 ** i, 0);
    if (signBit != null && v & (1 << signBit)) v = -(v & ((1 << signBit) - 1));
    return v;
  };

  /* (가) b01: angle -> ticks -> the 9-byte WRITE packet */
  M.goalPacket = (deg, dir = 1, id = 1) => {
    const rad = deg * (Math.PI / 180), raw = 2047 + dir * rad * 4096 / (2 * Math.PI), ticks = M.pyRound(raw);
    const ok = ticks >= 0 && ticks <= 4095, data = ok ? [ticks % 256, ticks >> 8] : [];
    const body = [id, 5, 3, 42, ...data];
    return { rad, raw, ticks, ok, data, body, sum: body.reduce((s, b) => s + b, 0), chk: M.checksum(body), packet: ok ? [0xFF, 0xFF, ...body, M.checksum(body)] : [] };
  };
  M.uartBits = (b) => [0, ...[0, 1, 2, 3, 4, 5, 6, 7].map((i) => (b >> i) & 1), 1];   // start, 8 data bits low first, stop

  /* (나) b02, b03: power budget and the voltage left at the end of the wire */
  M.power = ({ n, idle, stall, volt, adapter, wireR, minV, load }) => ({
    normalI: n * idle, normalP: volt * n * idle, stallI: n * stall, stallP: volt * n * stall, held: Math.floor(adapter / stall),
    endV: volt - load * wireR, maxI: (volt - minV) / wireR, heat: load * load * wireR });

  /* (다) b04, lab21c: pulse width and duty */
  M.pwm = (minW, maxW, range, angle) => { const width = minW + (maxW - minW) * angle / range; return { width, duty: width / 20, res: range / ((maxW - minW) * 1000) }; };

  /* (라) b06: 20 kHz PWM into a first-order DC motor, 20 slices per pulse, 0.3 s */
  M.dc = (duty) => {
    const supply = 12, K = 25, tau = 0.05, dt = 1 / 20000 / 20, n = Math.round(0.3 / dt), hist = new Float64Array(n);
    let speed = 0;
    for (let k = 0; k < n; k++) { const v = (k % 20) < duty * 20 ? supply : 0; speed += (K * v - speed) * dt / tau; hist[k] = speed; }
    let sum = 0, lo = Infinity, hi = -Infinity;
    for (let k = n - 2000; k < n; k++) { sum += hist[k]; lo = Math.min(lo, hist[k]); hi = Math.max(hi, hist[k]); }
    return { meanV: duty * supply, speed: sum / 2000, ripple: hi - lo, hist, dt };
  };

  /* (마) b07: bytes on the wire for one cycle of n servos */
  M.uart = (n, baud) => {
    const sep = n * (9 + 6) + n * (8 + 8), syn = (7 + n * 3 + 1) + (7 + n + 1) + n * 8, us = (N) => N * 10 / baud * 1e6;
    return { sep, syn, sepUs: us(sep), synUs: us(syn), byteUs: us(1) };
  };

  /* (바) b08: byte order and the two ways to write a negative number */
  M.byteLab = (value, signBit) => {
    const stored = M.encode(value, signBit), pattern = stored[0] + 256 * stored[1];
    const sm = value < 0 ? -value | 0x8000 : value, tc = value < 0 ? value + 0x10000 : value;
    return { stored, pattern, big: [stored[1], stored[0]], reversed: stored[0] * 256 + stored[1], sm, tc,
      smAsTc: sm >= 0x8000 ? sm - 0x10000 : sm, tcBytes: [tc % 256, tc >> 8], fits: Math.abs(value) < (1 << signBit) };
  };

  /* (사) b11: what the checksum catches */
  M.REPLY = [0xFF, 0xFF, 0x01, 0x04, 0x00, 0x50, 0x08, 0xA2];
  M.checkReply = (b) => {
    const sum = b.slice(2, 7).reduce((s, x) => s + x, 0), exp = ~sum & 0xFF;
    return { sum, exp, pass: b[0] === 0xFF && b[1] === 0xFF && exp === b[7], pos: M.decode([b[5], b[6]], 15) };
  };
  M.flipStats = () => {
    const flip = (k) => { const b = M.REPLY.slice(); b[2 + (k >> 3)] ^= 1 << (k & 7); return b; };
    let single = 0, pairs = 0, pass2 = 0;
    for (let i = 0; i < 48; i++) {
      single += M.checkReply(flip(i)).pass ? 1 : 0;
      for (let j = i + 1; j < 48; j++) { const b = flip(i); b[2 + (j >> 3)] ^= 1 << (j & 7); pairs++; pass2 += M.checkReply(b).pass ? 1 : 0; }
    }
    return { single, pairs, pass2 };
  };

  /* (아) fake_servo.py FakeServo.step and b12: one servo, 1 ms steps, first-order lag with a speed limit */
  M.stepRun = ({ tau = 0.05, vmax = 3000, start = 1500, goal = 2500, align = true, old = 2500, delay = 0, until = 0.7 } = {}) => {
    let x = start;
    const nDelay = align ? 0 : Math.round(delay / 0.001), N = Math.round(until / 0.001), curve = [[0, start]], samples = [];
    for (let s = 1; s <= N; s++) {
      const g = clip(s <= nDelay ? old : goal, 0, 4095);
      x += clip((g - x) / tau, -vmax, vmax) * 0.001;
      if (s % 5 === 0) curve.push([s / 1000, x]);
      if (s % 100 === 0) samples.push(M.mod(M.pyRound(x), 4096));
    }
    const dist = Math.abs(goal - start), t1 = dist > vmax * tau ? (dist - vmax * tau) / vmax : 0;
    return { curve, samples, t1 };
  };

  /* (자) b14, b15: one-servo calibration and what a zero error does at the tip */
  M.calib = ({ center = 3100, calibrated = true, lo = -1100, hi = 1200, goal = 4000 } = {}) => {
    const reading0 = M.mod(center, 4096), offset = calibrated ? reading0 - 2047 : 0, bytes = M.encode(offset, 11);
    const reads = [];
    for (let a = center + lo; a <= center + hi; a += 100) reads.push(M.mod(a - offset, 4096));
    const min = Math.min(...reads), max = Math.max(...reads);
    const wraps = reads.some((r, i) => i && Math.abs(r - reads[i - 1]) > 2048);
    return { reading0, offset, bytes, packet: M.instruction(1, 3, [31, ...bytes]), reread: M.mod(center - offset, 4096), reads, min, max, wraps,
      stop: clip(goal, min, max), fits: Math.abs(offset) < 2048 };
  };
  M.bias = (ticks, L) => { const deg = ticks * (360 / 4096); return { deg, mm: L * deg * (Math.PI / 180) * 1000 }; };

  /* (차) b16 and lab24a: three servos at 50 Hz (step, step limited to L per cycle, 1 Hz sine) */
  M.loopRun = ({ limitDeg = 5, T = 0.02, tau = 0.05, vmax = 3000, dur = 2 } = {}) => {
    const LIMIT = M.pyRound(limitDeg * TPD), steps = Math.round(T / 0.001), n = Math.round(dur / T);
    const x = [2047, 2047, 2047], goal = [2047, 2047, 2047], H = [];
    for (let k = 0; k < n; k++) {
      const t = k * T, p = x.map((v) => M.mod(M.pyRound(v), 4096));
      const d12 = 2047 + M.pyRound(90 * TPD) * (t >= 0.1 ? 1 : 0);
      const lim = p[1] + clip(d12 - p[1], -LIMIT, LIMIT);
      const d3 = 2047 + M.pyRound(30 * TPD * Math.sin(2 * Math.PI * 1.0 * t));
      goal[0] = d12; goal[1] = lim; goal[2] = d3;
      H.push([t, d12, p[0], p[1], d3, p[2]]);
      for (let s = 0; s < steps; s++) for (let i = 0; i < 3; i++) x[i] += clip((clip(goal[i], 0, 4095) - x[i]) / tau, -vmax, vmax) * 0.001;
    }
    const deg = H.map((r) => r.map((v, c) => (c ? (v - 2047) / TPD : v)));
    const arrival = (c) => { const i = deg.findIndex((r) => r[c] >= 89); return i < 0 ? null : deg[i][0] - 0.1; };
    const peak = (c) => { let m = -Infinity; for (let i = 1; i < deg.length; i++) m = Math.max(m, deg[i][c] - deg[i - 1][c]); return m / T; };
    const w = 2 * Math.PI;
    let ss = 0, sc = 0, cc = 0, sy = 0, cy = 0;
    for (const r of deg) if (r[0] >= 1.0) { const s = Math.sin(w * r[0]), co = Math.cos(w * r[0]); ss += s * s; sc += s * co; cc += co * co; sy += s * r[5]; cy += co * r[5]; }
    const det = ss * cc - sc * sc, a = (sy * cc - cy * sc) / det, b = (cy * ss - sy * sc) / det;
    return { deg, L: LIMIT, arrive1: arrival(2), arrive2: arrival(3), peak1: peak(2), peak2: peak(3), amp: Math.hypot(a, b), lagMs: Math.atan2(-b, a) / w * 1000,
      approx: (LIMIT / TPD) * (1 - Math.exp(-T / tau)) / T };
  };

  /* (카) the retry formula p^(k+1) of the 11-23 slides */
  M.retry = (p, k) => { let att = 0; for (let i = 0; i <= k; i++) att += p ** i; return { fail: p ** (k + 1), per1000: 1000 * p ** (k + 1), attempts: att }; };

  /* (타) b18, lab24c: a resting accelerometer, big-endian 2's complement registers, tilt from atan2 */
  M.imu = (rollDeg, pitchDeg, ay = 0) => {
    const r = rollDeg * (Math.PI / 180), p = pitchDeg * (Math.PI / 180);
    const truth = [-Math.sin(p), Math.sin(r) * Math.cos(p) + ay, Math.cos(r) * Math.cos(p)];
    const raw = truth.map((a) => clip(M.pyRound(a * 16384), -32768, 32767));
    const bytes = raw.flatMap((v) => { const u = v < 0 ? v + 65536 : v; return [u >> 8, u % 256]; });
    const acc = raw.map((v) => v / 16384);
    return { truth, raw, bytes, acc, roll: Math.atan2(acc[1], acc[2]) * 180 / Math.PI, pitch: Math.atan2(-acc[0], Math.hypot(acc[1], acc[2])) * 180 / Math.PI };
  };

  /* (파) mycobot_protocol.py, b22: frames without a checksum */
  M.mcAngleBytes = (angles) => angles.flatMap((a) => { const v = M.pyRound(a * 100), u = v < 0 ? v + 65536 : v; return [u >> 8, u % 256]; });
  M.mcFrame = (cmd, data) => [0xFE, 0xFE, data.length + 2, cmd, ...data, 0xFA];
  M.mcAngles = (data) => { const out = []; for (let i = 0; i + 1 < data.length; i += 2) { const u = data[i] * 256 + data[i + 1]; out.push((u >= 32768 ? u - 65536 : u) / 100); } return out; };

  /* (하) virtual_arm.py, b19: calibration table of the virtual SO-101; (거) b21: the bad cable and the watchdog */
  const ARM = { names: ['shoulder_pan', 'shoulder_lift', 'elbow_flex', 'wrist_flex', 'wrist_roll', 'gripper'],
    center: [1980, 2210, 1830, 2105, 2048, 2390], range: [110, 100, 95, 100, 180, 50], dir: [1, -1, 1, 1, 1, 1],
    rest: [0, -95, 90, 70, 0, 0], ready: [30, -20, 30, 50, 0, 40] };
  M.ARM = ARM;
  M.so101Row = (center, range, wholeTurn = false) => {
    const offset = center - 2047, lo = M.pyRound(2047 - range * TPD), hi = M.pyRound(2047 + range * TPD);
    return { offset, lo: wholeTurn ? 0 : lo, hi: wholeTurn ? 4095 : hi };
  };
  const smooth = (u) => (1 - Math.cos(Math.PI * clip(u, 0, 1))) / 2;
  M.targetPose = (t) => {
    if (t < 1.5) return ARM.rest.map((r, j) => r + (ARM.ready[j] - r) * smooth(t / 1.5));
    if (t < 4.5) { const p = ARM.ready.slice(); p[4] = 45 * Math.sin(2 * Math.PI * (t - 1.5) / 2.0); return p; }
    return ARM.ready.map((r, j) => r + (ARM.rest[j] - r) * smooth((t - 4.5) / 1.5));
  };
  // cycles whose SYNC_READ failed in b21 (seed 7): 6 scattered ones and the 30 of the cut cable (2.0-2.6 s)
  M.FAILED = [1, 88, 92, ...Array.from({ length: 30 }, (_, i) => 100 + i), 143, 222, 267];
  M.watchdogRun = ({ watchdog = true, limit = 0.1 } = {}) => {
    const T = 0.02, n = Math.round(6.5 / T), off = ARM.center.map((c) => c - 2047);
    const rows = ARM.center.map((c, j) => M.so101Row(c, ARM.range[j], j === 4));
    const x = ARM.center.map((c, j) => c + ARM.dir[j] * ARM.rest[j] * TPD);
    const present = () => x.map((v, j) => M.mod(M.pyRound(v - off[j]), 4096));
    const failed = new Set(M.FAILED), truths = [], cut = [];
    let goal = present(), now = 0, lastOk = 0, stoppedAt = null, lastOkAtStop = null;
    for (let k = 0; k < n; k++) {
      const t = k * T, out = now >= 2.0 && now < 2.6;        // the fake bus checks its virtual clock, which adds 0.02 each cycle
      if (out) cut.push(k);
      let reading = null;
      if (!out && !failed.has(k)) { reading = present(); lastOk = t; }
      if (watchdog && stoppedAt === null && t - lastOk >= limit) { stoppedAt = t; lastOkAtStop = lastOk; }
      if (!out) {
        if (stoppedAt === null) goal = M.targetPose(t).map((a, j) => M.pyRound(2047 + ARM.dir[j] * a * TPD));
        else if (reading) goal = reading;                      // back online after the stop: hold where it is
      }
      truths.push(x.map((v, j) => (v - ARM.center[j]) * ARM.dir[j] / TPD));
      for (let s = 0; s < 20; s++) for (let j = 0; j < 6; j++) x[j] += clip((clip(goal[j], rows[j].lo, rows[j].hi) + off[j] - x[j]) / 0.05, -3000, 3000) * 0.001;
      now += T;
    }
    const speed = truths.slice(1).map((r, i) => Math.max(...r.map((v, j) => Math.abs(v - truths[i][j]))) / T);
    const maxWhere = (f) => Math.max(...speed.filter((_, i) => f((i + 1) * T)));
    return { truths, speed, cut, stoppedAt, lastOkAtStop, before: maxWhere((t) => t < 2.0), after: maxWhere((t) => t > 2.6), lastWrist: truths[n - 1][4] };
  };

  window.Ch7Models = M;
  if (typeof document === 'undefined' || !document.createElement) return;      // loaded by test_widgets.js

  /* ---------- page helpers (adapted from the chapter-6 widgets) ---------- */
  const redraws = [];
  function colors() {
    const s = getComputedStyle(document.documentElement), g = (n) => s.getPropertyValue('--' + n).trim();
    return { ink: g('ink'), ink2: g('ink-2'), rule: g('rule'), grid: g('grid'), accent: g('accent'), a: g('sol-a'), b: g('sol-b'),
      ghost: g('ghost'), bad: g('bad'), good: g('good'), badSoft: g('bad-soft'), soft: g('accent-soft'), paper: g('paper'), sheet: g('sheet') };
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
  const readout = () => h('div', { class: 'readout', 'aria-live': 'polite' });
  const legend = (items) => h('div', { class: 'legend' }, items.map(([color, label, dash]) =>
    h('span', {}, h('i', { style: `background:${dash ? 'none' : color};${dash ? `border-top:2px dashed ${color};height:0` : ''}` }), label)));
  const note = (text) => h('p', { class: 'w-note' }, text);

  /* a canvas chart with pixel margins: set(x0, x1, y0, y1), then draw in data coordinates */
  function chart(box, margin) {
    const canvas = h('canvas', {});
    box.append(canvas);
    const ctx = canvas.getContext('2d'), m = Object.assign({ l: 44, r: 10, t: 10, b: 24 }, margin);
    const C = { ctx, m, draw: null, w: 0, h: 0, x0: 0, x1: 1, y0: 0, y1: 1 };
    C.set = (x0, x1, y0, y1) => Object.assign(C, { x0, x1, y0, y1 });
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
    C.rect = (x0, y0, x1, y1, color, alpha = 1) => { ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.fillRect(C.X(x0), C.Y(y1), C.X(x1) - C.X(x0), C.Y(y0) - C.Y(y1)); ctx.restore(); };
    C.dot = (x, y, r, color) => { ctx.save(); ctx.fillStyle = color; ctx.beginPath(); ctx.arc(C.X(x), C.Y(y), r, 0, 2 * Math.PI); ctx.fill(); ctx.restore(); };
    C.grid = (c, xs, ys, fx, fy) => {
      ctx.save(); ctx.strokeStyle = c.grid; ctx.lineWidth = 1;
      for (const x of xs) { ctx.beginPath(); ctx.moveTo(C.X(x), m.t); ctx.lineTo(C.X(x), C.h - m.b); ctx.stroke(); }
      for (const y of ys) { ctx.beginPath(); ctx.moveTo(m.l, C.Y(y)); ctx.lineTo(C.w - m.r, C.Y(y)); ctx.stroke(); }
      ctx.restore();
      if (fx) {
        // keep the outermost labels inside the canvas: align them to the edge they would cross
        ctx.save(); ctx.font = '10.5px "IBM Plex Sans KR", "Malgun Gothic", sans-serif';
        const half = xs.map((x) => ctx.measureText(fx(x)).width / 2); ctx.restore();
        xs.forEach((x, i) => {
          const X = C.X(x), Y = C.h - m.b + 12;
          if (X + half[i] > C.w - 1) C.text(fx(x), C.w - 1, Y, c.ink2, 'right', 10.5);
          else if (X - half[i] < 1) C.text(fx(x), 1, Y, c.ink2, 'left', 10.5);
          else C.text(fx(x), X, Y, c.ink2, 'center', 10.5);
        });
      }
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

  /* ======================= 21차시 들어가며: angle -> 9 bytes ======================= */
  function wPacket(root) {
    shell(root, '각도에서 9바이트까지', '각도, ID, 방향을 바꾸면 눈금, 몸통, 체크섬, 선 위의 비트가 함께 바뀝니다');
    let sel = 6;
    const box = canvasBox('strip'), ro = readout(), pick = h('div', { class: 'row w7-pick' });
    const ang = slider('ch7-pk-ang', '각도', -180, 180, 0.5, 30, '°', upd, 1);
    const id = slider('ch7-pk-id', '서보 ID', 1, 20, 1, 1, '', upd, 0);
    const dir = check('ch7-pk-dir', '거꾸로 단 관절(방향 -1)', false, upd);
    root.append(h('div', { class: 'w-grid stack' }, box,
      legend([['var(--accent)', '선의 전압(1Mbps면 한 칸이 1μs, 쉬는 동안은 1)'], ['var(--sol-b)', '고른 바이트']]),
      h('div', { class: 'w-side' }, ang.el, id.el, h('div', { class: 'row' }, dir.el), h('div', {}, '비트를 볼 바이트'), pick, ro)),
      note('b01_one_line.py와 같은 계산입니다. 눈금 = round(2047 + 방향 × 각도(rad) × 4096 / 2π)이고, 반올림은 파이썬처럼 딱 절반이면 짝수 쪽으로 갑니다. 선 위의 그림은 바이트마다 시작 비트 0, 작은 비트부터 8개, 정지 비트 1을 그린 것입니다(11-23판 부록 A2와 같은 규칙).'));
    const C = chart(box, { l: 8, r: 8, t: 20, b: 22 });
    let P;
    C.draw = (c) => {
      C.set(-3, 93, -0.25, 1.25);
      if (!P.ok) { C.text('눈금이 0~4095 밖이라 2바이트로 쓸 수 없습니다', C.w / 2, C.h / 2, c.bad, 'center', 12, true); return; }
      const pts = [[-3, 1], [0, 1]];
      P.packet.forEach((b, i) => M.uartBits(b).forEach((bit, j) => { const x = i * 10 + j; pts.push([x, pts[pts.length - 1][1]], [x, bit], [x + 1, bit]); }));
      pts.push([90, 1], [93, 1]);
      C.rect(sel * 10, -0.2, sel * 10 + 10, 1.2, c.b, 0.14);
      for (let i = 0; i <= 9; i++) C.path([[i * 10, -0.2], [i * 10, 1.2]], c.grid, 1);
      C.path(pts, c.accent, 1.6);
      P.packet.forEach((b, i) => C.text(b.toString(16).padStart(2, '0'), C.X(i * 10 + 5), C.m.t - 9, i === sel ? c.b : c.ink2, 'center', 11, i === sel));
      for (let i = 0; i <= 9; i++) C.text(String(i * 10), C.X(i * 10), C.h - 9, c.ink2, 'center', 10);
      C.text('μs', C.X(93), C.h - 9, c.ink2, 'right', 10);
    };
    function upd() {
      P = M.goalPacket(ang.get(), dir.get() ? -1 : 1, id.get());
      pick.replaceChildren(...(P.ok ? P.packet : []).map((b, i) => { const bt = button(b.toString(16).padStart(2, '0'), () => { sel = i; upd(); }, i === sel); bt.dataset.k = i; return bt; }));
      if (!P.ok) { ro.innerHTML = span('bad', `눈금 ${P.ticks}: 0~4095 밖입니다. 한가운데가 2047이라 -180도(방향 -1이면 +180도)는 -1이 됩니다.`); C.render(); return; }
      const b = P.packet[sel], bits = M.uartBits(b);
      ro.innerHTML = esc(`${f(ang.get(), 1)}° = ${f(P.rad, 4)} rad\n눈금 = round(2047 ${dir.get() ? '-' : '+'} ${f(Math.abs(P.rad), 4)} × 4096 / 2π) = round(${f(P.raw, 2)}) = `) +
        span('hl', `${P.ticks}`) + esc(` = 0x${P.ticks.toString(16).padStart(4, '0')}\n몸통 ${M.hex(P.body)}  (ID, 길이 5, WRITE 03, 42번지 2a, 작은 자리 먼저)\n` +
        `합 ${P.body.join(' + ')} = ${P.sum} → 아래 8비트 0x${(P.sum % 256).toString(16).padStart(2, '0')} → 뒤집기 → `) + span('hl', `0x${P.chk.toString(16).padStart(2, '0')}`) +
        esc(`\n패킷 ${M.hex(P.packet)} (9바이트, 1Mbps면 90μs)\n고른 바이트 0x${b.toString(16).padStart(2, '0')} → 선 위 순서 `) +
        span('b2', `${bits[0]} | ${bits.slice(1, 9).join(' ')} | ${bits[9]}`) + esc(' (시작 | 작은 비트부터 8개 | 정지)');
      C.render();
    }
    upd();
  }

  /* ======================= 21차시 7.1: power budget and wire drop ======================= */
  function wPower(root) {
    shell(root, '전원 계산과 전선의 전압 강하', '어댑터는 정지 전류로 고르고, 전선 끝의 전압이 컴퓨터의 최저 전압 아래로 내려가는지 봅니다');
    let volt = 5;
    const box = canvasBox('short'), ro = readout();
    const n = slider('ch7-pw-n', '서보 수', 1, 12, 1, 6, '개', upd, 0);
    const stall = slider('ch7-pw-stall', '정지 전류', 0.5, 3, 0.1, 2.0, 'A', upd, 1);
    const idle = slider('ch7-pw-idle', '평소 전류', 0.05, 0.5, 0.01, 0.15, 'A', upd, 2);
    const adapter = slider('ch7-pw-ad', '어댑터', 1, 20, 0.5, 6, 'A', upd, 1);
    const wire = slider('ch7-pw-r', '전선 왕복', 0.01, 0.3, 0.01, 0.1, 'Ω', upd, 2);
    const minV = slider('ch7-pw-min', '컴퓨터 최저', 3, 12, 0.05, 4.75, 'V', upd, 2);
    const load = slider('ch7-pw-load', '흐르는 전류', 0, 15, 0.5, 6, 'A', upd, 1);
    const pickV = choice([[5, '5V'], [6, '6V'], [7.4, '7.4V'], [12, '12V']], volt, (k) => { volt = +k; upd(); });
    root.append(h('div', { class: 'w-grid' }, h('div', {}, box, legend([['var(--accent)', '전선 끝 전압'], ['var(--bad)', '컴퓨터 최저 전압', true], ['var(--sol-b)', '지금 전류']])),
      h('div', { class: 'w-side' }, h('div', {}, '공급 전압'), pickV.el, n.el, stall.el, idle.el, adapter.el, wire.el, minV.el, load.el, ro)),
      note('b02_power.py(서보 6개, 평소 0.15A, 정지 2.0A, 5V)와 b03_wire_drop.py(왕복 0.1Ω, 컴퓨터 최저 4.75V)의 값이 처음 값입니다. 가로는 전선에 흐르는 전류(A), 세로는 전선 끝에 남는 전압(V)입니다.'));
    const C = chart(box, { l: 40, b: 24 });
    let S;
    C.draw = (c) => {
      const top = Math.ceil(volt + 0.5), bottom = Math.max(0, Math.floor(Math.min(volt - 15 * wire.get(), minV.get()) - 0.5));
      C.set(0, 15, bottom, top);
      C.grid(c, ticks(0, 15, 3), ticks(bottom, top, top - bottom > 6 ? 2 : 1), (x) => x + 'A', (y) => y + 'V');
      C.rect(0, bottom, 15, Math.min(minV.get(), top), c.bad, 0.08);
      C.path([[0, minV.get()], [15, minV.get()]], c.bad, 1.4, [5, 4]);
      C.path([[0, volt], [15, volt - 15 * wire.get()]], c.accent, 2.2);
      C.path([[load.get(), bottom], [load.get(), top]], c.b, 1.6);
      C.dot(load.get(), S.endV, 4, S.endV >= minV.get() ? c.good : c.bad);
      if (S.maxI > 0 && S.maxI < 15) C.dot(S.maxI, minV.get(), 3.5, c.ink);
    };
    function upd() {
      if (minV.get() > volt) minV.set(volt);
      S = M.power({ n: n.get(), idle: idle.get(), stall: stall.get(), volt, adapter: adapter.get(), wireR: wire.get(), minV: minV.get(), load: load.get() });
      const okV = S.endV >= minV.get();
      ro.innerHTML = esc(`평소: ${n.get()} × ${f(idle.get())}A = ${f(S.normalI)}A, ${f(S.normalP, 1)}W\n모두 막힘: ${n.get()} × ${f(stall.get(), 1)}A = `) + span('hl', `${f(S.stallI, 1)}A, ${f(S.stallP, 0)}W`) +
        esc(` ← 어댑터는 이것을 기준으로\n${f(adapter.get(), 1)}A 어댑터: 함께 막혀도 버티는 서보 ⌊${f(adapter.get(), 1)} / ${f(stall.get(), 1)}⌋ = `) +
        span(S.held >= n.get() ? 'ok' : 'bad', `${S.held}개`) + esc(`\n전선 끝: ${f(volt, 1)} - ${f(load.get(), 1)} × ${f(wire.get())} = `) +
        span(okV ? 'ok' : 'bad', `${f(S.endV)}V ${okV ? '[O]' : '[X] 컴퓨터 재부팅'}`) +
        esc(`\n버티는 최대 전류: (${f(volt, 1)} - ${f(minV.get())}) / ${f(wire.get())} = ${f(S.maxI, 1)}A\n전선의 열: ${f(load.get(), 1)}² × ${f(wire.get())} = ${f(S.heat, 1)}W`);
      C.render();
    }
    upd();
  }

  /* ======================= 21차시 7.2: PWM servo ======================= */
  function wPwm(root) {
    shell(root, 'PWM 서보: 각도를 펄스 폭으로', '20ms마다 한 번 켜지는 펄스의 폭이 각도입니다');
    let kind = 's180';
    const KINDS = { s180: [1.0, 2.0, 180], s270: [0.5, 2.5, 270] };
    const box = canvasBox('strip'), ro = readout();
    const ang = slider('ch7-pwm-ang', '각도', 0, 180, 1, 45, '°', upd, 0);
    const pickK = choice([['s180', '1.0~2.0ms, 180°'], ['s270', '0.5~2.5ms, 270°']], kind, (k) => { kind = k; ang.setMax(KINDS[k][2]); if (ang.get() > KINDS[k][2]) ang.set(KINDS[k][2]); upd(); });
    root.append(h('div', { class: 'w-grid stack' }, box, h('div', { class: 'w-side' }, pickK.el, ang.el, ro)),
      note('b04_pwm_servo.py와 lab21c_pwm.py의 식입니다. 폭 = 최소 폭 + (최대 폭 - 최소 폭) × 각도 / 범위, 듀티 = 폭 / 20ms. 가로는 시간 0~60ms입니다.'));
    const C = chart(box, { l: 30, b: 22, t: 16 });
    let S;
    C.draw = (c) => {
      C.set(0, 60, -0.6, 6.2);
      C.grid(c, ticks(0, 60, 10), [0, 5], (x) => x + 'ms', (y) => y + 'V');
      const pts = [];
      for (let p = 0; p < 3; p++) { const t0 = p * 20; pts.push([t0, 0], [t0, 5], [t0 + S.width, 5], [t0 + S.width, 0], [t0 + 20, 0]); }
      C.path(pts, c.accent, 2);
      C.text(`폭 ${f(S.width, 3)}ms`, C.X(S.width) + 6, C.Y(5) - 2, c.b, 'left', 11, true, 'bottom');
    };
    function upd() {
      const [lo, hi, range] = KINDS[kind];
      S = M.pwm(lo, hi, range, ang.get());
      ro.innerHTML = esc(`폭 = ${f(lo, 1)} + ${f(hi - lo, 1)} × ${ang.get()} / ${range} = `) + span('hl', `${f(S.width, 3)}ms`) +
        esc(`\n듀티 = ${f(S.width, 3)} / 20 = ${f(S.duty * 100, 3)}%  (파이썬 출력의 소수 한 자리는 딱 절반이면 짝수 쪽으로 반올림)\n1μs 해상도 = ${range} / ${f((hi - lo) * 1000, 0)} = ${f(S.res, 3)}°`);
      C.render();
    }
    upd();
  }

  /* ======================= 21차시 7.2: DC motor duty ======================= */
  function wDc(root) {
    shell(root, 'DC 모터: 듀티가 곧 세기', '12V를 20kHz로 켰다 끄면 모터는 평균만 느낍니다');
    const box = canvasBox('short'), ro = readout();
    const duty = slider('ch7-dc-duty', '듀티', 0, 1, 0.01, 0.5, '', upd, 2);
    root.append(h('div', { class: 'w-grid stack' }, box, legend([['var(--accent)', '모터 속도(rad/s)'], ['var(--ghost)', '끝 속도 K × D × V', true]]), h('div', { class: 'w-side' }, duty.el, ro)),
      note('b06_dc_duty.py를 그대로 옮겼습니다. 펄스 하나를 20조각(2.5μs)으로 나눠 0.3초 동안 1차 지연 τ dω/dt = K V - ω를 오일러 방법으로 풉니다(K = 25rad/s/V, τ = 0.05초). 속도와 흔들림은 마지막 0.005초의 평균과 최댓값 - 최솟값입니다.'));
    const C = chart(box, { l: 40 });
    let S;
    C.draw = (c) => {
      C.set(0, 0.3, 0, 320);
      C.grid(c, ticks(0, 0.3, 0.05), ticks(0, 300, 100), (x) => f(x, 2) + 's', (y) => String(y));
      const target = 25 * S.meanV;
      C.path([[0, target], [0.3, target]], c.ghost, 1.4, [5, 4]);
      const pts = [];
      for (let k = 0; k < S.hist.length; k += 300) pts.push([k * S.dt, S.hist[k]]);
      pts.push([0.3, S.hist[S.hist.length - 1]]);
      C.path(pts, c.accent, 2);
    };
    function upd() {
      S = M.dc(duty.get());
      ro.innerHTML = esc(`평균 전압 ${f(duty.get())} × 12 = ${f(S.meanV, 1)}V\n0.3초 뒤 속도 `) + span('hl', `${f(S.speed, 1)}rad/s`) +
        esc(`  (흔들림 ${f(S.ripple, 2)}rad/s)\n끝 속도 K × D × V = 25 × ${f(duty.get())} × 12 = ${f(25 * S.meanV, 1)}, 0.3초는 τ의 6배라 × (1 - e⁻⁶) = ${f(25 * S.meanV * (1 - Math.exp(-6)), 2)}`);
      C.render();
    }
    upd();
  }

  /* ======================= 22차시 7.3: bytes and time on the wire ======================= */
  function wUart(root) {
    shell(root, '서보 n개 한 주기, 선 위의 시간', '따로따로 보낼 때와 SYNC로 묶을 때를 50Hz 한 주기(20ms)와 견줍니다');
    let baud = 1000000;
    const box = canvasBox('strip'), ro = readout();
    const n = slider('ch7-ua-n', '서보 수', 1, 12, 1, 6, '개', upd, 0);
    const pickB = choice([[115200, '115,200bps'], [500000, '500,000bps'], [1000000, '1,000,000bps']], baud, (k) => { baud = +k; upd(); });
    root.append(h('div', { class: 'w-grid stack' }, box, legend([['var(--accent)', '컴퓨터가 보낸 패킷'], ['var(--sol-b)', '서보의 응답'], ['var(--bad)', '50Hz 한 주기 20ms', true]]),
      h('div', { class: 'w-side' }, pickB.el, n.el, ro)),
      note('b07_uart_time.py의 셈입니다. 바이트 하나는 시작 1 + 데이터 8 + 정지 1 = 10비트. 따로따로는 서보마다 WRITE 9 + 응답 6 + READ 8 + 응답 8 = 31바이트, 함께는 SYNC_WRITE 7 + 3n + 1, SYNC_READ 7 + n + 1, 응답 8n바이트입니다. 서보가 대답을 준비하는 시간과 USB 변환기의 지연은 넣지 않았습니다.'));
    const C = chart(box, { l: 62, b: 22 });
    let S;
    C.draw = (c) => {
      const end = Math.max(20, S.sepUs / 1000) * 1.04;
      C.set(0, end, 0, 2);
      C.grid(c, ticks(0, end, end > 60 ? 20 : end > 30 ? 10 : 5), [], (x) => x + 'ms', null);
      const row = (y, parts) => { let t = 0; parts.forEach(([N, reply]) => { const d = N * 10 / baud * 1000; C.rect(t, y - 0.32, t + d, y + 0.32, reply ? c.b : c.accent, 0.85); t += d; }); };
      const sepParts = [], synParts = [[7 + 3 * n.get() + 1, false], [7 + n.get() + 1, false]];
      for (let i = 0; i < n.get(); i++) sepParts.push([9, false], [6, true], [8, false], [8, true]);
      for (let i = 0; i < n.get(); i++) synParts.push([8, true]);
      row(1.45, sepParts); row(0.55, synParts);
      C.text('따로따로', C.m.l - 6, C.Y(1.45), c.ink, 'right', 11, true);
      C.text('함께', C.m.l - 6, C.Y(0.55), c.ink, 'right', 11, true);
      C.path([[20, 0], [20, 2]], c.bad, 1.5, [5, 4]);
    };
    function upd() {
      S = M.uart(n.get(), baud);
      const line = (name, N, us) => `${name} ${N}바이트 = ${f(us / 1000, 2)}ms → 선만 보면 최대 ${f(1e6 / us, 0)}Hz, 20ms의 ${f(us / 200, 1)}%`;
      ro.innerHTML = esc(`바이트 하나 ${f(S.byteUs, 1)}μs\n`) + span('hl', line('따로따로', S.sep, S.sepUs)) + '\n' + span('b2', line('함께   ', S.syn, S.synUs));
      C.render();
    }
    upd();
  }

  /* ======================= 22차시 7.3: byte order and negative numbers ======================= */
  function wBytes(root) {
    shell(root, '바이트 실험실', '한 숫자를 두 바이트로 나누고, 순서와 음수 표현을 바꿔 읽어 봅니다');
    let bit = 15;
    const ro = readout(), cells = h('div', { class: 'w7-cells' });
    const input = h('input', { type: 'number', id: 'ch7-by-v', min: -32767, max: 65535, step: 1, value: 2388 });
    input.addEventListener('input', upd);
    const pickR = choice([[15, '위치 레지스터(15번 비트)'], [11, '영점 보정(11번 비트)']], bit, (k) => { bit = +k; upd(); });
    const presets = h('div', { class: 'row' }, ...[2388, 1000, -100, -300, -1147].map((v) => button(String(v), () => { input.value = v; upd(); })));
    root.append(h('div', { class: 'w-grid' }, h('div', { class: 'w-side' }, h('label', { for: 'ch7-by-v' }, '값 '), input, presets, pickR.el, cells),
      h('div', { class: 'w-side' }, ro)),
      note('b08_bytes.py와 feetech.py의 encode_value, decode_value입니다. 위치는 15번 비트, 영점 보정은 11번 비트가 부호인 부호-크기이고, 작은 자리를 먼저 보냅니다(리틀 엔디언). 칸은 레지스터에 실제로 들어가는 16비트이고 빨간 칸이 부호 비트입니다.'));
    function upd() {
      const v = Math.trunc(Number(input.value) || 0);
      const L = M.byteLab(v, bit);
      cells.replaceChildren(h('div', { class: 'w7-cap' }, `레지스터의 16비트 0x${L.pattern.toString(16).padStart(4, '0')}`),
        h('div', { class: 'w7-grid16' }, ...Array.from({ length: 16 }, (_, i) => { const b = 15 - i; return h('span', { class: (b === bit ? 'sign ' : '') + ((L.pattern >> b) & 1 ? 'one' : '') }, String((L.pattern >> b) & 1)); })),
        h('div', { class: 'w7-cap' }, `선 위 순서: ${M.hex(L.stored)} (작은 자리 먼저)`));
      if (!L.fits) { ro.innerHTML = span('bad', `${v}: 크기가 2^${bit} = ${2 ** bit} 이상이라 이 레지스터에 담을 수 없습니다.`); return; }
      ro.innerHTML = esc(`작은 자리 먼저(little): `) + span('hl', M.hex(L.stored)) + esc(`\n큰 자리 먼저(big)    : ${M.hex(L.big)}\n거꾸로 읽으면        : ${L.reversed}\n`) +
        (v < 0 ? esc(`부호-크기(15번 비트) : ${L.sm.toString(2).padStart(16, '0')} = 0x${L.sm.toString(16)}\n2의 보수            : ${L.tc.toString(2).padStart(16, '0')} = 0x${L.tc.toString(16)}\n`) +
          esc('부호-크기를 2의 보수로 읽으면: ') + span('bad', String(L.smAsTc)) + esc(`\n2의 보수로 썼다면 선 위: ${M.hex(L.tcBytes)}`) : esc('양수는 부호-크기와 2의 보수가 같습니다.'));
    }
    upd();
  }

  /* ======================= 22차시 7.4: checksum game ======================= */
  function wChecksum(root) {
    shell(root, '체크섬이 잡는 것과 놓치는 것', '응답 FF FF 01 04 00 50 08 A2의 비트를 눌러 뒤집어 보세요');
    let pkt = M.REPLY.slice();
    const NAMES = ['ID', '길이', '오류', '위치 아래', '위치 위', '체크섬'];
    const grid = h('div', { class: 'w7-bits' }), ro = readout();
    const st = M.flipStats();
    root.append(h('div', { class: 'w-grid' }, h('div', { class: 'w-side' }, grid,
      h('div', { class: 'row' }, button('위치 두 바이트 자리 바꾸기', () => { [pkt[5], pkt[6]] = [pkt[6], pkt[5]]; upd(); }),
        button('+1과 -1', () => { pkt[5] = (pkt[5] + 1) & 0xFF; pkt[6] = (pkt[6] + 255) & 0xFF; upd(); }), button('처음으로', () => { pkt = M.REPLY.slice(); upd(); }, true))),
    h('div', { class: 'w-side' }, ro)),
    note(`b11_checksum.py의 검사와 같습니다. 이 위젯이 셌더니 비트 하나 48가지는 놓친 것이 ${48 - st.single === 48 ? '없고' : `${st.single}개이고`}, 비트 둘 ${st.pairs}가지 가운데 ${st.pass2}가지(${f(st.pass2 / st.pairs * 100, 1)}%)가 통과합니다. 노트의 직접 계산(1128가지 중 50가지)과 같습니다.`));
    function upd() {
      grid.replaceChildren(h('span', { class: 'w7-cap' }, ''), ...[7, 6, 5, 4, 3, 2, 1, 0].map((b) => h('span', { class: 'w7-cap' }, String(b))),
        ...NAMES.flatMap((name, r) => [h('span', { class: 'w7-cap' }, name), ...[7, 6, 5, 4, 3, 2, 1, 0].map((b) => {
          const on = (pkt[2 + r] >> b) & 1, changed = ((pkt[2 + r] ^ M.REPLY[2 + r]) >> b) & 1;
          const bt = h('button', { type: 'button', class: (on ? 'one ' : '') + (changed ? 'flip' : ''), 'aria-label': `${name} ${b}번 비트` }, String(on));
          bt.addEventListener('click', () => { pkt[2 + r] ^= 1 << b; upd(); });
          return bt;
        })]));
      const R = M.checkReply(pkt), inRange = R.pos >= 0 && R.pos <= 4095;
      ro.innerHTML = esc(`받은 응답 ${M.hex(pkt).toUpperCase()}\n합 ${pkt.slice(2, 7).join(' + ')} = ${R.sum}\n계산한 체크섬 0x${R.exp.toString(16).padStart(2, '0')}, 받은 체크섬 0x${pkt[7].toString(16).padStart(2, '0')}\n`) +
        (R.pass ? span('ok', '통과: 체크섬이 맞습니다') : span('bad', '잡음: 체크섬이 틀렸다(bad checksum)')) +
        esc(`\n읽힌 위치 ${R.pos} `) + (inRange ? span('ok', '(0~4095 안)') : span('bad', '(0~4095 밖, 범위 검사로 잡을 값)'));
    }
    upd();
  }

  /* ======================= 23차시 7.5: the fake servo's step response ======================= */
  function wStep(root) {
    shell(root, '가짜 서보의 계단 응답', '1500에서 2500으로: 최대 속도로 곧게 가다가 1차 지연으로 휩니다');
    const box = canvasBox('short'), ro = readout();
    const tau = slider('ch7-st-tau', '시간 상수 τ', 0.02, 0.2, 0.01, 0.05, 's', upd, 2);
    const vmax = slider('ch7-st-v', '최대 속도', 500, 6000, 100, 3000, '', upd, 0);
    const align = check('ch7-st-align', '토크를 켜기 전에 목표를 지금 위치로 맞춤', true, upd);
    const old = slider('ch7-st-old', '남아 있던 옛 목표', 0, 4095, 1, 2500, '', upd, 0);
    const delay = slider('ch7-st-delay', '새 목표까지 걸린 시간', 0, 0.3, 0.01, 0, 's', upd, 2);
    root.append(h('div', { class: 'w-grid stack' }, box, legend([['var(--accent)', '축의 위치(눈금)'], ['var(--ghost)', '목표 2500', true], ['var(--sol-b)', '0.1초마다 읽은 값']]),
      h('div', { class: 'w-side' }, tau.el, vmax.el, h('div', { class: 'row' }, align.el), old.el, delay.el, ro)),
      note('fake_servo.py의 움직이기를 1ms씩 그대로 계산합니다. 처음 값은 b12_first_talk.py와 같습니다. 아래 두 칸은 "맞춤"을 끌 때만 쓰입니다. 가상 시계에서는 토크를 켠 뒤 새 목표가 닿기까지 시간이 흐르지 않아(0초) lab23c처럼 결과가 같지만, 진짜 팔에서는 그동안 옛 목표로 달려갑니다. 옛 목표를 3500, 시간을 0.1초로 해 보세요.'));
    const C = chart(box, { l: 44 });
    let S;
    C.draw = (c) => {
      const ys = S.curve.map((p) => p[1]), lo = Math.min(1500, ...ys), hi = Math.max(2500, ...ys);
      const y0 = Math.floor((lo - 100) / 500) * 500, y1 = Math.ceil((hi + 100) / 500) * 500;
      C.set(0, 0.7, y0, y1);
      C.grid(c, ticks(0, 0.7, 0.1), ticks(y0, y1, (y1 - y0) > 2000 ? 1000 : 500), (x) => f(x, 1) + 's', (y) => String(y));
      C.path([[0, 2500], [0.7, 2500]], c.ghost, 1.4, [5, 4]);
      if (S.t1 > 0) C.path([[S.t1, y0], [S.t1, y1]], c.ghost, 1, [2, 3]);
      C.path(S.curve, c.accent, 2);
      S.samples.forEach((v, i) => C.dot((i + 1) * 0.1, v, 3.5, c.b));
    };
    function upd() {
      old.input.disabled = delay.input.disabled = align.get();
      S = M.stepRun({ tau: tau.get(), vmax: vmax.get(), align: align.get(), old: old.get(), delay: delay.get() });
      const peakOld = !align.get() && delay.get() > 0 ? Math.max(...S.curve.map((p) => p[1])) : null;
      ro.innerHTML = esc('토크를 켜고 0.1, 0.2, 0.3, 0.4, 0.5초: ') + span('hl', S.samples.slice(0, 5).join(', ')) +
        esc(`\n곧은 구간: 남은 거리가 v_max × τ = ${f(vmax.get() * tau.get(), 0)}눈금이 될 때까지, t₁ = `) + (S.t1 > 0 ? esc(`(1000 - ${f(vmax.get() * tau.get(), 0)}) / ${vmax.get()} = ${f(S.t1, 4)}s`) : esc('없음(처음부터 휨)')) +
        (peakOld !== null && peakOld > 2510 ? '\n' + span('bad', `옛 목표 쪽으로 ${f(peakOld, 0)}까지 달려갔다가 돌아옵니다`) : '');
      C.render();
    }
    upd();
  }

  /* ======================= 23차시 7.6: calibration and zero error ======================= */
  function wCalib(root) {
    shell(root, '보정 따라 하기', '조립된 한가운데 → 영점 보정 → 범위 → 한계 밖 목표, 그리고 영점이 어긋나면');
    const box = canvasBox(), ro = readout();
    const center = slider('ch7-ca-c', '조립 가운데', 0, 4094, 1, 3100, '', upd, 0);
    const doCal = check('ch7-ca-on', '영점 보정을 쓴다', true, upd);
    const bias = slider('ch7-ca-b', '영점 어긋남', 0, 60, 1, 10, '눈금', upd, 0);
    const arm = slider('ch7-ca-l', '팔 길이', 0.1, 0.6, 0.01, 0.25, 'm', upd, 2);
    root.append(h('div', { class: 'w-grid' }, h('div', {}, box, legend([['var(--accent)', '손으로 돌린 범위(읽힌 값)'], ['var(--bad)', '0과 4095의 이음매'], ['var(--sol-b)', '한가운데에서 읽은 값']])),
      h('div', { class: 'w-side' }, center.el, h('div', { class: 'row' }, doCal.el), bias.el, arm.el, ro)),
      note('b14_calibrate.py처럼 사람이 축을 가운데 - 1100부터 + 1200까지 100씩 돌립니다. 영점 보정 = 한가운데에서 읽은 값 - 2047이고, 읽히는 위치 = (실제 위치 - 영점 보정) mod 4096입니다. 영점 보정을 끄고 가운데를 3100으로 두면 범위가 이음매를 넘어 최소·최대가 엉뚱해집니다. 손끝 오차는 b15_bias_effect.py의 호의 길이 식입니다.'));
    const C = chart(box, { l: 8, r: 8, t: 8, b: 8 });
    let S;
    C.draw = (c) => {
      C.set(-1.25, 1.25, -1.25, 1.25);
      const cx = C.X(0), cy = C.Y(0), R = Math.min(C.w, C.h) * 0.36, ctx = C.ctx;
      const at = (tick, r = R) => { const a = tick / 4096 * 2 * Math.PI - Math.PI / 2; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; };
      ctx.save(); ctx.strokeStyle = c.rule; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 2 * Math.PI); ctx.stroke();
      ctx.strokeStyle = c.accent; ctx.lineWidth = 10; ctx.lineCap = 'butt';
      for (let i = 1; i < S.reads.length; i++) {
        let a0 = S.reads[i - 1], a1 = S.reads[i];
        if (a1 < a0) a1 += 4096;
        ctx.beginPath(); ctx.arc(cx, cy, R, a0 / 4096 * 2 * Math.PI - Math.PI / 2, a1 / 4096 * 2 * Math.PI - Math.PI / 2); ctx.stroke();
      }
      ctx.restore();
      const [sx0, sy0] = at(0, R - 14), [sx1, sy1] = at(0, R + 14);
      C.ctx.save(); C.ctx.strokeStyle = c.bad; C.ctx.lineWidth = 3; C.ctx.beginPath(); C.ctx.moveTo(sx0, sy0); C.ctx.lineTo(sx1, sy1); C.ctx.stroke(); C.ctx.restore();
      for (const t of [0, 1024, 2047, 3072]) { const [x, y] = at(t, R + 24); C.text(String(t), x, y, t === 2047 ? c.ink : c.ink2, 'center', 11, t === 2047); }
      const [mx, my] = at(S.reread, R - 22);
      C.ctx.save(); C.ctx.fillStyle = c.b; C.ctx.beginPath(); C.ctx.arc(mx, my, 5, 0, 2 * Math.PI); C.ctx.fill(); C.ctx.restore();
      C.text(`${S.min} ~ ${S.max}`, cx, cy, S.wraps ? c.bad : c.ink, 'center', 13, true);
    };
    function upd() {
      S = M.calib({ center: center.get(), calibrated: doCal.get() });
      const B = M.bias(bias.get(), arm.get());
      ro.innerHTML = esc(`한가운데에서 읽은 값 ${S.reading0}\n영점 보정 = ${S.reading0} - 2047 = `) + span('hl', doCal.get() ? String(S.offset) : '0 (쓰지 않음)') +
        (doCal.get() ? esc(`\n  부호-크기(11번 비트) 두 바이트 ${M.hex(S.bytes)}\n  패킷 ${M.hex(S.packet)}`) : '') +
        esc(`\n다시 읽으면 ${S.reread}\n움직인 범위 `) + span(S.wraps ? 'bad' : 'ok', `${S.min} ~ ${S.max}${S.wraps ? ' (이음매를 넘어 엉뚱한 범위)' : ''}`) +
        esc(`\n목표 4000을 보내면 멈춘 곳 ${S.stop}\n영점 ${bias.get()}눈금 어긋남 = ${f(B.deg, 2)}° → ${f(arm.get(), 2)}m 팔 끝 약 `) + span('b2', `${f(B.mm, 1)}mm`) + esc(' 빗나감');
      C.render();
    }
    upd();
  }

  /* ======================= 24차시 7.7: the 50 Hz loop ======================= */
  function wLoop(root) {
    shell(root, '50Hz 고리와 한 주기 제한', '한 주기에 앞서는 거리 L을 바꾸면 도착 시간과 가장 빠른 속도가 바뀝니다');
    let T = 0.02;
    const boxA = canvasBox('short'), boxB = canvasBox('short'), ro = readout();
    const lim = slider('ch7-lp-l', '한 주기 제한 L', 1, 30, 1, 5, '°', upd, 0);
    const tau = slider('ch7-lp-tau', '시간 상수 τ', 0.02, 0.2, 0.01, 0.05, 's', upd, 2);
    const pickT = choice([[0.01, '100Hz'], [0.02, '50Hz'], [0.05, '20Hz']], T, (k) => { T = +k; upd(); });
    root.append(h('div', { class: 'w-grid stack' }, boxA, legend([['var(--ghost)', '원하는 각도', true], ['var(--sol-a)', '한 번에 보냄'], ['var(--sol-b)', `L만큼씩 제한`]]),
      boxB, legend([['var(--ghost)', '1Hz 사인 목표', true], ['var(--accent)', '읽은 위치']]), h('div', { class: 'w-side' }, pickT.el, lim.el, tau.el, ro)),
      note('b16_loop.py를 그대로 옮겼습니다(가짜 서보 셋, 최대 속도 3000눈금/초). 주기마다 읽고, 보내고, 가상 시계를 한 주기 돌립니다. 처음 값은 b16의 출력(0.42초, 264, 1.10초, 83, 28.7도, 59ms)과 같고, L을 10도로 하면 lab24a_limit.py(0.60초, 167)와 같습니다. 가로는 시간(초), 세로는 각도(도)입니다.'));
    const A = chart(boxA, { l: 38 }), Bc = chart(boxB, { l: 38 });
    let S;
    A.draw = (c) => {
      A.set(0, 2, -5, 100); A.grid(c, ticks(0, 2, 0.25), [0, 30, 60, 90], (x) => (x % 0.5 ? '' : f(x, 1) + 's'), (y) => y + '°');
      const st = (col) => S.deg.flatMap((r, i) => (i ? [[r[0], S.deg[i - 1][col]], [r[0], r[col]]] : [[r[0], r[col]]]));
      A.path(st(1), c.ghost, 1.4, [5, 4]);
      A.path(S.deg.map((r) => [r[0], r[2]]), c.a, 2); A.path(S.deg.map((r) => [r[0], r[3]]), c.b, 2);
    };
    Bc.draw = (c) => {
      Bc.set(0, 2, -36, 36); Bc.grid(c, ticks(0, 2, 0.25), [-30, 0, 30], (x) => (x % 0.5 ? '' : f(x, 1) + 's'), (y) => y + '°');
      Bc.path(S.deg.map((r) => [r[0], r[4]]), c.ghost, 1.4, [5, 4]); Bc.path(S.deg.map((r) => [r[0], r[5]]), c.accent, 2);
    };
    function upd() {
      S = M.loopRun({ limitDeg: lim.get(), T, tau: tau.get() });
      const arr = (v) => (v === null ? '도착 못 함(2초 안)' : `89도 도착 ${f(v, 2)}초 뒤`);
      ro.innerHTML = span('a', `한 번에: ${arr(S.arrive1)}, 가장 빠를 때 초당 ${f(S.peak1, 0)}도`) + '\n' +
        span('b2', `${lim.get()}도씩 제한: ${arr(S.arrive2)}, 가장 빠를 때 초당 ${f(S.peak2, 0)}도`) +
        esc(`\n  근사 L(1 - e^(-T/τ))/T = ${f(S.L / TPD, 2)} × ${f(1 - Math.exp(-T / tau.get()), 3)} / ${T} = ${f(S.approx, 0)}도/초 (L = ${S.L}눈금)\n1Hz 사인: 크기 ${f(S.amp, 1)}도(목표 30도), 목표보다 ${f(S.lagMs, 0)}ms 늦다`);
      A.render(); Bc.render();
    }
    upd();
  }

  /* ======================= 24차시 7.8: retry ======================= */
  function wRetry(root) {
    shell(root, '재시도의 값과 대가', '실패 확률 p^(k+1)은 빠르게 줄지만, 시간 초과 한 번이 박자 여럿을 먹습니다');
    const box = canvasBox('strip'), ro = readout();
    const p = slider('ch7-rt-p', '한 번 실패 확률 p', 0.01, 0.5, 0.001, 0.143, '', upd, 3);
    const k = slider('ch7-rt-k', '재시도 k', 0, 5, 1, 2, '번', upd, 0);
    const wait = slider('ch7-rt-w', '기다림', 10, 200, 5, 50, 'ms', upd, 0);
    const per = slider('ch7-rt-T', '제어 주기', 5, 50, 1, 20, 'ms', upd, 0);
    const pre = h('div', { class: 'row' }, button('b17: p = 0.143', () => { p.set(0.143); upd(); }), button('lab24b: p = 0.239', () => { p.set(0.239); upd(); }), button('설정값 0.15', () => { p.set(0.15); upd(); }));
    root.append(h('div', { class: 'w-grid stack' }, box, legend([['var(--accent)', '1000번 중 끝까지 실패한 기대 횟수(세로는 로그 눈금)'], ['var(--sol-b)', '고른 k']]),
      h('div', { class: 'w-side' }, pre, p.el, k.el, wait.el, per.el, ro)),
      note('시도마다 실패가 서로 상관없다고(독립) 보는 11-23판 56쪽의 식입니다. 실행 결과는 b17이 143, 20, 4번, lab24b가 239, 59, 14번이었습니다. 선이 빠져 실패가 붙어 다니면 이 계산은 맞지 않습니다.'));
    const C = chart(box, { l: 44, b: 22 });
    C.draw = (c) => {
      C.set(-0.6, 5.6, -2, 3);
      C.grid(c, [0, 1, 2, 3, 4, 5], [-2, -1, 0, 1, 2, 3], (x) => `k=${x}`, (y) => (y < 0 ? String(10 ** y) : String(10 ** y)));
      for (let i = 0; i <= 5; i++) {
        const v = M.retry(p.get(), i).per1000, top = Math.max(Math.log10(v), -2);
        C.rect(i - 0.3, -2, i + 0.3, top, i === k.get() ? c.b : c.accent, 0.85);
        C.text(v >= 10 ? f(v, 0) : v >= 0.1 ? f(v, 1) : v.toExponential(0), C.X(i), C.Y(top) - 3, c.ink, 'center', 10.5, i === k.get(), 'bottom');
      }
    };
    function upd() {
      const R = M.retry(p.get(), k.get()), beats = wait.get() / per.get();
      ro.innerHTML = esc(`끝까지 실패할 확률 p^(k+1) = ${f(p.get(), 3)}^${k.get() + 1} = ${f(R.fail * 100, 3)}%\n1000번 읽으면 기대 실패 `) + span('hl', `${f(R.per1000, 1)}번`) +
        esc(`\n읽기 한 번의 평균 시도 1 + p + … + p^k = ${f(R.attempts, 3)}번\n시간 초과 한 번 = ${wait.get()}ms ÷ ${per.get()}ms = `) + span(beats > 1 ? 'bad' : 'ok', `${f(beats, 1)}박자`);
      C.render();
    }
    upd();
  }

  /* ======================= 24차시 7.9: fake IMU ======================= */
  function wImu(root) {
    shell(root, '가짜 IMU에서 기울기 읽기', '롤과 피치를 바꾸면 중력 벡터, 받은 6바이트, 되찾은 각도가 바뀝니다');
    const box = canvasBox('strip'), ro = readout();
    const roll = slider('ch7-im-r', '롤 φ', -90, 90, 1, 20, '°', upd, 0);
    const pitch = slider('ch7-im-p', '피치 ϑ', -89, 89, 1, -10, '°', upd, 0);
    const ay = slider('ch7-im-a', '움직임 a_y', -0.5, 0.5, 0.01, 0, 'g', upd, 2);
    root.append(h('div', { class: 'w-grid stack' }, box, h('div', { class: 'w-side' }, roll.el, pitch.el, ay.el, ro)),
      note('b18_imu.py, lab24c_imu.py와 같은 계산입니다. 가만히 있는 칩은 중력만 재어 a = (-sin ϑ, sin φ cos ϑ, cos φ cos ϑ)이고, 감도 16384(1g)로 반올림해 빅 엔디언 2의 보수로 담습니다. "움직임 a_y"는 예제에 없는 가정입니다. 팔이 옆으로 가속하면 그만큼이 y축에 더해져 롤이 틀리게 나옵니다(8장 칼만 필터로 이어지는 문제).'));
    const C = chart(box, { l: 30, r: 30, t: 8, b: 8 });
    let S;
    C.draw = (c) => {
      C.set(-1.6, 1.6, -0.5, 3.5);
      [['a_x', 0], ['a_y', 1], ['a_z', 2]].forEach(([name, i]) => {
        const y = 2.6 - i * 1.1, v = S.acc[i];
        C.rect(Math.min(0, v), y - 0.3, Math.max(0, v), y + 0.3, i === 1 && ay.get() ? c.b : c.accent, 0.85);
        C.text(name, C.X(-1.6) + 2, C.Y(y), c.ink2, 'left', 11, true);
        C.text(f(v, 4) + 'g', C.X(v) + (v >= 0 ? 6 : -6), C.Y(y), c.ink, v >= 0 ? 'left' : 'right', 11);
      });
      C.path([[0, -0.3], [0, 3.3]], c.ink2, 1);
      for (const g of [-1, 1]) C.path([[g, -0.3], [g, 3.3]], c.grid, 1, [3, 3]);
    };
    function upd() {
      S = M.imu(roll.get(), pitch.get(), ay.get());
      const er = S.roll - roll.get();
      ro.innerHTML = esc(`정수 ${S.raw.join(', ')} (÷ 16384 = g)\n받은 바이트 `) + span('hl', M.hex(S.bytes)) +
        esc(`\n롤 = atan2(a_y, a_z) = ${f(S.roll, 2)}°, 피치 = atan2(-a_x, √(a_y² + a_z²)) = ${f(S.pitch, 2)}°`) +
        (Math.abs(er) > 0.05 ? '\n' + span('bad', `움직임 가속 때문에 롤이 ${f(er, 2)}° 틀립니다`) : '');
      C.render();
    }
    upd();
  }

  /* ======================= 25차시 7.12: myCobot frames ======================= */
  function wMycobot(root) {
    shell(root, 'myCobot 프레임: 체크섬이 없다', '각도 6개를 프레임으로 만들고, 대답의 비트 하나를 뒤집어 봅니다');
    const ro = readout();
    const input = h('input', { type: 'text', id: 'ch7-mc-a', value: '0, 10, -20.5, 30, 0, 0', class: 'w7-text' });
    input.addEventListener('input', upd);
    const speed = slider('ch7-mc-s', '빠르기', 1, 100, 1, 50, '', upd, 0);
    let joint = 2, high = true, bit = 0;
    const pickJ = choice([1, 2, 3, 4, 5, 6].map((j) => [j, `${j}번`]), joint, (j) => { joint = +j; upd(); });
    const pickH = choice([['hi', '위 바이트'], ['lo', '아래 바이트']], 'hi', (k) => { high = k === 'hi'; upd(); });
    const bitS = slider('ch7-mc-b', '뒤집을 비트', 0, 7, 1, 0, '', () => { bit = bitS.get(); upd(); }, 0);
    root.append(h('div', { class: 'w-grid' }, h('div', { class: 'w-side' }, h('label', { for: 'ch7-mc-a' }, 'send_angles의 각도(도, 쉼표로 6개)'), input, speed.el,
      h('div', {}, '팔의 대답 [1.5, -90, 45.25, 0, 12, -180]에서 뒤집을 곳'), pickJ.el, pickH.el, bitS.el), h('div', { class: 'w-side' }, ro)),
      note('mycobot_protocol.py와 b22_mycobot_frames.py의 계산입니다. 프레임은 FE FE, 길이(데이터 수 + 2), 명령, 데이터, FA이고 각도는 100배 한 2바이트 정수를 큰 자리 먼저 2의 보수로 적습니다. 처음 값의 프레임은 b22가 pymycobot이 보낸 바이트(파일에 적힌 값)와 같다고 확인한 것입니다.'));
    function upd() {
      const nums = input.value.split(',').map((s) => Number(s.trim()));
      const ok = nums.length === 6 && nums.every((v) => Number.isFinite(v) && Math.abs(v) <= 327.67);
      const fr = ok ? M.mcFrame(0x22, [...M.mcAngleBytes(nums), speed.get()]) : null;
      const reply = M.mcFrame(0x20, M.mcAngleBytes([1.5, -90, 45.25, 0, 12, -180])), bad = reply.slice();
      const idx = 4 + (joint - 1) * 2 + (high ? 0 : 1);
      bad[idx] ^= 1 << bit;
      const angles = M.mcAngles(bad.slice(4, -1)), diff = angles[joint - 1] - [1.5, -90, 45.25, 0, 12, -180][joint - 1];
      ro.innerHTML = (ok ? esc('보낼 프레임 ') + span('hl', M.hex(fr)) + esc(`\n  FE FE | 길이 ${fr[2]} | 명령 22 | 각도 12바이트 | 빠르기 ${speed.get()} | FA`)
        : span('bad', '각도를 쉼표로 6개, -327.67~327.67 안에서 적어 주세요')) +
        esc(`\n\n대답 ${M.hex(reply)}\n뒤집은 뒤 ${M.hex(bad)}\n풀린 각도 [${angles.join(', ')}]\n`) +
        span('bad', `${joint}번 관절이 ${f(diff, 2)}도 틀렸는데 오류 없이 풀립니다`) + esc('\n같은 일을 Feetech 응답에 하면 체크섬이 잡습니다(bad checksum)');
    }
    upd();
  }

  /* ======================= 25차시 7.13: calibration table of the virtual SO-101 ======================= */
  function wSo101(root) {
    shell(root, '가상 SO-101의 보정 표', '조립 가운데와 범위에서 영점 보정과 최소·최대가 나오는 길');
    let j = 2;
    const ro = readout(), tbl = h('div', { class: 'tbl' });
    const center = slider('ch7-so-c', '조립 가운데', 1000, 3000, 1, ARM.center[j], '', upd, 0);
    const range = slider('ch7-so-r', '범위 ±', 10, 180, 1, ARM.range[j], '°', upd, 0);
    const pickJ = choice(ARM.names.map((name, i) => [i, `${i + 1} ${name}`]), j, (k) => { j = +k; center.set(ARM.center[j]); range.set(ARM.range[j]); upd(); });
    root.append(h('div', { class: 'w-grid stack' }, h('div', { class: 'w-side' }, pickJ.el, center.el, range.el, ro, tbl)),
      note('virtual_arm.py의 보정하기와 같은 셈입니다. 영점 보정 = 조립 가운데 - 2047, 최소·최대 = round(2047 ∓ 범위 × 4096/360)이고, 손목 돌리기(5번)는 한 바퀴를 다 써서 0~4095입니다. 아래 표는 b19_so101_setup.py의 값이고, 고른 관절의 줄만 슬라이더를 따라 바뀝니다.'));
    function upd() {
      const row = M.so101Row(center.get(), range.get(), j === 4);
      ro.innerHTML = esc(`영점 보정 = ${center.get()} - 2047 = `) + span('hl', String(row.offset)) +
        (j === 4 ? esc('\n손목 돌리기: 최소·최대 0~4095') : esc(`\n최소·최대 = round(2047 ∓ ${range.get()} × 11.378) = `) + span('hl', `${row.lo} ~ ${row.hi}`));
      const rows = ARM.names.map((name, i) => { const r = i === j ? row : M.so101Row(ARM.center[i], ARM.range[i], i === 4); return `<tr${i === j ? ' class="w7-on"' : ''}><td>${name}</td><td class="n">${i + 1}</td><td class="n">${r.offset}</td><td class="n">${r.lo}</td><td class="n">${r.hi}</td></tr>`; });
      tbl.innerHTML = `<table><thead><tr><th>관절</th><th class="n">ID</th><th class="n">영점 보정</th><th class="n">최소</th><th class="n">최대</th></tr></thead><tbody>${rows.join('')}</tbody></table>`;
    }
    upd();
  }

  /* ======================= 25차시 7.13: watchdog timeline ======================= */
  function wWatchdog(root) {
    shell(root, '감시견 타임라인', '선이 2.0~2.6초에 빠지고, 흩어진 실패 6주기가 있는 b21의 장면을 감시 한계를 바꿔 다시 돌립니다');
    const boxA = canvasBox('short'), boxB = canvasBox('strip'), ro = readout();
    const on = check('ch7-wd-on', '감시견 켬', true, upd);
    const lim = slider('ch7-wd-l', '감시 한계', 0.02, 1, 0.02, 0.1, 's', upd, 2);
    const pre = h('div', { class: 'row' }, ...[0.02, 0.1, 0.3, 0.7].map((v) => button(`${v}초`, () => { lim.set(v); on.input.checked = true; upd(); })));
    root.append(h('div', { class: 'w-grid stack' }, boxA, legend([['var(--ghost)', '궤적', true], ['var(--accent)', 'wrist_roll 참 각도'], ['var(--bad)', '읽기 실패와 선이 빠진 구간'], ['var(--sol-b)', '멈춘 시각']]),
      boxB, legend([['var(--accent)', '가장 빠른 관절의 속도(도/초)']]), h('div', { class: 'w-side' }, h('div', { class: 'row' }, on.el), pre, lim.el, ro)),
      note('b21_so101_faults.py의 고리를 옮겼습니다(가상 SO-101 6관절, 50Hz, 보정 값은 b19와 같음). 읽기가 실패한 주기는 b21과 같은 씨앗 7로 영문판을 WSL에서 돌려 기록한 36개(흩어진 6개: 0.02, 1.76, 1.84, 2.86, 4.44, 5.34초, 선이 빠진 30개)입니다. 0.1초와 0.3초는 b21, lab25a의 출력과, 0.02초와 0.7초는 노트의 "직접 바꿔 본 것"과 같습니다.'));
    const A = chart(boxA, { l: 38 }), Bc = chart(boxB, { l: 38 });
    let S;
    const band = (C, c, y0, y1) => { C.rect(2.0, y0, 2.6, y1, c.bad, 0.12); M.FAILED.filter((k) => k < 100 || k >= 130).forEach((k) => C.path([[k * 0.02, y0], [k * 0.02, y0 + (y1 - y0) * 0.08]], c.bad, 2)); };
    A.draw = (c) => {
      A.set(0, 6.5, -55, 55); A.grid(c, ticks(0, 6.5, 1), [-45, 0, 45], (x) => x + 's', (y) => y + '°'); band(A, c, -55, 55);
      const traj = []; for (let t = 0; t <= 6.5; t += 0.02) traj.push([t, M.targetPose(t)[4]]);
      A.path(traj, c.ghost, 1.4, [5, 4]);
      A.path(S.truths.map((r, k) => [k * 0.02, r[4]]), c.accent, 2);
      if (S.stoppedAt !== null) A.path([[S.stoppedAt, -55], [S.stoppedAt, 55]], c.b, 2);
    };
    Bc.draw = (c) => {
      Bc.set(0, 6.5, 0, 300); Bc.grid(c, ticks(0, 6.5, 1), [0, 100, 200, 300], (x) => x + 's', (y) => String(y)); band(Bc, c, 0, 300);
      Bc.path(S.speed.map((v, i) => [(i + 1) * 0.02, v]), c.accent, 1.8);
      if (S.stoppedAt !== null) Bc.path([[S.stoppedAt, 0], [S.stoppedAt, 300]], c.b, 2);
    };
    function upd() {
      lim.input.disabled = !on.get();
      S = M.watchdogRun({ watchdog: on.get(), limit: lim.get() });
      ro.innerHTML = (S.stoppedAt !== null ? span('b2', `[!] ${f(S.stoppedAt, 2)}초: 마지막 측정(${f(S.lastOkAtStop, 2)}초) 뒤 ${f(lim.get(), 2)}초가 지나 멈춤`) : esc(on.get() ? '감시견이 한 번도 울리지 않았습니다' : '감시견 끔')) +
        esc(`\n실패한 주기 36개(선이 빠진 30 + 흩어진 6), 통계 {'timeout': 100, 'checksum error': 46}\n가장 빠른 관절 속도: 끊기기 전 초당 ${f(S.before, 0)}도, 연결이 돌아온 뒤 `) +
        span(S.after > 150 ? 'bad' : 'ok', `초당 ${f(S.after, 0)}도`) + esc(`\n마지막 wrist_roll ${f(S.lastWrist, 1)}도`);
      A.render(); Bc.render();
    }
    upd();
  }

  const REGISTRY = { packet: wPacket, power: wPower, pwm: wPwm, dc: wDc, uart: wUart, bytes: wBytes, checksum: wChecksum, step: wStep,
    calib: wCalib, loop: wLoop, retry: wRetry, imu: wImu, mycobot: wMycobot, so101: wSo101, watchdog: wWatchdog };
  const style = document.createElement('style');
  style.textContent = '.w7-pick button,.w7-bits,.w7-grid16{font-family:var(--mono)}' +
    '.w7-bits{display:grid;grid-template-columns:max-content repeat(8,minmax(0,1fr));gap:3px;align-items:center;font-size:12px}' +
    '.w7-bits button{font:inherit;font-family:var(--mono);padding:4px 0;border:1px solid var(--rule);border-radius:4px;background:var(--paper);color:var(--ink);cursor:pointer;min-width:0}' +
    '.w7-bits button.one{background:var(--accent-soft)}.w7-bits button.flip{border-color:var(--bad);box-shadow:inset 0 0 0 1.5px var(--bad);color:var(--bad);font-weight:600}' +
    '.w7-cap{font-size:var(--t-xs);color:var(--ink-2);text-align:center;white-space:nowrap;padding-right:4px}.w7-bits .w7-cap:nth-child(9n+1){text-align:right}' +
    '.w7-grid16{display:grid;grid-template-columns:repeat(16,minmax(0,1fr));gap:2px;font-size:12px}' +
    '.w7-grid16 span{text-align:center;border:1px solid var(--rule);border-radius:3px;padding:2px 0;background:var(--paper)}' +
    '.w7-grid16 span.one{background:var(--accent-soft)}.w7-grid16 span.sign{border-color:var(--bad);color:var(--bad);font-weight:600}' +
    '.w7-grid16 span:nth-child(8){margin-right:4px}.w7-text{font-family:var(--mono);font-size:13px;width:100%;max-width:100%;padding:4px 6px;border:1px solid var(--rule);border-radius:5px;background:var(--paper);color:var(--ink)}' +
    '.widget tr.w7-on td{background:var(--accent-soft);font-weight:600}.ctl input:disabled{opacity:.45}' +
    '.legend{padding:0 2px}.legend span{display:inline-flex;align-items:center}';
  document.head.append(style);
  window.initWidgets = function () {
    let made = 0;
    document.querySelectorAll('.widget[data-widget]').forEach((el) => {
      const make = REGISTRY[el.dataset.widget];
      if (make && !el.children.length) { make(el); made++; }
    });
    const n = document.getElementById('widget-note');
    if (n && made) {
      n.textContent = `위젯 ${made}개(9바이트 패킷, 전원과 전압 강하, PWM 서보, DC 모터 듀티, 선 위의 시간, 바이트 실험실, 체크섬, 계단 응답, 보정, 50Hz 고리, 재시도, IMU, myCobot 프레임, SO-101 보정 표, 감시견)는 하드웨어 없이 영문판 코드의 계산을 자바스크립트로 옮긴 것입니다. 처음 값에서 위젯이 내는 숫자는 검증한 출력과 같은지 확인해 두었습니다.`;
    }
    const again = () => redraws.forEach((fn) => fn());
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again);
    new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  };
})();
