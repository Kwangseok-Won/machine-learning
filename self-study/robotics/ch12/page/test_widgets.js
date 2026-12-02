// Check the model of the chapter-12 widget (the step response of the class pendulum with P, I and D) against the
// Python code of R/en/12-pid on the same settings:
// - step_expected.json (written by gen_widget_data.py with MuJoCo: pendulum_scene.run, pid.PID, step_metrics),
// - the verified English outputs in R/en/12-pid/outputs (b02, b04, b05, b06, b07, b08),
// - numbers R/ch12/notes.md works out by hand (damping ratios, kd x period / J, the first torque, quiz answers).
// usage: node test_widgets.js        exits 1 when a check fails; the last line is "all checks passed"
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const ctx = { console, Math };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'widgets.js'), 'utf8'), ctx);
const M = ctx.Ch12Models;
const EXP = JSON.parse(fs.readFileSync(path.join(__dirname, 'step_expected.json'), 'utf8'));
const OUTS = path.join(__dirname, '..', '..', 'en', '12-pid', 'outputs');
const output = (name) => fs.readFileSync(path.join(OUTS, name), 'utf8').replace(/\r/g, '').split('\n');
const RAD = 180 / Math.PI;
let failed = 0, passed = 0;
function same(name, got, want) {
  const g = JSON.stringify(got), w = JSON.stringify(want), ok = g === w;
  if (!ok) { console.log(`FAIL ${name}: got ${g}, want ${w}`); failed++; } else { console.log(`ok   ${name}: ${g.length > 150 ? g.slice(0, 150) + ' ...' : g}`); passed++; }
}
function near(name, got, want, tol) {
  const flat = (v) => (Array.isArray(v) ? v.flat(Infinity) : [v]);
  const g = flat(got), w = flat(want);
  const worst = g.length === w.length ? Math.max(...g.map((v, i) => Math.abs(v - w[i]))) : Infinity;
  if (!(worst <= tol)) { console.log(`FAIL ${name}: largest difference ${worst} > ${tol}`); failed++; } else { console.log(`ok   ${name}: largest difference ${worst.toExponential(1)} (tolerance ${tol})`); passed++; }
}
const nan = (x) => (x === null ? NaN : x);                  // the JSON writes Python's nan as null
const sim = (r) => M.simulate({ kp: r.kp, ki: r.ki, kd: r.kd, period: r.period, duration: r.duration });
const pad = (s, n) => String(s).padStart(n);

// ---------- the constants and the settings on offer are the ones gen_widget_data.py read and used
same('plant: J, mgl, damping, time step, motor limit, target', [M.PLANT.J, M.PLANT.mgl, M.PLANT.damping, M.PLANT.timestep, M.PLANT.torqueLimit, M.PLANT.targetDeg],
  [EXP.plant.J, EXP.plant.mgl, EXP.plant.damping, EXP.plant.timestep, EXP.plant.torque_limit, EXP.plant.target_deg]);
same('the slider grid of the widget is the grid the sample was drawn from', [M.GRID.kp, M.GRID.ki, M.GRID.kd, M.GRID.periods, M.GRID.durations],
  [EXP.grid.kp, EXP.grid.ki, EXP.grid.kd, EXP.grid.periods, EXP.grid.durations]);
near('mgl is 9.81 x (1.0 x 0.5 + 0.01 x 0.25) as section "들어가며" computes it', M.PLANT.mgl, 9.81 * 0.5025, 1e-14);

// ---------- numbers are written and rounded the way Python does it
const wrongFormat = EXP.format.filter(([x, n, text]) => M.pyFixed(x, n) !== text);
same(`pyFixed equals Python's format(x, '.nf') on ${EXP.format.length} cases (ties, signs, tiny and large numbers)`, wrongFormat.slice(0, 5), []);
const ties = EXP.format.filter(([x, n, text]) => Math.abs(x).toFixed(n) !== text.replace('-', ''));
same('the cases include ties where toFixed alone would differ from Python', ties.length > 20, true);
same(`pyRound equals Python's round() on ${EXP.round.length} cases`, EXP.round.filter(([x, r]) => M.pyRound(x) !== r), []);

