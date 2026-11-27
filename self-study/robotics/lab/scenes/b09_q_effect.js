/**
 * Live scene b09_q_effect (section 8.3): Q, how much the filter believes the world changes.
 * A 1-D Kalman filter estimates the distance to a wall that moves from 1.0 m to 0.8 m at the 100th measurement.
 * The noise is numpy's default_rng(seed).normal(0, sigma, 200): sigma times the standard normals in lab/rng.json,
 * added in numpy's order (loc + scale * z), so the estimates equal the Python ones bit for bit.
 * The first values come from the English rewrite en/08-kalman/b09_q_effect.py when it exists; until then the
 * source is marked provisional (textbook numbers, see STATE.md).
 */
(function (root) {
  'use strict';
  const LabKit = root.LabKit || (root.LabKit = {});
  LabKit.scenes = LabKit.scenes || {};
  const COLORS = ['--ghost', '--sol-a', '--accent', '--sol-b', '--bad'];
  /** Q slider steps: 0 and 1, 2, 5 times 10^-8 ... 10^-2 (values that can be typed in code as they are). */
  const Q_STEPS = [0, ...[-8, -7, -6, -5, -4, -3, -2].flatMap((e) => [1, 2, 5].map((m) => Number(`${m}e${e}`)))];
  const qIndex = (q) => { const i = Q_STEPS.findIndex((x) => Math.abs(x - q) <= 1e-12 * Math.max(1, q)); return i < 0 ? 0 : i; };

  function defaults(source) {
    const d = source.defaults, v = { noise: d.noise_sigma, rSigma: d.r_sigma, after: d.after, seed: d.seed };
    d.qs.forEach((q, i) => { v[`q${i}`] = qIndex(q); });
    return v;
  }

  /** numpy's pairwise sum of a float64 array as np.add.reduce does it (the identity 0.0 plus the pairwise sum). */
  function pairwise(a, start, n) {
    if (n < 8) { let res = 0; for (let i = 0; i < n; i++) res += a[start + i]; return res; }
    if (n <= 128) {
      const r = a.slice(start, start + 8);
      let i = 8;
      for (; i < n - (n % 8); i += 8) for (let j = 0; j < 8; j++) r[j] += a[start + i + j];
      let res = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]));
      for (; i < n; i++) res += a[start + i];
      return res;
    }
    let n2 = Math.floor(n / 2);
    n2 -= n2 % 8;
    return pairwise(a, start, n2) + pairwise(a, start + n2, n - n2);
  }
  const npSum = (a) => 0 + pairwise(a, 0, a.length);
  /** np.std(a) with ddof = 0. */
  function npStd(a) {
    const mean = npSum(a) / a.length;
    const sq = a.map((x) => (x - mean) * (x - mean));
    return Math.sqrt(npSum(sq) / a.length);
  }

  /** normals: default_rng(seed).standard_normal(200). Q values are Q_STEPS[v.q0] ... Q_STEPS[v.q4]. */
  function simulate(normals, v) {
    const R = v.rSigma * v.rSigma;
    const truth = Array.from({ length: 200 }, (_, i) => (i < 100 ? 1.0 : v.after));
    const measured = truth.map((t, i) => t + (0 + v.noise * normals[i]));
    const runs = [0, 1, 2, 3, 4].map((i) => {
      const Q = Q_STEPS[v[`q${i}`]];
      let x = 0.0, P = 100.0, K = 0;
      const estimates = [], gains = [];
      for (const z of measured) {
        P = P + Q;
        K = P / (P + R);
        x = x + K * (z - x);
        P = (1 - K) * P;
        estimates.push(x);
        gains.push(K);
      }
      const errors = estimates.slice(100).map((e) => Math.abs(e - v.after));
      const k = errors.findIndex((e) => e < 0.01);
      return { Q, estimates, gains, finalGain: K, catchUp: k < 0 ? null : k + 1, spread: k < 0 ? null : npStd(estimates.slice(160)) };
    });
    return { v, R, truth, measured, runs };
  }

  /** Table cells as the textbook program prints them: Q {:8.0e}, catch-up, spread {:5.1f}mm, K {:.3f}. */
  function rows(res, T) {
    const L = T.b09;
    const qText = (q) => { const [m, e] = q.toExponential(0).split('e'); const n = Number(e); return `${m}e${n < 0 ? '-' : '+'}${String(Math.abs(n)).padStart(2, '0')}`; };
    return res.runs.map((r) => [qText(r.Q), r.catchUp == null ? L.never : L.catchUp(r.catchUp),
      r.spread == null ? '-' : `${(r.spread * 1000).toFixed(1)}mm`, r.finalGain.toFixed(3)]);
  }

  function mount(el, ctx) {
    const { T, ui, source } = ctx;
    const L = T.b09;
    const first = defaults(source);
    const v = { ...first };
    let res = null, seeds = null;
    el.textContent = '';
    const controls = ui.h('div', 'lab-controls');
    el.appendChild(controls);
    const qFmt = (i) => (Q_STEPS[i] === 0 ? '0' : Q_STEPS[i].toExponential(0));
    const sliders = {};
    for (let i = 0; i < 5; i++) {
      sliders[`q${i}`] = ui.slider(controls, { label: L.q(i + 1), unit: 'm²', min: 0, max: Q_STEPS.length - 1, step: 1, value: v[`q${i}`], fmt: qFmt }, (x) => change(`q${i}`, x));
    }
    sliders.noise = ui.slider(controls, { label: L.noise, unit: 'm', min: 0.002, max: 0.1, step: 0.002, value: v.noise }, (x) => change('noise', x));
    sliders.rSigma = ui.slider(controls, { label: L.rSigma, unit: 'm', min: 0.002, max: 0.1, step: 0.002, value: v.rSigma }, (x) => change('rSigma', x));
    sliders.after = ui.slider(controls, { label: L.after, unit: 'm', min: 0.5, max: 1.2, step: 0.05, value: v.after }, (x) => change('after', x));
    sliders.seed = ui.slider(controls, { label: L.seed, unit: '', min: 0, max: 20, step: 1, value: v.seed }, (x) => change('seed', x));
    const tools = ui.h('div', 'lab-tools');
    el.appendChild(tools);
    ui.button(tools, T.resetValues, () => { Object.assign(v, first); for (const k in sliders) sliders[k].set(v[k]); recompute(); });
    const view = ui.h('div', 'lab-view lab-view-short');
    const cv = ui.h('canvas', 'lab-canvas2d');
    view.appendChild(cv);
    el.appendChild(view);
    const timeline = LabKit.createTimeline(el, { duration: 10, onTime: draw });
    const plots = ui.h('div', 'lab-plots');
    const canvases = [ui.h('canvas', 'lab-plot'), ui.h('canvas', 'lab-plot')];
    canvases.forEach((c) => plots.appendChild(c));
    el.appendChild(plots);
    const wrap = ui.h('div', 'lab-table-wrap');
    const table = ui.h('table', 'lab-table');
    wrap.appendChild(table);
    el.appendChild(wrap);
    el.appendChild(ui.h('p', 'lab-note', `${L.hint} ${source.provisional ? T.provisionalNote : T.sourceNote(source.file)}`));
    LabKit.onTheme(() => draw(timeline.time));
    if (typeof ResizeObserver === 'function') new ResizeObserver(() => draw(timeline.time)).observe(plots);

    function change(key, x) { v[key] = x; recompute(); }
    function recompute() {
      if (!seeds) return;
      res = simulate(seeds[String(v.seed)], v);
      table.textContent = '';
      const head = ui.h('tr');
      L.head.forEach((x) => head.appendChild(ui.h('th', null, x)));
      table.appendChild(head);
      rows(res, T).forEach((cells, i) => {
        const tr = ui.h('tr');
        cells.forEach((c, j) => { const td = ui.h('td', j ? 'lab-num' : 'lab-num lab-key', c); if (!j) td.style.setProperty('--chip', `var(${COLORS[i]})`); tr.appendChild(td); });
        table.appendChild(tr);
      });
      draw(timeline.time);
    }
    const stepAt = (t) => Math.max(0, Math.min(199, Math.floor((t / 10) * 200)));
    function draw(t) {
      if (!res) return;
      const tok = (n, fb) => LabKit.token(el, n, fb);
      const dpr = root.devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight;
      if (!W || !H) return;
      if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
      const g = cv.getContext('2d');
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      const font = tok('--body', 'sans-serif'), ink = tok('--ink', '#14202A'), sub = tok('--ink-2', '#4B5A66');
      g.fillStyle = tok('--code-bg', '#F2F5F7'); g.fillRect(0, 0, W, H);
      const n = stepAt(t), lo = Math.min(0.4, v.after - 0.2), hi = 1.25;
      const left = 84, right = W - 24, X = (d) => left + ((d - lo) / (hi - lo)) * (right - left), axisY = H - 44;
      g.strokeStyle = sub; g.lineWidth = 1; g.beginPath(); g.moveTo(left, axisY); g.lineTo(right, axisY); g.stroke();
      g.fillStyle = sub; g.font = `12px ${font}`; g.textAlign = 'center';
      for (let d = Math.ceil(lo * 10) / 10; d <= hi + 1e-9; d += 0.1) { g.fillRect(X(d) - 0.5, axisY, 1, 5); g.fillText(d.toFixed(1), X(d), axisY + 18); }
      g.fillText(L.axis, (left + right) / 2, axisY + 34);
      g.fillStyle = ink; g.fillRect(10, axisY - 30, 56, 24);
      g.fillStyle = tok('--sheet', '#FFFFFF'); g.fillText(L.robot, 38, axisY - 13);
      const wall = res.truth[n];
      g.fillStyle = tok('--ghost', '#9AA8B2'); g.fillRect(X(wall) - 4, 24, 8, axisY - 24);
      g.fillStyle = sub; g.fillText(L.wall(wall), Math.min(right - 40, X(wall)), 16);
      g.fillStyle = ink; g.globalAlpha = 0.35;
      for (let i = Math.max(0, n - 15); i < n; i++) { g.beginPath(); g.arc(X(res.measured[i]), axisY - 12, 2.5, 0, 2 * Math.PI); g.fill(); }
      g.globalAlpha = 1; g.beginPath(); g.arc(X(res.measured[n]), axisY - 12, 5, 0, 2 * Math.PI); g.fill();
      res.runs.forEach((r, i) => {
        const y = 40 + i * ((axisY - 80) / 4), e = r.estimates[n];
        g.strokeStyle = tok(COLORS[i], ink); g.lineWidth = 3; g.beginPath(); g.moveTo(X(e), y - 10); g.lineTo(X(e), y + 10); g.stroke();
        g.fillStyle = tok(COLORS[i], ink); g.font = `600 12px ${font}`; g.textAlign = 'right';
        g.fillText(`Q ${qFmt(Q_STEPS.indexOf(r.Q))}`, left - 8, y + 4);
      });
      g.fillStyle = ink; g.font = `700 13px ${font}`; g.textAlign = 'left';
      g.fillText(L.step(n + 1), 10, 16);
      const idx = Array.from({ length: 200 }, (_, i) => i + 1), now = n + 1;
      LabKit.drawPlot(canvases[0], {
        title: L.plotEstimate,
        series: [{ name: L.measured, x: idx, y: res.measured, color: '--ink', dots: true, r: 1.8, alpha: 0.35 },
          { name: L.truth, x: idx, y: res.truth, color: '--ghost', width: 3 },
          ...res.runs.map((r, i) => ({ name: `Q ${qFmt(Q_STEPS.indexOf(r.Q))}`, x: idx, y: r.estimates, color: COLORS[i], width: 1.8 }))],
        xLabel: L.xLabel, yLabel: L.yEstimate, xRange: [1, 200], yRange: [Math.min(v.after, 1) - 0.12, Math.max(v.after, 1) + 0.12], playhead: now,
      });
      LabKit.drawPlot(canvases[1], {
        title: L.plotGain,
        series: res.runs.map((r, i) => ({ name: `Q ${qFmt(Q_STEPS.indexOf(r.Q))}`, x: idx, y: r.gains, color: COLORS[i] })),
        xLabel: L.xLabel, yLabel: 'K', xRange: [1, 200], yRange: [0, 1.05], playhead: now,
      });
    }
    LabKit.fetchJson('rng.json').then((data) => { seeds = data.seeds; recompute(); }).catch((e) => ui.showError(el, e));
  }

  LabKit.scenes.b09_q_effect = { id: 'b09_q_effect', needs: { mujoco: false, three: false }, Q_STEPS, defaults, npStd, simulate, rows, mount };
  if (typeof module === 'object' && module.exports) module.exports = LabKit.scenes.b09_q_effect;
})(typeof window !== 'undefined' ? window : globalThis);
