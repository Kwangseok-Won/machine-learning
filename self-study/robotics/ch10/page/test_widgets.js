// Check the widget models of widgets.js against the verified outputs of the English code (R/en/10-human-pose/outputs)
// and the hand-checked values of the widget section of R/ch10/notes.md. usage: node test_widgets.js (last line: ALL CHECKS PASSED)
'use strict';
const fs = require('fs');
const path = require('path');
const M = require('./widgets.js');

const OUTS = path.join(__dirname, '..', '..', 'en', '10-human-pose', 'outputs');
const out = (name) => fs.readFileSync(path.join(OUTS, name), 'utf8');
let failed = 0, passed = 0;
function near(label, got, want, tol) {
  const ok = Math.abs(got - want) <= tol;
  if (ok) passed++; else { failed++; console.log(`FAIL ${label}: got ${got}, want ${want} (tol ${tol})`); }
}
function same(label, got, want) {
  if (got === want) passed++; else { failed++; console.log(`FAIL ${label}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`); }
}
const nums = (s) => (s.match(/-?\d+(?:\.\d+)?/g) || []).map(Number);
const D = Math.PI / 180;

// b03: five right-arm poses and the three twists (printed rounded to 2 decimals)
const b03 = out('b03_arm_fk.txt').split('\n');
let rows = 0;
for (const line of b03) {
  const m = line.match(/^\s*\[([-\d\s]+)\]\s*->\s*\[([^\]]+)\]/);
  if (!m) continue;
  const q = nums(m[1]), want = nums(m[2]), got = M.armPoints(-1, q.map((v) => v * D)).wrist;
  want.forEach((w, i) => near(`b03 ${q} wrist[${i}]`, got[i], w, 0.0051));
  rows++;
}
same('b03 pose rows', rows, 5);
let twists = 0;
for (const line of b03) {
  const m = line.match(/^twist\s+(-?\d+) deg -> elbow \[([^\]]+)\], wrist \[([^\]]+)\]/);
  if (!m) continue;
  const a = M.armPoints(-1, [90 * D, 0, Number(m[1]) * D, 90 * D]);
  nums(m[2]).forEach((w, i) => near(`b03 twist ${m[1]} elbow[${i}]`, a.elbow[i], w, 0.0051));
  nums(m[3]).forEach((w, i) => near(`b03 twist ${m[1]} wrist[${i}]`, a.wrist[i], w, 0.0051));
  twists++;
}
same('b03 twist rows', twists, 3);
// notes (나): the waving pose in detail and the salute of the first "직접 실행" task
const wave = M.armPoints(-1, [120 * D, 0, -90 * D, 60 * D]);
[0, -0.26, 0.15].forEach((w, i) => near(`waving elbow[${i}]`, wave.elbow[i], w, 0.0051));
const salute = M.armPoints(-1, [0, 90 * D, 0, 90 * D]);
[0.3, 0, 0].forEach((w, i) => near(`salute elbow[${i}]`, salute.elbow[i], w, 1e-9));
[0.3, 0, 0.27].forEach((w, i) => near(`salute wrist[${i}]`, salute.wrist[i], w, 1e-9));

// b04: the waving right wrist in world coordinates
const b04 = nums(out('b04_body3d.txt').split('\n').find((l) => l.includes('right wrist')));
const pts = M.keypoints3d([120 * D, 0, -90 * D, 60 * D], [10 * D, 0, 0, 20 * D]);
b04.forEach((w, i) => near(`b04 right wrist[${i}]`, pts[M.INDEX.right_wrist][i], w, 0.0051));

