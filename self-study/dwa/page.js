/* Page "동적 창(DWA) 그림 풀이": deck page 81 (session 23, book section 14.5) and the class code (shown in its English rewrite,
   dynamic_window.py).

   Part 1 is the computation: a port of the class function dwa() and its rollout rollout_candidates (dynamic_window.py, the English
   rewrite of the class module), and of unicycle_step (motion_tools.py), written so that every floating-point operation happens in the same order as in
   numpy. test_dwa.js runs Part 1 in Node and compares it with data.json, which gen_data.py made by running the
   class code itself. Part 2 draws the figures in the browser; every number it shows comes from Part 1 or from the
   data embedded in the page. */
(function () {
  'use strict';

  /* ================= Part 1: the class computation ================= */
  const G = {};

  /* Python's round(): halves go to the even neighbour (round(2.5) == 2) */
  G.pyRound = (x) => {
    const r = Math.round(x);
    return Math.abs(x % 1) === 0.5 && r % 2 !== 0 ? r - 1 : r;
  };

  /* numpy.linspace: y[i] = i * step + start, and the last one is stop itself (endpoint=True) */
  G.linspace = (start, stop, num, endpoint = true) => {
    const div = endpoint ? num - 1 : num, delta = stop - start, out = new Array(num);
    if (div > 0) {
      const step = delta / div;
      for (let i = 0; i < num; i++) out[i] = step === 0 ? (i / div) * delta + start : i * step + start;
    } else {
      for (let i = 0; i < num; i++) out[i] = i * delta + start;
    }
    if (endpoint && num > 1) out[num - 1] = stop;
    return out;
  };

  /* numpy's float remainder: the result takes the sign of the divisor */
  G.pyMod = (a, b) => {
    let m = a % b;
    if (m !== 0) { if ((b < 0) !== (m < 0)) m += b; } else m = 0;
    return m;
  };
  /* motion_tools.wrap_angle */
  G.wrap = (a) => G.pyMod(a + Math.PI, 2 * Math.PI) - Math.PI;

  /* motion_tools.unicycle_step: the pose after holding (v, w) for dt seconds, along the exact arc */
  G.unicycle = (pose, v, w, dt) => {
    const x = pose[0], y = pose[1], th = pose[2];
    if (Math.abs(w) < 1e-9) return [x + v * dt * Math.cos(th), y + v * dt * Math.sin(th), th];
    const r = v / w, nth = th + w * dt;
    return [x + r * (Math.sin(nth) - Math.sin(th)), y - r * (Math.cos(nth) - Math.cos(th)), G.wrap(nth)];
  };

  /* the points of a round pillar, as b09_dwa_fan.py writes them (np.linspace(0, 2 pi, n, endpoint=False)) */
  G.pillar = (cx, cy, r, n) => G.linspace(0, 2 * Math.PI, n, false).map((a) => [cx + r * Math.cos(a), cy + r * Math.sin(a)]);

  /* the dynamic window: lines 29 and 30 of dynamic_window.py, before the grid */
  G.window = (vNow, wNow, P) => {
    const dv = P.acc_v * P.cycle, dw = P.acc_w * P.cycle;
    const raw = { v: [vNow - dv, vNow + dv], w: [wNow - dw, wNow + dw] };
    return { raw, v: [Math.max(P.v_min, raw.v[0]), Math.min(P.v_max, raw.v[1])], w: [Math.max(-P.w_max, raw.w[0]), Math.min(P.w_max, raw.w[1])] };
  };

  /* rollout_candidates for one candidate: theta turns first, then x and y move (Euler steps); the start pose is not kept */
  G.rollout = (pose, v, w, horizon, step) => {
    const n = G.pyRound(horizon / step), out = new Array(n);
    let x = pose[0], y = pose[1], th = pose[2];
    for (let k = 0; k < n; k++) {
      th = th + w * step;
      x = x + v * Math.cos(th) * step;
      y = y + v * Math.sin(th) * step;
      out[k] = [x, y, th];
    }
    return out;
  };

  /* the class function dwa(): every candidate of the window with the numbers the function computes.
     P: the constants of dynamic_window.py (params of data.json); opts.horizon overrides HORIZON; opts.weights overrides
     WEIGHTS. cand.reason: 'kept' (feasible), 'contact' (clearance <= 0) or 'too_fast' (clearance > 0 but
     v > sqrt(2 a clearance)). */
  G.dwa = (pose, vNow, wNow, goal, points, P, opts) => {
    const o = opts || {};
    const horizon = o.horizon === undefined ? P.horizon : o.horizon;
    const win = G.window(vNow, wNow, P);
    const gv = G.linspace(win.v[0], win.v[1], P.n_v), gw = G.linspace(win.w[0], win.w[1], P.n_w);
    const near = points.filter((p) => { const dx = p[0] - pose[0], dy = p[1] - pose[1]; return Math.sqrt(dx * dx + dy * dy) < P.sense_r; });
    const cands = [];
    for (let iw = 0; iw < gw.length; iw++) {
      for (let jv = 0; jv < gv.length; jv++) {
        const v = gv[jv], w = gw[iw], traj = G.rollout(pose, v, w, horizon, P.step);
        let best = Infinity, dStep = -1, dPoint = -1;
        if (near.length) {
          for (let k = 0; k < traj.length; k++) {
            for (let j = 0; j < near.length; j++) {
              const dx = traj[k][0] - near[j][0], dy = traj[k][1] - near[j][1], s = Math.sqrt(dx * dx + dy * dy);
              if (s < best) { best = s; dStep = k + 1; dPoint = j; }
            }
          }
        }
        const d = near.length ? best - P.body_r : P.clear_none;
        const vAllow = Math.sqrt(2 * P.acc_v * Math.max(d, 0));
        const ok = d > 0 && v <= vAllow;
        const end = traj[traj.length - 1], ex = end[0] - goal[0], ey = end[1] - goal[1];
        const endDist = Math.sqrt(ex * ex + ey * ey);
        cands.push({ i: iw * gv.length + jv, iw, jv, v, w, traj, d, dStep, dPoint, near: dPoint >= 0 ? near[dPoint] : null,
          reason: d <= 0 ? 'contact' : ok ? 'kept' : 'too_fast', ok, vAllow, stop: v * v / (2 * P.acc_v), end, endDist });
      }
    }
    const res = { pose, now: [vNow, wNow], win, gv, gw, cands, horizon, steps: G.pyRound(horizon / P.step), near };
    return G.score(res, o.weights || P.weights, P);
  };

  /* line 41 and the choice (lines 42 to 45); can be called again with other weights without rolling again */
  G.score = (res, weights, P) => {
    const cap = P.clear_cap;
    for (const c of res.cands) {
      c.tGoal = -weights.goal * c.endDist;
      c.tClear = weights.clear * Math.min(c.d, cap);
      c.tSpeed = weights.speed * c.v;
      c.raw = c.tGoal + c.tClear + c.tSpeed;
      c.score = c.ok ? c.raw : -Infinity;
    }
    let best = 0;
    for (let i = 1; i < res.cands.length; i++) if (res.cands[i].score > res.cands[best].score) best = i;
    const kept = res.cands.filter((c) => c.ok).sort((a, b) => b.raw - a.raw || a.i - b.i);
    const any = kept.length > 0;
    const count = (r) => res.cands.filter((c) => c.reason === r).length;
    Object.assign(res, {
      weights, best, blocked: !any, cmd: any ? [res.cands[best].v, res.cands[best].w] : [0, 0],
      rank: kept.map((c) => c.i), runner: kept.length > 1 ? kept[1].i : null, gap: kept.length > 1 ? kept[0].raw - kept[1].raw : null,
      nKept: kept.length, nContact: count('contact'), nTooFast: count('too_fast'),
      perV: res.gv.map((v, j) => {
        const col = res.cands.filter((c) => c.jv === j);
        return { v, kept: col.filter((c) => c.reason === 'kept').length, too_fast: col.filter((c) => c.reason === 'too_fast').length,
          contact: col.filter((c) => c.reason === 'contact').length };
      }),
    });
    res.nDropped = res.nContact + res.nTooFast;
    return res;
  };

  /* b10_dwa_vs_pp.py's loop on the page-81 scene: dwa() every 0.1 s with the last command as the current velocity,
     the pose moved by unicycle_step in 0.01 s steps, stop within 0.1 m of the goal (checked every 0.01 s) */
  G.runLoop = (P, scene, points) => {
    let pose = [0, 0, 0], v = scene.v, w = scene.w;
    const goal = scene.goal, cycles = [], path = [[0, 0]];
    let stopT = null, gapMin = Infinity, gapT = 0;
    for (let k = 0; k < 4000; k++) {
      const t = k * 0.01;
      const px = pose[0] - scene.pillar_c[0], py = pose[1] - scene.pillar_c[1];
      const gap = Math.sqrt(px * px + py * py) - scene.pillar_r - P.body_r;
      if (gap < gapMin) { gapMin = gap; gapT = t; }
      const gx = pose[0] - goal[0], gy = pose[1] - goal[1];
      if (Math.sqrt(gx * gx + gy * gy) < 0.1) { stopT = t; break; }
      if (k % 10 === 0) {
        const res = G.dwa(pose, v, w, goal, points, P);
        cycles.push({ k: k / 10, t, pose: pose.slice(), now: [v, w], best: res.best, cmd: res.cmd, blocked: res.blocked,
          nContact: res.nContact, nTooFast: res.nTooFast, win: res.win });
        v = res.cmd[0]; w = res.cmd[1];
      }
      pose = G.unicycle(pose, v, w, 0.01);
      path.push([pose[0], pose[1]]);
    }
    return { cycles, path, stopT, pose, gapMin, gapT };
  };

  /* a point on the exact arc of (v, w) from (0, 0) heading +x, after arc length s (for drawing the paper's rule) */
  G.arcPoint = (v, w, s) => {
    if (Math.abs(w) < 1e-12) return [s, 0];
    const r = v / w, a = s / r;
    return [r * Math.sin(a), r * (1 - Math.cos(a))];
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = G;
  if (typeof document === 'undefined') return;

  /* ================= Part 2: figures ================= */
  const DATA = JSON.parse(document.getElementById('dwa-data').textContent);
  const P = DATA.params, S = DATA.scene, NAMED = DATA.named;
  const NS = 'http://www.w3.org/2000/svg';
  const MINUS = '−';
  const $ = (id) => document.getElementById(id);
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  /* numbers as the page writes them: a real minus sign, no "-0.000" */
  const fx = (v, d) => { let s = Number(v).toFixed(d); if (/^-0(\.0*)?$/.test(s)) s = s.slice(1); return s.replace('-', MINUS); };
  const sg = (v, d) => { const s = fx(v, d); return s[0] === MINUS || /^0(\.0*)?$/.test(s) ? s : '+' + s; };
  const pairOf = (v, w) => `(${fx(v, 3)}, ${sg(w, 3)})`;
  const fill = (node, attrs, kids) => {
    for (const [k, v] of Object.entries(attrs || {})) if (v !== null && v !== undefined && v !== false) node.setAttribute(k, v);
    for (const kid of kids.flat()) if (kid !== null && kid !== undefined && kid !== false) node.append(kid);
    return node;
  };
  const el = (tag, attrs, ...kids) => fill(document.createElementNS(NS, tag), attrs, kids);      // SVG element
  const ht = (tag, attrs, ...kids) => fill(document.createElement(tag), attrs, kids);            // HTML element
  const textWidth = (s) => { let w = 0; for (const ch of String(s)) w += ch.charCodeAt(0) > 0x2E80 ? 12.7 : (ch === ' ' ? 3.8 : 7.4); return w; };
  const REASON = { kept: '남음', too_fast: '가까움', contact: '닿음' };
  const SHAPE = { kept: '●', too_fast: '▲', contact: '×' };
  const PILLAR_DN = G.pillar(S.pillar_c[0], DATA.var.pillar_dn.pillar_y, S.pillar_r, S.pillar_n);
  const API = window.__dwa = window.__dwa || {};
  API.G = G;
  API.figs = {};

  /* theme: the page follows the reader's setting, or the site's data-theme when it has one */
  const darkQ = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  const isDark = () => {
    const t = document.documentElement.getAttribute('data-theme');
    if (t === 'dark' || t === 'light') return t === 'dark';
    return Boolean(darkQ && darkQ.matches);
  };
  /* the score colour: one blue hue, pale to deep for low to high (dark theme: the same steps reversed) */
  const BLUE = ['#cce3fd', '#b6d5f8', '#9dc8f7', '#84b9f3', '#6aabf1', '#519ced', '#338ced', '#257de0', '#2370cd', '#1b64be', '#1757ac', '#0f4a96', '#0e3d7e'];
  const hexRgb = (hx) => [1, 3, 5].map((i) => parseInt(hx.slice(i, i + 2), 16));
  function heat(t) {
    const ramp = isDark() ? BLUE.slice().reverse() : BLUE;
    const x = clamp(t, 0, 1) * (ramp.length - 1), i = Math.min(Math.floor(x), ramp.length - 2), f = x - i;
    const a = hexRgb(ramp[i]), b = hexRgb(ramp[i + 1]);
    return `rgb(${a.map((c, k) => Math.round(c + (b[k] - c) * f)).join(',')})`;
  }
  const heatGradient = () => `linear-gradient(90deg, ${[0, 0.25, 0.5, 0.75, 1].map(heat).join(', ')})`;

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

  /* labels that step aside (the labeler of the depth page): each tries a few places round its point and takes the
     first free one; a name that cannot sit next to its own dot gets a thin line to it */
  function labeler(svg, W, H) {
    const taken = [], dots = [];
    const PAD = 2, LINE = 18;
    const free = (b) => b.x >= 2 && b.y >= 2 && b.x + b.w <= W - 2 && b.y + b.h <= H - 2 &&
      !taken.some((o) => b.x < o.x + o.w && o.x < b.x + b.w && b.y < o.y + o.h && o.y < b.y + b.h);
    const reach = (b, x, y) => Math.hypot(Math.max(b.x + PAD - x, 0, x - (b.x + b.w - PAD)), Math.max(b.y + 2 - y, 0, y - (b.y + b.h - 2)));
    const isDot = (x, y) => dots.some((q) => Math.abs(q[0] - x) < 1 && Math.abs(q[1] - y) < 1);
    const own = (b, x, y) => { const mine = reach(b, x, y); return !dots.some((q) => (Math.abs(q[0] - x) >= 1 || Math.abs(q[1] - y) >= 1) && reach(b, q[0], q[1]) < mine + 2); };
    const SPOT = { r: [1, 0], l: [-1, 0], t: [0, -1], b: [0, 1], tr: [1, -1], br: [1, 1], tl: [-1, -1], bl: [-1, 1] };
    return {
      keep(x, y, r) { taken.push({ x: x - r, y: y - r, w: 2 * r, h: 2 * r }); },
      keepBox(x, y, w, h) { taken.push({ x, y, w, h }); },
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

  /* bind a range input: the returned function writes the slider and its output */
  function slider(id, format, onInput) {
    const input = $(id), out = $(id + '-out');
    input.addEventListener('input', () => onInput(Number(input.value)));
    return (value) => { input.value = value; out.textContent = format(value); input.setAttribute('aria-valuetext', format(value)); };
  }
  function readout(dl, rows) {
    dl.replaceChildren(...rows.flatMap(([k, v]) => [ht('dt', null, k), ht('dd', null, v)]));
  }
  function pressGroup(buttons, isOn) { for (const b of buttons) b.setAttribute('aria-pressed', String(Boolean(isOn(b)))); }
  /* a small floating note over a drawing, for the hover of a mouse */
  function tipAt(svg, W, H, x, y, text) {
    const old = svg.querySelector('.tip');
    if (old) old.remove();
    if (!text) return;
    const w = textWidth(text) + 14, bx = x + 12 + w > W - 4 ? x - 12 - w : x + 12, by = clamp(y - 30, 2, H - 26);
    svg.append(el('g', { class: 'tip', 'pointer-events': 'none' }, el('rect', { x: bx, y: by, width: w, height: 22, rx: 4 }),
      el('text', { x: bx + 7, y: by + 15.5 }, text)));
  }

  /* ---------- markers of a candidate: kept a dot, too fast a triangle, contact a cross ---------- */
  function marker(reason, x, y, r) {
    if (reason === 'kept') return el('circle', { cx: x.toFixed(1), cy: y.toFixed(1), r, class: 'm-kept' });
    if (reason === 'too_fast') return el('path', { d: `M${x.toFixed(1)},${(y - r * 1.25).toFixed(1)} L${(x + r * 1.2).toFixed(1)},${(y + r * 0.9).toFixed(1)} L${(x - r * 1.2).toFixed(1)},${(y + r * 0.9).toFixed(1)} Z`, class: 'm-fast' });
    return el('path', { d: `M${(x - r).toFixed(1)},${(y - r).toFixed(1)} L${(x + r).toFixed(1)},${(y + r).toFixed(1)} M${(x + r).toFixed(1)},${(y - r).toFixed(1)} L${(x - r).toFixed(1)},${(y + r).toFixed(1)}`, class: 'm-hit' });
  }
  const star = (cx, cy, r) => {
    const pts = [];
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; pts.push(`${(cx + rr * Math.cos(a)).toFixed(1)},${(cy + rr * Math.sin(a)).toFixed(1)}`); }
    return el('polygon', { points: pts.join(' '), class: 'goal' });
  };

  /* ---------- the velocity space of page 81: w across, v up ---------- */
  function velFrame(W, H, wr, vr, m) {
    const X = (w) => m.l + (w - wr[0]) / (wr[1] - wr[0]) * (W - m.l - m.r);
    const Y = (v) => H - m.b - (v - vr[0]) / (vr[1] - vr[0]) * (H - m.t - m.b);
    const inv = (px, py) => [wr[0] + (px - m.l) / (W - m.l - m.r) * (wr[1] - wr[0]), vr[0] + (H - m.b - py) / (H - m.t - m.b) * (vr[1] - vr[0])];
    return { W, H, m, wr, vr, X, Y, inv };
  }
  const fullFrame = (W, tall) => velFrame(W, Math.round(clamp(W * (tall ? 0.46 : 0.62), 200, tall ? 360 : 300)), [-1.9, 1.9], [-0.12, 0.62], { l: 44, r: 12, t: 14, b: 40 });
  function drawVelAxes(svg, f) {
    const { X, Y, W, H, m } = f;
    for (const t of [0, 0.1, 0.2, 0.3, 0.4, 0.5]) {
      svg.append(el('line', { x1: m.l, y1: Y(t), x2: W - m.r, y2: Y(t), class: 'gridline' }),
        el('text', { x: m.l - 6, y: Y(t) + 4, 'text-anchor': 'end', class: 'num t2' }, fx(t, 1)));
    }
    const wt = W < 470 ? [-1.5, -0.5, 0.5, 1.5] : [-1.5, -1, -0.5, 0, 0.5, 1, 1.5];
    if (W < 470) wt.splice(2, 0, 0);
    for (const t of wt) {
      svg.append(el('line', { x1: X(t), y1: H - m.b, x2: X(t), y2: H - m.b + 4, class: 'axis' }),
        el('text', { x: X(t), y: H - m.b + 17, 'text-anchor': 'middle', class: 'num t2' }, sg(t, 1)));
    }
    svg.append(el('line', { x1: m.l, y1: H - m.b, x2: W - m.r, y2: H - m.b, class: 'axis' }),
      el('text', { x: W - m.r, y: H - 5, 'text-anchor': 'end', class: 't2' }, '각속도 ω (rad/s)'),
      el('text', { x: m.l + 4, y: m.t + 2, class: 't2' }, '선속도 v (m/s)'));
  }
  /* the whole range, the window (and the part the limits cut off), the 105 points and the current velocity */
  function drawWindow(svg, f, win, gv, gw, now, o) {
    const { X, Y } = f;
    svg.append(el('rect', { x: X(-P.w_max), y: Y(P.v_max), width: X(P.w_max) - X(-P.w_max), height: Y(P.v_min) - Y(P.v_max), class: 'range' }));
    const r = win.raw;
    if (r.v[0] < win.v[0] - 1e-12 || r.v[1] > win.v[1] + 1e-12 || r.w[0] < win.w[0] - 1e-12 || r.w[1] > win.w[1] + 1e-12) {
      svg.append(el('rect', { x: X(r.w[0]), y: Y(r.v[1]), width: X(r.w[1]) - X(r.w[0]), height: Y(r.v[0]) - Y(r.v[1]), class: 'win-cut' }));
    }
    svg.append(el('rect', { x: X(win.w[0]), y: Y(win.v[1]), width: Math.max(X(win.w[1]) - X(win.w[0]), 1), height: Math.max(Y(win.v[0]) - Y(win.v[1]), 1), class: 'win' }));
    if (o && o.grey) for (const v of DATA.grey.v) for (const w of DATA.grey.w) svg.append(el('circle', { cx: X(w), cy: Y(v), r: 3.4, class: 'm-off' }));
    for (const v of gv) for (const w of gw) svg.append(el('circle', { cx: X(w).toFixed(1), cy: Y(v).toFixed(1), r: 1.7, class: 'pt' }));
    if (o && o.trail && o.trail.length > 1) svg.append(el('polyline', { points: o.trail.map((c) => `${X(c[1]).toFixed(1)},${Y(c[0]).toFixed(1)}`).join(' '), class: 'trail' }));
    if (o && o.cmd) svg.append(el('circle', { cx: X(o.cmd[1]), cy: Y(o.cmd[0]), r: 7, class: 'pick-ring' }));
    svg.append(el('circle', { cx: X(now[1]), cy: Y(now[0]), r: 5.5, class: 'now' }));
  }

  /* ---------- the 105 candidates of one window, one cell each (columns w, rows v) ---------- */
  const where = (c) => `격자 왼쪽에서 ${c.iw + 1}번째 열, 아래에서 ${c.jv + 1}번째 줄`;
  function gridFrame(W) {
    const m = { l: 50, r: 24, t: 22, b: 40 };   // room on the right for the last tick, +0.300
    const cw = (W - m.l - m.r) / 15, ch = clamp(cw * 1.1, 24, 36);
    return { W, m, cw, ch, H: Math.round(m.t + m.b + 7 * ch), cx: (iw) => m.l + (iw + 0.5) * cw, cy: (jv) => m.t + (6.5 - jv) * ch };
  }
  /* o.get() -> { res, sel, mode, marks: {i: 'pick' | 'second'} }; mode 'plain' (page 81's dots), 'status' or 'heat' */
  function candGrid(holder, o) {
    let fr = null, lastTip = null;
    const s = surface(holder, (W) => (fr = gridFrame(W)).H, (svg, W, H) => draw(svg, W, H));
    function draw(svg, W, H) {
      const { res, sel, mode, marks } = o.get(), { m, cw, ch, cx, cy } = fr;
      const x0 = m.l, x1 = W - m.r, y0 = m.t, y1 = m.t + 7 * ch;
      if (mode === 'plain') svg.append(el('rect', { x: x0, y: y0, width: x1 - x0, height: y1 - y0, class: 'win' }));
      for (let j = 0; j <= 7; j++) svg.append(el('line', { x1: x0, y1: y0 + j * ch, x2: x1, y2: y0 + j * ch, class: 'gridline' }));
      for (let i = 0; i <= 15; i++) svg.append(el('line', { x1: x0 + i * cw, y1: y0, x2: x0 + i * cw, y2: y1, class: 'gridline' }));
      for (let j = 0; j < 7; j++) svg.append(el('text', { x: m.l - 6, y: cy(j) + 4, 'text-anchor': 'end', class: 'num t2' }, fx(res.gv[j], 3)));
      for (const i of [0, 7, 14]) svg.append(el('text', { x: cx(i), y: y1 + 16, 'text-anchor': 'middle', class: 'num t2' }, sg(res.gw[i], 3)));
      svg.append(el('text', { x: W - m.r, y: H - 5, 'text-anchor': 'end', class: 't2' }, 'ω (rad/s)'),
        el('text', { x: 4, y: 14, class: 't2' }, 'v (m/s)'));
      let lo = Infinity, hi = -Infinity;
      if (mode === 'heat') for (const c of res.cands) if (c.ok) { lo = Math.min(lo, c.raw); hi = Math.max(hi, c.raw); }
      for (const c of res.cands) {
        const x = cx(c.iw), y = cy(c.jv);
        if (mode === 'plain') svg.append(el('circle', { cx: x.toFixed(1), cy: y.toFixed(1), r: 2.6, class: 'pt' }));
        else if (mode === 'heat' && c.ok) svg.append(el('rect', { x: (x - cw / 2 + 1).toFixed(1), y: (y - ch / 2 + 1).toFixed(1), width: (cw - 2).toFixed(1), height: (ch - 2).toFixed(1), rx: 2, fill: heat(hi > lo ? (c.raw - lo) / (hi - lo) : 1) }));
        else if (mode === 'heat') svg.append(marker(c.reason, x, y, 3.4));
        else if (mode === 'paper') svg.append(marker('kept', x, y, 4.2));
        else svg.append(marker(c.reason, x, y, c.reason === 'kept' ? 4.2 : 4.4));
      }
      if (o.now) { const c = res.cands[o.now]; svg.append(el('circle', { cx: cx(c.iw), cy: cy(c.jv), r: 4.6, class: 'now' })); }
      for (const [i, kind] of Object.entries(marks || {})) {
        const c = res.cands[i];
        if (c) svg.append(el('rect', { x: (cx(c.iw) - cw / 2 + 0.5).toFixed(1), y: (cy(c.jv) - ch / 2 + 0.5).toFixed(1), width: (cw - 1).toFixed(1), height: (ch - 1).toFixed(1), rx: 3, class: kind === 'pick' ? 'pick-ring' : 'pick-ring second-ring', 'stroke-dasharray': kind === 'pick' ? null : '4 3' }));
      }
      if (sel !== null && sel !== undefined) {
        const c = res.cands[sel];
        svg.append(el('circle', { cx: cx(c.iw), cy: cy(c.jv), r: Math.min(cw, ch) / 2 + 1, class: 'sel-ring' }));
      }
      if (lastTip) tipAt(svg, W, H, lastTip[0], lastTip[1], lastTip[2]);
    }
    const cellAt = (e) => {
      const [px, py] = svgPos(s.svg, e), { m, cw, ch } = fr;
      const iw = Math.floor((px - m.l) / cw), jv = 6 - Math.floor((py - m.t) / ch);
      return iw >= 0 && iw < 15 && jv >= 0 && jv < 7 ? { i: iw * 7 + jv, px, py } : null;
    };
    holder.addEventListener('pointerdown', (e) => { const c = cellAt(e); if (c) { o.pick(c.i); } });
    holder.addEventListener('pointermove', (e) => {
      const c = cellAt(e);
      lastTip = c ? [c.px, c.py, o.tip(c.i)] : null;
      const vb = s.svg.viewBox.baseVal;
      tipAt(s.svg, vb.width, vb.height, c ? c.px : 0, c ? c.py : 0, c ? lastTip[2] : null);
    });
    holder.addEventListener('pointerleave', () => { lastTip = null; tipAt(s.svg, 0, 0, 0, 0, null); });
    holder.addEventListener('keydown', (e) => {
      const { sel } = o.get();
      const cur = sel === null || sel === undefined ? 52 : sel, iw = Math.floor(cur / 7), jv = cur % 7;
      const moves = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
      if (moves[e.key]) {
        e.preventDefault();
        o.pick(clamp(iw + moves[e.key][0], 0, 14) * 7 + clamp(jv + moves[e.key][1], 0, 6));
      } else if (e.key === 'Home' && o.home !== undefined) { e.preventDefault(); o.pick(o.home()); }
    });
    return s;
  }

  /* ---------- the top view: x across, y up, metres ---------- */
  function topFrame(W, xr, yr) {
    const pad = { l: 36, r: 10, t: 10, b: 32 };
    const k = (W - pad.l - pad.r) / (xr[1] - xr[0]);
    return { W, k, xr, yr, pad, H: Math.round(pad.t + pad.b + k * (yr[1] - yr[0])), X: (x) => pad.l + (x - xr[0]) * k, Y: (y) => pad.t + (yr[1] - y) * k };
  }
  function drawWorld(svg, f, o) {
    const { X, Y, k, xr, yr, W, H, pad } = f;
    for (let x = Math.ceil(xr[0] * 2) / 2; x <= xr[1] + 1e-9; x += 0.5) {
      svg.append(el('line', { x1: X(x), y1: pad.t, x2: X(x), y2: H - pad.b, class: 'gridline' }));
      if (W >= 420 || Math.round(x * 2) % 2 === 0) svg.append(el('text', { x: X(x), y: H - pad.b + 16, 'text-anchor': 'middle', class: 'num t2' }, fx(x, 1)));
    }
    for (let y = Math.ceil(yr[0] * 2) / 2; y <= yr[1] + 1e-9; y += 0.5) {
      svg.append(el('line', { x1: pad.l, y1: Y(y), x2: W - pad.r, y2: Y(y), class: 'gridline' }),
        el('text', { x: pad.l - 5, y: Y(y) + 4, 'text-anchor': 'end', class: 'num t2' }, fx(y, 1)));
    }
    svg.append(el('text', { x: W - pad.r, y: H - 4, 'text-anchor': 'end', class: 't2' }, 'x (m)'));
    const pc = o.pc || S.pillar_c, pts = o.points || S.points;
    svg.append(el('circle', { cx: X(pc[0]), cy: Y(pc[1]), r: (S.inflated_r * k).toFixed(1), class: 'inflated' }));
    if (o.band) svg.append(el('circle', { cx: X(pc[0]), cy: Y(pc[1]), r: (o.band * k).toFixed(1), class: 'band' }));
    svg.append(el('circle', { cx: X(pc[0]), cy: Y(pc[1]), r: (S.pillar_r * k).toFixed(1), class: 'pillar' }));
    for (const p of pts) svg.append(el('circle', { cx: X(p[0]).toFixed(1), cy: Y(p[1]).toFixed(1), r: 1.5, class: 'pillar-pt' }));
    svg.append(star(X(S.goal[0]), Y(S.goal[1]), 9));
  }
  const pathOf = (f, start, pts) => 'M' + [start, ...pts].map((p) => `${f.X(p[0]).toFixed(1)},${f.Y(p[1]).toFixed(1)}`).join(' L');
  function robot(svg, f, p, cls) {
    const r = P.body_r * f.k;
    svg.append(el('circle', { cx: f.X(p[0]).toFixed(1), cy: f.Y(p[1]).toFixed(1), r: r.toFixed(1), class: cls || 'body' }));
    if (!cls || cls === 'body') svg.append(el('line', { x1: f.X(p[0]), y1: f.Y(p[1]), x2: (f.X(p[0]) + r * Math.cos(p[2])).toFixed(1), y2: (f.Y(p[1]) - r * Math.sin(p[2])).toFixed(1), class: 'head' }));
  }
  const TOP_X = [-0.3, 2.75], TOP_Y = [-0.8, 0.8];
  const statusClass = { kept: 'tr kept', too_fast: 'tr fast', contact: 'tr hit' };
  const tipOf = (c) => `${pairOf(c.v, c.w)} ${REASON[c.reason]} ${SHAPE[c.reason]}`;

  /* ---------- section 2: the window of page 81 ---------- */
  function windowFigure(root) {
    const W0 = DATA.windows;
    const st = { v: W0.p81.now[0], w: W0.p81.now[1], a: P.acc_v, al: P.acc_w, dt: P.cycle, grey: false };
    const holder = root.querySelector('[data-role=vel]'), status = root.querySelector('.status'), dl = root.querySelector('.readout');
    const sets = [...root.querySelectorAll('[data-set]')], greyBtn = root.querySelector('[data-toggle=grey]');
    const setV = slider('win-v', (x) => fx(x, 2) + ' m/s', (x) => { st.v = x; update(); });
    const setW = slider('win-w', (x) => sg(x, 1) + ' rad/s', (x) => { st.w = x; update(); });
    const setA = slider('win-a', (x) => fx(x, 2) + ' m/s²', (x) => { st.a = x; update(); });
    const setAl = slider('win-al', (x) => fx(x, 1) + ' rad/s²', (x) => { st.al = x; update(); });
    const setDt = slider('win-dt', (x) => fx(x, 2) + ' s', (x) => { st.dt = x; update(); });
    const calc = () => {
      const Q = Object.assign({}, P, { acc_v: st.a, acc_w: st.al, cycle: st.dt }), win = G.window(st.v, st.w, Q);
      return { Q, win, gv: G.linspace(win.v[0], win.v[1], P.n_v), gw: G.linspace(win.w[0], win.w[1], P.n_w) };
    };
    let fr = null;
    const surf = surface(holder, (W) => (fr = fullFrame(W, true)).H, (svg, W, H) => {
      const c = calc();
      drawVelAxes(svg, fr);
      drawWindow(svg, fr, c.win, c.gv, c.gw, [st.v, st.w], { grey: st.grey });
      const lab = labeler(svg, W, H);
      lab.keepBox(fr.X(c.win.w[0]) - 3, fr.Y(c.win.v[1]) - 3, fr.X(c.win.w[1]) - fr.X(c.win.w[0]) + 6, fr.Y(c.win.v[0]) - fr.Y(c.win.v[1]) + 6);
      lab.keep(fr.X(st.w), fr.Y(st.v), 7);
      lab.put('로봇이 낼 수 있는 전체', fr.X(-P.w_max) + 4, fr.Y(P.v_max) + 4, 'br', 2, 't2', true);
      lab.put(`지금 (${fx(st.v, 2)}, ${sg(st.w, 2)})`, fr.X(st.w), fr.Y(st.v), 'b,t,r,l,br,bl', 10, 'strong');
      lab.put('동적 창', fr.X(c.win.w[1]), fr.Y(c.win.v[1]), 'tr,r,br,tl,l', 6, 'strong');
    });
    function setAll(v, w, a, al, dt) { st.v = v; st.w = w; st.a = a; st.al = al; st.dt = dt; update(); }
    for (const b of sets) b.addEventListener('click', () => { const n = W0[b.dataset.set].now; setAll(n[0], n[1], P.acc_v, P.acc_w, P.cycle); });
    greyBtn.addEventListener('click', () => { st.grey = !st.grey; update(); });
    // the drawing itself: a click or a drag puts the current velocity there (snapped to the sliders' steps)
    let dragging = false;
    const putAt = (e) => {
      const [px, py] = svgPos(surf.svg, e), [w, v] = fr.inv(px, py);
      st.v = clamp(Math.round(v / 0.05) * 0.05, 0, P.v_max);
      st.w = clamp(Math.round(w / 0.1) * 0.1, -P.w_max, P.w_max);
      st.v = Math.round(st.v * 100) / 100; st.w = Math.round(st.w * 10) / 10;
      update();
    };
    holder.addEventListener('pointerdown', (e) => { dragging = true; try { holder.setPointerCapture(e.pointerId); } catch (err) { /* synthetic */ } putAt(e); });
    holder.addEventListener('pointermove', (e) => { if (dragging) putAt(e); });
    holder.addEventListener('pointerup', () => { dragging = false; });
    holder.addEventListener('pointercancel', () => { dragging = false; });
    holder.addEventListener('keydown', (e) => {
      const moves = { ArrowUp: [0.05, 0], ArrowDown: [-0.05, 0], ArrowRight: [0, 0.1], ArrowLeft: [0, -0.1] }, mv = moves[e.key];
      if (!mv) return;
      e.preventDefault();
      st.v = Math.round(clamp(st.v + mv[0], 0, P.v_max) * 100) / 100;
      st.w = Math.round(clamp(st.w + mv[1], -P.w_max, P.w_max) * 10) / 10;
      update();
    });
    function update() {
      setV(st.v); setW(st.w); setA(st.a); setAl(st.al); setDt(st.dt);
      const c = calc(), win = c.win, Q = c.Q;
      const classic = st.a === P.acc_v && st.al === P.acc_w && st.dt === P.cycle;
      pressGroup(sets, (b) => classic && W0[b.dataset.set].now[0] === st.v && W0[b.dataset.set].now[1] === st.w);
      greyBtn.setAttribute('aria-pressed', String(st.grey));
      surf.redraw();
      const reach = (x) => win.v[0] <= x && x <= win.v[1];
      const cutV = win.raw.v[0] < win.v[0] || win.raw.v[1] > win.v[1], cutW = win.raw.w[0] < win.w[0] || win.raw.w[1] > win.w[1];
      const share = (win.v[1] - win.v[0]) * (win.w[1] - win.w[0]) / ((P.v_max - P.v_min) * 2 * P.w_max);
      const greyIn = DATA.grey.v.filter((v) => reach(v)).length * DATA.grey.w.filter((w) => win.w[0] <= w && w <= win.w[1]).length;
      const rows = [
        ['v 창', `max(0, ${fx(st.v, 2)} − ${fx(Q.acc_v, 2)} × ${fx(Q.cycle, 2)}) ~ min(${fx(P.v_max, 1)}, ${fx(st.v, 2)} + ${fx(Q.acc_v, 2)} × ${fx(Q.cycle, 2)}) = ${fx(win.v[0], 3)} ~ ${fx(win.v[1], 3)} m/s`],
        ['ω 창', `${sg(win.w[0], 3)} ~ ${sg(win.w[1], 3)} rad/s (지금 ω ${sg(st.w, 2)} ± ${fx(Q.acc_w, 1)} × ${fx(Q.cycle, 2)}${cutW ? ', 한계 ±1.5에서 잘림' : ''})`],
        ['후보', `${P.n_v} × ${P.n_w} = ${P.n_v * P.n_w}개, 간격 v ${fx((win.v[1] - win.v[0]) / (P.n_v - 1), 4)} m/s, ω ${fx((win.w[1] - win.w[0]) / (P.n_w - 1), 4)} rad/s`],
        [`${fx(Q.cycle, 2)}초 뒤 0 m/s`, reach(0) ? '낼 수 있습니다(창 안)' : `낼 수 없습니다(창의 아래 끝 ${fx(win.v[0], 3)}보다 느림)`],
        [`${fx(Q.cycle, 2)}초 뒤 0.5 m/s`, reach(0.5) ? `낼 수 있습니다(창의 위 끝 ${fx(win.v[1], 3)})` : `낼 수 없습니다(창의 위 끝 ${fx(win.v[1], 3)}보다 빠름)`],
        ['창의 넓이', `낼 수 있는 전체의 ${fx(share * 100, 1)}%`],
      ];
      if (st.grey) rows.push(['84쪽 회색 속도', `${DATA.grey.n}개 중 창 안에 ${greyIn}개`]);
      readout(dl, rows);
      status.textContent = `지금 (v ${fx(st.v, 2)}, ω ${sg(st.w, 2)})에서 ${fx(Q.cycle, 2)}초 안에 낼 수 있는 곳은 v ${fx(win.v[0], 3)}~${fx(win.v[1], 3)}, ω ${sg(win.w[0], 3)}~${sg(win.w[1], 3)}입니다.` +
        (cutV && cutW ? ' v는 로봇의 한계(0~0.5)에서, ω는 로봇의 한계(±1.5)에서 잘립니다.'
          : cutV ? ' v는 로봇의 한계(0~0.5)에서 잘립니다.' : cutW ? ' ω는 로봇의 한계(±1.5)에서 잘립니다.' : '');
      API.figs.window = { state: Object.assign({}, st), win, greyIn };
    }
    update();
  }

  /* ---------- section 3: one candidate rolled for 1.5 s ---------- */
  function rolloutFigure(root) {
    const res = G.dwa(S.pose, S.v, S.w, S.goal, S.points, P);
    const st = { sel: NAMED.choice, k: res.steps, all: false, exact: false };
    const dl = root.querySelector('.readout'), status = root.querySelector('.status');
    const named = [...root.querySelectorAll('[data-cand]')], toggles = [...root.querySelectorAll('[data-toggle]')];
    const grid = candGrid(root.querySelector('[data-role=grid]'), {
      get: () => ({ res, sel: st.sel, mode: 'plain', marks: {} }), now: NAMED.current,
      pick: (i) => { st.sel = i; update(); }, tip: (i) => pairOf(res.cands[i].v, res.cands[i].w), home: () => NAMED.choice,
    });
    const setK = slider('rol-t', (k) => `${fx(k * P.step, 1)}초 (${k}번째 점)`, (k) => { st.k = k; update(); });
    let tf = null;
    const top = surface(root.querySelector('[data-role=top]'), (W) => (tf = topFrame(W, TOP_X, TOP_Y)).H, (svg, W, H) => {
      drawWorld(svg, tf, {});
      if (st.all) for (const c of res.cands) svg.append(el('path', { d: pathOf(tf, S.pose, c.traj), class: 'tr plain' }));
      const c = res.cands[st.sel];
      if (st.exact) {
        const pts = [];
        for (let i = 1; i <= 60; i++) pts.push(G.arcPoint(c.v, c.w, c.v * P.horizon * i / 60));
        svg.append(el('path', { d: pathOf(tf, S.pose, pts), class: 'tr second' }));
      }
      svg.append(el('path', { d: pathOf(tf, S.pose, c.traj), class: 'tr sel' }));
      c.traj.forEach((p, i) => svg.append(el('circle', { cx: tf.X(p[0]).toFixed(1), cy: tf.Y(p[1]).toFixed(1), r: i + 1 === st.k ? 4.5 : 2.6, class: 'step-dot' })));
      robot(svg, tf, S.pose, 'body ghost');
      robot(svg, tf, c.traj[st.k - 1]);
      const lab = labeler(svg, W, H), e = c.traj[st.k - 1];
      lab.keep(tf.X(S.goal[0]), tf.Y(S.goal[1]), 10);
      lab.keep(tf.X(S.pillar_c[0]), tf.Y(S.pillar_c[1]), S.pillar_r * tf.k);
      lab.put(`${fx(st.k * P.step, 1)}초`, tf.X(e[0]), tf.Y(e[1]), 'tr,br,tl,bl,t,b', P.body_r * tf.k * 0.8, 'strong', true);
      lab.put('목표', tf.X(S.goal[0]), tf.Y(S.goal[1]), 't,b,r,l', 10, 't2', true);
      lab.put('기둥', tf.X(S.pillar_c[0]), tf.Y(S.pillar_c[1]), 't,b', S.pillar_r * tf.k + 4, 't2', true);
    });
    for (const b of named) b.addEventListener('click', () => { st.sel = NAMED[b.dataset.cand]; update(); });
    for (const b of toggles) b.addEventListener('click', () => { st[b.dataset.toggle] = !st[b.dataset.toggle]; update(); });
    function update() {
      setK(st.k);
      pressGroup(named, (b) => NAMED[b.dataset.cand] === st.sel);
      pressGroup(toggles, (b) => st[b.dataset.toggle]);
      grid.redraw(); top.redraw();
      const c = res.cands[st.sel], p = c.traj[st.k - 1], e = c.end;
      const rows = [
        ['후보', `${pairOf(c.v, c.w)}, ${where(c)}`],
        ['원의 반지름', Math.abs(c.w) < 1e-12 ? '곧은 선(ω = 0)' : `|v/ω| = ${fx(Math.abs(c.v / c.w), 3)} m, ${c.w < 0 ? '오른쪽(시계 방향)' : '왼쪽(반시계 방향)'}으로 돎`],
        [`${fx(st.k * P.step, 1)}초의 자세`, `(${fx(p[0], 3)}, ${fx(p[1], 3)}), 방향 ${fx(p[2], 3)} rad`],
        [`${fx(P.horizon, 1)}초 끝점`, `(${fx(e[0], 3)}, ${fx(e[1], 3)}), 목표까지 ${fx(c.endDist, 3)} m`],
        ['여유(가장 가까울 때)', `${fx(c.d, 3)} m, ${c.dStep}번째 점(${fx(c.dStep * P.step, 1)}초)에서`],
      ];
      if (st.exact) {
        const q = G.arcPoint(c.v, c.w, c.v * P.horizon);
        rows.push(['정확한 원호와 끝점 차이', `${fx(Math.hypot(q[0] - e[0], q[1] - e[1]) * 1000, 1)} mm`]);
      }
      readout(dl, rows);
      status.textContent = `후보 ${pairOf(c.v, c.w)}: ${fx(P.horizon, 1)}초 동안 그대로 낸다고 치고 0.1초마다 한 점씩 ${res.steps}점을 굴렸습니다.`;
      API.figs.rollout = { state: Object.assign({}, st), cand: { i: c.i, v: c.v, w: c.w, d: c.d, end: c.end } };
    }
    update();
  }

  /* ---------- section 4: the two discard rules ---------- */
  function discardFigure(root) {
    const st = { sel: NAMED.v433, rule: 'class', h: P.horizon };
    let res = null;
    const recompute = () => { res = G.dwa(S.pose, S.v, S.w, S.goal, S.points, P, { horizon: st.h }); };
    recompute();
    const dl = root.querySelector('.readout'), status = root.querySelector('.status'), body = root.querySelector('tbody[data-role=rows]');
    const named = [...root.querySelectorAll('[data-cand]')], rules = [...root.querySelectorAll('[data-rule]')];
    const hInput = $('dis-h');
    const arcs = DATA.arc40;
    const grid = candGrid(root.querySelector('[data-role=grid]'), {
      get: () => ({ res, sel: st.sel, mode: st.rule === 'paper' ? 'paper' : 'status', marks: {} }),
      pick: (i) => { st.sel = i; update(); }, home: () => NAMED.v433,
      tip: (i) => (st.rule === 'paper' ? `${pairOf(res.cands[i].v, res.cands[i].w)} 남음 ●` : tipOf(res.cands[i])),
    });
    const setH = slider('dis-h', (x) => `${fx(x, 1)}초 (${G.pyRound(x / P.step)}점)`, (x) => { st.h = x; recompute(); update(); });
    let tf = null;
    const top = surface(root.querySelector('[data-role=top]'), (W) => (tf = topFrame(W, TOP_X, TOP_Y)).H, (svg, W, H) => {
      const c = res.cands[st.sel];
      const band = st.rule === 'class' && c.d > 0 ? S.inflated_r + c.stop : null;
      drawWorld(svg, tf, { band });
      const lab = labeler(svg, W, H);
      if (st.rule === 'class') {
        for (const reason of ['kept', 'too_fast', 'contact']) for (const q of res.cands) if (q.reason === reason) svg.append(el('path', { d: pathOf(tf, S.pose, q.traj), class: statusClass[reason] }));
        svg.append(el('path', { d: pathOf(tf, S.pose, c.traj), class: 'tr sel' }));
        const p = c.traj[c.dStep - 1], q = c.near, dx = q[0] - p[0], dy = q[1] - p[1], n = Math.hypot(dx, dy);
        robot(svg, tf, p, 'body ghost');
        const ex = p[0] + dx / n * P.body_r, ey = p[1] + dy / n * P.body_r;
        if (c.d > 0) svg.append(el('line', { x1: tf.X(ex).toFixed(1), y1: tf.Y(ey).toFixed(1), x2: tf.X(q[0]).toFixed(1), y2: tf.Y(q[1]).toFixed(1), class: 'gap' }));
        lab.keep(tf.X(S.pillar_c[0]), tf.Y(S.pillar_c[1]), S.pillar_r * tf.k);
        lab.put(c.d > 0 ? `여유 ${fx(c.d, 3)} m` : `겹침 ${fx(-c.d, 3)} m`, tf.X(p[0]), tf.Y(p[1]), 'bl,b,br,tl,l', P.body_r * tf.k * 0.75, 'strong');
        if (band) lab.put(`띠 ${fx(band, 3)} m`, tf.X(S.pillar_c[0]), tf.Y(S.pillar_c[1] + band), 't,tr,tl', 3, 't2', true);
      } else {
        for (const q of res.cands) {
          const s = arcs[q.i] !== null ? arcs[q.i] : Math.abs(q.w) < 1e-12 ? 2.5 : 2 * Math.PI * Math.abs(q.v / q.w), pts = [];
          for (let i = 1; i <= 50; i++) pts.push(G.arcPoint(q.v, q.w, s * i / 50));
          svg.append(el('path', { d: pathOf(tf, S.pose, pts), class: q.i === st.sel ? 'tr sel' : 'tr kept' }));
        }
        const s = arcs[c.i];
        const stopP = G.arcPoint(c.v, c.w, c.stop);
        svg.append(el('circle', { cx: tf.X(stopP[0]).toFixed(1), cy: tf.Y(stopP[1]).toFixed(1), r: 4.5, class: 'pick-ring' }));
        lab.put(`멈춤 ${fx(c.stop, 3)} m`, tf.X(stopP[0]), tf.Y(stopP[1]), 'b,t,bl,tl', 7, 'strong');
        if (s !== null) {
          const hit = G.arcPoint(c.v, c.w, s);
          robot(svg, tf, [hit[0], hit[1], 0], 'body ghost');
          svg.append(marker('contact', tf.X(hit[0]), tf.Y(hit[1]), 5));
          lab.put(`닿는 곳 ${fx(s, 3)} m`, tf.X(hit[0]), tf.Y(hit[1]), 'bl,b,tl,l', P.body_r * tf.k, 'strong');
        }
      }
      robot(svg, tf, S.pose);
    });
    for (const b of named) b.addEventListener('click', () => { st.sel = NAMED[b.dataset.cand]; update(); });
    for (const b of rules) b.addEventListener('click', () => { st.rule = b.dataset.rule; update(); });
    function update() {
      setH(st.h);
      hInput.disabled = st.rule === 'paper';
      pressGroup(named, (b) => NAMED[b.dataset.cand] === st.sel);
      pressGroup(rules, (b) => b.dataset.rule === st.rule);
      grid.redraw(); top.redraw();
      const c = res.cands[st.sel], a = P.acc_v;
      if (body) {
        body.replaceChildren(...res.perV.slice().reverse().map((r) => ht('tr', null, ht('td', { class: 'n' }, fx(r.v, 3)),
          ht('td', { class: 'n' }, String(st.rule === 'paper' ? 15 : r.kept)), ht('td', { class: 'n' }, String(st.rule === 'paper' ? 0 : r.too_fast)),
          ht('td', { class: 'n' }, String(st.rule === 'paper' ? 0 : r.contact)))));
      }
      let rows;
      if (st.rule === 'class') {
        const verdict = c.d <= 0 ? '닿음: 여유가 0 이하이므로 버립니다.'
          : `√(2 × ${fx(a, 1)} × ${fx(c.d, 3)}) = ${fx(c.vAllow, 3)} m/s ${c.v <= c.vAllow ? '≥' : '<'} v ${fx(c.v, 3)}: ${c.v <= c.vAllow ? '남깁니다.' : '가까움으로 버립니다.'}`;
        rows = [
          ['후보', `${pairOf(c.v, c.w)}, ${where(c)}`],
          ['여유', `${fx(c.d, 3)} m (${c.dStep}번째 점, ${fx(c.dStep * P.step, 1)}초에서 가장 가까움)`],
          ['40줄', verdict],
          ['멈춤 거리', `v²/(2a) = ${fx(c.v, 3)}² / (2 × ${fx(a, 1)}) = ${fx(c.stop, 3)} m`],
          ['띠', `기둥 중심에서 ${fx(S.inflated_r, 2)} + ${fx(c.stop, 3)} = ${fx(S.inflated_r + c.stop, 3)} m 안으로 스치면 버림(둘레를 원으로 볼 때)`],
        ];
        status.textContent = `굴리는 시간 ${fx(st.h, 1)}초: 105개 중 ${res.nDropped}개를 버립니다(닿음 ${res.nContact}, 가까움 ${res.nTooFast}). 남은 것 ${res.nKept}개${res.blocked ? ', 막힘: (0, 0)을 냅니다' : `, 고른 것 ${pairOf(res.cmd[0], res.cmd[1])}`}.`;
      } else {
        const s = arcs[c.i];
        rows = [
          ['후보', `${pairOf(c.v, c.w)}, ${where(c)}`],
          ['dist(원호를 따라)', s === null ? '원을 한 바퀴 돌아도 기둥에 닿지 않습니다' : `${fx(s, 3)} m 가면 몸이 기둥에 닿습니다`],
          ['식 (14)', s === null ? '닿을 곳이 없으므로 남깁니다.' : `√(2 × ${fx(s, 3)} × ${fx(a, 1)}) = ${fx(Math.sqrt(2 * s * a), 3)} m/s ≥ v ${fx(c.v, 3)}: 남깁니다.`],
          ['멈춤 거리', `${fx(c.stop, 3)} m. 지금 멈추기 시작하면 ${s === null ? '닿을 곳이 없습니다' : '닿기 전에 섭니다'}.`],
        ];
        status.textContent = `논문 식 (14)로는 105개 중 ${DATA.paper.n_dropped_v}개를 버립니다. 가장 짧은 dist ${fx(DATA.paper.min_arc40, 3)} m에서도 ${fx(DATA.paper.v_allow_at_min, 2)} m/s까지 허용하기 때문입니다.`;
      }
      readout(dl, rows);
      API.figs.discard = { state: Object.assign({}, st), counts: { dropped: res.nDropped, contact: res.nContact, tooFast: res.nTooFast, kept: res.nKept }, cmd: res.cmd };
    }
    update();
  }

  /* ---------- section 5: scores, the choice and the runner-up (with the 3D bars beside the plane figure) ---------- */
  function scoreFigure(root) {
    const V = DATA.var;
    const VARS = { p81: { vNow: S.v, points: S.points, pc: S.pillar_c }, pillar_dn: { vNow: V.pillar_dn.v_now, points: PILLAR_DN, pc: [S.pillar_c[0], V.pillar_dn.pillar_y] },
      start_v02: { vNow: V.start_v02.v_now, points: S.points, pc: S.pillar_c }, both: { vNow: V.both.v_now, points: PILLAR_DN, pc: [S.pillar_c[0], V.both.pillar_y] } };
    const st = { key: 'p81', w: Object.assign({}, P.weights), sel: null };
    let res = null;
    const recompute = () => { const q = VARS[st.key]; res = G.dwa(S.pose, q.vNow, 0, S.goal, q.points, P, { weights: st.w }); };
    recompute();
    st.sel = res.best;
    const dl = root.querySelector('.readout'), status = root.querySelector('.status'), body = root.querySelector('tbody[data-role=rank]');
    const varBtns = [...root.querySelectorAll('[data-var]')], reset = root.querySelector('[data-reset]'), swatch = root.querySelector('[data-role=swatch]');
    const swatchText = root.querySelector('[data-role=swatch-text]');
    const marks = () => { const m = {}; if (!res.blocked) m[res.best] = 'pick'; if (res.runner !== null) m[res.runner] = 'second'; return m; };
    const grid = candGrid(root.querySelector('[data-role=grid]'), {
      get: () => ({ res, sel: st.sel, mode: 'heat', marks: marks() }),
      pick: (i) => { st.sel = i; update(); }, home: () => res.best,
      tip: (i) => { const c = res.cands[i]; return c.ok ? `${pairOf(c.v, c.w)} 점수 ${fx(c.raw, 4)}` : tipOf(c); },
    });
    const sw = {
      goal: slider('sco-wg', (x) => fx(x, 1), (x) => { st.w.goal = x; rescore(); }),
      clear: slider('sco-wc', (x) => fx(x, 1), (x) => { st.w.clear = x; rescore(); }),
      speed: slider('sco-ws', (x) => fx(x, 1), (x) => { st.w.speed = x; rescore(); }),
    };
    let tf = null;
    const top = surface(root.querySelector('[data-role=top]'), (W) => (tf = topFrame(W, TOP_X, TOP_Y)).H, (svg, W, H) => {
      const q = VARS[st.key];
      drawWorld(svg, tf, { pc: q.pc, points: q.points });
      for (const c of res.cands) if (c.ok) svg.append(el('path', { d: pathOf(tf, S.pose, c.traj), class: 'tr plain' }));
      const lab = labeler(svg, W, H);
      const sel = res.cands[st.sel];
      svg.append(el('line', { x1: tf.X(sel.end[0]), y1: tf.Y(sel.end[1]), x2: tf.X(S.goal[0]), y2: tf.Y(S.goal[1]), class: 'to-goal' }));
      if (res.runner !== null) svg.append(el('path', { d: pathOf(tf, S.pose, res.cands[res.runner].traj), class: 'tr second' }));
      if (!res.blocked) svg.append(el('path', { d: pathOf(tf, S.pose, res.cands[res.best].traj), class: 'tr pick' }));
      if (st.sel !== res.best) svg.append(el('path', { d: pathOf(tf, S.pose, sel.traj), class: 'tr sel' }));
      robot(svg, tf, S.pose);
      lab.keep(tf.X(q.pc[0]), tf.Y(q.pc[1]), S.pillar_r * tf.k);
      lab.keep(tf.X(S.goal[0]), tf.Y(S.goal[1]), 10);
      lab.put(`목표까지 ${fx(sel.endDist, 3)} m`, (tf.X(sel.end[0]) + tf.X(S.goal[0])) / 2, (tf.Y(sel.end[1]) + tf.Y(S.goal[1])) / 2, 'b,t,br,tr', 6, 't2', true);
    });
    for (const b of varBtns) b.addEventListener('click', () => { st.key = b.dataset.var; recompute(); st.sel = res.blocked ? 0 : res.best; update(); });
    reset.addEventListener('click', () => { st.w = Object.assign({}, P.weights); rescore(); });
    function rescore() { G.score(res, st.w, P); update(); }
    const listeners = new Set();
    let snap = null;
    API.score = {
      get: () => snap,
      subscribe: (f) => { listeners.add(f); return () => listeners.delete(f); },
      select: (i) => { if (i >= 0 && i < res.cands.length) { st.sel = i; update(); } },
    };
    function update() {
      for (const k of ['goal', 'clear', 'speed']) sw[k](st.w[k]);
      const classic = st.w.goal === P.weights.goal && st.w.clear === P.weights.clear && st.w.speed === P.weights.speed;
      pressGroup(varBtns, (b) => b.dataset.var === st.key);
      const resetHadFocus = document.activeElement === reset;
      reset.disabled = classic;
      if (classic && resetHadFocus) $('sco-wg').focus({ preventScroll: true });   // reset turned itself off: keep the keyboard in the widget
      grid.redraw(); top.redraw();
      const kept = res.cands.filter((c) => c.ok);
      const lo = Math.min(...kept.map((c) => c.raw)), hi = Math.max(...kept.map((c) => c.raw));
      if (swatch) swatch.style.background = heatGradient();
      if (swatchText) swatchText.textContent = kept.length ? `점수 ${fx(lo, 3)}(낮음) ~ ${fx(hi, 3)}(높음)` : '남은 후보가 없습니다';
      if (body) {
        const top5 = res.rank.slice(0, 5), shown = top5.includes(st.sel) || !res.cands[st.sel].ok ? top5 : top5.concat([st.sel]);
        const first = res.blocked ? 0 : res.cands[res.best].raw;
        body.replaceChildren(...shown.map((i) => {
          const c = res.cands[i];
          return ht('tr', { class: i === st.sel ? 'sel' : null }, ht('td', { class: 'n' }, String(res.rank.indexOf(i) + 1)),
            ht('td', { class: 'c' }, pairOf(c.v, c.w)), ht('td', { class: 'n' }, sg(c.tGoal, 3)), ht('td', { class: 'n' }, sg(c.tClear, 3)),
            ht('td', { class: 'n' }, sg(c.tSpeed, 3)), ht('td', { class: 'n' }, fx(c.raw, 5)), ht('td', { class: 'n' }, fx(first - c.raw, 5)));
        }));
      }
      const c = res.cands[st.sel];
      const rows = [['고른 칸', `${pairOf(c.v, c.w)}, ${REASON[c.reason]}${c.ok ? `, ${res.rank.indexOf(c.i) + 1}위` : ''}`]];
      if (c.ok) {
        rows.push(['목표 항', `−${fx(st.w.goal, 1)} × ${fx(c.endDist, 3)} = ${sg(c.tGoal, 3)}`],
          ['여유 항', `${fx(st.w.clear, 1)} × min(${fx(c.d, 3)}, 0.5) = ${sg(c.tClear, 3)}`],
          ['속도 항', `${fx(st.w.speed, 1)} × ${fx(c.v, 3)} = ${sg(c.tSpeed, 3)}`],
          ['점수', fx(c.raw, 5)]);
      } else rows.push(['점수', '버린 후보는 −∞로 둡니다(43줄)']);
      readout(dl, rows);
      status.textContent = res.blocked ? '남은 후보가 없습니다. 함수는 (0, 0)을 돌려주고 막혔다고 알립니다.'
        : `고른 명령은 ${pairOf(res.cmd[0], res.cmd[1])}입니다. ${res.cmd[1] < 0 ? '오른쪽으로 비킵니다' : res.cmd[1] > 0 ? '왼쪽으로 비킵니다' : '곧게 갑니다'}. ` +
          (res.runner !== null ? `1위와 2위 ${pairOf(res.cands[res.runner].v, res.cands[res.runner].w)}의 점수 차이는 ${fx(res.gap, 5)}입니다.` : '');
      snap = { key: st.key, weights: Object.assign({}, st.w), gv: res.gv, gw: res.gw, best: res.best, runner: res.runner, sel: st.sel, blocked: res.blocked,
        lo, hi, cands: res.cands.map((q) => ({ i: q.i, iw: q.iw, jv: q.jv, v: q.v, w: q.w, reason: q.reason, ok: q.ok, raw: q.raw })) };
      listeners.forEach((f) => f());
      API.figs.score = { state: { key: st.key, sel: st.sel, w: Object.assign({}, st.w) }, best: res.best, cmd: res.cmd, runner: res.runner, gap: res.gap, rank: res.rank.slice(0, 5) };
    }
    update();
  }

  /* ---------- section 6: the closed loop, cycle by cycle ---------- */
  function loopFigure(root) {
    const L = DATA.loop, C = L.cycles, path = L.path, n = C.length;
    const st = { k: 0, playing: false };
    const fans = new Map();
    const fanAt = (k) => { if (!fans.has(k)) { const c = C[k]; fans.set(k, G.dwa(c.pose, c.now[0], c.now[1], S.goal, S.points, P)); } return fans.get(k); };
    const dl = root.querySelector('.readout'), status = root.querySelector('.status');
    const btn = (r) => root.querySelector(`[data-step=${r}]`), play = btn('play');
    const setK = slider('loop-k', (k) => `${k}번째 / ${n}`, (k) => { stop(); st.k = k - 1; update(); });
    let vf = null, tf = null;
    const vel = surface(root.querySelector('[data-role=vel]'), (W) => (vf = fullFrame(W, false)).H, (svg, W, H) => {
      const c = C[st.k], res = fanAt(st.k);
      drawVelAxes(svg, vf);
      drawWindow(svg, vf, res.win, res.gv, res.gw, c.now, { cmd: c.cmd, trail: C.slice(0, st.k + 1).map((q) => q.cmd) });
      const lab = labeler(svg, W, H);
      lab.keepBox(vf.X(res.win.w[0]) - 3, vf.Y(res.win.v[1]) - 3, vf.X(res.win.w[1]) - vf.X(res.win.w[0]) + 6, vf.Y(res.win.v[0]) - vf.Y(res.win.v[1]) + 6);
      lab.put('명령', vf.X(c.cmd[1]), vf.Y(c.cmd[0]), 'tr,tl,r,l', 8, 'strong', true);
    });
    const LOOP_X = [-0.3, 2.75], LOOP_Y = [-0.9, 0.55];
    const top = surface(root.querySelector('[data-role=top]'), (W) => (tf = topFrame(W, LOOP_X, LOOP_Y)).H, (svg, W, H) => {
      const c = C[st.k], res = fanAt(st.k);
      drawWorld(svg, tf, {});
      svg.append(el('path', { d: 'M' + path.map((p) => `${tf.X(p[0]).toFixed(1)},${tf.Y(p[1]).toFixed(1)}`).join(' L'), class: 'tr path-ahead' }));
      for (const reason of ['kept', 'too_fast', 'contact']) for (const q of res.cands) if (q.reason === reason) svg.append(el('path', { d: pathOf(tf, c.pose, q.traj), class: statusClass[reason] }));
      if (!res.blocked) svg.append(el('path', { d: pathOf(tf, c.pose, res.cands[res.best].traj), class: 'tr pick' }));
      const done = path.slice(0, st.k * 10 + 1);
      if (done.length > 1) svg.append(el('path', { d: 'M' + done.map((p) => `${tf.X(p[0]).toFixed(1)},${tf.Y(p[1]).toFixed(1)}`).join(' L'), class: 'tr path' }));
      robot(svg, tf, c.pose);
    });
    let timer = null;
    function stop() { if (timer) { clearInterval(timer); timer = null; } st.playing = false; }
    function go(k) { st.k = clamp(k, 0, n - 1); update(); }
    btn('first').addEventListener('click', () => { stop(); go(0); });
    btn('prev').addEventListener('click', () => { stop(); go(st.k - 1); });
    btn('next').addEventListener('click', () => { stop(); go(st.k + 1); });
    play.addEventListener('click', () => {
      if (st.playing) { stop(); update(); return; }
      if (st.k >= n - 1) st.k = 0;
      st.playing = true;
      timer = setInterval(() => { if (st.k >= n - 1) { stop(); update(); return; } go(st.k + 1); }, 450);
      update();
    });
    function update() {
      setK(st.k + 1);
      play.setAttribute('aria-pressed', String(st.playing));
      play.textContent = st.playing ? '멈춤' : '재생';
      const had = document.activeElement;
      btn('prev').disabled = st.k === 0; btn('first').disabled = st.k === 0; btn('next').disabled = st.k === n - 1;
      if (had && had.disabled && root.contains(had)) play.focus({ preventScroll: true });   // a step button turned itself off: keep the keyboard on 재생
      vel.redraw(); top.redraw();
      const c = C[st.k], res = fanAt(st.k), p = c.pose;
      const gap = Math.hypot(p[0] - S.pillar_c[0], p[1] - S.pillar_c[1]) - S.pillar_r - P.body_r;
      readout(dl, [
        ['주기', `${st.k + 1}번째 / ${n} (t ${fx(c.t, 1)}초)`],
        ['자세', `(${fx(p[0], 3)}, ${fx(p[1], 3)}), 방향 ${fx(p[2] * 180 / Math.PI, 1)}°`],
        ['지금 속도', pairOf(c.now[0], c.now[1])],
        ['창', `v ${fx(res.win.v[0], 3)}~${fx(res.win.v[1], 3)}, ω ${sg(res.win.w[0], 3)}~${sg(res.win.w[1], 3)}`],
        ['버림', `${res.nDropped}개(닿음 ${res.nContact}, 가까움 ${res.nTooFast})`],
        ['명령', res.blocked ? '막힘: (0, 0)' : pairOf(res.cmd[0], res.cmd[1])],
        ['몸과 기둥 사이', `${fx(gap, 3)} m`],
        ['목표까지', `${fx(Math.hypot(p[0] - S.goal[0], p[1] - S.goal[1]), 3)} m`],
      ]);
      status.textContent = st.k === n - 1
        ? `마지막 명령은 ${n}번째의 ${pairOf(c.cmd[0], c.cmd[1])}입니다. ${fx(L.stop_t, 2)}초에 목표에서 0.1 m 안에 들어와 멈춥니다.`
        : `${st.k + 1}번째 주기: 지금 속도 ${pairOf(c.now[0], c.now[1])} 둘레에 창이 있습니다. 버린 후보는 ${res.nDropped}개이고, 명령은 ${pairOf(c.cmd[0], c.cmd[1])}입니다.`;
      API.figs.loop = { state: { k: st.k, playing: st.playing }, dropped: res.nDropped, best: res.best, cmd: res.cmd };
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
      const replaced = box.tagName === 'PRE' && box.nextElementSibling?.matches('.study-terminal[data-ready]');
      if (!replaced && box.scrollWidth > box.clientWidth + 1) fill(box, { tabindex: '0', role: 'region', 'aria-label': box.dataset.name || (box.tagName !== 'PRE' ? '옆으로 넘기는 표' : box.classList.contains('out') ? '옆으로 넘기는 출력' : '옆으로 넘기는 코드') }, []);
      else { box.removeAttribute('tabindex'); box.removeAttribute('role'); box.removeAttribute('aria-label'); }
    }
  }
  function start() {
    const figures = { window: windowFigure, rollout: rolloutFigure, discard: discardFigure, score: scoreFigure, loop: loopFigure };
    for (const root of document.querySelectorAll('.widget[data-fig]')) {
      try { figures[root.dataset.fig](root); } catch (err) { console.error('figure ' + root.dataset.fig, err); }
    }
    buildToc();
    fitScrollers();
    window.addEventListener('resize', fitScrollers);
    // The site reflows the score table after a resize or a new calculation.
    if (window.ResizeObserver) {
      const tables = new ResizeObserver(fitScrollers);
      for (const table of document.querySelectorAll('main .tbl > table')) tables.observe(table);
    }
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
    window.dispatchEvent(new Event('dwa:ready'));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
