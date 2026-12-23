/* The interactive figure of impedance-control against the closed form and against the forces that MuJoCo gave for the
   class's bench (the curves of figures/impedance-control/class-lowering.svg). usage (from the kit's folder):
     node check/impedance-control.js
   The last line is ALL CHECKS PASSED. */
'use strict';
const fs = require('fs'), path = require('path');
const { execFileSync } = require('child_process');
const core = require('../widgets/impedance-control/widget.js');
let failed = 0;
const ok = (good, what) => { console.log((good ? 'ok   ' : 'FAIL ') + what); if (!good) failed++; };
const { run, settled, STEPS, WEIGHT } = core;
const kps = Array.from({ length: 15 }, (_, i) => 100 + 100 * i), depths = Array.from({ length: 26 }, (_, i) => (i - 10) / 1000);
const every = kps.flatMap((kp) => depths.map((depth) => [kp, depth]));

// ---- every setting the sliders have: the force at the end is the weight plus kp times the depth, or nothing
const off = Math.max(...every.map(([kp, d]) => Math.abs(run(kp, d, false).force[STEPS] - settled(kp, d))));
ok(off < 0.001, `${every.length} settings: the last force differs from max(0, 1.962 + kp × depth) by at most ${off.toExponential(1)} N`);
const hanging = every.filter(([kp, d]) => settled(kp, d) === 0).map(([kp, d]) => Math.abs(run(kp, d, false).hand[STEPS] - (-d - WEIGHT / kp)));
ok(hanging.length > 50 && Math.max(...hanging) < 1e-4, `${hanging.length} settings never reach the table: the box hangs weight ÷ kp under its target (${(Math.max(...hanging) * 1000).toFixed(3)} mm off at most)`);
ok(every.every(([kp, d]) => { const s = run(kp, d, false); return Math.abs(s.hand[0] - (0.06 - WEIGHT / kp)) < 1e-12 && s.hand.every((x) => x >= 0) && s.force.every((f) => f >= 0); }), 'at the start the box hangs weight ÷ kp under 6 cm; it never sinks into the table, which never pulls');

// ---- stopping on contact
const guarded = every.map(([kp, d]) => [kp, d, run(kp, d, true)]), stopped = guarded.filter(([, , s]) => s.stopped !== null);
ok(stopped.every(([, , s]) => Math.abs(s.force[STEPS] - WEIGHT) < 0.001 && Math.max(...s.force) < WEIGHT + 0.05), `${stopped.length} settings stop on contact: the table gets the weight and at no time more than 0.05 N above it`);
ok(guarded.every(([kp, d, s]) => (s.stopped !== null) === (settled(kp, d) > WEIGHT / 2 + 1e-9)), 'they are those in which the table would take more than half of the weight');
ok(guarded.filter(([, , s]) => s.stopped === null).every(([kp, d, s]) => Math.abs(s.force[STEPS] - settled(kp, d)) < 0.001), 'in the others nothing changes');

// ---- the class's bench in MuJoCo
const svg = fs.readFileSync(path.join(__dirname, '../figures/impedance-control/class-lowering.svg'), 'utf8');
const lines = [...svg.matchAll(/<polyline[^>]*points="([^"]+)"/g)].map((m) => m[1].trim().split(/\s+/).map((p) => p.split(',').map(Number)).map(([x, y]) => [0.6 + (x - 70) / 370 * 0.9, (270 - y) / 208 * 12.5]));
ok(lines.length === 4, `${lines.length} curves in the figure`);
const at = (force, t) => { const k = Math.min(STEPS - 1, Math.floor(t * 100)), f = t * 100 - k; return force[k] * (1 - f) + force[k + 1] * f; };
[[1000, false, 0.6], [500, false, 0.25], [200, false, 0.25], [1000, true, 0.25]].forEach(([kp, guard, most], n) => {
  const sim = run(kp, 0.01, guard), real = lines[n], edge = real.find(([, f]) => f > 0.3)[0];
  const calm = real.filter(([t]) => Math.abs(t - edge) > 0.03), gap = Math.max(...calm.map(([t, f]) => Math.abs(f - at(sim.force, t))));
  ok(gap <= most, `kp ${kp}${guard ? ', stops' : ''}: within ${gap.toFixed(2)} N of MuJoCo away from the moment of contact (${most} allowed)`);
  ok(Math.abs(sim.touched - edge) < 0.02, `and contact at ${sim.touched.toFixed(3)} s, in MuJoCo at ${edge.toFixed(3)} s`);
});
ok(Math.abs(run(1000, 0.01, false).touched - run(200, 0.01, false).touched - 0.056) < 0.01, 'the soft spring touches about 0.06 s earlier, as in the class (deck page 84)');

// ---- what it says, and the first picture
const says = (kp, d, guard) => core.verdict(kp, d, guard, run(kp, d, guard));
ok(says(1000, 0.01, false).includes('11.96N으로 누릅니다') && says(1000, 0.01, false).includes('1000 × 0.01 = 10N'), says(1000, 0.01, false));
ok(says(1000, 0.01, true).includes('1.96N뿐입니다') && says(1000, 0.01, true).includes('11.96N입니다'), says(1000, 0.01, true));
ok(says(1000, -0.005, false).includes('탁자 위 3.0mm에'), says(1000, -0.005, false));
ok(says(200, -0.005, true).includes('0.96N') && says(200, -0.005, true).includes('절반 넘게'), says(200, -0.005, true));
ok(every.every(([kp, d]) => [false, true].every((g) => { const t = says(kp, d, g), s = run(kp, d, g); return !/NaN|undefined|−0\.00|e-/.test(t) && (s.force[STEPS] === 0 || t.includes(`${core.fixed(s.force[STEPS], 2)}N`)); })), `all ${2 * every.length} sentences name the force that the figure shows`);
const plain = (inner) => !/NaN|undefined/.test(inner);
ok(every.every(([kp, d]) => plain(core.plot(run(kp, d, true), run(kp, d, false), 320)) && plain(core.scene(run(kp, d, true), 75))), 'every picture can be drawn');
ok(execFileSync(process.execPath, [path.join(__dirname, '../widgets/impedance-control/make_static.js'), '--check'], { encoding: 'utf8' }).trim() === 'OK', 'the first picture in widget.html is the one the script draws');
console.log(failed ? `${failed} checks failed` : 'ALL CHECKS PASSED');
process.exit(failed ? 1 : 0);
