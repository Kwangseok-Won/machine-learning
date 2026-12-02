// Check the chapter-8 widget models against the verified numbers: the English runs in R/en/08-kalman/outputs
// (b05, b07, b09, b15, b17), the widget section and the "직접 해 본 것" tables of R/ch8/notes.md.
// The b09 replay uses the numbers of numpy default_rng(0) from R/lab/data/rng.json, as the page does.
// usage: node test_widgets.js        exits 1 when a check fails; the last line is "all checks passed"
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const ctx = { console, Math };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'widgets.js'), 'utf8'), ctx);
const M = ctx.Ch8Models;
const OUTS = path.join(__dirname, '..', '..', 'en', '08-kalman', 'outputs');
const output = (name) => fs.readFileSync(path.join(OUTS, name), 'utf8').replace(/\r/g, '').split('\n');
let failed = 0, passed = 0;
function same(name, got, want) {
  const g = JSON.stringify(got), w = JSON.stringify(want), ok = g === w;
  if (!ok) { console.log(`FAIL ${name}: got ${g}, want ${w}`); failed++; } else { console.log(`ok   ${name}: ${g}`); passed++; }
}
function near(name, got, want, tol) {
  const ok = Math.abs(got - want) <= tol;
  if (!ok) { console.log(`FAIL ${name}: got ${got}, want ${want} ± ${tol}`); failed++; } else { console.log(`ok   ${name}: ${got}`); passed++; }
}
// Python's format(x, '.nf'): round half to even on the exact binary value, keep the sign of a negative zero result
function py(x, n) {
  const a = Math.abs(x), s = a.toPrecision(100), [ip, fp = ''] = s.split('.');
  const tie = /^50*$/.test(fp.slice(n)), last = n ? +fp[n - 1] : +ip.slice(-1);
  const out = tie && last % 2 === 0 ? (n ? `${ip}.${fp.slice(0, n)}` : ip) : a.toFixed(n);
  return (x < 0 || Object.is(x, -0) ? '-' : '') + out;
}
const plus = (x, n) => (x >= 0 && !Object.is(x, -0) ? '+' : '') + py(x, n);      // format(x, '+.nf')
const DEG = Math.PI / 180;

// (가) b05 and the notes: multiply two normal distributions
const g = M.gauss(10, 4, 16, 3);
same('b05 formula line', `Formula: mean ${py(g.mean, 2)} deg, std ${py(g.std, 2)} deg`, output('b05_gauss_product.txt')[0]);
same('notes (가) K for 10±4 and 16±3', py(g.K, 2), '0.64');
for (const [a, b, want] of [[[20, 2], [26, 2], ['23.00', '1.41']], [[10, 4], [16, 1], ['15.65', '0.97']]]) {
  const r = M.gauss(a[0], a[1], b[0], b[1]);
  same(`notes (가) ${a[0]}±${a[1]} and ${b[0]}±${b[1]}`, [py(r.mean, 2), py(r.std, 2)], want);
}

// (다) b07 and the notes: time constant, crossing frequency, drift
const b07 = output('b07_alpha_sweep.txt').slice(1, 6).map((l) => l.split('|')[1].trim());
same('b07 tau column', [0.5, 0.9, 0.98, 0.995, 0.999].map((a) => `${py(M.comp(a, 0.01, 0).tau, 2)} s`), b07);
same('notes (다) 0.98, 0.01 s: tau and f_c', [py(M.comp(0.98, 0.01, 0).tau, 2), py(M.comp(0.98, 0.01, 0).fc, 2)], ['0.49', '0.32']);
same('notes (다) 0.97 and 0.999', [py(M.comp(0.97, 0.01, 0).tau, 2), py(M.comp(0.999, 0.01, 0).tau, 2)], ['0.32', '9.99']);
same('notes (다) drift b*tau for b 0.02 and 0.05', [py(M.comp(0.98, 0.01, 0.02).driftDeg, 2), py(M.comp(0.98, 0.01, 0.05).driftDeg, 2)], ['0.56', '1.40']);
same('notes (2차시) 0.98 at 1000 Hz', py(M.comp(0.98, 0.001, 0).tau, 3), '0.049');
near('slide 18: the two shares cross at f_c', M.lowShare(0.3248, 0.3248) - M.highShare(0.3248, 0.3248), 0, 1e-12);

