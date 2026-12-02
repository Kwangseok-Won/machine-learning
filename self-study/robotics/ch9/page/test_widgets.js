// Check the chapter-9 widget models (widgets.js) against the verified numbers: the English runs in
// R/en/09-robot-vision/outputs (b02, b03, b06, b07, b08, b10, b11, b12, b16), the module color_finder.py, and the
// widget section and the self-run results of R/ch9/notes.md.
// usage: node test_widgets.js        exits 1 when a check fails
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const ctx = { console, Math };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'widgets.js'), 'utf8'), ctx);
const M = ctx.Ch9Models;
const EN = path.join(__dirname, '..', '..', 'en', '09-robot-vision');
const out = (name) => fs.readFileSync(path.join(EN, 'outputs', name), 'utf8');
let failed = 0, passed = 0;
function same(name, got, want) {
  const g = JSON.stringify(got), w = JSON.stringify(want), ok = g === w;
  if (!ok) { console.log(`FAIL ${name}: got ${g}, want ${w}`); failed++; } else { console.log(`ok   ${name}: ${g}`); passed++; }
}
// Python's format(x, '.nf'): round half to even on the exact binary value, keep the sign of a negative result
function py(x, n) {
  const a = Math.abs(x), s = a.toPrecision(100), [ip, fp = ''] = s.split('.');
  const tie = /^50*$/.test(fp.slice(n)), last = n ? +fp[n - 1] : +ip.slice(-1);
  const res = tie && last % 2 === 0 ? (n ? `${ip}.${fp.slice(0, n)}` : ip) : a.toFixed(n);
  return (x < 0 && !/^[0.]+$/.test(res) ? '-' : '') + res;
}
const nums = (line) => (line.match(/-?\d+(?:\.\d+)?/g) || []).map(Number);

// ---- 6차시: projector (vision_scene.make_K, b02, b03, b08; notes widget (가) and (라))
const f60 = M.focal(60);
same('make_K(60) f, b03 K', py(f60, 1), nums(out('b03_K_check.txt').split('\n')[1])[0].toFixed(1));
same('notes (가) f for fovy 45, 60, 90', [45, 60, 90].map((a) => py(M.focal(a), 1)), ['579.4', '415.7', '240.0']);
same('notes (가) horizontal field of view at fovy 60', py(M.hfov(f60), 1), '75.2');
for (const line of out('b02_pinhole.txt').trim().split('\n')) {
  const [X, Y, Z, u, v] = nums(line);
  const p = M.project(X, Y, Z, 415.7);                   // b02 writes f = 415.7
  same(`b02 [${X}, ${Y}, ${Z}]`, [py(p.u, 1), py(p.v, 1)], [u.toFixed(1), v.toFixed(1)]);
}
same('notes (가) [0.3, 0, 3] and [0.1, 0.05, 0.5]', [M.project(0.3, 0, 3, f60), M.project(0.1, 0.05, 0.5, f60)].map((p) => [py(p.u, 1), py(p.v, 1)]),
  [['361.1', '239.5'], ['402.6', '281.1']]);
same('notes (가) u of [0.1, 0, 1] at fovy 45 and 90', [45, 90].map((a) => py(M.project(0.1, 0, 1, M.focal(a)).u, 1)), ['377.4', '343.5']);
for (const line of out('b08_depth.txt').split('\n').filter((l) => l.startsWith('Pixel'))) {
  const [u, v, depth, , straight] = nums(line);
  same(`b08 straight distance at (${u}, ${v})`, py(M.straightFromPixel(u, v, depth, f60), 4), straight.toFixed(4));
}

