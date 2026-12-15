/**
 * Live scene b19_timestep (section 4.9): a large timestep makes the simulation blow up.
 * The XML and the first values come from the English rewrite en/04-mujoco-basics/b19_timestep.py. simulate()
 * repeats that file's loop with MuJoCo 3.17.0 (WebAssembly); stiffness and mass are written into the same XML.
 */
(function (root) {
  'use strict';
  const LabKit = root.LabKit || (root.LabKit = {});
  LabKit.scenes = LabKit.scenes || {};
  const COLORS = ['--accent', '--sol-b', '--bad'];
  const WALL_X = -0.35, ROW_Z = [0.66, 0.4, 0.14], CLAMP = 0.6;

  function defaults(source) {
    const d = source.defaults;
    return { dt0: d.dts[0], dt1: d.dts[1], dt2: d.dts[2], stiffness: d.stiffness, mass: d.mass, x0: d.x0, duration: d.duration };
  }

  /** The file's XML with this stiffness and mass (unchanged for the first values). */
  function modelXml(source, v) {
    return source.xml.replace(/stiffness="[\d.]+"/, `stiffness="${v.stiffness}"`)
      .replace(/(<geom type="sphere"[^>]*mass=")[\d.]+(")/, `$1${v.mass}$2`);
  }

  function simulate(mujoco, source, v) {
    const xml = modelXml(source, v);
    const runs = [v.dt0, v.dt1, v.dt2].map((dt) => {
      const model = mujoco.MjModel.from_xml_string(xml.replace(source.placeholder, String(dt)));
      const data = new mujoco.MjData(model);
      try {
        data.qpos[0] = v.x0;
        const t = [0.0], x = [v.x0];
        while (data.time < v.duration) {
          mujoco.mj_step(model, data);
          t.push(data.time);
          x.push(data.qpos[0]);
        }
        let far = 0;
        for (const p of x) far = Math.max(far, Math.abs(p));
        return { dt, t, x, farthest: far };
      } finally { data.delete(); model.delete(); }
    });
    return { v, runs, omega: Math.sqrt(v.stiffness / v.mass) };
  }

  function printLines(res) {
    const { omega, v } = res;
    const g = LabKit.util.pyG;
    return [`time for one oscillation: ${((2 * Math.PI) / omega).toFixed(4)} s, 2/omega = ${(2 / omega).toFixed(3)} s`,
      ...res.runs.map((r) => `timestep ${r.dt}: farthest within ${v.duration} s ${g(r.farthest)} m`)];
  }

  /**
   * Semi-implicit Euler on x'' = -w^2 x with step h: stable when h w < 2, and then the swing grows to at most
   * x0 / sqrt(1 - (h w / 2)^2). At h w = 2 both eigenvalues are -1 and A cannot be diagonalized, so a swing started
   * from rest grows by 2 x0 per step; above 2 it grows by |lambda| per step.
   */
  function theory(h, w, x0) {
    const hw = h * w, b = 1 - (hw * hw) / 2;
    if (hw < 2) return { stable: true, hw, bound: x0 / Math.sqrt(1 - (hw / 2) ** 2), lambda: 1 };
    return { stable: false, hw, bound: Infinity, lambda: Math.abs(b) + Math.sqrt(b * b - 1) };
  }

  function mount(el, ctx) {
    const { T, ui, mujoco, THREE, source } = ctx;
    const L = T.b19;
    const first = defaults(source);
    const v = { ...first };
    let res = null;
    el.textContent = '';
    const controls = ui.h('div', 'lab-controls');
    el.appendChild(controls);
    const step = { min: 0.001, max: 0.03, step: 0.001, unit: T.seconds };
    const sliders = {
      dt0: ui.slider(controls, { ...step, label: L.dt(1), value: v.dt0 }, (x) => change('dt0', x)),
      dt1: ui.slider(controls, { ...step, label: L.dt(2), value: v.dt1 }, (x) => change('dt1', x)),
      dt2: ui.slider(controls, { ...step, label: L.dt(3), value: v.dt2 }, (x) => change('dt2', x)),
      stiffness: ui.slider(controls, { label: L.stiffness, unit: 'N/m', min: 100, max: 40000, step: 100, value: v.stiffness }, (x) => change('stiffness', x)),
      mass: ui.slider(controls, { label: L.mass, unit: 'kg', min: 0.1, max: 5, step: 0.1, value: v.mass }, (x) => change('mass', x)),
      x0: ui.slider(controls, { label: L.x0, unit: 'm', min: 0.01, max: 0.3, step: 0.01, value: v.x0 }, (x) => change('x0', x)),
      duration: ui.slider(controls, { label: L.duration, unit: T.seconds, min: 0.1, max: 2, step: 0.1, value: v.duration }, (x) => change('duration', x)),
    };
    const tools = ui.h('div', 'lab-tools');
    el.appendChild(tools);
    ui.button(tools, T.resetValues, () => { Object.assign(v, first); for (const k in sliders) sliders[k].set(v[k]); recompute(); });
    const view = ui.h('div', 'lab-view lab-view-wide');
    el.appendChild(view);
    const legend = ui.h('div', 'lab-rows');
    el.appendChild(legend);
    const viewer = LabKit.createViewer(THREE, view, { onEvict: () => { if (ctx.onEvict) ctx.onEvict(); } });
    const timeline = LabKit.createTimeline(el, { duration: v.duration, onTime: draw, onHome: () => viewer.goHome() });
    const plots = ui.h('div', 'lab-plots lab-plots-3');
    const canvases = [0, 1, 2].map(() => { const c = ui.h('canvas', 'lab-plot'); plots.appendChild(c); return c; });
    el.appendChild(plots);
    el.appendChild(ui.h('p', 'lab-cap', T.printed));
    const pre = ui.h('pre', 'lab-out');
    el.appendChild(pre);
    const status = ui.h('p', 'lab-note');
    el.appendChild(status);
    el.appendChild(ui.h('p', 'lab-note', `${L.hint} ${T.dragHint} ${T.sourceNote(source.file)}`));
    LabKit.onTheme(() => { build3D(); draw(timeline.time); });
    if (typeof ResizeObserver === 'function') new ResizeObserver(() => drawPlots(timeline.time)).observe(plots);
    const rows = [];

    function change(key, x) { v[key] = x; schedule(); }
    const schedule = ui.debounce(() => recompute(), 80);

    function springPoints(x1, z) {
      const pts = [], n = 14, xs = WALL_X + 0.02;
      for (let i = 0; i <= n; i++) {
        const off = i === 0 || i === n ? 0 : (i % 2 ? 0.025 : -0.025);
        pts.push(new THREE.Vector3(xs + (x1 - xs) * (i / n), 0, z + off));
      }
      return pts;
    }
    function build3D() {
      viewer.clear();
      rows.length = 0;
      const ink = LabKit.token(el, '--ink', '#14202A');
      ROW_Z.forEach((z, i) => {
        const wall = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.12, 0.16), new THREE.MeshStandardMaterial({ color: 0x56656a }));
        wall.position.set(WALL_X, 0, z);
        const ball = new THREE.Mesh(new THREE.SphereGeometry(0.05, 32, 16), new THREE.MeshStandardMaterial({ color: LabKit.token(el, COLORS[i], '#0F6B8C'), roughness: 0.4 }));
        ball.castShadow = true;
        const spring = new THREE.Line(new THREE.BufferGeometry().setFromPoints(springPoints(0, z)), new THREE.LineBasicMaterial({ color: ink }));
        const mark = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.004, 0.13), new THREE.MeshBasicMaterial({ color: LabKit.token(el, '--sol-b', '#C85F12') }));
        mark.position.set(v.x0, 0, z);
        viewer.extras.add(wall, ball, spring, mark);
        rows.push({ ball, spring, mark, z });
      });
      const zero = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.003, 0.75), new THREE.MeshBasicMaterial({ color: LabKit.token(el, '--ghost', '#9AA8B2') }));
      zero.position.set(0, 0, 0.4);
      viewer.extras.add(zero);
      const d = Math.max(1.45, 0.82 / (Math.tan((20 * Math.PI) / 180) * viewer.camera.aspect));
      viewer.look([0.05, -d, 0.42], [0.05, 0, 0.38]);
    }
    function recompute() {
      const t0 = performance.now();
      try { res = simulate(mujoco, source, v); } catch (e) { ui.showError(el, e); return; }
      const ms = Math.round(performance.now() - t0);
      pre.textContent = printLines(res).join('\n');
      status.textContent = T.computedIn(ms);
      legend.textContent = '';
      res.runs.forEach((run, i) => {
        const th = theory(run.dt, res.omega, v.x0);
        const row = ui.h('p', 'lab-row-label');
        const chip = ui.h('span', 'lab-chip', L.row(run.dt, th.hw.toFixed(2)));
        chip.style.setProperty('--chip', `var(${COLORS[i]})`);
        row.append(chip, ui.h('span', th.stable ? 'lab-ok-text' : 'lab-bad-text', th.stable ? L.stable : L.unstable), ui.h('span', 'lab-clamp'));
        legend.appendChild(row);
      });
      rows.forEach((r) => r.mark.position.set(v.x0, 0, r.z));
      timeline.setDuration(v.duration);
      draw(timeline.time);
    }
    function draw(t) {
      if (!res) return;
      res.runs.forEach((run, i) => {
        const k = Math.min(run.x.length - 1, Math.max(0, Math.round(t / run.dt)));
        const x = run.x[k], row = rows[i], shown = Math.max(-CLAMP, Math.min(CLAMP, x));
        if (!row) return;
        row.ball.position.set(shown, 0, row.z);
        row.spring.geometry.setFromPoints(springPoints(shown, row.z));
        const note = legend.children[i] && legend.children[i].querySelector('.lab-clamp');
        if (note) note.textContent = Math.abs(x) > CLAMP ? L.clamped(LabKit.util.pyG(x)) : '';
      });
      viewer.requestRender();
      drawPlots(t);
    }
    function drawPlots(t) {
      if (!res) return;
      res.runs.forEach((run, i) => {
        const th = theory(run.dt, res.omega, v.x0);
        const k = run.x.map(Math.abs).indexOf(run.farthest);
        LabKit.drawPlot(canvases[i], {
          title: `timestep = ${run.dt}${T.seconds} ${th.stable ? L.stable : L.unstable}`,
          series: [{ x: run.t, y: run.x, color: COLORS[i], width: 1.5 }],
          hlines: th.stable ? [{ y: th.bound, label: L.theoryLine(th.bound.toFixed(3)), color: '--sol-b' }, { y: -th.bound, label: '', color: '--sol-b' }] : [],
          notes: [{ x: run.t[k], y: run.x[k], text: L.farthestNote(LabKit.util.pyG(run.farthest)), color: COLORS[i] }],
          xLabel: L.xLabel, yLabel: L.yLabel, xRange: [0, v.duration], playhead: t,
        });
      });
    }
    build3D();
    recompute();
  }

  LabKit.scenes.b19_timestep = { id: 'b19_timestep', needs: { mujoco: true, three: true }, defaults, modelXml, simulate, printLines, theory, mount };
  if (typeof module === 'object' && module.exports) module.exports = LabKit.scenes.b19_timestep;
})(typeof window !== 'undefined' ? window : globalThis);