// ---------- the class runs: every measure, the printed line, and whole curves against MuJoCo
let worstCurve = 0;
for (const r of EXP.named) {
  const got = sim(r), m = got.metrics;
  same(`${r.name}: the line metrics_text prints`, got.text, r.text);
  same(`${r.name}: samples, and which measures are nan`, [got.samples, Number.isNaN(m.rise), Number.isNaN(m.settle)], [r.samples, r.rise === null, r.settle === null]);
  near(`${r.name}: rise, overshoot, settle, error, highest and last angle`,
    [m.rise, m.overshoot, m.settle, m.error, got.peakDeg, got.endDeg].map((x) => (Number.isNaN(x) ? -1 : x)),
    [nan(r.rise), r.overshoot, nan(r.settle), r.error, r.peak_deg, r.end_deg].map((x) => (Number.isNaN(x) ? -1 : x)), r.period >= 0.08 ? 1e-6 : 1e-9);
  if (r.angles) {
    const diff = Math.max(...got.log.angle.map((a, i) => Math.abs(a - r.angles[i]))) * RAD;
    worstCurve = Math.max(worstCurve, diff);
    near(`${r.name}: every angle of the log against MuJoCo (degrees)`, diff, 0, 1e-10);
  }
}
console.log(`     whole curves: the widget's pendulum is within ${worstCurve.toExponential(1)} degrees of MuJoCo`);

// ---------- what the sliders, the period buttons and the log-length buttons can be set to: the corners of the
// slider ranges (all gains off, each alone at full strength, every mix of extremes), then a seeded random sample
const rows = EXP.sample.map((row) => Object.fromEntries(EXP.sample_columns.map((name, i) => [name, row[i]])));
same('the first rows are the corners of the slider ranges, at three pairs of control period and log length',
  [EXP.corners, rows.slice(0, EXP.corners).every((r) => M.GRID.kp.slice(0, 2).includes(r.kp) && M.GRID.ki.slice(0, 2).includes(r.ki) && M.GRID.kd.slice(0, 2).includes(r.kd))], [24, true]);
same('corner: no control at all leaves the pendulum hanging (error 60 degrees, no rise, no settling)', sim({ kp: 0, ki: 0, kd: 0, period: 0.01, duration: 4 }).text,
  'rise    -     overshoot   0.0%  settling    -     steady-state error  60.00 deg');
const offGrid = rows.filter((r) => !(Number.isInteger(r.kp) && r.kp >= M.GRID.kp[0] && r.kp <= M.GRID.kp[1] && Number.isInteger(r.ki) && r.ki <= M.GRID.ki[1] &&
  Math.abs(r.kd * 10 - Math.round(r.kd * 10)) < 1e-9 && r.kd <= M.GRID.kd[1] && M.GRID.periods.includes(r.period) && M.GRID.durations.includes(r.duration)));
same(`the ${rows.length} sampled settings are settings the widget offers`, offGrid.length, 0);
const wrongText = [], wrongNumbers = [];
let worstSettled = 0, worstUnsettled = 0;       // a run that never settles can be unstable, where the last bits of the arithmetic grow
for (const r of rows) {
  const got = sim(r), m = got.metrics;
  if (got.text !== r.text || got.samples !== r.samples) wrongText.push([r.kp, r.ki, r.kd, r.period, r.duration, got.text, r.text]);
  const g = [m.rise, m.settle, m.overshoot, m.error * RAD, got.peakDeg], w = [nan(r.rise), nan(r.settle), r.overshoot, r.error * RAD, r.peak_deg];
  const diff = Math.max(...g.map((x, i) => (Number.isNaN(x) && Number.isNaN(w[i]) ? 0 : Math.abs(x - w[i]))));
  if (r.settle === null) worstUnsettled = Math.max(worstUnsettled, diff); else worstSettled = Math.max(worstSettled, diff);
  if (!(diff <= (r.settle === null ? 1e-3 : 1e-9))) wrongNumbers.push([r.kp, r.ki, r.kd, r.period, r.duration, diff]);
}
same(`sample: the printed line and the number of samples equal the Python run in all ${rows.length} settings`, wrongText.slice(0, 3), []);
same(`sample: rise, settle, overshoot (%), error and highest angle (deg) within 1e-9 where the run settles (worst ${worstSettled.toExponential(1)}) and within 1e-3 where it does not (worst ${worstUnsettled.toExponential(1)})`, wrongNumbers.slice(0, 3), []);
same('sample: settings that never settle are among them', rows.filter((r) => r.settle === null).length > 50 && rows.filter((r) => r.settle !== null).length > 50, true);
same('sample: control periods other than 0.01 s and log lengths other than 4 s are among them', [new Set(rows.map((r) => r.period)).size, new Set(rows.map((r) => r.duration)).size], [6, 3]);

