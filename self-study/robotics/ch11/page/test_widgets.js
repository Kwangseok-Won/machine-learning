// Check the chapter-11 widget models against the Python code of R/en/11-slam on the same data:
// - icp_expected.json (written by gen_widget_data.py with icp_tools.icp, best_fit_transform and the drive log),
// - the verified English outputs in R/en/11-slam/outputs (b05, b07, b10, b12 and the log-odds check file),
// - numbers the notes work out by hand (R/ch11/notes.md: the quiz answers and the widget section).
// usage: node test_widgets.js        exits 1 when a check fails; the last line is "all checks passed"
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const ctx = { console, Math };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'widgets.js'), 'utf8'), ctx);
const M = ctx.Ch11Models;
const DATA = JSON.parse(fs.readFileSync(path.join(__dirname, 'widget_data.json'), 'utf8'));
const EXP = JSON.parse(fs.readFileSync(path.join(__dirname, 'icp_expected.json'), 'utf8'));
const OUTS = path.join(__dirname, '..', '..', 'en', '11-slam', 'outputs');
const output = (name) => fs.readFileSync(path.join(OUTS, name), 'utf8').replace(/\r/g, '').split('\n');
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
// Python's format(x, '.nf'): round half to even on the exact binary value, keep the sign of a negative zero result
function py(x, n) {
  const a = Math.abs(x), s = a.toPrecision(100), [ip, fp = ''] = s.split('.');
  const tie = /^50*$/.test(fp.slice(n)), last = n ? +fp[n - 1] : +ip.slice(-1);
  const out = tie && last % 2 === 0 ? (n ? `${ip}.${fp.slice(0, n)}` : ip) : a.toFixed(n);
  return (x < 0 || Object.is(x, -0) ? '-' : '') + out;
}
const RAD = 180 / Math.PI;
const { target, source, truth } = DATA.icp;

// ---------- data
same('widget data: two scans and the true pose', [target.length, source.length, truth], [EXP.n_target, EXP.n_source, EXP.truth]);
same('widget data: wheel noise pairs', DATA.drift.noise.length, 84);

// ---------- the closed-form 2x2 SVD
const mul2 = (A, B) => [[A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]], [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]]];
for (const [name, H] of [['a rotation and stretch', [[3, 1], [-2, 4]]], ['negative determinant', [[1, 2], [3, 1]]], ['nearly singular', [[2, 4], [1, 2.000001]]], ['zero', [[0, 0], [0, 0]]]]) {
  const { U, S, Vt } = M.svd2(H);
  near(`svd2 ${name}: U diag(S) Vt gives H back`, mul2(mul2(U, [[S[0], 0], [0, S[1]]]), Vt), H, 1e-12);
  same(`svd2 ${name}: S sorted and not negative`, S[0] >= S[1] && S[1] >= 0, true);
  near(`svd2 ${name}: U and Vt are orthogonal`, [mul2(U, [[U[0][0], U[1][0]], [U[0][1], U[1][1]]]), mul2(Vt, [[Vt[0][0], Vt[1][0]], [Vt[0][1], Vt[1][1]]])], [[[1, 0], [0, 1]], [[1, 0], [0, 1]]], 1e-12);
}

// ---------- best_fit_transform: b07_best_fit.py (pairs known, pairs shuffled) and a mirrored point set
const b07 = EXP.b07, b07out = output('b07_best_fit.txt');
const known = M.bestFit(b07.source, b07.target);
near('best fit, b07 pairs known: T equals the Python T', known.T, b07.T, 1e-12);
const pose07 = M.matrixPose(known.T);
same('b07 output line 1', `Found transform : x ${py(pose07[0], 3)} m, y ${py(pose07[1], 3)} m, angle ${py(pose07[2] * RAD, 2)} deg`, b07out[0]);
const after = M.transformPoints(known.T, b07.source).reduce((s, p, i) => s + Math.hypot(p[0] - b07.target[i][0], p[1] - b07.target[i][1]), 0) / 50;
same('b07 output line 2', `Mean distance after overlaying: ${py(after, 4)} m`, b07out[1]);
const shuffled = M.bestFit(b07.source, b07.shuffled.map((i) => b07.target[i]));
near('best fit, b07 pairs shuffled: T equals the Python T', shuffled.T, b07.T_shuffled, 1e-12);
const poseSh = M.matrixPose(shuffled.T);
same('b07 output line 3', `With wrong pairs: x ${py(poseSh[0], 3)} m, y ${py(poseSh[1], 3)} m, angle ${py(poseSh[2] * RAD, 2)} deg`, b07out[2]);
const mirror = M.bestFit(EXP.mirror.source, EXP.mirror.target);
same('mirrored set: V U^T is a reflection before D (as in Python)', [Math.sign(mirror.det), Math.sign(EXP.mirror.det_before)], [-1, -1]);
near('mirrored set: T equals the Python T (the matrix D at work)', mirror.T, EXP.mirror.T, 1e-12);
near('mirrored set: the answer is a rotation (determinant +1)', mirror.T[0][0] * mirror.T[1][1] - mirror.T[0][1] * mirror.T[1][0], 1, 1e-12);
// the notes' shorter planar solution: the angle is atan2(B, A) with the sums of dot and cross products
{
  const c = (pts, k) => pts.reduce((s, p) => s + p[k], 0) / pts.length;
  const sc = [c(b07.source, 0), c(b07.source, 1)], tc = [c(b07.target, 0), c(b07.target, 1)];
  let A = 0, B = 0;
  b07.source.forEach((p, i) => { const px = p[0] - sc[0], py_ = p[1] - sc[1], qx = b07.target[i][0] - tc[0], qy = b07.target[i][1] - tc[1]; A += px * qx + py_ * qy; B += px * qy - py_ * qx; });
  near('notes 11.3: atan2(B, A) is the SVD angle', Math.atan2(B, A), pose07[2], 1e-12);
}
const q12 = M.bestFit([[0, 0], [1, 0]], [[1, 1], [1, 2]]), p12 = M.matrixPose(q12.T);
same('notes quiz 12: p {(0,0),(1,0)}, q {(1,1),(1,2)} gives 90 deg and t (1, 1)', [py(p12[2] * RAD, 1), py(p12[0], 3), py(p12[1], 3)], ['90.0', '1.000', '1.000']);

