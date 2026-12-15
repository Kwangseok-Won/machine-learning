// Check the widget models against the verified MuJoCo runs (values from notes.md and en/04-mujoco-basics/outputs).
// usage: node test_widgets.js
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const ctx = { console, Math };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'widgets.js'), 'utf8'), ctx);
const M = ctx.Ch4Models;
let failed = 0;
function near(name, got, want, tol) {
  const ok = Math.abs(got - want) <= tol;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: got ${+got.toPrecision(6)}, want ${want} (tol ${tol})`);
  if (!ok) failed++;
}

// b08: height error after 1 s
for (const [h, mm] of [[0.002, -9.810], [0.001, -4.905], [0.0005, -2.453], [0.004, -19.620], [0.2, -981]]) {
  near(`fall h=${h} error mm`, M.fall(h, 1).err * 1000, mm, h === 0.2 ? 1 : 0.002);
}
// b10: direct spring solref (-10000 -10)
const b = M.bounce(10000, 10);
near('bounce zeta', b.zeta, 0.05, 1e-9);
near('bounce predicted rebound (0.9 e^2)', b.predicted, 0.657, 0.001);
near('bounce widget rebound vs MuJoCo 0.650', b.rebound, 0.650, 0.03);
near('bounce widget deepest vs MuJoCo 0.039', b.deepest, 0.039, 0.008);
// b15: hanging pendulum servo, target 60 deg
for (const [kp, max, end] of [[5, 63.5, 30.9], [20, 100.9, 49.3], [100, 116.0, 57.6]]) {
  near(`servo kp=${kp} undamped max`, M.servo(kp, 0, 60).max, max, 0.3);
  near(`servo kp=${kp} dampratio=1 after 3 s`, M.servo(kp, 1, 60).end, end, 0.3);
}
// b19: spring k = 10000, 0.5 s
near('spring h=0.002 farthest', M.spring(0.002).far, 0.1005, 0.0006);
near('spring h=0.019 farthest', M.spring(0.019).far, 0.3202, 0.002);
near('spring h=0.021 farthest (log10)', Math.log10(M.spring(0.021).far), Math.log10(7.859e5), 0.01);
near('spring h=0.021 eigenvalue', M.spring(0.021).lamSigned, -1.877, 0.001);
near('spring h=0.002 amplitude bound', M.spring(0.002).bound, 0.1005, 0.0001);
// on the bound h*omega = 2: the eigenvalues meet at -1 and the swing grows by 2 x0 per step (MuJoCo 4.0.1: 5.1 m in 25 steps)
near('spring h=0.02 farthest (on the bound)', M.spring(0.02).far, 5.1, 0.001);
near('spring h=0.02 counts as unstable (hw >= 2)', M.spring(0.02).hw >= 2 ? 1 : 0, 1, 0);
near('spring h=0.0195 farthest (just below, MuJoCo 4.0.1)', M.spring(0.0195).far, 0.45, 0.001);
// b09: 20 degree slope, distance after 1 s by the formula (MuJoCo values differ by a few mm, see notes)
near('slope tan 20', M.slope(20, 0).tan, 0.364, 0.0005);
for (const [mu, d] of [[0.1, 1.217], [0.2, 0.756], [0.3, 0.295], [0.35, 0.064], [0.37, 0], [0.4, 0], [0.6, 0]]) {
  near(`slope mu=${mu} formula distance`, M.slope(20, mu).d, d, 0.001);
}
// b20: kp 100, h 0.01, 2 s
for (const kind of ['Euler', 'implicitfast', 'RK4']) {
  const r = M.integrate(kind, 20, 0.01);
  near(`integrator ${kind} kv=20 position after 2 s`, r.blew === null ? r.end : NaN, 0.1, 0.00005);
}
near('integrator implicitfast kv=300 position after 2 s', M.integrate('implicitfast', 300, 0.01).end, 0.0487, 0.00005);
near('integrator Euler kv=300 blows up at (MuJoCo warning 0.30 s)', M.integrate('Euler', 300, 0.01).blew ?? NaN, 0.30, 0.02);
near('integrator RK4 kv=300 blows up at (MuJoCo warning 0.67 s)', M.integrate('RK4', 300, 0.01).blew ?? NaN, 0.67, 0.02);
console.log(failed ? `${failed} FAILED` : 'all passed');
process.exit(failed ? 1 : 0);