// ---------- the verified outputs of the English examples (the blocks the page shows)
const line = (g) => M.simulate(g).text;
same('b02_metrics.txt line 1', line({ kp: 30, ki: 30, kd: 3, duration: 2 }), output('b02_metrics.txt')[0]);
const b06 = output('b06_add_i.txt');
[0, 10, 30, 100].forEach((ki, i) => same(`b06_add_i.txt line ${i + 1}`, `ki=${pad(ki, 3)}: ` + line({ kp: 30, ki, kd: 5.7 }), b06[i]));
const b07 = output('b07_period.txt');
[0.002, 0.01, 0.02, 0.04, 0.06, 0.08].forEach((period, i) => same(`b07_period.txt line ${i + 1}`,
  `period ${M.pyFixed(period, 3)} s (${pad(M.pyFixed(1 / period, 0), 4)} Hz, kd*period/J = ${M.pyFixed(5.7 * period / 0.2515, 2)}): ` + line({ kp: 30, ki: 30, kd: 5.7, period }), b07[i]));
const b08 = output('b08_tick_gains.txt');
same('b08_tick_gains.txt line 1 (100 Hz, PID with the period)', '100 Hz PID with the period: ' + line({ kp: 30, ki: 30, kd: 5.7, period: 0.01 }), b08[0]);
same('b08_tick_gains.txt line 3 (200 Hz, PID with the period)', '200 Hz PID with the period: ' + line({ kp: 30, ki: 30, kd: 5.7, period: 0.005 }), b08[2]);
// notes 12.5: the tick gains tuned at 100 Hz act at 200 Hz like ki 60 and kd 2.85 in a PID that knows its period
same('b08 line 4 (tick gains at 200 Hz) is the PID (30, 60, 2.85) at 200 Hz', line({ kp: 30, ki: 60, kd: 2.85, period: 0.005 }), b08[3].split(': ')[1]);
const b04 = output('b04_p_only.txt');
[5, 15, 30].forEach((kp, i) => {
  const deg = M.simulate({ kp, ki: 0, kd: 0 }).log.angle.map((a) => a * RAD), first = deg.slice(0, 100), last = deg.slice(-100);
  const lo = Math.min(...last), hi = Math.max(...last);
  same(`b04_p_only.txt line ${i + 1}`, `kp=${pad(kp, 2)}: first 1 s ${pad(M.pyFixed(Math.min(...first) + 0.0, 1), 5)} to ${pad(M.pyFixed(Math.max(...first), 1), 5)} deg, ` +
    `last 1 s ${pad(M.pyFixed(lo, 1), 5)} to ${pad(M.pyFixed(hi, 1), 5)} deg, center of the swing ${pad(M.pyFixed((lo + hi) / 2, 1), 4)} deg`, b04[i]);
});
const b05 = output('b05_add_d.txt');
const D30 = M.derived({ kp: 30, kd: 0 });
same('b05_add_d.txt line 1 (J and the critical kd)', `J = ${M.pyFixed(M.PLANT.J, 4)} kg·m², kd at which the swinging just disappears ≈ ${M.pyFixed(D30.criticalKd, 2)}`, b05[0]);
[0, 1, 3, 5.7, 12].forEach((kd, i) => {
  const run = M.simulate({ kp: 30, ki: 0, kd, duration: 3 }), deg = run.log.angle.map((a) => a * RAD);
  const settled = deg.slice(-50).reduce((s, x) => s + x, 0) / 50;
  let lastOutside = -1;
  deg.forEach((x, k) => { if (Math.abs(x - settled) > 1.0) lastOutside = k; });
  const text = lastOutside === deg.length - 1 ? ' never' : `${M.pyFixed(run.log.time[lastOutside + 1], 2)} s`;
  same(`b05_add_d.txt line ${i + 2}`, `kd=${pad(M.pyFixed(kd, 1), 4)}: highest ${pad(M.pyFixed(run.peakDeg, 1), 5)} deg, end ${pad(M.pyFixed(settled, 1), 5)} deg, time to settle within ±1 deg of the end ${text}`, b05[i + 1]);
});