// ---------- icp: every first guess of the slider against the Python icp on the same two scans
same('icp defaults', [EXP.pair_limit, EXP.max_iter, EXP.tol], [0.5, 60, 1e-6]);
const b10 = output('b10_icp_init.txt');
const lineOf = (deg, T) => { const [pos, ang] = M.poseError(T, truth); return `  guess with the heading ${String(deg).padStart(2)} deg off: position error ${py(pos, 3)} m, angle error ${py(ang, 2).padStart(5)} deg`; };
const lines = {};
let worstT = 0, worstH = 0, iterOk = true, lineOk = true;
for (const c of EXP.cases) {
  const r = M.icp(source, target, M.guess(truth, c.wrong_deg));
  iterOk = iterOk && r.history.length === c.iterations;
  if (r.history.length === c.iterations) worstH = Math.max(worstH, ...r.history.map((v, i) => Math.abs(v - c.history[i])));
  worstT = Math.max(worstT, ...r.T.flat().map((v, i) => Math.abs(v - c.T.flat()[i])));
  lines[c.wrong_deg] = lineOf(c.wrong_deg, r.T);
  lineOk = lineOk && lines[c.wrong_deg] === c.line;
  if (r.history.length !== c.iterations || lines[c.wrong_deg] !== c.line) console.log(`     ${c.wrong_deg} deg: ${r.history.length} iterations (Python ${c.iterations}), "${lines[c.wrong_deg]}" (Python "${c.line}")`);
}
same(`icp, ${EXP.cases.length} first guesses (0 to 90 deg): same number of iterations as Python`, iterOk, true);
same('icp: the printed line of every first guess equals the Python line', lineOk, true);
near('icp: final transform against Python, all first guesses', worstT, 0, 1e-9);
near('icp: mean pair distance of every iteration against Python, all first guesses', worstH, 0, 1e-9);
same('b10 output, second experiment (0, 15, 30, 45, 60, 90 deg)', [0, 15, 30, 45, 60, 90].map((d) => lines[d]), b10.slice(7, 13));
same('notes: 55 deg still lands (0.029 m), 60 deg does not (0.418 m)', [lines[55].includes('0.029 m'), lines[60].includes('0.418 m')], [true, true]);
same('notes: 50 and 55 deg use all 60 iterations', EXP.cases.filter((c) => c.iterations === 60).map((c) => c.wrong_deg), [50, 55, 60]);
// the verdict of the widget (off when more than 0.1 m or 5 deg from the truth) splits the guesses at 60 deg
same('widget verdict: guesses up to 55 deg land, from 60 deg on they do not',
  EXP.cases.map((c) => (c.pos_err > 0.1 || c.ang_err > 5 ? 'off' : 'ok')).join(' '), Array(12).fill('ok').concat(Array(7).fill('off')).join(' '));

