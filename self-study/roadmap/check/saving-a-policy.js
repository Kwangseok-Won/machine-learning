/* The interactive figure of saving-a-policy against PyTorch and MuJoCo. usage (from the kit's folder):
     node check/saving-a-policy.js [<file of make_data.py --full>]
   The last line is ALL CHECKS PASSED. */
'use strict';
const fs = require('fs'), path = require('path');
const core = require('../widgets/saving-a-policy/widget.js');
const read = (name) => JSON.parse(fs.readFileSync(path.resolve(name), 'utf8'));
const data = read(path.join(__dirname, '../widgets/saving-a-policy/data.json'));
const wanted = read(process.argv[2] || path.join(__dirname, 'saving-a-policy.json'));
let failed = 0;
const ok = (good, what) => { console.log((good ? 'ok   ' : 'FAIL ') + what); if (!good) failed++; };

const numbers = core.decode(data.numbers), places = core.layout(data.tensors);
const policy = core.network(numbers, places, 'policy.mean_net'), critic = core.network(numbers, places, 'value_net');
ok(numbers.length === 8963 && data.tensors.length === 13, `${numbers.length} numbers in ${data.tensors.length} tensors`);
const gap = (net, column) => Math.max(...wanted.observations.map((o, i) => Math.abs(core.forward(net, ...o) - wanted[column][i])));
const da = gap(policy, 'actions'), dv = gap(critic, 'values');
ok(da < 2e-6 && dv < 1e-5, `${wanted.observations.length} observations: the policy differs from PyTorch by at most ${da.toExponential(1)}, the value network by ${dv.toExponential(1)}`);

let angle = 0, torque = 0, same = 0;
wanted.tests.forEach((rows, n) => {
  const sim = core.run(data.pendulum, policy, critic, rows[0][0], rows[0][1]);
  rows.forEach(([q, , a], i) => {
    const k = i * wanted.every;
    angle = Math.max(angle, Math.abs(sim.angle[k] - q) * 180 / Math.PI);
    torque = Math.max(torque, 2 * Math.abs(Math.min(1, Math.max(-1, sim.action[k])) - Math.min(1, Math.max(-1, a))));
  });
  const verdict = core.judge(sim);
  same += verdict.success && verdict.upright.toFixed(2) === wanted.upright_times[n].toFixed(2);
});
ok(angle < 0.01 && torque < 0.01, `20 test episodes against MuJoCo, every ${wanted.every === 1 ? 'step' : wanted.every + 'th step'}: angle within ${angle.toExponential(1)} degrees, torque within ${torque.toExponential(1)} N·m`);
ok(same === 20, `${same} of 20 end upright at the same step`);

const at = (net, degrees) => core.judge(core.run(data.pendulum, net, null, degrees * Math.PI / 180, 0));
const round = (grid) => core.network(core.change(numbers, places, ['policy.mean_net'], [], 0, grid), places, 'policy.mean_net');
const starts = Array.from({ length: 361 }, (_, i) => i - 180), good = starts.filter((d) => at(policy, d).success);
const real = [...wanted['stands_from_-180_to_180']].map((c, i) => (c === '1' ? i - 180 : null)).filter((d) => d !== null);
ok(good.join() === real.join(), `${good.length} of 361 start angles end upright, the same ones as in MuJoCo`);
console.log('     failing:', starts.filter((d) => !good.includes(d) && good.includes(d - 1)).map((d) => { let e = d; while (starts.includes(e + 1) && !good.includes(e + 1)) e++; return `${d} to ${e}`; }).join(', '));
const near = Array.from({ length: 225 }, (_, i) => [(i % 15 - 7) / 70, (Math.floor(i / 15) - 7) / 70]);
ok(near.every(([q, v]) => core.judge(core.run(data.pendulum, policy, null, q, v)).success), `all ${near.length} starts of a grid within 0.1 rad and 0.1 rad/s, where training started, end upright`);
for (const [grid, stands, values] of [[0.01, true, 132], [0.1, true, 18], [0.25, false, 7], [0.5, false, 5]]) {
  const net = round(grid), v = core.judge(core.run(data.pendulum, net, null, data.start.angle, data.start.speed));
  ok(v.success === stands && core.kinds(net) === values, `rounded to ${grid}: ${core.kinds(net)} different values, ${v.success ? 'stands' : 'falls'}, ${v.worst.toFixed(1)} degrees in the last second`);
}
const share = (sigma, net) => { let n = 0; for (let seed = 1; seed <= 100; seed++) n += core.judge(core.run(data.pendulum, core.network(core.change(numbers, places, [net], core.normals(numbers.length, seed), sigma, 0), places, 'policy.mean_net'), null, data.start.angle, data.start.speed)).success; return n; };
const counts = [0.01, 0.02, 0.05, 0.1, 0.2].map((s) => [s, share(s, 'policy.mean_net')]);
ok(counts[0][1] === 100 && counts[4][1] < 5, `noise, 100 draws each: ${counts.map(([s, n]) => `${s}: ${n}`).join(', ')}`);
ok(share(0.2, 'value_net') === 100, 'noise in the value network changes no motion');
console.log(failed ? `${failed} checks failed` : 'ALL CHECKS PASSED');
process.exit(failed ? 1 : 0);
