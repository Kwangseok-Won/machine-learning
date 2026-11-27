/**
 * Live scene b15_position_kp (section 4.6): a position actuator is a spring.
 * The XML and the first values come from the English rewrite en/04-mujoco-basics/b15_position_kp.py (embedded by
 * embed.py). simulate() repeats response() of that file line by line with MuJoCo 3.17.0 (WebAssembly), so the
 * printed lines equal the file's output (test_lab.js checks them).
 */
(function (root) {
  'use strict';
  const LabKit = root.LabKit || (root.LabKit = {});
  LabKit.scenes = LabKit.scenes || {};
  const COLORS = ['--accent', '--sol-b', '--sol-a'];
  const DEG2RAD = Math.PI / 180, RAD2DEG = 180 / Math.PI;   // numpy deg2rad and rad2deg multiply by these constants

  function defaults(source) {
    const d = source.defaults;
    return { target_deg: d.target_deg, kp0: d.kps[0], kp1: d.kps[1], kp2: d.kps[2], dampratio: d.dampratio, duration: d.duration };
  }

  /** response(settings, target_deg, duration) of the English file. */
  function response(mujoco, source, settings, targetDeg, duration) {
    const model = mujoco.MjModel.from_xml_string(source.xml.replace(source.placeholder, settings));
    const data = new mujoco.MjData(model);
    try {
      data.ctrl[0] = targetDeg * DEG2RAD;
      const t = [], deg = [];
      while (data.time < duration) {
        mujoco.mj_step(model, data);
        t.push(data.time);
        deg.push(data.qpos[0] * RAD2DEG);
      }
      return { t, deg };
    } finally { data.delete(); model.delete(); }
  }

  function simulate(mujoco, source, v) {
    const runs = [v.kp0, v.kp1, v.kp2].map((kp) => ({
      kp,
      undamped: response(mujoco, source, `kp="${kp}"`, v.target_deg, v.duration),
      damped: response(mujoco, source, `kp="${kp}" dampratio="${v.dampratio}"`, v.target_deg, v.duration),
    }));
    return { v, runs };
  }

  const fixed = (x, d, w) => x.toFixed(d).padStart(w);
  /** round(x, 1) + 0.0 with :5.1f; round() of a numpy float multiplies by 10, rounds half to even, divides by 10. */
  const noNegZero = (x, d, w) => (LabKit.util.npRound(x, d) + 0).toFixed(d).padStart(w);
  const minOf = (a) => a.reduce((m, x) => (x < m ? x : m), Infinity);
  const maxOf = (a) => a.reduce((m, x) => (x > m ? x : m), -Infinity);

  /** The lines the English file prints for these values (the "saved:" line is left out). */
  function printLines(res) {
    const { v } = res;
    return res.runs.map(({ kp, undamped, damped }) => {
      const last = damped.deg[damped.deg.length - 1];
      return `kp=${String(kp).padStart(3)}: no damping -> swings between ${noNegZero(minOf(undamped.deg), 1, 5)} and ${fixed(maxOf(undamped.deg), 1, 5)} deg / `
        + `dampratio=${v.dampratio} -> after ${v.duration} s ${fixed(last, 1, 5)} deg (${fixed(v.target_deg - last, 1, 4)} deg short of the target)`;
    });
  }

  /**
   * The number a plot writes next to a curve: the highest angle without damping, the last angle with damping.
   * Both are the numbers of the printed line (test_lab.js checks it).
   */
  function noteAt(trace, key) {
    const k = key === 'undamped' ? trace.deg.indexOf(maxOf(trace.deg)) : trace.deg.length - 1;
    return { k, text: trace.deg[k].toFixed(1) };
  }

  /** Index of the recorded step at time t (steps are at dt, 2dt, ...); -1 is the start pose. */
  function indexAt(trace, t) {
    if (t <= 0 || !trace.t.length) return -1;
    return Math.min(trace.t.length - 1, Math.round(t / trace.t[0]) - 1);
  }

  function mount(el, ctx) {
    const { T, ui, mujoco, THREE, source } = ctx;
    const L = T.b15;
    const first = defaults(source);
    const v = { ...first };
    let res = null, mode = 'undamped', models = [], viewer = null;
    el.textContent = '';
    const controls = ui.h('div', 'lab-controls');
    el.appendChild(controls);
    const sliders = {
      target_deg: ui.slider(controls, { label: L.target, unit: T.degrees, min: 0, max: 150, step: 1, value: v.target_deg }, (x) => change('target_deg', x)),
      kp0: ui.slider(controls, { label: L.kp(1), unit: 'N·m/rad', min: 1, max: 300, step: 1, value: v.kp0 }, (x) => change('kp0', x)),
      kp1: ui.slider(controls, { label: L.kp(2), unit: 'N·m/rad', min: 1, max: 300, step: 1, value: v.kp1 }, (x) => change('kp1', x)),
      kp2: ui.slider(controls, { label: L.kp(3), unit: 'N·m/rad', min: 1, max: 300, step: 1, value: v.kp2 }, (x) => change('kp2', x)),
      dampratio: ui.slider(controls, { label: L.dampratio, unit: '', min: 0, max: 3, step: 0.1, value: v.dampratio }, (x) => change('dampratio', x)),
      duration: ui.slider(controls, { label: L.duration, unit: T.seconds, min: 0.5, max: 10, step: 0.5, value: v.duration }, (x) => change('duration', x)),
    };
    const tools = ui.h('div', 'lab-tools');
    el.appendChild(tools);
    ui.toggles(tools, [{ text: L.modeUndamped, value: 'undamped' }, { text: L.modeDamped, value: 'damped' }], mode, (m) => { mode = m; draw(timeline.time); });
    ui.button(tools, T.resetValues, () => { Object.assign(v, first); for (const k in sliders) sliders[k].set(v[k]); recompute(true); });
    const view = ui.h('div', 'lab-view');
    el.appendChild(view);
    const legend = ui.h('p', 'lab-legend');
    el.appendChild(legend);
    viewer = LabKit.createViewer(THREE, view, {
      onEvict: () => {
        for (const m of models) { m.data.delete(); m.model.delete(); }   // free the WebAssembly memory of the 3D models
        models = [];
        if (ctx.onEvict) ctx.onEvict();
      },
    });
    const timeline = LabKit.createTimeline(el, { duration: v.duration, onTime: draw, onHome: () => viewer.goHome() });
    const plots = ui.h('div', 'lab-plots lab-plots-2');
    const canvases = [ui.h('canvas', 'lab-plot'), ui.h('canvas', 'lab-plot')];
    canvases.forEach((c) => plots.appendChild(c));
    el.appendChild(plots);
    el.appendChild(ui.h('p', 'lab-cap', T.printed));
    const pre = ui.h('pre', 'lab-out');
    el.appendChild(pre);
    const status = ui.h('p', 'lab-note');
    el.appendChild(status);
    el.appendChild(ui.h('p', 'lab-note', `${L.hint} ${T.dragHint} ${T.sourceNote(source.file)}`));
    LabKit.onTheme(() => draw(timeline.time));
    if (typeof ResizeObserver === 'function') new ResizeObserver(() => drawPlots(timeline.time)).observe(plots);

    function change(key, x) { v[key] = x; schedule(['kp0', 'kp1', 'kp2'].includes(key)); }
    const schedule = ui.debounce((rebuild) => recompute(rebuild), 80);

    function build3D() {
      for (const m of models) { m.data.delete(); m.model.delete(); }
      models = [];
      viewer.clear();
      res.runs.forEach((run, i) => {
        const model = mujoco.MjModel.from_xml_string(source.xml.replace(source.placeholder, `kp="${run.kp}"`));
        const data = new mujoco.MjData(model);
        const x = (i - 1) * 1.3;
        const inst = viewer.addModel(model, [x, 0, 0], LabKit.token(el, COLORS[i], '#0F6B8C'));
        models.push({ model, data, inst });
        const mount = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.08, 0.03), new THREE.MeshStandardMaterial({ color: 0x56656a }));
        mount.position.set(x, 0, 1.03);
        viewer.extras.add(mount);
      });
      targets3D();
      const d = Math.max(3.4, 1.95 / (Math.tan((20 * Math.PI) / 180) * viewer.camera.aspect));
      viewer.look([0, -d, 1.05], [0, 0, 0.82]);
    }
    function targets3D() {
      viewer.extras.children.filter((c) => c.userData.target).forEach((c) => viewer.extras.remove(c));
      res.runs.forEach((run, i) => {
        const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(0, 0, -0.5)]);
        const line = new THREE.Line(geo, new THREE.LineDashedMaterial({ color: LabKit.token(el, '--sol-b', '#C85F12'), dashSize: 0.03, gapSize: 0.02 }));
        line.computeLineDistances();
        line.position.set((i - 1) * 1.3, 0, 1);
        line.rotation.y = v.target_deg * DEG2RAD;
        line.userData.target = true;
        viewer.extras.add(line);
      });
    }
    function recompute(rebuild) {
      const t0 = performance.now();
      try { res = simulate(mujoco, source, v); } catch (e) { ui.showError(el, e); return; }
      const ms = Math.round(performance.now() - t0);
      pre.textContent = printLines(res).join('\n');
      status.textContent = T.computedIn(ms) + (LabKit.mujocoLog.length ? ` / MuJoCo: ${LabKit.mujocoLog[LabKit.mujocoLog.length - 1]}` : '');
      legend.textContent = '';
      res.runs.forEach((run, i) => {
        const chip = ui.h('span', 'lab-chip', `kp=${run.kp}`);
        chip.style.setProperty('--chip', `var(${COLORS[i]})`);
        legend.appendChild(chip);
      });
      if (rebuild || !models.length) build3D(); else targets3D();
      timeline.setDuration(v.duration);
      draw(timeline.time);
    }
    function draw(t) {
      if (!res) return;
      res.runs.forEach((run, i) => {
        const trace = run[mode], k = indexAt(trace, t), m = models[i];
        if (!m) return;
        m.data.qpos[0] = k < 0 ? 0 : trace.deg[k] * DEG2RAD;
        mujoco.mj_forward(m.model, m.data);
        viewer.setPose(m.inst, m.data.geom_xpos, m.data.geom_xmat);
      });
      drawPlots(t);
    }
    function drawPlots(t) {
      if (!res) return;
      let lo = 0, hi = v.target_deg;
      for (const r of res.runs) for (const k of ['undamped', 'damped']) { lo = Math.min(lo, minOf(r[k].deg)); hi = Math.max(hi, maxOf(r[k].deg)); }
      const pad = (hi - lo) * 0.08 || 1;
      [['undamped', L.plotUndamped], ['damped', L.plotDamped(v.dampratio)]].forEach(([key, title], j) => {
        LabKit.drawPlot(canvases[j], {
          title,
          series: res.runs.map((r, i) => ({ name: `kp=${r.kp}`, color: COLORS[i], x: r[key].t, y: r[key].deg })),
          notes: res.runs.map((r, i) => {
            const n = noteAt(r[key], key);
            return { x: r[key].t[n.k], y: r[key].deg[n.k], text: (key === 'undamped' ? L.maxNote : L.lastNote)(n.text), color: COLORS[i] };
          }),
          hlines: [{ y: v.target_deg, label: L.targetLine(v.target_deg), color: '--sol-b' }],
          yRange: [lo - pad, hi + pad], xRange: [0, v.duration], xLabel: L.xLabel, yLabel: L.yLabel, playhead: t,
        });
      });
    }
    recompute(true);
  }

  LabKit.scenes.b15_position_kp = { id: 'b15_position_kp', needs: { mujoco: true, three: true }, defaults, simulate, printLines, noteAt, indexAt, mount };
  if (typeof module === 'object' && module.exports) module.exports = LabKit.scenes.b15_position_kp;
})(typeof window !== 'undefined' ? window : globalThis);
