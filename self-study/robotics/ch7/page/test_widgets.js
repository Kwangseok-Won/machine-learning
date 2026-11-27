// Check the chapter-7 widget models against the verified numbers: the English runs in R/en/07-hardware/outputs
// (b01-b04, b06-b08, b11, b12, b14-b19, b21, b22 and the lab files), the widget section of R/ch7/notes.md and the
// watchdog probe (probe/watchdog.json, the failed cycles and true wrist_roll angles of b21 with seed 7, run in WSL).
// usage: node test_widgets.js        exits 1 when a check fails
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const ctx = { console, Math };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'widgets.js'), 'utf8'), ctx);
const M = ctx.Ch7Models;
let failed = 0, passed = 0;
function same(name, got, want) {
  const g = JSON.stringify(got), w = JSON.stringify(want), ok = g === w;
  if (!ok) { console.log(`FAIL ${name}: got ${g}, want ${w}`); failed++; } else { console.log(`ok   ${name}: ${g}`); passed++; }
}
// Python's format(x, '.nf'): round half to even on the exact binary value, keep the sign of a negative zero result
function py(x, n) {
  const a = Math.abs(x), s = a.toPrecision(100), [ip, fp = ''] = s.split('.');
  const tie = /^50*$/.test(fp.slice(n)), last = n ? +fp[n - 1] : +ip.slice(-1);
  const out = tie && last % 2 === 0 ? (n ? `${ip}.${fp.slice(0, n)}` : ip) : a.toFixed(n);
  return (x < 0 || Object.is(x, -0) ? '-' : '') + out;
}
const hex = (b) => M.hex(b);

// (가) b01 and the notes: angle -> ticks -> 9 bytes
same('b01 30 deg ticks', M.goalPacket(30).ticks, 2388);
same('b01 30 deg packet', hex(M.goalPacket(30).packet), 'ff ff 01 05 03 2a 54 09 6f');
for (const [deg, ticks, pkt] of [[-90, 1023, 'ff ff 01 05 03 2a ff 03 ca'], [0, 2047, 'ff ff 01 05 03 2a ff 07 c6'], [90, 3071, 'ff ff 01 05 03 2a ff 0b c2']]) {
  same(`notes (가) ${deg} deg`, [M.goalPacket(deg).ticks, hex(M.goalPacket(deg).packet)], [ticks, pkt]);
}
same('notes (가) 30 deg, direction -1', M.goalPacket(30, -1).ticks, 1706);
same('UART frame of 0x54 (start, bits low first, stop)', M.uartBits(0x54).join(''), '0001010101');

// (나) b02, lab21a (adapters) and b03, lab21b (wire)
const P = (o) => M.power(Object.assign({ n: 6, idle: 0.15, stall: 2.0, volt: 5, adapter: 6, wireR: 0.1, minV: 4.75, load: 6 }, o));
same('b02 normal', [py(P({}).normalI, 1), py(P({}).normalP, 1)], ['0.9', '4.5']);
same('b02 all stalled', [py(P({}).stallI, 1), py(P({}).stallP, 0)], ['12.0', '60']);
same('b02/lab21a servos held at 2, 4, 6, 10 A', [2, 4, 6, 10].map((a) => P({ adapter: a }).held), [1, 2, 3, 5]);
same('b03 end voltage at 0.5, 2, 6, 12 A (0.1 ohm)', [0.5, 2, 6, 12].map((i) => py(P({ load: i }).endV, 2)), ['4.95', '4.80', '4.40', '3.80']);
same('lab21b end voltage (0.05 ohm)', [0.5, 2, 6, 12].map((i) => py(P({ load: i, wireR: 0.05 }).endV, 2)), ['4.97', '4.90', '4.70', '4.40']);
same('notes (나) max current 0.1 / 0.05 ohm', [py(P({}).maxI, 1), py(P({ wireR: 0.05 }).maxI, 1)], ['2.5', '5.0']);
same('notes (나) heat at 6 A', py(P({}).heat, 1), '3.6');

