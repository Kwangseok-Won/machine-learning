/**
 * Live scene b10_ik2_analytic (section 3.4): inverse kinematics of a two-link arm from a triangle.
 * Link lengths and targets come from the English rewrite en/03-kinematics/b10_ik2_analytic.py; tip() and
 * inverse_kinematics2() are that file's functions line by line (no MuJoCo). The first target can be moved.
 */
(function (root) {
  'use strict';
  const LabKit = root.LabKit || (root.LabKit = {});
  LabKit.scenes = LabKit.scenes || {};
  const COLORS = ['--accent', '--sol-b'];
  const RAD2DEG = 180 / Math.PI;

  function defaults(source) {
    const d = source.defaults;
    return { x: d.targets[0][0], y: d.targets[0][1], upper: d.upper_arm, fore: d.forearm };
  }

  function tip(L1, L2, shoulder, elbow) {
    return [L1 * Math.cos(shoulder) + L2 * Math.cos(shoulder + elbow), L1 * Math.sin(shoulder) + L2 * Math.sin(shoulder + elbow)];
  }
  /** np.isclose(a, b) with rtol 1e-5 and atol 1e-8. */
  const isclose = (a, b) => Math.abs(a - b) <= 1e-8 + 1e-5 * Math.abs(b);

  /** inverse_kinematics2(x, y) -> {c2, solutions: [[shoulder, elbow], ...]} in rad. */
  function inverseKinematics2(L1, L2, x, y) {
    const c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2);   // law of cosines
    if (Math.abs(c2) > 1) return { c2, solutions: [] };                // out of reach
    const angle = Math.acos(c2);
    const elbows = isclose(Math.abs(c2), 1) ? [angle] : [-angle, angle];
    const solutions = elbows.map((elbow) => {
      const shoulder = Math.atan2(y, x) - Math.atan2(L2 * Math.sin(elbow), L1 + L2 * Math.cos(elbow));
      return [LabKit.util.pyMod(shoulder + Math.PI, 2 * Math.PI) - Math.PI, elbow];
    });
    return { c2, solutions };
  }

  function simulate(_mujoco, source, v) {
    const targets = source.defaults.targets.map((p) => [...p]);
    targets[0] = [v.x, v.y];
    return { v, results: targets.map(([x, y]) => ({ target: [x, y], ...inverseKinematics2(v.upper, v.fore, x, y) })) };
  }

  /** Inner and outer radius of the ring the tip can reach (the shaded ring of the picture). */
  const reachRadii = (L1, L2) => [Math.abs(L1 - L2), L1 + L2];

  /** check error = |tip(shoulder, elbow) - target| (np.linalg.norm). */
  function checkError(v, target, s, e) {
    const p = tip(v.upper, v.fore, s, e), dx = p[0] - target[0], dy = p[1] - target[1];
    return Math.sqrt(dx * dx + dy * dy);
  }

  /** round(np.rad2deg(a), 1) + 0.0 as text, the way the file prints an angle. */
  const degText = (a) => (LabKit.util.npRound(a * RAD2DEG, 1) + 0).toFixed(1);

  function printLines(res) {
    const { pyE, pyFloat } = LabKit.util;
    const deg = (a) => degText(a).padStart(6);
    const out = [];
    for (const r of res.results) {
      out.push(`target (${pyFloat(r.target[0])}, ${pyFloat(r.target[1])}): ${r.solutions.length} solutions`);
      for (const [s, e] of r.solutions) {
        out.push(`   shoulder ${deg(s)} deg, elbow ${deg(e)} deg (check error ${pyE(checkError(res.v, r.target, s, e))}m)`);
      }
    }
    return out;
  }

  const ease = (s) => { s = Math.max(0, Math.min(1, s)); return 3 * s * s - 2 * s * s * s; };

  function mount(el, ctx) {
    const { T, ui, source } = ctx;
    const L = T.b10;
    const first = defaults(source);
    const v = { ...first };
    let res = null, frameOf = null;
    el.textContent = '';
    const controls = ui.h('div', 'lab-controls');
    el.appendChild(controls);
    const sliders = {
      x: ui.slider(controls, { label: L.x, unit: 'm', min: -0.8, max: 0.8, step: 0.01, value: v.x }, (x) => change('x', x)),
      y: ui.slider(controls, { label: L.y, unit: 'm', min: -0.8, max: 0.8, step: 0.01, value: v.y }, (x) => change('y', x)),
      upper: ui.slider(controls, { label: L.upper, unit: 'm', min: 0.1, max: 0.6, step: 0.01, value: v.upper }, (x) => change('upper', x)),
      fore: ui.slider(controls, { label: L.fore, unit: 'm', min: 0.1, max: 0.6, step: 0.01, value: v.fore }, (x) => change('fore', x)),
    };
    const tools = ui.h('div', 'lab-tools');
    el.appendChild(tools);
    ui.button(tools, T.resetValues, () => { Object.assign(v, first); for (const k in sliders) sliders[k].set(v[k]); recompute(); });
    const view = ui.h('div', 'lab-view lab-view-square');
    const cv = ui.h('canvas', 'lab-canvas2d');
    view.appendChild(cv);
    el.appendChild(view);
    const timeline = LabKit.createTimeline(el, { duration: 2, onTime: draw });
    const plots = ui.h('div', 'lab-plots');
    const plot = ui.h('canvas', 'lab-plot');
    plots.appendChild(plot);
    el.appendChild(plots);
    el.appendChild(ui.h('p', 'lab-cap', T.printed));
    const pre = ui.h('pre', 'lab-out');
    el.appendChild(pre);
    el.appendChild(ui.h('p', 'lab-note', L.checkNote));
    el.appendChild(ui.h('p', 'lab-note', `${L.hint} ${T.sourceNote(source.file)}`));
    LabKit.onTheme(() => draw(timeline.time));
    if (typeof ResizeObserver === 'function') new ResizeObserver(() => draw(timeline.time)).observe(view);

    function change(key, x) { v[key] = x; recompute(); }
    let drag = false;
    const pick = (e) => {
      if (!frameOf) return;
      const r = cv.getBoundingClientRect(), [x, y] = frameOf.inv(e.clientX - r.left, e.clientY - r.top);
      const c = (q) => Math.max(-0.8, Math.min(0.8, Math.round(q * 100) / 100));
      v.x = c(x); v.y = c(y);
      sliders.x.set(v.x); sliders.y.set(v.y);
      recompute();
    };
    cv.style.touchAction = 'pan-y';
    cv.addEventListener('pointerdown', (e) => { drag = true; cv.setPointerCapture(e.pointerId); pick(e); });
    cv.addEventListener('pointermove', (e) => { if (drag) pick(e); });
    cv.addEventListener('pointerup', () => { drag = false; });
    cv.addEventListener('pointercancel', () => { drag = false; });

    function recompute() {
      res = simulate(null, source, v);
      pre.textContent = printLines(res).join('\n');
      timeline.setTime(timeline.time || 2);
    }
    function draw(t) {
      if (!res) return;
      const tok = (n, fb) => LabKit.token(el, n, fb);
      const dpr = root.devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight;
      if (!W || !H) return;
      if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
      const g = cv.getContext('2d');
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      const { upper: L1, fore: L2, x, y } = v;
      const R = Math.max(L1 + L2, 0.85), s = Math.min(W, H) / (2 * R * 1.12);
      const X = (q) => W / 2 + q * s, Y = (q) => H / 2 - q * s;
      frameOf = { inv: (px, py) => [(px - W / 2) / s, (H / 2 - py) / s] };
      const font = tok('--body', 'sans-serif'), ink = tok('--ink', '#14202A'), sub = tok('--ink-2', '#4B5A66');
      g.fillStyle = tok('--code-bg', '#F2F5F7'); g.fillRect(0, 0, W, H);
      g.strokeStyle = tok('--grid', '#E3E9EC'); g.lineWidth = 1;
      for (let q = -1; q <= 1.0001; q += 0.1) {
        g.beginPath(); g.moveTo(X(q), 0); g.lineTo(X(q), H); g.stroke();
        g.beginPath(); g.moveTo(0, Y(q)); g.lineTo(W, Y(q)); g.stroke();
      }
      g.strokeStyle = tok('--ghost', '#9AA8B2');
      g.beginPath(); g.moveTo(0, Y(0)); g.lineTo(W, Y(0)); g.moveTo(X(0), 0); g.lineTo(X(0), H); g.stroke();
      g.fillStyle = sub; g.font = `12px ${font}`;
      g.fillText(L.axisX, W - 40, Y(0) - 6); g.fillText(L.axisY, X(0) + 6, 14);
      const [rin, rout] = reachRadii(L1, L2);
      g.fillStyle = tok('--accent-soft', '#DCEEF4'); g.globalAlpha = 0.7;
      g.beginPath(); g.arc(X(0), Y(0), rout * s, 0, 2 * Math.PI); g.arc(X(0), Y(0), rin * s, 0, 2 * Math.PI, true); g.fill();
      g.globalAlpha = 1; g.setLineDash([5, 4]); g.strokeStyle = sub;
      for (const r of [rin, rout]) { g.beginPath(); g.arc(X(0), Y(0), r * s, 0, 2 * Math.PI); g.stroke(); }
      g.setLineDash([]);
      g.fillStyle = sub; g.fillText(L.reach(rin.toFixed(2), rout.toFixed(2)), 10, H - 10);
      res.results.slice(1).forEach((r) => {
        g.fillStyle = r.solutions.length ? tok('--ghost', '#9AA8B2') : tok('--bad', '#B3261E');
        g.beginPath(); g.arc(X(r.target[0]), Y(r.target[1]), 3.5, 0, 2 * Math.PI); g.fill();
        label(`(${r.target[0]}, ${r.target[1]})`, X(r.target[0]), Y(r.target[1]) - 6, 6);
      });
      const r0 = res.results[0], k = ease(t / 2);
      r0.solutions.forEach(([a, b], i) => {
        const A = a * k, B = b * k, e = [L1 * Math.cos(A), L1 * Math.sin(A)], p = tip(L1, L2, A, B);
        g.strokeStyle = tok(COLORS[i], '#0F6B8C'); g.lineWidth = 7; g.lineCap = 'round'; g.globalAlpha = 0.9;
        g.beginPath(); g.moveTo(X(0), Y(0)); g.lineTo(X(e[0]), Y(e[1])); g.lineTo(X(p[0]), Y(p[1])); g.stroke();
        g.globalAlpha = 1; g.fillStyle = ink;
        for (const q of [[0, 0], e]) { g.beginPath(); g.arc(X(q[0]), Y(q[1]), 5, 0, 2 * Math.PI); g.fill(); }
      });
      g.fillStyle = ink; g.fillRect(X(0) - 7, Y(0) - 7, 14, 14);
      const lines = r0.solutions.length
        ? r0.solutions.map(([a, b], i) => [COLORS[i], L.answer(i + 1, degText(a), degText(b))])
        : [['--bad', L.none]];
      g.font = `600 13px ${font}`;
      const boxW = Math.min(W - 20, Math.max(...lines.map(([, txt]) => g.measureText(txt).width)) + 40);
      g.globalAlpha = 0.9; g.fillStyle = tok('--sheet', '#FFFFFF'); g.fillRect(10, 10, boxW, 12 + lines.length * 20); g.globalAlpha = 1;
      lines.forEach(([c, txt], i) => { g.fillStyle = tok(c, ink); g.fillRect(18, 22 + i * 20, 14, 5); g.fillStyle = ink; g.fillText(txt, 38, 28 + i * 20); });
      const reach = r0.solutions.length > 0;
      g.strokeStyle = reach ? ink : tok('--bad', '#B3261E'); g.lineWidth = 2.5;
      g.beginPath(); g.arc(X(x), Y(y), 8, 0, 2 * Math.PI); g.moveTo(X(x) - 12, Y(y)); g.lineTo(X(x) + 12, Y(y)); g.moveTo(X(x), Y(y) - 12); g.lineTo(X(x), Y(y) + 12); g.stroke();
      // above the cross (the fixed targets write their labels above their points too), below it near the top edge
      g.fillStyle = ink; label(`${L.target} (${x}, ${y})`, X(x), Y(y) > 40 ? Y(y) - 14 : Y(y) + 22, 12);
      drawCurve();
      /** Text to the right of a point, or to its left when it would run past the right edge (phone screens). */
      function label(text, px, py, gap) {
        const w = g.measureText(text).width, left = px + gap + w > W - 4;
        g.textAlign = left ? 'right' : 'left';
        g.fillText(text, left ? px - gap : px + gap, py);
        g.textAlign = 'left';
      }
    }
    function drawCurve() {
      const { upper: L1, fore: L2 } = v;
      const rs = Array.from({ length: 201 }, (_, i) => (i / 200) * (L1 + L2) * 1.3);
      LabKit.drawPlot(plot, {
        title: L.plotTitle,
        series: [{ name: 'cos θ2 = (r² - L1² - L2²) / (2 L1 L2)', x: rs, y: rs.map((r) => (r * r - L1 * L1 - L2 * L2) / (2 * L1 * L2)), color: '--accent' }],
        hlines: [{ y: 1, label: L.plus1, color: '--sol-b' }, { y: -1, label: L.minus1, color: '--sol-b' }],
        notes: res.results.map((r, i) => ({ x: Math.hypot(...r.target), y: r.c2, text: `(${r.target[0]}, ${r.target[1]})`, color: i === 0 ? '--ink' : '--ghost' })),
        xLabel: L.xLabel, yLabel: L.yLabel, yRange: [-2.2, 2.2],
      });
    }
    recompute();
  }

  LabKit.scenes.b10_ik2_analytic = { id: 'b10_ik2_analytic', needs: { mujoco: false, three: false }, defaults, tip, reachRadii, inverseKinematics2, checkError, simulate, printLines, mount };
  if (typeof module === 'object' && module.exports) module.exports = LabKit.scenes.b10_ik2_analytic;
})(typeof window !== 'undefined' ? window : globalThis);