// (라) b09: the replay with the numbers of default_rng(0) gives the example's table line by line
const rng = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'lab', 'data', 'rng.json'), 'utf8'));
same('rng.json holds standard_normal(200)', [rng.formula, rng.seeds['0'].length], ['numpy.random.default_rng(seed).standard_normal(200)', 200]);
const z = rng.seeds['0'];
const qFmt = (Q) => (Q === 0 ? '0e+00' : Q.toExponential(0).replace(/e([+-])(\d)$/, 'e$10$2')).padStart(8);   // format(Q, '8.0e')
const qLine = (Q, R, noise) => {
  const r = M.qRun(z, Q, R, noise);
  const catchUp = r.catchUp == null ? 'never' : `${String(r.catchUp).padStart(3)} steps`;
  const jitter = r.jitterMm == null ? '-' : `${py(r.jitterMm, 1).padStart(5)} mm`;
  return ` ${qFmt(Q)} | ${catchUp.padStart(12)} | ${jitter.padStart(10)} | ${py(r.K, 3)}`;
};
const QS = [0.0, 1e-6, 1e-5, 1e-4, 1e-3];
same('b09 table (R = 0.02², noise 0.02)', QS.map((Q) => qLine(Q, 0.02 ** 2, 0.02)), output('b09_q_effect.txt').slice(1, 6));
same('notes (라) steady K from the formula', [1e-6, 1e-5, 1e-4, 1e-3].map((Q) => py(M.steady(Q, 0.02 ** 2).K, 3)), ['0.049', '0.146', '0.390', '0.766']);
same('notes (라) R = 0.01², Q = 1e-4', py(M.steady(1e-4, 0.01 ** 2).K, 3), '0.618');
same('notes (2차시) catch-up estimates for K 0.390 and 0.766', [py(M.steady(1e-4, 4e-4).catchUp, 1), py(M.steady(1e-3, 4e-4).catchUp, 1)], ['6.1', '2.1']);
same('notes (2차시) jitter estimate for K 0.390', py(0.02 * M.steady(1e-4, 4e-4).jitterFactor * 1000, 1), '9.8');
// the notes' table of the slide-26 task: R alone set to 0.01², then the measurement noise too
const row = (Q, noise) => { const r = M.qRun(z, Q, 0.01 ** 2, noise); return [r.catchUp, r.jitterMm == null ? '-' : py(r.jitterMm, 1), py(r.K, 3)]; };
same('notes (2차시) R only 0.01²', [1e-6, 1e-5, 1e-4, 1e-3].map((Q) => row(Q, 0.02)), [[29, '3.2', '0.095'], [9, '7.0', '0.270'], [4, '12.2', '0.618'], [3, '17.2', '0.916']]);
same('notes (2차시) R and noise 0.01', [1e-6, 1e-5, 1e-4, 1e-3].map((Q) => row(Q, 0.01)), [[29, '1.6', '0.095'], [9, '3.5', '0.270'], [4, '6.1', '0.618'], [3, '8.6', '0.916']]);
same('notes (2차시) Q = 0 never catches up, K 0.005', row(0, 0.02), [null, '-', '0.005']);

// (바) cv_data and the notes: F P F^T, the gain of one position measurement, the Q of the constant-velocity model
const v = M.cov(0.5, 1, 2, 2);
same('notes (바) F P F^T for dt 0.5, P = diag(1, 4)', v.Pm, [[2, 2], [2, 4]]);
same('notes (바) K for H = [1, 0], R = 2', v.K, [0.5, 0.5]);
const q = M.cvQ(0.1, 0.1);
same('notes (바) cv Q for q 0.1, dt 0.1', q.map((r) => r.map((x) => x.toExponential(1))), [['2.5e-6', '5.0e-5'], ['5.0e-5', '1.0e-3']]);
const e = M.ellipse([[2, 2], [2, 4]], 1);
near('ellipse axes are the square roots of the eigenvalues (3 ± √5)', e.r1 ** 2 + e.r2 ** 2, 6, 1e-12);