// b13: the 3D angle and the photo angles from three cameras (printed to 0.1 deg)
const b13 = out('b13_joint_angles.txt').split('\n');
const poses = [[120, 0, -90, 60], [10, 70, 0, 90]];
poses.forEach((q, k) => {
  const want = [...b13[2 * k + 1].matchAll(/(\d+\.\d) deg/g)].map((m) => Number(m[1])), v = M.viewAngles(q);
  same(`b13 pose ${k} values`, want.length, 4);
  near(`b13 pose ${k} 3D`, v.true, want[0], 0.051);
  v.views.forEach((view, i) => near(`b13 pose ${k} ${view.name}`, view.angle, want[i + 1], 0.051));
});
// notes (사): the pixels of the reaching pose in the front photo
const front = M.viewAngles([10, 70, 0, 90]).views[0].P, reach = M.keypoints3d([10 * D, 70 * D, 0, 90 * D]);
[['right_shoulder', [283.5, 209.5]], ['right_elbow', [275.8, 228.7]], ['right_wrist', [284.4, 171.2]]].forEach(([n, w]) => {
  const p = M.project(front, reach[M.INDEX[n]]);
  near(`front pixel ${n} u`, p[0], w[0], 0.051); near(`front pixel ${n} v`, p[1], w[1], 0.051);
});
// b01 and the notes (가): the angle at the elbow from three photo points
near('b01 angle', M.angleBetween([528, 285], [571, 357], [585, 450]), 157.7, 0.051);
near('task 2 angle (manuscript points)', M.angleBetween([349, 301], [336, 458], [392, 530]), 137.4, 0.051);
near('this computer\'s b05 points', M.angleBetween([534, 289], [572, 365], [585, 447]), 162.4, 0.051);

// b14: joint mapping and tip mapping at elbow 25, 60, 95 deg (shoulder 30 deg)
const b14 = out('b14_retarget.txt').split('\n');
near('b14 scale', M.retarget(30, 60).scale, nums(b14[0])[2], 0.00051);
for (let k = 0; k < 3; k++) {
  const head = nums(b14[1 + 3 * k]), joint = nums(b14[2 + 3 * k]), tip = nums(b14[3 + 3 * k]);
  const T = M.retarget(30, head[0]);
  near(`b14 ${head[0]} target x`, T.target[0], head[1], 0.00051); near(`b14 ${head[0]} target y`, T.target[1], head[2], 0.00051);
  near(`b14 ${head[0]} joint hand x`, T.jointHand[0], joint[2], 0.00051); near(`b14 ${head[0]} joint hand y`, T.jointHand[1], joint[3], 0.00051);
  near(`b14 ${head[0]} joint error`, T.jointErr, joint[4], 0.051);
  near(`b14 ${head[0]} tip shoulder`, T.tip[0] / D, tip[0], 0.051); near(`b14 ${head[0]} tip elbow`, T.tip[1] / D, tip[1], 0.051);
  near(`b14 ${head[0]} tip hand x`, T.tipHand[0], tip[2], 0.00051); near(`b14 ${head[0]} tip error`, T.tipErr, tip[4], 0.051);
}
// notes (자) and quiz 30: with the human ratio the joint mapping hits the target (to about a millimetre)
near('same ratio joint error', M.retarget(30, 60, 0.342, 0.308).jointErr, 0, 1.0);
// a target the robot cannot reach (inside |l1 - l2|) falls back to tip_mapping's stretched target, as the Python does
const far = M.retarget(30, 150, 0.6, 0.2);
same('unreachable target is stretched', far.stretched, true);
near('stretched hand distance', M.vec.norm(far.tipHand), 0.999 * 0.8, 1e-9);

// notes (다): one peak of height 10 on a cell centre, and two peaks
[[1.0, 5, 0.814], [1.5, 9, 0.549], [2.0, 21, 0.334], [3.0, 37, 0.153], [4.0, 69, 0.087]].forEach(([s, cells, p]) => {
  const H = M.heatmap(s, 10, 0);
  same(`heatmap sigma ${s} cells above half`, H.above, cells);
  near(`heatmap sigma ${s} top probability`, H.prob, p, 0.00051);
});
const two = M.heatmap(2, 10, 8);
same('two peaks: keypoint x', two.peak[0], 15);
near('two peaks: regression middle x', two.middle[0], 27.5, 1e-9);