// ---------- the controller and the motor limit
const first = M.pid(30, 30, 5.7, 0.01)(60 / RAD, 0);
same('notes 12.1: the first torque of PID(30, 30, 5.7) for 0 -> 60 deg is 31.42 + 0.31 + 0 = 31.73 N·m', M.pyFixed(first, 2), '31.73');
same('quiz 14-2: the first torque of PID(20, 10, 2) for 0 -> 90 deg is 31.57 N·m', M.pyFixed(M.pid(20, 10, 2, 0.01)(Math.PI / 2, 0), 2), '31.57');
const pid = M.pid(2, 3, 5, 0.1);
near('PID keeps its integral and its last error between calls (the second call by hand)', [pid(1, 0), pid(1, 0.4)], [2 * 1 + 3 * 0.1 + 0, 2 * 0.6 + 3 * (0.1 + 0.06) + 5 * (0.6 - 1) / 0.1], 1e-12);
const strong = M.run(M.pid(100, 0, 0, 0.01), 60 / RAD, 0.05, 0.01);
same('kp 100 asks for 104.7 N·m at the start and the motor gives 50', [M.pyFixed(strong.request[0], 1), strong.torque[0]], ['104.7', 50]);
same('the log has one row per control period and starts at rest', [strong.time.length, strong.time[1], strong.angle[0]], [5, 0.01, 0]);

// ---------- step_metrics on small made-up logs (the branches of the Python function)
const T5 = [0, 1, 2, 3, 4];
const mm = (values) => { const m = M.stepMetrics(T5, values, 0, 1); return [m.rise, m.overshoot, m.settle, m.error].map((x) => (Number.isNaN(x) ? 'nan' : +x.toFixed(6))); };
same('step_metrics: reaches 90%, overshoots, settles (settle = the sample after the last one outside)', mm([0, 0.5, 1.2, 1.01, 1.0]), [1, 20, 3, 0]);
same('step_metrics: last sample outside the band -> settle nan', mm([0, 0.5, 1.0, 1.0, 1.05]), [1, 5, 'nan', -0.05]);
same('step_metrics: never reaches 90% -> rise nan, overshoot 0', mm([0, 0.2, 0.5, 0.7, 0.8]), ['nan', 0, 'nan', 0.2]);
same('step_metrics: inside the band from the first sample -> settle = first time', mm([1, 1, 1.01, 1, 1]), [0, 1, 0, 0]);
same('metrics_text of nan measures', M.metricsText({ rise: NaN, overshoot: 0, settle: NaN, error: 7.47 / RAD }), 'rise    -     overshoot   0.0%  settling    -     steady-state error   7.47 deg');
same('metrics_text: a small negative error prints -0.00 as Python does (b08 line 4)', M.metricsText({ rise: 0.14, overshoot: 24.1, settle: 0.77, error: -0.004 / RAD }).slice(-9), '-0.00 deg');

// ---------- the hand formulas the readout shows next to the measured numbers (notes 12.2, 12.3, 12.5)
same('12.3: stiffness K = kp + mgl cos 60 = 32.46 and the critical kd 5.71', [M.pyFixed(D30.stiffness, 2), M.pyFixed(D30.criticalKd, 2)], ['32.46', '5.71']);
same('12.3 table: damping ratio for kd 0, 1, 3, 5.7, 12 (joint friction included)', [0, 1, 3, 5.7, 12].map((kd) => M.pyFixed(M.derived({ kp: 30, kd }).zeta, kd ? 2 : 3)), ['0.003', '0.18', '0.53', '1.00', '2.10']);
same('quiz 14-6: kd for a damping ratio of 0.7 is 4.0', M.pyFixed(0.7 * D30.criticalKd, 1), '4.0');
same('12.5: kd x period / J for the six periods of b07', M.GRID.periods.map((period) => M.pyFixed(M.derived({ kp: 30, kd: 5.7, period }).kdTJ, 2)), ['0.05', '0.23', '0.45', '0.91', '1.36', '1.81']);
same('12.2 table: the negative damping kp x period / 2 for kp 5, 15, 30 at 100 Hz', [5, 15, 30].map((kp) => M.derived({ kp, kd: 0 }).delayDamping), [0.025, 0.075, 0.15]);

console.log(`\n${passed} checks passed, ${failed} failed`);
if (failed) process.exit(1);
console.log('all checks passed');