// ---- 6차시: lens distortion (checkerboard.py, b06, b07; notes widget (나) and (다))
const T = M.TRUE_LENS;
same('notes (나) shift at 100, 200, 300, 390 px', [100, 200, 300, 390].map((r) => py(M.shift(r, M.F50, ...T), 2)), ['1.05', '8.09', '25.77', '52.41']);
// b06 measures the shift on a 20-pixel grid of the photo: the largest shift within each radius
const grid = [];
for (let v = 0; v < 480; v += 20) for (let u = 0; u < 640; u += 20) grid.push(Math.hypot(u - M.CX, v - M.CY));
for (const line of out('b06_distortion_look.txt').split('\n').filter((l) => l.startsWith('Within'))) {
  const [radius, shift] = nums(line);
  same(`b06 largest shift within ${radius}px`, py(Math.max(...grid.filter((r) => r <= radius).map((r) => M.shift(r, M.F50, ...T))), 1), shift.toFixed(1));
}
same('corner ray of cv2.undistortPoints (probe: 0.9565565)', py(M.RU_CORNER, 4), '0.9566');
const c5 = M.corner(-0.337, 0.990, -4.493), c3 = M.corner(-0.306, 0.267, 0), ct = M.corner(...T);
// probe_corner.py (scratch, 2026-12-02) with numpy: -1.9214 / -946.0 / 1345.3, 0.9435 / 464.5 / 65.2, 0.8108 / 399.2
same('manuscript model, five coefficients: scale, land, difference', [py(c5.s, 4), py(c5.land, 1), py(c5.diff, 1)], ['-1.9214', '-946.0', '1345.3']);
same('manuscript model, k3 = 0', [py(c3.s, 4), py(c3.land, 1), py(c3.diff, 1)], ['0.9435', '464.5', '65.2']);
same('true lens', [py(ct.s, 3), py(ct.land, 1)], ['0.811', '399.2']);
const b07 = out('b07_calibrate.txt').split('\n').find((l) => l.startsWith('center only 15 photos all'));
const [, , , , , k1, k2, k3, , largest] = nums(b07);
same('this PC\'s b07 model: the corner is within 2px of its largest difference', Math.abs(M.corner(k1, k2, k3).diff - largest) < 2, true);

// ---- 7차시: stereo (b10; notes widget (마) and self-run task 1)
for (const line of out('b10_stereo.txt').split('\n').filter((l) => l.startsWith('Z ='))) {
  const [Z, size, , err] = nums(line);
  const r = M.zsq(f60, 0.06, Z, 0.5);
  same(`b10 Z = ${Z}`, [py(r.size, 1), py(r.exact, 3)], [size.toFixed(1), err.toFixed(3)]);
}
same('b10 cup distance from 42.97 px', py(f60 * 0.06 / 42.97, 3), nums(out('b10_stereo.txt').split('\n')[2])[1].toFixed(3));
same('notes (마) approximation at 4 m', py(M.zsq(f60, 0.06, 4, 0.5).approx, 3), '0.321');
const wide = M.zsq(f60, 0.12, 4, 0.5).exact, narrow = M.zsq(f60, 0.06, 4, 0.5).exact;
same('self-run 1: baseline 0.12 at 4 m, ratio', [py(wide, 3), py(wide / narrow, 3)], ['0.167', '0.479']);

// ---- 8차시: marker size and distance error (b16; notes widget (자) and self-run task 1)
for (const line of out('b16_aruco_distance.txt').split('\n').filter((l) => /^ *\d\.\dm/.test(l))) {
  const [Z, size, pos] = nums(line);
  same(`b16 ${Z} m: size, measured error kept by the widget`, [py(M.zsq(f60, 0.08, Z, 1).size, 1), M.B16_MEASURED[Z]], [size.toFixed(1), pos]);
}
same('notes (자) 0.671 m: 49.6 px; 1 px at 0.67 m', [py(M.zsq(f60, 0.08, 0.671, 1).size, 1), py(M.zsq(f60, 0.08, 0.67, 1).approx * 100, 2)], ['49.6', '1.35']);
same('self-run 1: side 0.16 at 1.5 m', py(M.zsq(f60, 0.16, 1.5, 1).size, 1), '44.3');