// notes (라) and b10: the depth and side spread of two rays 3 m away, 2 px noise (sigma 10 mm)
[[5, 162.1, 7.1], [15, 54.2, 7.1], [30, 27.3, 7.3], [60, 14.1, 8.2], [90, 10.0, 10.0], [120, 8.2, 14.1]].forEach(([g, d, s]) => {
  const B = M.baseline(g, 2);
  near(`baseline ${g} sigma`, B.sigma, 10, 1e-9);
  near(`baseline ${g} depth`, B.depth, d, 0.051); near(`baseline ${g} side`, B.side, s, 0.051);
});
near('rhombus ratio 15 deg', M.baseline(15, 2).lenRatio, 7.66, 0.0051);
near('rhombus ratio 90 deg', M.baseline(90, 2).lenRatio, 1.41, 0.0051);
const b10 = out('b10_baseline.txt').split('\n').slice(1).map(nums).filter((r) => r.length);
same('b10 rows', b10.length, 6);
b10.forEach((r) => { const sim = M.B10[r[0]]; near(`b10 table ${r[0]} depth`, sim[0], r[2], 1e-9); near(`b10 table ${r[0]} side`, sim[1], r[3], 1e-9); });

// notes (바): smoothing theory at 30 fps, 1.5 Hz (tau, exact lag, amplitude, jitter factor)
[[0.7, 14.3, 13.7, 0.971, 0.734], [0.5, 33.3, 30.4, 0.914, 0.577], [0.3, 77.8, 60.9, 0.753, 0.420], [0.15, 188.9, 99.8, 0.461, 0.285]].forEach(([a, tau, lag, mag, jit]) => {
  const T = M.filterTheory('lp', a, 1.5);
  near(`low-pass ${a} tau`, T.meanLag, tau, 0.051); near(`low-pass ${a} lag`, T.lag, lag, 0.051);
  near(`low-pass ${a} amplitude`, T.mag, mag, 0.00051); near(`low-pass ${a} jitter`, T.jitter, jit, 0.00051);
});
near('low-pass 0.15 continuous lag', M.filterTheory('lp', 0.15, 1.5).lagCont, 112.4, 0.051);
[[3, 33.3, 0.967, 0.577], [9, 133.3, 0.702, 0.333]].forEach(([n, lag, mag, jit]) => {
  const T = M.filterTheory('ma', n, 1.5);
  near(`window ${n} lag`, T.lag, lag, 0.051); near(`window ${n} amplitude`, T.mag, mag, 0.00051); near(`window ${n} jitter`, T.jitter, jit, 0.00051);
});
const slow = M.filterTheory('lp', 0.5, 0.5);
near('low-pass 0.5 at 0.5 Hz lag', slow.lag, 33.0, 0.051); near('low-pass 0.5 at 0.5 Hz amplitude', slow.mag, 0.989, 0.00051);
// the two filters of b12 (retarget_tools.low_pass and b12's moving_average) on a short sequence
const seq = [0, 10, 10, 10, 0];
M.lowPass(seq, 0.5).forEach((v, i) => near(`low_pass[${i}]`, v, [0, 5, 7.5, 8.75, 4.375][i], 1e-12));
M.movingAverage(seq, 3).forEach((v, i) => near(`moving_average[${i}]`, v, [0, 5, 20 / 3, 10, 20 / 3][i], 1e-12));
// the widget's noise is a fixed sequence with about unit spread
const z = M.noise(4000), mean = z.reduce((a, b) => a + b, 0) / z.length, sd = Math.sqrt(z.reduce((a, b) => a + (b - mean) ** 2, 0) / z.length);
near('noise mean', mean, 0, 0.05); near('noise sd', sd, 1, 0.05);
same('noise is repeatable', M.noise(5).join(), M.noise(5).join());

console.log(`${passed} checks passed, ${failed} failed`);
if (failed) process.exit(1);
console.log('ALL CHECKS PASSED');
