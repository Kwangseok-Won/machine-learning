/* The interactive figure of path-tracking against the printed numbers of the class code (robotics/en/14-navigation/outputs)
   and against what the text says about it. usage (from the kit's folder):
     node check/path-tracking.js
   The last line is ALL CHECKS PASSED. */
'use strict';
const fs = require('fs'), path = require('path');
const { execFileSync } = require('child_process');
const core = require('../widgets/path-tracking/widget.js');
const { run, short, best, PATH, VALUES, START } = core;
let failed = 0;
const ok = (good, what) => { console.log((good ? 'ok   ' : 'FAIL ') + what); if (!good) failed++; };
const printed = (name) => fs.readFileSync(path.join(__dirname, '../../robotics/en/14-navigation/outputs', name + '.txt'), 'utf8');

// ---- the port: every line that the class code prints about the trial path
ok(PATH.length === 206 && Math.abs(PATH[205][0] - 6.98102089) < 1e-8 && Math.abs(PATH[205][1] - 1.97624811) < 1e-8, `the trial path has ${PATH.length} points and ends at (${PATH[205].map((x) => x.toFixed(5))})`);
const same = (what, sim, [seconds, mean, most]) => ok(sim.seconds.toFixed(1) === seconds && sim.mean.toFixed(3) === mean && sim.most.toFixed(3) === most, `${what}: ${sim.seconds.toFixed(1)} s, mean ${sim.mean.toFixed(3)} m, largest ${sim.most.toFixed(3)} m`);
let lines = 0;
for (const m of printed('b05_pure_pursuit').matchAll(/look-ahead ([\d.]+) m: time ([\d.]+) s, cross-track error mean ([\d.]+) m, max ([\d.]+) m/g)) { lines++; same(`pursuit, ${m[1]} m`, run('pursuit', Number(m[1]), 0.4, 0.15), m.slice(2)); }
for (const m of printed('b05_pure_pursuit').matchAll(/Stanley \(k=2\) +: time ([\d.]+) s, cross-track error mean ([\d.]+) m, max ([\d.]+) m/g)) { lines++; same('Stanley, k 2', run('stanley', 2, 0.4, 0.15), m.slice(1)); }
for (const m of printed('lab22b_fast_pursuit').matchAll(/v ([\d.]+) m\/s, look-ahead ([\d.]+) m: ([\d.]+) s, cross-track error mean ([\d.]+) m, max ([\d.]+) m/g)) { lines++; same(`pursuit, ${m[2]} m at ${m[1]} m/s`, run('pursuit', Number(m[2]), Number(m[1]), 0.15), m.slice(3)); }
for (const m of printed('lab22c_stanley_k').matchAll(/Stanley k=([\d.]+): ([\d.]+) s, cross-track error mean ([\d.]+) m, max ([\d.]+) m/g)) { lines++; same(`Stanley, k ${m[1]}, going on as the class code does`, run('stanley', Number(m[1]), 0.4, 0.15, true), m.slice(2)); }
ok(lines === 14, `${lines} printed lines compared`);

// ---- where it differs from the class code: a robot that has the end behind it stops
const missed = run('stanley', 0.5, 0.4, 0.15);
ok(missed.how === 'past' && missed.seconds < 30 && missed.most < 0.21, `Stanley, k 0.5: passes the end at ${missed.seconds.toFixed(1)} s, largest ${missed.most.toFixed(3)} m until there`);
const speeds = [3, 4, 5, 6, 7, 8, 9, 10].map((v) => v / 10), lags = [0, 5, 10, 15, 20, 25, 30].map((l) => l / 100);
const every = speeds.flatMap((v) => lags.flatMap((l) => ['pursuit', 'stanley'].flatMap((m) => VALUES[m].map((x) => [m, x, v, l, run(m, x, v, l)]))));
const differ = every.filter(([m, x, v, l, s]) => s.how === 'end' && run(m, x, v, l, true).most !== s.most);
ok(differ.length === 0, `${every.filter((e) => e[4].how === 'end').length} of the ${every.length} settings reach the end, and there both rules give the same`);
ok(every.every(([, , , , s]) => Number.isFinite(s.most) && s.most < 1.6 && s.sees.length === s.frames + 1), `no setting runs away: largest error ${Math.max(...every.map((e) => e[4].most)).toFixed(2)} m, ${every.filter((e) => e[4].how === 'late').length} do not arrive in 60 s`);