// (다) b04 and lab21c
same('b04 widths 0, 45, 90, 180 deg', [0, 45, 90, 180].map((a) => py(M.pwm(1, 2, 180, a).width, 3)), ['1.000', '1.250', '1.500', '2.000']);
same('b04 duty (Python rounds 6.25 to 6.2)', [0, 45, 90, 180].map((a) => py(M.pwm(1, 2, 180, a).duty * 100, 1)), ['5.0', '6.2', '7.5', '10.0']);
same('b04 1 us resolution', py(M.pwm(1, 2, 180, 0).res, 2), '0.18');
same('lab21c widths and duty', [0, 135, 270].map((a) => [py(M.pwm(0.5, 2.5, 270, a).width, 3), py(M.pwm(0.5, 2.5, 270, a).duty * 100, 1)]),
  [['0.500', '2.5'], ['1.500', '7.5'], ['2.500', '12.5']]);
same('lab21c 1 us resolution', py(M.pwm(0.5, 2.5, 270, 0).res, 2), '0.14');

// (라) b06, lab21d
same('b06/lab21d speed and ripple at 25, 50, 75, 90 %', [0.25, 0.5, 0.75, 0.9].map((d) => { const r = M.dc(d); return [py(r.meanV, 1), py(r.speed, 1), py(r.ripple, 2)]; }),
  [['3.0', '74.8', '0.08'], ['6.0', '149.6', '0.11'], ['9.0', '224.4', '0.11'], ['10.8', '269.3', '0.10']]);

// (마) b07
for (const [baud, byte, sep, syn, hzSep, hzSyn] of [[115200, '86.8', '16.15', '7.64', '62', '131'], [1000000, '10.0', '1.86', '0.88', '538', '1136']]) {
  const u = M.uart(6, baud);
  same(`b07 ${baud} bps`, [u.sep, u.syn, py(u.byteUs, 1), py(u.sepUs / 1000, 2), py(u.synUs / 1000, 2), py(1e6 / u.sepUs, 0), py(1e6 / u.synUs, 0)],
    [186, 88, byte, sep, syn, hzSep, hzSyn]);
}

// (바) b08 and the notes
let L = M.byteLab(2388, 15);
same('b08 2388 little, big, reversed', [hex(L.stored), hex(L.big), L.reversed], ['54 09', '09 54', 21513]);
L = M.byteLab(-100, 15);
same('b08 -100 sign-magnitude, 2s complement, misread', [L.sm.toString(2), '0x' + L.sm.toString(16), L.tc.toString(2), '0x' + L.tc.toString(16), L.smAsTc],
  ['1000000001100100', '0x8064', '1111111110011100', '0xff9c', -32668]);
same('notes (바) position -100 on the wire', hex(L.stored), '64 80');
same('notes (바) homing offset -100, -300, -1147', [-100, -300, -1147].map((v) => hex(M.byteLab(v, 11).stored)), ['64 08', '2c 09', '7b 0c']);

// (사) b11 and the notes
const st = M.flipStats();
same('b11 one-bit errors missed / two-bit pairs / pairs that pass', [st.single, st.pairs, st.pass2], [0, 1128, 50]);
const swapped = M.REPLY.slice(); [swapped[5], swapped[6]] = [swapped[6], swapped[5]];
same('b11 two bytes swapped passes, position read', [M.checkReply(swapped).pass, M.checkReply(swapped).pos], [true, 20488]);
const pm = M.REPLY.slice(); pm[5] += 1; pm[6] -= 1;
same('b11 +1 and -1 together passes', M.checkReply(pm).pass, true);
same('the unchanged reply passes, position 2128', [M.checkReply(M.REPLY).pass, M.checkReply(M.REPLY).pos], [true, 2128]);

// (아) b12, lab23a, lab23c
same('b12 tau 0.05', M.stepRun({ tau: 0.05 }).samples.slice(0, 5), [1800, 2100, 2393, 2486, 2498]);
same('lab23a tau 0.1', M.stepRun({ tau: 0.1 }).samples.slice(0, 5), [1800, 2100, 2346, 2444, 2479]);
same('lab23c without aligning, no time between (virtual clock)', M.stepRun({ align: false, delay: 0 }).samples.slice(0, 5), [1800, 2100, 2393, 2486, 2498]);
same('notes (아) end of the straight part', [py(M.stepRun({ tau: 0.05 }).t1, 4), py(M.stepRun({ tau: 0.1 }).t1, 4)], ['0.2833', '0.2333']);