// iteration by iteration: the pairs are the ones scipy's KDTree finds, and the stepper is the Python loop
for (const c of EXP.cases.filter((x) => x.steps)) {
  const S = M.icpState(source, target, M.guess(truth, c.wrong_deg));
  let pairsOk = true, keptOk = true, worstMean = 0, worstBefore = 0;
  for (const step of c.steps.slice(0, -1)) {
    const P = S.pairs();
    pairsOk = pairsOk && JSON.stringify(P.idx) === JSON.stringify(step.idx);
    keptOk = keptOk && P.kept === step.kept;
    worstMean = Math.max(worstMean, Math.abs(P.mean - step.mean));
    worstBefore = Math.max(worstBefore, ...S.T.flat().map((v, i) => Math.abs(v - step.T_before.flat()[i])));
    S.solve();
  }
  same(`trace ${c.wrong_deg} deg: ${c.steps.length - 1} iterations, nearest points equal KDTree's, kept pairs equal, stops where Python stops`,
    [pairsOk, keptOk, S.done, S.iter], [true, true, true, c.iterations]);
  near(`trace ${c.wrong_deg} deg: transform and mean distance before every iteration`, [worstMean, worstBefore], [0, 0], 1e-9);
  near(`trace ${c.wrong_deg} deg: transform after the last iteration`, S.T, c.steps[c.steps.length - 1].T_after, 1e-9);
}
same('stepper: stop reasons (0 deg meets the tolerance, 60 deg uses all 60 iterations)',
  [M.icp(source, target, M.guess(truth, 0)).reason, M.icp(source, target, M.guess(truth, 60)).reason], ['tol', 'max']);

// first guess "did not move" (the 0.50 m line of b10's first experiment)
{
  const r = M.icp(source, target, null), [pos, ang] = M.poseError(r.T, truth);
  same('b10 output, first experiment, 0.50 m apart', `  ${py(truth[0], 2)} m apart: position error ${py(pos, 3)} m, angle error ${py(ang, 2).padStart(5)} deg`, b10[2]);
  same('"did not move": same number of iterations as Python', r.history.length, EXP.identity.iterations);
  near('"did not move": final transform against Python', r.T, EXP.identity.T, 1e-9);
}

// ---------- drive_data and b05_odom_map: the lap and the wheel odometry
const b05 = output('b05_odom_map.txt');
const incs = M.trueIncrements();
same('true increments: 84 steps, 21.3 m', [incs.length, py(incs.reduce((s, i) => s + (i[2] ? i[2] * 1.0 : Math.hypot(i[0], i[1])), 0), 1)], [84, '21.3']);
same('notes 11.2: one 15-degree arc step is (0.2588, 0.0341, 0.2618)', incs[18].map((v) => py(v, 4)), ['0.2588', '0.0341', '0.2618']);
const lap = M.drift(DATA.drift.bias, DATA.drift.noise, DATA.drift.start);
// a heading of 180 degrees may come out as +π or -π: compare the angle through wrap_angle
for (const k of [0, 24, 60, 84]) {
  const a = lap.truth[k], b = EXP.true_poses[k];
  near(`true pose ${k} against Python`, [a[0] - b[0], a[1] - b[1], M.wrap(a[2] - b[2])], [0, 0, 0], 1e-9);
}
same('notes 11.2: pose 24 is (8.25, 2.5, 90 deg), pose 60 is (2.75, 6.5, 180 deg), pose 84 is the start',
  [24, 60, 84].map((k) => [py(lap.truth[k][0], 2), py(lap.truth[k][1], 2), py(Math.abs(lap.truth[k][2]) * RAD, 0)]), [['8.25', '2.50', '90'], ['2.75', '6.50', '180'], ['2.75', '1.50', '0']]);
const w0 = M.wheelIncrements(DATA.drift.bias, DATA.drift.noise)[0];
same('b05 output line 1', `Poses: ${lap.wheel.length} / first wheel increment (forward, left, turn): [${w0.map((v) => py(v, 4)).join(' ')}]`, b05[0]);
const driftLines = (D) => [21, 42, 63, 84].map((k) => `After ${k} steps: position error ${py(D.posErr[k], 3)} m, heading error ${py(D.headErr[k], 1)} deg`);
same('b05 output lines 2 to 5 (wheel bias 0.004)', driftLines(lap), b05.slice(1, 5));
for (const d of EXP.drift) {
  const D = M.drift(d.bias, DATA.drift.noise, DATA.drift.start);
  same(`wheel bias ${d.bias}: the four printed lines equal Python's`, driftLines(D), d.lines);
  near(`wheel bias ${d.bias}: errors against Python`, [d.steps.map((k) => D.posErr[k]), d.steps.map((k) => D.headErr[k])], [d.pos_err, d.heading_err], 1e-9);
}
{
  const at84 = (b) => { const D = M.drift(b, DATA.drift.noise, DATA.drift.start); return [py(D.posErr[84], 3), py(D.headErr[84], 1)]; };
  same('notes table: bias 0, 0.006 and 0.008 after 84 steps', [at84(0), at84(0.006), at84(0.008)], [['0.083', '1.8'], ['1.586', '30.6'], ['2.027', '40.3']]);
}