// ---- 7차시: holes (b11; notes widget (바))
const h5 = M.holes(0.05, 571.5, 3237), h20 = M.holes(0.2, 571.5, 3237);
same('notes (바) holes 5%', [py(h5.oneBias, 1), py(h5.oneSd, 1), py(h5.meanBias, 1), py(h5.meanSd, 1), py(h5.quantile * 100, 1)],
  ['-28.6', '124.6', '-28.6', '2.2', '47.4']);
same('notes (바) holes 20%', [py(h20.meanBias, 1), py(h20.oneSd, 1), py(h20.quantile * 100, 1)], ['-114.3', '228.6', '37.5']);
same('b11 one pixel and mean spread are near the formula', [Math.abs(120.68 - h5.oneSd) < 10, Math.abs(2.15 - h5.meanSd) < 0.2], [true, true]);
same('b11 cup pixels and depth', nums(out('b11_depth_noise.txt').split('\n')[0]), [3237, 0.5715]);
// check:ch9 (2026-12-02): the centre pixel of b11 is on the cup's side, 553.3 mm deep (553.266; the cup median is 571.539).
// With that depth the one-pixel line of the run is the formula: bias 0.95 * 553.3 - 571.5, spread 553.3 * sqrt(0.05 * 0.95).
const hc = M.holes(0.05, 553.3, 3237), hc20 = M.holes(0.215, 553.3, 3237);
same('b11 one pixel with its own depth: bias, spread; widget slider value 553.5',
  [py(hc.oneBias + 553.3 - 571.5, 1), py(hc.oneSd, 1), py(M.holes(0.05, 553.5, 3237).oneSd, 1)], ['-45.9', '120.6', '120.6']);
same('b11 one pixel is the run within 0.5 mm', [Math.abs(-45.65 - (hc.oneBias + 553.3 - 571.5)) < 0.5, Math.abs(120.68 - hc.oneSd) < 0.5], [true, true]);
same('self-run 2 one pixel with 43 zeros of 200', [py(hc20.oneBias + 553.3 - 571.5, 1), py(hc20.oneSd, 1)], ['-137.2', '227.3']);

// ---- 7차시: HSV (b12, color_finder.py; notes widget (사), quiz 16)
for (const line of out('b12_hsv.txt').split('\n').filter((l) => l.includes('->'))) {
  const v = nums(line);
  same(`b12 ${line.split(':')[0].trim()}`, M.rgb2hsv(v[0], v[1], v[2]), v.slice(3, 6));
}
same('notes (사) RGB taken as BGR: (255, 33, 33) -> blue', [M.rgb2hsv(33, 33, 255), M.colorsOf(M.rgb2hsv(33, 33, 255))], [[120, 222, 255], ['blue']]);
same('quiz 16: (40, 200, 40)', [M.rgb2hsv(40, 200, 40), M.colorsOf(M.rgb2hsv(40, 200, 40))], [[60, 204, 200], ['green']]);
same('notes (사) ranges of the four points', [[255, 33, 33], [143, 17, 17], [138, 138, 133], [248, 248, 239]].map((p) => M.colorsOf(M.rgb2hsv(...p)).join('')),
  ['red', 'red', '', '']);
const src = fs.readFileSync(path.join(EN, 'color_finder.py'), 'utf8');
const ranges = {};
for (const m of src.matchAll(/^\s+"(\w+)": \[(.*)\],/gm)) ranges[m[1]] = [...m[2].matchAll(/\(\((\d+), (\d+), (\d+)\), \((\d+), (\d+), (\d+)\)\)/g)].map((t) => [t.slice(1, 4).map(Number), t.slice(4, 7).map(Number)]);
same('COLOR_RANGES equal color_finder.py', JSON.stringify(M.COLOR_RANGES), JSON.stringify(ranges));

console.log(`${passed} passed, ${failed} failed`);
if (failed) process.exit(1);
console.log('ALL CHECKS PASSED');