// (자) b14, b15, lab23b and the notes
const c = M.calib({});
same('b14 reading, offset, reread, range, stop', [c.reading0, c.offset, c.reread, c.min, c.max, c.stop], [3100, 1053, 2047, 947, 3247, 3247]);
same('notes (자) offset bytes for 1053', hex(c.bytes), '1d 04');
same('b14 packet that writes homing offset -300', hex(M.instruction(1, 3, [31, ...M.encode(-300, 11)])), 'ff ff 01 05 03 1f 2c 09 a2');
same('notes (자) center 900 -> offset and packet', [M.calib({ center: 900 }).offset, hex(M.calib({ center: 900 }).packet)], [-1147, 'ff ff 01 05 03 1f 7b 0c 50']);
same('without the offset, the range at 3100 crosses the 0/4095 seam', [M.calib({ calibrated: false }).wraps, M.calib({}).wraps], [true, false]);
same('b15/lab23b 1, 10, 25, 50 ticks on a 0.25 m arm', [1, 10, 25, 50].map((t) => [py(M.bias(t, 0.25).deg, 2), py(M.bias(t, 0.25).mm, 1)]),
  [['0.09', '0.4'], ['0.88', '3.8'], ['2.20', '9.6'], ['4.39', '19.2']]);

// (차) b16, lab24a
let lp = M.loopRun({});
same('b16 all at once', [py(lp.arrive1, 2), py(lp.peak1, 0)], ['0.42', '264']);
same('b16 5 deg limit', [py(lp.arrive2, 2), py(lp.peak2, 0)], ['1.10', '83']);
same('b16 1 Hz sine amplitude and lag', [py(lp.amp, 1), py(lp.lagMs, 0)], ['28.7', '59']);
lp = M.loopRun({ limitDeg: 10 });
same('lab24a 10 deg limit', [py(lp.arrive1, 2), py(lp.peak1, 0), py(lp.arrive2, 2), py(lp.peak2, 0), py(lp.amp, 1), py(lp.lagMs, 0)],
  ['0.42', '264', '0.60', '167', '28.7', '59']);

// (카) the retry formula (notes) next to b17 and lab24b
same('notes (카) p 0.143', [0, 1, 2].map((k) => py(M.retry(0.143, k).per1000, 1)), ['143.0', '20.4', '2.9']);
same('notes (카) p 0.239', [0, 1, 2].map((k) => py(M.retry(0.239, k).per1000, 1)), ['239.0', '57.1', '13.7']);

// (타) b18, lab24c
for (const [r, p, bytes, acc, roll, pitch] of [[20, -10, '0b 1d 15 8f 3b 3a', ['0.1736', '0.3369', '0.9254'], '20.00', '-10.00'],
  [-30, 15, 'ef 70 e1 17 35 89', ['-0.2588', '-0.4830', '0.8365'], '-30.00', '15.00']]) {
  const im = M.imu(r, p);
  same(`b18/lab24c roll ${r}, pitch ${p}`, [hex(im.bytes), im.acc.map((v) => py(v, 4)), py(im.roll, 2), py(im.pitch, 2)], [bytes, acc, roll, pitch]);
}

// (파) b22
same('b22 send_angles([0, 10, -20.5, 30, 0, 0], 50)', hex(M.mcFrame(0x22, [...M.mcAngleBytes([0, 10, -20.5, 30, 0, 0]), 50])),
  'fe fe 0f 22 00 00 03 e8 f7 fe 0b b8 00 00 00 00 32 fa');
same('b22 set_gripper_value, stop, get_angles', [hex(M.mcFrame(0x67, [100, 50])), hex(M.mcFrame(0x29, [])), hex(M.mcFrame(0x20, []))],
  ['fe fe 04 67 64 32 fa', 'fe fe 02 29 fa', 'fe fe 02 20 fa']);