// ---- what the text says
const line = (m, v, l) => VALUES[m].map((x) => short(run(m, x, v, l)));
const low = (v) => VALUES.pursuit[best(line('pursuit', v, 0.15))];
ok([0.4, 0.8, 1].map(low).join() === '0.25,0.45,0.55', `the lowest place of the curve at 0.4, 0.8 and 1 m/s: ${[0.4, 0.8, 1].map(low).join(', ')} m`);
const all = speeds.map(low);
ok(all.every((d, i) => i === 0 || d > all[i - 1]), `it moves on with every step of the speed: ${all.join(', ')} m`);
const range = (v) => { const e = line('stanley', v, 0.15).map((p) => p.most); return [Math.min(...e).toFixed(3), Math.max(...e).toFixed(3)].join(' to '); };
ok(range(0.4) === '0.199 to 0.202' && range(0.8) === '0.435 to 0.442', `Stanley over all gains: ${range(0.4)} m at 0.4 m/s, ${range(0.8)} m at 0.8 m/s`);
const text = fs.readFileSync(path.join(__dirname, '../lessons/path-tracking.md'), 'utf8');
ok(['0.25m에서 0.45m로', '1m/s이면 0.55m입니다', '0.199m와 0.202m 사이', '0.435m와 0.442m 사이'].every((w) => text.includes(w)), 'and the text has these numbers');
const signs = (sim) => { let n = 0, was = 0; for (let i = 0; i < sim.x.length; i++) { if (sim.y[i] > 0.35 && sim.y[i] < 1.8 && Math.abs(sim.x[i] - 3) < 0.4) { const s = Math.sign(sim.x[i] - 3); if (was && s && s !== was) n++; if (s) was = s; } } return n; };
ok(signs(run('pursuit', 0.15, 0.4, 0.15)) >= 2 && signs(run('pursuit', 1.2, 0.4, 0.15)) <= 1, `crossings of the second straight: ${signs(run('pursuit', 0.15, 0.4, 0.15))} with 0.15 m, ${signs(run('pursuit', 1.2, 0.4, 0.15))} with 1.2 m`);

// ---- the sentences and the pictures
const says = (m, x, v, l) => core.verdict(m, x, v, l, run(m, x, v, l), line(m, v, l));
ok(says('pursuit', 0.3, 0.4, 0.15).includes('0.06m를 갑니다. 앞을 보는 거리의 20%') && says('pursuit', 0.3, 0.4, 0.15).includes('0.25m입니다. 옆 오차의 최대가 0.045m'), says('pursuit', 0.3, 0.4, 0.15));
ok(says('pursuit', 0.25, 0.4, 0.15).includes('가장 잘 붙는 거리입니다'), says('pursuit', 0.25, 0.4, 0.15));
ok(says('stanley', 0.5, 0.4, 0.15).startsWith('끝점을 비켜') && says('stanley', 0.5, 0.4, 0.15).includes('0.199m에서 0.202m 사이'), says('stanley', 0.5, 0.4, 0.15));
const lineOf = new Map();
ok(every.every(([m, x, v, l, s]) => { const name = [m, v, l].join(); if (!lineOf.has(name)) lineOf.set(name, line(m, v, l)); const t = core.verdict(m, x, v, l, s, lineOf.get(name)); return t && !/NaN|undefined|e-/.test(t); }), `all ${every.length} sentences`);
ok(every.every(([m, x, v, l, s], i) => i % 7 || (!/NaN|undefined/.test(core.scene(s, 72, 320)) && !/NaN|undefined/.test(core.plot(m, lineOf.get([m, v, l].join()), lineOf.get([m, 0.4, 0.15].join()), x, 320)))), 'the pictures can be drawn');
const at = run('pursuit', 0.3, 0.4, 0.15), seen = PATH[at.sees[START.k]], x = at.x[START.k * 10];
ok(x > 2.6 && x < 3 && seen[1] > 0.02, `the first picture: the robot at x ${x.toFixed(2)} m looks around the corner at (${seen.map((q) => q.toFixed(2))})`);
ok(execFileSync(process.execPath, [path.join(__dirname, '../widgets/path-tracking/make_static.js'), '--check'], { encoding: 'utf8' }).trim() === 'OK', 'the first picture in widget.html is the one the script draws');
console.log(failed ? `${failed} checks failed` : 'ALL CHECKS PASSED');
process.exit(failed ? 1 : 0);
