// Check the chapter-5 widget models against the verified numbers (notes.md widget and answer sections,
// en/05-ros2-basics/outputs, and a run of the English extra_calcs.py / pointbot.py on 2026-11-26).
// usage: node test_widgets.js
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const ctx = { console, Math, DataView, ArrayBuffer };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'widgets.js'), 'utf8'), ctx);
const M = ctx.Ch5Models;
let failed = 0;
function same(name, got, want) {
  const g = JSON.stringify(got), w = JSON.stringify(want), ok = g === w;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: got ${g}${ok ? '' : `, want ${w}`}`);
  if (!ok) failed++;
}
const r3 = (v) => +v.toFixed(3);

// b01_one_program.py (outputs/b01_one_program.txt) and the notes' direct-run answer for 0.02
let r = M.oneLoop(0.05, 4);
same('b01 stop time', r.stop.toFixed(2), '0.20');
same('b01 command times', r.times, [0.05, 0.1, 0.15]);
same('b01 gaps', r.gaps, [0.05, 0.05]);
r = M.oneLoop(0.02, 4);
same('b01 camera 0.02: stop, times, gaps', [r.stop.toFixed(2), r.times, r.gaps], ['0.08', [0.02, 0.04, 0.06], [0.02, 0.02]]);

// Float32 (extra_calcs.txt line 3 and the notes' struct round trip)
same('float32 12.4', M.f32(12.4).f, 12.399999618530273);
same('float32 12.1', M.f32(12.1).f, 12.100000381469727);
same('float32 12.0 and 12.5 exact', [M.f32(12).err, M.f32(12.5).err], [0, 0]);
same('float32 0.1', M.f32(0.1).f, 0.10000000149011612);
same('float32 12.4 error', +M.f32(12.4).err.toExponential(2), -3.81e-7);
same('float32 12.4 bits', M.f32(12.4).bits, '01000001010001100110011001100110');
same('float32 12.4 exponent and spacing', [M.f32(12.4).exp, M.f32(12.4).spacing], [3, Math.pow(2, -20)]);

// QoS (b11 and b12 manuscript outputs, extra_calcs.txt)
const q = (pubRel, subRel, pubDur, subDur, depth, n, late) => M.qos({ pubRel, subRel, pubDur, subDur, depth, n, late });
same('reliability BE -> BE', q('BEST_EFFORT', 'BEST_EFFORT', 'VOLATILE', 'VOLATILE', 10, 5, false).connected, true);
same('reliability BE -> RELIABLE', q('BEST_EFFORT', 'RELIABLE', 'VOLATILE', 'VOLATILE', 10, 5, false).connected, false);
same('reliability RELIABLE -> BE', q('RELIABLE', 'BEST_EFFORT', 'VOLATILE', 'VOLATILE', 10, 5, false).received, ['0', '1', '2', '3', '4']);
same('depth 3, 10 in a burst', q('RELIABLE', 'RELIABLE', 'VOLATILE', 'VOLATILE', 3, 10, false).received, ['7', '8', '9']);
same('depth 10, 10 in a burst', q('RELIABLE', 'RELIABLE', 'VOLATILE', 'VOLATILE', 10, 10, false).received.length, 10);
same('depth 5 (answer 21-1)', q('BEST_EFFORT', 'BEST_EFFORT', 'VOLATILE', 'VOLATILE', 5, 10, false).received, ['5', '6', '7', '8', '9']);
same('late subscriber VOLATILE', q('RELIABLE', 'RELIABLE', 'TRANSIENT_LOCAL', 'VOLATILE', 1, 2, true).received, []);
same('late subscriber TRANSIENT_LOCAL', q('RELIABLE', 'RELIABLE', 'TRANSIENT_LOCAL', 'TRANSIENT_LOCAL', 1, 2, true).received, ['map v2']);
same('durability VOLATILE pub -> TRANSIENT_LOCAL sub', q('RELIABLE', 'RELIABLE', 'VOLATILE', 'TRANSIENT_LOCAL', 1, 2, true).connected, false);

// executor_sim (extra_calcs.txt; call counts from the English extra_calcs.executor_sim, 2026-11-26)
for (const [th, split, cam, gap, calls] of [[1, false, 0.2, '0.21', 142], [2, false, 0.2, '0.21', 142], [2, true, 0.2, '0.01', 199],
  [1, false, 0.1, '0.11', 172], [1, false, 0.3, '0.31', 112], [2, true, 0.3, '0.01', 199]]) {
  const e = M.executor(th, split, cam);
  same(`executor ${th} thread(s) split=${split} camera ${cam}`, [e.gap.toFixed(2), e.motor.length], [gap, calls]);
}

// move_server.py class version (manuscript output for the book sequence; notes' direct-run answers 22-2)
let pos = [0, 0];
const send = (goal, tol = 0.01, cancel = 0) => { const a = M.action(pos, goal, tol, cancel); if (a.accepted) pos = a.pos; return a; };
let a = send([2, 1]);
same('action (2, 1) feedback', a.fb.map(([, d]) => r3(d)), [1.736, 1.236, 0.736, 0.243, 0.048, 0.009]);
same('action (2, 1) result', [a.state, r3(a.remaining)], ['succeeded', 0.009]);
same('action (9, 9) rejected', send([9, 9]).accepted, false);
a = send([0, 0], 0.01, 2);
same('action (0, 0) start and feedback before cancel', [r3(a.d0), a.fb.map(([, d]) => r3(d)), a.state], [2.227, [1.727, 1.227], 'canceled']);
pos = [0, 0];
same('action (4, 3.1) rejected at 5.061', [send([4, 3.1]).accepted, r3(M.action([0, 0], [4, 3.1]).d0)], [false, 5.061]);
a = send([4, 3]);
same('action (4, 3) feedback', a.fb.map(([, d]) => r3(d)), [4.5, 4.0, 3.5, 3.0, 2.5, 2.0, 1.5, 1.0, 0.5, 0.113]);
same('action (4, 3) aborted', [a.state, r3(a.remaining), a.steps, pos.map(r3)], ['aborted', 0.113, 100, [3.909, 2.932]]);
a = send([4, 3.1]);
same('action (4, 3.1) from there', [r3(a.d0), a.fb.map(([, d]) => r3(d)), a.state, r3(a.remaining), a.steps], [0.191, [0.038], 'succeeded', 0.009, 19]);
pos = [0, 0];
send([4, 3.1], 0.2);
a = send([4, 3], 0.2);
same('action tolerance 0.2, (4, 3)', [a.state, r3(a.remaining), a.steps], ['succeeded', 0.184, 97]);
a = send([4, 3.1], 0.2);
same('action tolerance 0.2, (4, 3.1)', [r3(a.d0), a.state, r3(a.remaining), a.steps], [0.257, 'succeeded', 0.186, 2]);

// b16_sim_time.py manuscript output
const s = M.simTime(35);
same('sim time: timer fires and end', [s.fires, s.end], [[1, 2, 3], 3.5]);
same('sim time without /clock', M.simTime(0), { fires: [], end: 0 });

// p control (extra_calcs.txt line 2, notes table and noise formula)
same('common ratios', [0.5, 1.5, 3, 10, 12, 21].map((K) => +(1 - K * 0.1).toFixed(2)), [0.95, 0.85, 0.7, 0, -0.2, -1.1]);
same('characters', [1.5, 10, 12, 20, 21].map((K) => M.character(K, 0.1)[1]),
  ['converges calmly', 'arrives in one step', 'converges with overshoot', 'oscillates at a constant amplitude', 'diverges']);
same('noise spread K=1.5 and K=12', [+M.noiseSpread(1.5, 0.1, 0.02).toFixed(4), +M.noiseSpread(12, 0.1, 0.02).toFixed(4)], [0.0057, 0.0245]);
same('error after 10 steps at K=1.5 (0.85^10)', +M.pControl(1.5, 0.1)[10].toFixed(4), 0.1969);
const lim = M.pControl(21, 0.1, 1, 200, true);
same('K=21 with the speed limit stays bounded', Math.max(...lim.slice(100).map(Math.abs)) < 0.1, true);

// log_node.py (slide output and the notes' table)
let lg = M.logLines('INFO', 0.5);
same('log INFO lines', lg.lines.map(([lv, m]) => lv + ' ' + m.split('V')[0]),
  ['INFO Battery monitoring started', 'WARN 11.72', 'WARN 11.48', 'WARN 11.24', 'ERROR 11.16', 'ERROR 11.08']);
same('log warn calls', lg.warnCalls, 7);
same('log line counts DEBUG / WARN / ERROR', ['DEBUG', 'WARN', 'ERROR'].map((lv) => M.logLines(lv, 0.5).lines.length), [26, 5, 2]);
same('log warnings without throttle / 0.3 s / 1.3 s', [0, 0.3, 1.3].map((t) => M.logLines('INFO', t).lines.filter(([lv]) => lv === 'WARN').length), [7, 4, 1]);

// lockstep (outputs/lockstep_replay.txt: 1.0 s position [0.447 0.224])
let ev = M.lockstepEvents(10, false);
const steps = ev.filter((x) => x.type === 'step');
same('lockstep first command and step', [ev[2].v, steps[0].xy.map((v) => +v.toFixed(4))], [[3, 1.5], [0.0447, 0.0224]]);
same('lockstep position after 1.0 s', steps[9].xy.map(r3), [0.447, 0.224]);
ev = M.lockstepEvents(2, true);
same('lockstep duplicate: one drop of stamp 0 at now 0.1 s', ev.filter((x) => x.type === 'drop').map((x) => [x.stamp, x.now]), [[0, 100000000]]);
same('lockstep duplicate: steps unchanged', ev.filter((x) => x.type === 'step').length, 2);

console.log(failed ? `${failed} FAILED` : 'all passed');
process.exit(failed ? 1 : 0);