const reply = M.mcFrame(0x20, M.mcAngleBytes([1.5, -90, 45.25, 0, 12, -180]));
same('b22 the arm\'s reply', hex(reply), 'fe fe 0e 20 00 96 dc d8 11 ad 00 00 04 b0 b9 b0 fa');
same('b22 parsed angles', M.mcAngles(reply.slice(4, -1)), [1.5, -90, 45.25, 0, 12, -180]);
const flipped = reply.slice(); flipped[6] ^= 1;
same('b22 reply with one bit flipped (dc -> dd)', M.mcAngles(flipped.slice(4, -1)), [1.5, -87.44, 45.25, 0, 12, -180]);

// (하) b19 and the notes' trajectory speeds
same('b19 offsets', M.ARM.center.map((cc, j) => M.so101Row(cc, M.ARM.range[j], j === 4).offset), [-67, 163, -217, 58, 1, 343]);
same('b19 min and max', M.ARM.center.map((cc, j) => { const r = M.so101Row(cc, M.ARM.range[j], j === 4); return [r.lo, r.hi]; }),
  [[795, 3299], [909, 3185], [966, 3128], [909, 3185], [0, 4095], [1478, 2616]]);
let vLift = 0, vWrist = 0;
for (let t = 0; t < 6.5; t += 1e-4) {
  const a = M.targetPose(t), b = M.targetPose(t + 1e-4);
  vLift = Math.max(vLift, Math.abs(b[1] - a[1]) / 1e-4); vWrist = Math.max(vWrist, Math.abs(b[4] - a[4]) / 1e-4);
}
same('notes (하) fastest trajectory speeds (shoulder_lift, wrist_roll)', [py(vLift, 1), py(vWrist, 1)], ['78.5', '141.4']);

// (거) b21, lab25a, the notes' own runs (0.02 s, 0.7 s) and the probe of b21
const probe = JSON.parse(fs.readFileSync(path.join(__dirname, 'probe', 'watchdog.json'), 'utf8'));
same('probe: failed cycles of b21 (seed 7)', probe.None.failed, M.FAILED);
same('probe: failed cycles with the 0.1 s watchdog are the same', probe['0.1'].failed, M.FAILED);
const row = (w) => [w.stoppedAt === null ? null : py(w.stoppedAt, 2), py(w.before, 0), py(w.after, 0), py(w.lastWrist, 1)];
let w = M.watchdogRun({ watchdog: false });
same('b21 watchdog off: stop, before, after, last wrist_roll', row(w), [null, '127', '264', '0.0']);
same('b21 cycles in the cut (2.0-2.6 s)', [w.cut.length, w.cut[0], w.cut[w.cut.length - 1]], [30, 100, 129]);
const dev = (run, ref) => Math.max(...ref.map((v, k) => Math.abs(run.truths[k][4] - v)));
same('probe: wrist_roll of every cycle, watchdog off (max difference < 0.001 deg)', dev(w, probe.None.wrist_roll) < 1e-3, true);
w = M.watchdogRun({ limit: 0.1 });
same('b21 watchdog 0.1 s', [...row(w), py(w.lastOkAtStop, 2)], ['2.08', '127', '0', '44.9', '1.98']);
same('probe: stop time 0.1 s', probe['0.1'].stopped_at, 2.08);
same('probe: wrist_roll of every cycle, watchdog 0.1 s (max difference < 0.001 deg)', dev(w, probe['0.1'].wrist_roll) < 1e-3, true);
same('probe: last true angles, watchdog 0.1 s', w.truths[w.truths.length - 1].map((v) => py(v, 2)), probe['0.1'].truths_last.map((v) => py(v, 2)));
w = M.watchdogRun({ limit: 0.3 });
same('lab25a watchdog 0.3 s', [...row(w), py(w.lastOkAtStop, 2)], ['2.28', '127', '0', '44.9', '1.98']);
w = M.watchdogRun({ limit: 0.02 });
// the notes' run of this variant printed "before the cut 1 deg per second, after 0, last wrist_roll 0.0" (25차시 절)
same('notes (거) 0.02 s: stops at once and the arm barely moves', [...row(w), py(w.lastOkAtStop, 2)], ['0.02', '1', '0', '0.0', '0.00']);
w = M.watchdogRun({ limit: 0.7 });
same('notes (거) 0.7 s: never stops', row(w), [null, '127', '264', '0.0']);

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