// ---------- grid_tools and b12_logodds: one cell
const b12 = output('b12_logodds.txt');
same('b12 output line 1', `Log-odds of probability 0.7: ${py(M.logOdds(0.7), 3)} / log-odds of 0.4: ${py(M.logOdds(0.4), 3)}`, b12[0]);
same('b12 output line 2', `Log-odds of probability 0.5 (unknown): ${py(M.logOdds(0.5), 1)}`, b12[1]);
const flow = (r) => r.probs.map((p) => py(p, 2)).join(' -> ');
same('b12 output lines 3 to 5', [['wall cell     ', 'OOOOO'], ['empty floor   ', 'FFFFF'], ['person passing', 'FFOOFFF']].map(([n, o]) => `${n}: ${flow(M.cell(o))}`), b12.slice(2, 5));
same('notes: free evidence -0.85, empty floor and person passing',
  [flow(M.cell('FFFFF', 0.85, -0.85)), flow(M.cell('FFOOFFF', 0.85, -0.85))], ['0.30 -> 0.15 -> 0.07 -> 0.03 -> 0.01', '0.30 -> 0.15 -> 0.30 -> 0.50 -> 0.30 -> 0.15 -> 0.07']);
same('notes: log-odds of the person-passing cell', M.cell('FFOOFFF').values.map((v) => py(v, 2)), ['-0.40', '-0.80', '0.05', '0.90', '0.50', '0.10', '-0.30']);
const check = output('_logodds_check.txt');
near('log_odds(0.2) against Python', M.logOdds(0.2), Number(check[0].split('= ')[1]), 1e-15);
for (const row of check.slice(2, 7)) {                         // the table of reference 5: log-odds, odds, probability
  const [l, , odds, , p] = row.split(' ').map(Number);
  near(`reference 5 table, log-odds ${l}: odds and probability against Python`, [Math.exp(l) / odds, M.toProbability(l)], [1, p], 1e-14);
}
same('reference 5 table as the notes print it', [-5, -0.5, 0, 0.5, 5].map((l) => Number(M.toProbability(l).toPrecision(7))), [0.006692851, 0.3775407, 0.5, 0.6224593, 0.9933071]);
same('notes: p(-l) = 1 - p(l), and -1..1 is 0.269..0.731', [py(M.toProbability(-0.5) + M.toProbability(0.5), 6), py(M.toProbability(-1), 3), py(M.toProbability(1), 3)], ['1.000000', '0.269', '0.731']);
same('notes: clipped wall cell flips after 13 misses, unclipped after 213',
  [M.cell('O'.repeat(100), 0.85, -0.4, 5).value, M.missesToFlip(5), py(M.cell('O'.repeat(100)).value, 2), M.missesToFlip(M.cell('O'.repeat(100)).value)], [5, 13, '85.00', 213]);
same('notes quiz 16 to 18', [py(M.logOdds(0.9), 3), py(M.toProbability(-2), 3), py(M.cell('OOF').probs[2], 3), M.missesToFlip(M.cell('O'.repeat(50)).value), M.missesToFlip(M.cell('O'.repeat(50), 0.85, -0.4, 5).value)],
  ['2.197', '0.119', '0.786', 107, 13]);

// ---------- particle_tools.resample and the effective sample size
same('notes 11.5: weights (0.7, 0.1, 0.1, 0.1): N_eff 1.92, comb at u 0.5 picks (0, 0, 0, 2)',
  [py(M.neff([0.7, 0.1, 0.1, 0.1]), 2), M.resample([0.7, 0.1, 0.1, 0.1], 0.5).comb, M.resample([0.7, 0.1, 0.1, 0.1], 0.5).idx], ['1.92', [0.125, 0.375, 0.625, 0.875], [0, 0, 0, 2]]);
same('notes quiz 22: weights (0.4, 0.4, 0.1, 0.1): N_eff 2.94, comb at u 0.3 picks (0, 0, 1, 2)',
  [py(M.neff([0.4, 0.4, 0.1, 0.1]), 2), M.resample([0.4, 0.4, 0.1, 0.1], 0.3).idx], ['2.94', [0, 0, 1, 2]]);
same('equal weights: N_eff is the number of particles and every particle is picked once', [py(M.neff([0.25, 0.25, 0.25, 0.25]), 6), M.resample([0.25, 0.25, 0.25, 0.25], 0.5).idx], ['4.000000', [0, 1, 2, 3]]);
same('a weight of 0.7 among four is picked 2 or 3 times for every comb position',
  [...new Set(Array.from({ length: 100 }, (_, i) => M.resample([0.7, 0.1, 0.1, 0.1], i / 100).idx.filter((k) => k === 0).length))].sort(), [2, 3]);

console.log(`${passed} checks passed, ${failed} failed`);
if (failed) process.exit(1);
console.log('all checks passed');