// (아) b15: the EKF and sigma-point rows equal the example's output; the exact mean matches the notes
const b15 = output('b15_banana.txt');
const B = M.banana(30 * DEG);
const bRow = (label, d) => ` ${label.padEnd(12)} | ${py(d.m[0], 3)} m | ${py(Math.sqrt(d.C[0][0]), 3)} m | ${py(Math.sqrt(d.C[1][1]), 3)} m`;
same('b15 EKF row', bRow('EKF', B.ekf), b15[2]);
same('b15 sigma points row', bRow('sigma points', B.sigma), b15[3]);
same('notes (아) mean x at 30 deg: exact, EKF, sigma points', [py(B.exact.m[0], 3), py(B.ekf.m[0], 3), py(B.sigma.m[0], 3)], ['0.872', '1.000', '0.872']);
const B10 = M.banana(10 * DEG);
same('notes (아) mean x at 10 deg: exact, EKF, sigma points', [py(B10.exact.m[0], 3), py(B10.ekf.m[0], 3), py(B10.sigma.m[0], 3)], ['0.985', '1.000', '0.985']);
near('b15 5000 points vs the exact distribution: mean x', B.exact.m[0], 0.870, 0.005);
near('b15 5000 points vs the exact distribution: x std', Math.sqrt(B.exact.C[0][0]), 0.175, 0.006);
near('b15 5000 points vs the exact distribution: y std', Math.sqrt(B.exact.C[1][1]), 0.463, 0.006);

// (자) b17: the corrected states with and without folding the bearing difference, printed as the example prints them
const W = M.wrapDemo(-179.5, 0.03, 2.0);
const wLine = (on, r) => `Wrapping ${on ? 'on ' : 'off'}: bearing innovation ${plus(r.nu[1] / DEG, 1).padStart(7)} deg -> corrected heading ` +
  `${plus(r.headingDeg, 1).padStart(7)} deg, position (${plus(r.x[0], 2)}, ${plus(r.x[1], 2)}) m`;
same('b17 output', [`Expected bearing ${plus(W.expectedDeg, 1)} deg, measured bearing ${plus(W.measDeg, 1)} deg`, wLine(false, W.off), wLine(true, W.on)],
  output('b17_angle_wrap.txt').slice(0, 3));
// the readout of the wrap widget formats with M.sgn: the same digits and signs as the example's output (also "-0.00")
const shown = (r) => [M.sgn(r.nu[1] / DEG, 1), M.sgn(r.headingDeg, 1), `(${M.sgn(r.x[0], 2)}, ${M.sgn(r.x[1], 2)})`];
same('wrap widget readout: innovation, heading, position', [shown(W.off), shown(W.on)],
  [['-358.6', '-145.5', '(-0.03, -1.71)'], ['+1.4', '-0.8', '(-0.00, +0.01)']]);
same('readout formats: sgn keeps a sign, f drops the sign of a rounded zero', [M.sgn(0, 1), M.sgn(-0.0004, 2), M.sgn(179.14, 1), M.f(-0.0004, 2), M.f(-1.26, 1)],
  ['+0.0', '-0.00', '+179.1', '0.00', '-1.3']);
same('notes (자) expected -170, measured +175', [py(175 - (-170), 0), py(M.wrap((175 - (-170)) * DEG) / DEG, 0)], ['345', '-15']);
same('wrap_angle folds into [-180, 180)', [M.wrap(Math.PI) / DEG, M.wrap(-Math.PI) / DEG], [-180, -180]);

console.log(`${passed} passed, ${failed} failed`);
if (failed) process.exit(1);
console.log('all checks passed');
