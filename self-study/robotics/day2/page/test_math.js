// Check the page's JS math (math.js) against values computed by the English Python code (ref_values.json).
// usage: node test_math.js            (run ref_values.py first; see build.py)
'use strict';
const path = require('path');
const fs = require('fs');
const KM = require('./math.js');
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'ref_values.json'), 'utf8'));

let pass = 0, fail = 0;
function close(name, got, want, tol = 1e-9) {
  const g = [got].flat(3), w = [want].flat(3);
  const bad = g.length !== w.length || g.some((x, i) => !(Math.abs(x - w[i]) <= tol * Math.max(1, Math.abs(w[i]))));
  if (bad) { fail++; console.log(`FAIL ${name}\n  got  ${JSON.stringify(g)}\n  want ${JSON.stringify(w)}`); }
  else pass++;
}
const rad = (a) => a.map(KM.rad);

for (const c of ref.fk2) close(`fk2 ${c.q_deg}`, KM.fk2(rad(c.q_deg)), c.tip, 1e-12);

for (const c of ref.ik2) {
  const got = KM.ik2(c.target).solutions.map((s) => s.q);
  close(`ik2 count ${c.target}`, got.length, c.solutions.length, 0);
  close(`ik2 ${c.target}`, got, c.solutions, 1e-12);
}

{
  const c = ref.jacobian2, q = rad(c.q_deg);
  close('jacobian2 analytic', KM.jacobian2(q), c.J, 1e-12);
  close('jacobian2 finite difference', KM.numericalJacobian((x) => KM.fk2(x), q), c.J_num, 1e-9);
  close('v = J qdot', KM.matVec(KM.jacobian2(q), c.qdot), c.v, 1e-12);
}

for (const c of ref.newton) {
  let q = rad(c.start_deg); const errors = [];
  for (let k = 0; k < 8; k++) {
    const e = KM.norm(KM.sub([0.5, 0.3], KM.fk2(q)));
    errors.push(e);
    if (e < 1e-9) break;
    q = KM.ikStep2(q, [0.5, 0.3], { method: 'pinv' });
  }
  close(`newton iterations ${c.start_deg}`, errors.length, c.errors.length, 0);
  // errors below 1e-12 are rounding noise; compare those with an absolute tolerance
  close(`newton errors ${c.start_deg}`, errors.map((e) => Math.max(e, 1e-12)), c.errors.map((e) => Math.max(e, 1e-12)), 1e-6);
  close(`newton answer ${c.start_deg}`, q, c.q, 1e-9);
}

for (const c of ref.svd) {
  const J = KM.jacobian2(rad([0, c.elbow_deg]));
  close(`singular values elbow ${c.elbow_deg}`, KM.svd2n(J).s, c.s, 1e-9);
  close(`det elbow ${c.elbow_deg}`, J[0][0] * J[1][1] - J[0][1] * J[1][0], c.det, 1e-12);
}

{
  const J = KM.jacobian2(rad([0, 1]));
  for (const c of ref.dls) {
    const v = c.case === 'sideways' ? [0, 0.1] : [0.1, 0];
    const inv = c.lambda === 0 ? KM.pinv(J) : KM.dampedInverse(J, c.lambda);
    const qdot = KM.matVec(inv, v);
    close(`${c.case} lambda ${c.lambda} qdot`, qdot, c.qdot, 1e-8);
    close(`${c.case} lambda ${c.lambda} tip`, KM.matVec(J, qdot), c.tip, 1e-8);
  }
}

for (const c of ref.limits) {
  let q = rad([90, 10]);
  const opts = { method: 'dls', lambda: 0.01 };
  if (c.keep) { opts.lower = rad([-90, 0]); opts.upper = rad([90, 150]); }
  for (let k = 0; k < 50; k++) q = KM.ikStep2(q, [0.5, 0.3], opts);
  close(`joint limits keep=${c.keep}`, q, c.q, 1e-8);
}

{
  const r = ref.redundant;
  for (const c of r.solve) close(`3-link solve ${c.start_deg}`, KM.solve3(rad(c.start_deg), [0.5, 0.3]), c.q, 1e-9);
  let q = r.walk[0].q.slice();
  close('3-link J at start', KM.jacobian3(q), r.J0, 1e-12);
  close('3-link null-space projector', KM.nullSpace(KM.jacobian3(q)), r.N0, 1e-9);
  let worst = 0;
  for (let step = 0; step <= 300; step++) {
    const w = r.walk.find((x) => x.step === step);
    if (w) close(`null-space walk step ${step}`, q, w.q, 1e-9);
    worst = Math.max(worst, KM.norm(KM.sub(KM.tip3(q), [0.5, 0.3])));
    q = KM.nullStep(q, [0.5, 0.3], [0, 0, 0.002]);
  }
  close('null-space walk keeps the tip (max error < 1e-9)', worst < 1e-9 ? 1 : 0, 1, 0);
  console.log(`  null-space walk: largest tip error over 300 steps = ${worst.toExponential(2)} m`);
  // the page's slider goes the other way too
  q = r.walk[0].q.slice(); worst = 0;
  for (let k = 0; k < 300; k++) { q = KM.nullStep(q, [0.5, 0.3], [0, 0, -0.002]); worst = Math.max(worst, KM.norm(KM.sub(KM.tip3(q), [0.5, 0.3]))); }
  close('null-space walk backwards keeps the tip', worst < 1e-9 ? 1 : 0, 1, 0);
}

{
  let T = KM.eye(4);
  for (const [t, d, a, al] of [[30, 0, 0.4, 0], [45, 0, 0.3, 0]]) T = KM.matMul(T, KM.dh(KM.rad(t), d, a, KM.rad(al)));
  close('DH 2-link product', T, ref.dh.T, 1e-12);
  const [t, d, a, al] = ref.dh.row_twisted.row;
  close('DH twisted row', KM.dh(KM.rad(t), d, a, KM.rad(al)), ref.dh.row_twisted.T, 1e-12);
  for (const c of ref.fk6) {
    const frames = KM.forwardKinematics(rad(c.q_deg));
    close(`fk6 positions ${c.q_deg}`, frames.map((f) => [f[0][3], f[1][3], f[2][3]]), c.positions, 1e-12);
    const Tt = frames[frames.length - 1];
    close(`fk6 tip z axis ${c.q_deg}`, [Tt[0][2], Tt[1][2], Tt[2][2]], c.tip_z, 1e-12);
  }
}

console.log(`${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
