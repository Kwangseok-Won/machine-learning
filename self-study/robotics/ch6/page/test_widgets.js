// Check the chapter-6 widget models against the verified numbers: R/ch6/notes.md (widget section, 24-28차시 tables)
// and the English runs in R/en/06-urdf/outputs (b03, b09, the container runs of b17, b22 and lab28 (same numbers as the stand-in runs before), supplement28/so101_torque,
// fig_dh, fig_dh_steps, b24). usage: node test_widgets.js
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const ctx = { console, Math };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'widgets.js'), 'utf8'), ctx);
const M = ctx.Ch6Models;
let failed = 0;
function same(name, got, want) {
  const g = JSON.stringify(got), w = JSON.stringify(want), ok = g === w;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: got ${g}${ok ? '' : `, want ${w}`}`);
  if (!ok) failed++;
}
const fx = (v, n = 3) => { const t = Number(v).toFixed(n); return /^-0\.?0*$/.test(t) ? t.slice(1) : t; };
const vec = (v, n = 3) => v.map((x) => fx(x, n));
const pos = (T) => [T[0][3], T[1][3], T[2][3]];
const col = (T, j) => [T[0][j], T[1][j], T[2][j]];
const DEG = Math.PI / 180;

// URDF trees: b03 output (get_chain), b09 output (links=False), counts from the files and the notes' SO-101 table
same('two_link get_chain', M.getChain('two', 'tip'), ['base_link', 'shoulder', 'upper_arm', 'elbow', 'forearm', 'tip_joint', 'tip']);
same('arm6 get_chain links=False', M.getChain('arm6', 'tip', false), ['joint1', 'joint2', 'joint3', 'joint4', 'joint5', 'joint6', 'tip_joint']);
for (const [k, nl] of [['two', 4], ['arm6', 8], ['arm3', 5], ['so101', 8]]) {
  const T = M.tree(k);
  same(`${k}: links, joints, root`, [T.links.length, T.joints.length, T.root], [nl, nl - 1, 'base_link']);
}
same('so101 leaves (one branch at gripper_link)', M.tree('so101').leaves, ['moving_jaw_so101_v1_link', 'gripper_frame_link']);

// two-link chain: notes widget (나) and the 24차시 table
for (const [q1, q2, want] of [[0, 0, ['0.700', '0.000', '0.050']], [90, 0, ['0.000', '0.700', '0.050']], [90, 90, ['-0.300', '0.400', '0.050']],
  [30, 45, ['0.424', '0.490', '0.050']], [90, -90, ['0.300', '0.400', '0.050']]]) {
  same(`two-link tip (${q1}, ${q2})`, vec(pos(M.twoLink(q1, q2, false).tip)), want);
}
same('two-link forearm origin (30, 45)', vec(pos(M.twoLink(30, 45, false).fore)), ['0.346', '0.200', '0.050']);
same('two-link tip without elbow axis (30, 45)', vec(pos(M.twoLink(30, 45, true).tip)), ['0.606', '0.350', '0.050']);
same('forearm z axis without elbow axis', vec(col(M.twoLink(30, 45, true).fore, 2)), ['0.354', '-0.612', '0.707']);

// rpy: notes widget (가), slides 18-22
let r = M.rpy(90, 0, 90);
same('URDF (90,0,90) x, y, z axes', [0, 1, 2].map((j) => vec(col(r.urdf, j), 0)), [['0', '1', '0'], ['0', '0', '1'], ['1', '0', '0']]);
same('MuJoCo (90,0,90) x, y, z axes', [0, 1, 2].map((j) => vec(col(r.mujoco, j), 0)), [['0', '0', '1'], ['-1', '0', '0'], ['0', '-1', '0']]);
same('(10,20,30) max element difference', fx(M.rpy(10, 20, 30).diff), '0.181');

// collision: notes widget (라), 25차시
same('first contact r 0.025 and 0.020', [fx(M.contactDeg(0.025), 2), fx(M.contactDeg(0.02), 2)], ['12.00', '12.90']);
same('gap at the contact angle is 0', fx(M.gap(0.025, M.contactDeg(0.025)), 9), '0.000000000');

// tf2 buffer: b17 and lab27 outputs, notes widget (사)
for (const [t, tip, yaw] of [[1, ['0.500', '0.000'], '0.0'], [1.25, ['0.462', '0.191'], '22.5'], [1.5, ['0.354', '0.354'], '45.0'],
  [1.75, ['0.191', '0.462'], '67.5'], [2, ['0.000', '0.500'], '90.0']]) {
  const b = M.buffer(t);
  same(`buffer ${t} s`, [vec(b.tip.slice(0, 2)), fx(b.yaw, 1)], [tip, yaw]);
}
same('linear interpolation at 1.5 s', vec(M.buffer(1.5).lin.slice(0, 2), 2), ['0.25', '0.25']);
same('reversed lookup at 1.5 s', vec(M.buffer(1.5).inv), ['-0.500', '0.000', '0.000']);
same('0.5 s and 2.5 s', [M.buffer(0.5).error, M.buffer(2.5).error],
  ['Lookup would require extrapolation into the past', 'Lookup would require extrapolation into the future']);

// servo: supplement28/so101_torque.txt and notes widget (차)
let s = M.servo('shoulder_lift', 19.5, 0.192, 12, 345);
same('19.5 kg.cm in Nm, extra g', [fx(s.nm), Math.round(s.extra * 1000)], ['1.913', 265]);
same('16.5 and 6.5 kg.cm extra g', [Math.round(M.servo('shoulder_lift', 16.5, 0.192, 12, 345).extra * 1000), Math.round(M.servo('shoulder_lift', 6.5, 0.192, 12, 345).extra * 1000)], [191, -54]);
same('12 V version 30 kg.cm: Nm, extra kg', [fx(M.servo('shoulder_lift', 30, 0.192, 12, 345).nm), fx(M.servo('shoulder_lift', 30, 0.192, 12, 345).extra, 2)], ['2.943', '0.52']);
same('elbow and wrist extra g at 19.5', [Math.round(M.servo('elbow_flex', 19.5, 0.192, 12, 345).extra * 1000), Math.round(M.servo('wrist_flex', 19.5, 0.192, 12, 345).extra * 1000)], [506, 1150]);
same('encoder step mm, deg/s, RPM, tip m/s, motor RPM', [fx(s.step * 1000, 2), fx(s.degs, 1), fx(s.rpm, 1), fx(s.v, 1), s.motor], ['0.62', '312.5', '52.1', '2.2', 17940]);

// myCobot DH: b24 output, fig_dh output, fig_dh_steps output, notes widget (아)
let d = M.dhChain([0, 0, 0, 0, 0, 0], 'standard');
same('standard DH origins at 0 deg', d.origins.map((o) => vec(o, 2)), [['0.00', '0.00', '0.00'], ['0.00', '0.00', '131.22'], ['0.00', '0.00', '241.62'],
  ['0.00', '0.00', '337.62'], ['0.00', '-63.40', '337.62'], ['0.00', '-63.40', '412.67'], ['45.60', '-63.40', '412.67']]);
same('tip z axis at 0 deg', vec(col(d.T, 2), 3), ['1.000', '0.000', '0.000']);
d = M.dhChain([0, -90, 0, 0, 0, 0], 'standard');
same('shoulder -90: tip and z axis', [vec(pos(d.T), 2), vec(col(d.T, 2), 3)], [['281.45', '-63.40', '85.62'], ['0.000', '0.000', '-1.000']]);
same('waist 90: tip', vec(pos(M.dhChain([90, 0, 0, 0, 0, 0], 'standard').T), 2), ['63.40', '45.60', '412.67']);
same('modified DH origins at 0 deg', M.dhChain([0, 0, 0, 0, 0, 0], 'modified').origins.map((o) => vec(o, 2)), [['0.00', '0.00', '0.00'], ['0.00', '-131.22', '0.00'],
  ['-110.40', '-131.22', '0.00'], ['-110.40', '-131.22', '96.00'], ['-173.80', '-131.22', '96.00'], ['-173.80', '-131.22', '20.95'], ['-173.80', '-131.22', '-24.65']]);
const steps = M.dhSteps([0, 0, 0, 0, 0, 0], 'standard');
same('standard steps at 0 deg', steps.map((x) => [x.row, x.kind]), [[1, 'd'], [1, 'alpha'], [2, 'theta'], [2, 'a'], [3, 'a'], [4, 'theta'], [4, 'd'], [4, 'alpha'],
  [5, 'theta'], [5, 'd'], [5, 'alpha'], [6, 'd']]);
same('last step ends at the tip', vec(pos(steps[steps.length - 1].after), 2), ['45.60', '-63.40', '412.67']);
let maxDiff = 0;
for (let n = 0; n < 50; n++) {
  const q = M.LIMITS.map(([lo, hi], i) => lo + (hi - lo) * ((n * 0.37 + i * 0.11) % 1));
  for (const conv of ['standard', 'modified']) {
    const a = M.dhSteps(q, conv), T1 = a.length ? a[a.length - 1].after : null, T2 = M.dhChain(q, conv).T;
    for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) maxDiff = Math.max(maxDiff, Math.abs(T1[i][j] - T2[i][j]));
  }
}
same('steps product = row product (50 poses, both conventions)', maxDiff < 1e-9, true);

// 3-joint arm circle: b22 and lab28 container outputs, the 28차시 table and step values
let c = M.circle(0.08, 0.2, 0.18);
same('step 0 (pan, lift, elbow)', c.rows[0].q.map((v) => fx(v / DEG, 2)), ['0.00', '64.83', '73.79']);
same('step 36 elbow', fx(c.rows[36].q[2] / DEG, 1), '134.3');
same('r 0.08: off, pan, lift, elbow', [c.nOff, vec(c.pan, 1), vec(c.lift, 1), vec(c.elbow, 1), c.maxOff < 1e-12],
  [0, ['-21.3', '21.3'], ['49.5', '64.8'], ['73.8', '134.3'], true]);
same('reach', fx(c.reach), '0.377');
c = M.circle(0.15, 0.2, 0.18);
same('r 0.15: off, pan, lift max, elbow', [c.nOff, vec(c.pan, 1), fx(c.lift[1], 1), vec(c.elbow, 1)], [0, ['-43.0', '43.0'], '87.5', ['21.5', '154.5']]);
c = M.circle(0.18, 0.2, 0.18);
same('r 0.18: off, max off, pan, lift max, elbow', [c.nOff, fx(c.maxOff, 4), vec(c.pan, 1), fx(c.lift[1], 1), vec(c.elbow, 1)],
  [16, '0.0231', ['-54.9', '54.9'], '97.5', ['0.0', '161.6']]);
c = M.circle(0.08, 0.25, 0.15);
same('upper 0.25 fore 0.15: off, pan, lift max, elbow', [c.nOff, vec(c.pan, 1), fx(c.lift[1], 1), vec(c.elbow, 1)], [0, ['-21.3', '21.3'], '76.3', ['84.3', '147.0']]);
same('elbow limit in degrees', fx(M.ELBOW_LIMIT, 2), '148.97');

console.log(failed ? `${failed} check(s) FAILED` : 'all widget checks passed');
process.exit(failed ? 1 : 0);
