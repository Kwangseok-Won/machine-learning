// The page's own geometry functions (page.js, part 1) must give the numbers of data.json,
// which gen_data.py computed with the class code. usage: node test_depth.js   (last line: ALL CHECKS PASSED)
'use strict';
const fs = require('fs');
const path = require('path');
const G = require('./page.js');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'data.json'), 'utf8'));
const { add, sub, mul, dot, norm, unit } = G.vec;

let passed = 0, failed = 0;
function near(label, got, want, tol = 1e-9) {
  const g = [got].flat(3), w = [want].flat(3);
  const ok = g.length === w.length && g.every((v, i) => Number.isFinite(v) && Math.abs(v - w[i]) <= tol);
  if (ok) passed++; else { failed++; console.log(`FAIL ${label}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)} (tol ${tol})`); }
}
function same(label, got, want) {
  if (JSON.stringify(got) === JSON.stringify(want)) passed++;
  else { failed++; console.log(`FAIL ${label}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`); }
}
const angleDeg = (u, v) => Math.acos(Math.min(1, Math.max(-1, dot(unit(u), unit(v))))) * 180 / Math.PI;

// ---- the class camera and the three joints ----
const S = D.setup, PT = D.points;
const P = G.makeCamera(S.camera, S.target, S.focal_px, S.width, S.height);
near('P', P, D.P);
for (const k of ['shoulder', 'elbow', 'wrist']) near(`pixel of the ${k}`, G.project(P, PT[k]), D.pixels[k]);
const er = G.ray(P, D.pixels.elbow), wr = G.ray(P, D.pixels.wrist), sr = G.ray(P, D.pixels.shoulder);
near('camera centre from P', er.center, D.elbow_ray.center);
near('camera centre = camera position', er.center, S.camera);
near('elbow ray direction', er.direction, D.elbow_ray.direction);
near('wrist ray direction', wr.direction, D.wrist_ray.direction);

// ---- statement e: the two elbow candidates, their gap, the pushed point ----
const ins = G.inside(PT.shoulder, er.center, er.direction, S.upper);
for (const k of ['b', 'disc', 's0', 'h', 'foot']) near(`elbow ray ${k}`, ins[k], D.elbow_ray[k]);
near('half chord', Math.sqrt(ins.disc), D.elbow_ray.half_chord);
near('camera to shoulder', norm(sub(PT.shoulder, er.center)), D.elbow_ray.camera_to_shoulder);
near('angle at the camera', angleDeg(sr.direction, er.direction), D.elbow_ray.angle_at_camera_deg, 1e-7);
near('largest angle at the camera', Math.asin(S.upper / D.elbow_ray.camera_to_shoulder) * 180 / Math.PI, D.elbow_ray.tangent_angle_deg, 1e-9);
const cands = G.findByLength(PT.shoulder, er.center, er.direction, S.upper);
same('elbow candidates', cands.length, 2);
cands.forEach((c, k) => {
  const want = D.elbow_candidates[k];
  near(`elbow candidate ${k + 1} point`, c, want.point);
  near(`elbow candidate ${k + 1} distance from the camera`, dot(er.direction, sub(c, er.center)), want.s);
  near(`elbow candidate ${k + 1} distance from the shoulder`, norm(sub(c, PT.shoulder)), want.from_shoulder);
  near(`elbow candidate ${k + 1} pixel`, G.project(P, c), want.pixel, 1e-7);
  near(`elbow candidate ${k + 1} pixel = elbow pixel`, G.project(P, c), D.pixels.elbow, 1e-7);
  near(`elbow candidate ${k + 1} upper arm to ray`, angleDeg(sub(c, PT.shoulder), er.direction), want.arm_to_ray_deg, 1e-6);
});
near('gap between the candidates', norm(sub(cands[1], cands[0])), D.gap);
near('gap = 2 sqrt(disc)', 2 * Math.sqrt(ins.disc), D.gap);
near('the true elbow is candidate 2', cands[D.true_candidate], PT.elbow);
same('true candidate index', D.true_candidate, 1);
const pushed = add(PT.elbow, mul(er.direction, S.push));
near('pushed point', pushed, D.pushed.point);
near('pushed point from the camera', norm(sub(pushed, er.center)), D.pushed.from_camera);
near('pushed point from the shoulder', norm(sub(pushed, PT.shoulder)), D.pushed.from_shoulder);
near('pushed point pixel', G.project(P, pushed), D.pixels.elbow, 1e-7);
// the printed lines of the class run say the same (rounded as printed)
const printed = D.output.class.split('\n');
same('printed lines', printed.filter((l) => l.trim()).length, 5);
same('printed upper arm length', (printed[1].match(/(\d\.\d+)m/) || [])[1], D.pushed.from_shoulder.toFixed(3));
const printedNumbers = (line) => (line.match(/-?\d+\.\d*/g) || []).map(Number);
[0, 1].forEach((k) => {
  const nums = printedNumbers(printed[2 + k].split(':')[1]);
  near(`printed elbow candidate ${k + 1}`, nums.slice(0, 3), D.elbow_candidates[k].point, 0.00051);
  near(`printed wrist candidates of elbow ${k + 1}`, nums.slice(3, 9), D.wrist_groups[k].candidates.map((c) => c.point), 0.00051);
});

// ---- the wrist: 2 x 2 poses ----
const arm = G.armPoses(er.center, PT.shoulder, er.direction, wr.direction, S.upper, S.fore);
same('pose names', arm.poses.map((p) => p.name), ['1-1', '1-2', '2-1', '2-2']);
arm.poses.forEach((p, i) => {
  const want = D.poses[i];
  near(`pose ${p.name} elbow`, p.elbow, want.elbow);
  near(`pose ${p.name} wrist`, p.wrist, want.wrist);
  near(`pose ${p.name} distances`, [p.elbowS, p.wristS], [want.elbow_s, want.wrist_s]);
  near(`pose ${p.name} bone lengths`, [norm(sub(p.elbow, PT.shoulder)), norm(sub(p.wrist, p.elbow))], [S.upper, S.fore]);
  near(`pose ${p.name} pixels`, [G.project(P, p.elbow), G.project(P, p.wrist)], [D.pixels.elbow, D.pixels.wrist], 1e-7);
  near(`pose ${p.name} elbow angle`, angleDeg(sub(PT.shoulder, p.elbow), sub(p.wrist, p.elbow)), want.elbow_angle_deg, 1e-6);
});
same('the true pose is 2-2', D.poses.map((p) => p.is_true), [false, false, false, true]);
near('pose 2-2 = the true arm', [arm.poses[3].elbow, arm.poses[3].wrist], [PT.elbow, PT.wrist]);
D.wrist_groups.forEach((g, k) => {
  const w = G.inside(cands[k], er.center, wr.direction, S.fore);
  for (const key of ['b', 'disc', 's0', 'h']) near(`wrist group ${k + 1} ${key}`, w[key], g[key]);
  const pts = G.findByLength(cands[k], er.center, wr.direction, S.fore);
  near(`wrist group ${k + 1} class points`, pts, g.candidates.map((c) => c.point));
  near(`wrist group ${k + 1} to the true wrist`, pts.map((x) => norm(sub(x, PT.wrist))), g.candidates.map((c) => c.to_true_wrist));
});
const allS = [...arm.elbows.map((e) => e.s), ...arm.poses.map((p) => p.wristS)];
same('every root is in front of the camera', allS.every((s) => s > 0), D.all_in_front);
near('range of the roots', [Math.min(...allS), Math.max(...allS)], D.s_range);

// ---- statement h: the second camera, and its way round the person ----
const seen = (position) => {
  const Q = G.makeCamera(position, S.target, S.focal_px, S.width, S.height);
  const e = cands.map((c) => G.project(Q, c));
  return { Q, e, gap: norm(sub(e[1], e[0])) };
};
const second = seen(D.second_camera.position);
near('second camera P', second.Q, D.second_camera.P);
near('second camera elbow pixels', second.e, D.second_camera.elbow, 1e-7);
near('second camera gap', second.gap, D.second_camera.elbow_gap_px, 1e-7);
near('second camera shoulder', G.project(second.Q, PT.shoulder), D.second_camera.shoulder, 1e-7);
near('second camera pushed point', G.project(second.Q, pushed), D.second_camera.pushed, 1e-7);
near('second camera wrists', arm.elbows.map((e) => e.wrists.map((w) => G.project(second.Q, w.point))), D.second_camera.wrist, 1e-7);
for (const o of D.orbit) {
  near(`orbit ${o.phi} position`, G.orbitPosition(o.phi), o.position);
  const got = seen(G.orbitPosition(o.phi));
  near(`orbit ${o.phi} elbow pixels`, got.e, o.elbow, 1e-7);
  near(`orbit ${o.phi} gap`, got.gap, o.elbow_gap_px, 1e-7);
}
near('orbit 0 = the front camera: no gap', seen(G.orbitPosition(0)).gap, 0, 1e-7);
near('orbit 90 = the second camera', G.orbitPosition(90), D.second_camera.position);
let best = [0, 0], firstOver = null;
for (let i = 0; i <= 900; i++) {
  const g = seen(G.orbitPosition(i / 10)).gap;
  if (g > best[1]) best = [i / 10, g];
  if (firstOver === null && g > 5) firstOver = i / 10;
}
near('orbit: largest gap', best, [D.orbit_summary.max_phi_deg, D.orbit_summary.max_gap_px], 1e-6);
same('orbit: first angle with more than 5 px', firstOver, D.orbit_summary.first_over_5px_deg);

// ---- statements f and l: which way the upper arm points ----
const armCase = (c) => {
  const px = G.project(P, c.elbow), r = G.ray(P, px), w = G.inside(PT.shoulder, r.center, r.direction, S.upper);
  return { px, length: norm(sub(px, D.pixels.shoulder)), atCamera: angleDeg(sr.direction, r.direction),
    toRay: angleDeg(sub(c.elbow, PT.shoulder), r.direction), disc: w.disc, h: w.h, r };
};
for (const c of [...D.sweep, D.special.toward_camera, D.special.tangent, D.special.true]) {
  const got = armCase(c), tag = `arm at ${c.psi_deg.toFixed(2)} deg`;
  near(`${tag} pixel`, got.px, c.pixel, 1e-7);
  near(`${tag} length on the screen`, got.length, c.length_px, 1e-7);
  near(`${tag} angle at the camera`, got.atCamera, c.angle_at_camera_deg, 1e-5);   // acos near 0 loses digits
  near(`${tag} disc`, got.disc, c.disc, 1e-9);
  near(`${tag} gap`, 2 * Math.sqrt(Math.max(got.disc, 0)), c.gap, 1e-6);
  near(`${tag} length kept`, norm(sub(c.elbow, PT.shoulder)), S.upper);
}
const toward = armCase(D.special.toward_camera), tangent = armCase(D.special.tangent);
near('arm pointing at the camera: length 0 on the screen', toward.length, 0, 1e-7);
near('arm pointing at the camera: gap 2a', 2 * Math.sqrt(toward.disc), 2 * S.upper, 1e-9);
near('arm pointing at the camera: candidates at |CS| -+ a', G.distancesCareful(PT.shoulder, toward.r.center, toward.r.direction, S.upper),
  [D.elbow_ray.camera_to_shoulder - S.upper, D.elbow_ray.camera_to_shoulder + S.upper], 1e-7);
near('ray touching the sphere: arm at 90 deg to the ray', tangent.toRay, 90, 1e-5);
near('ray touching the sphere: h = a', tangent.h, S.upper, 1e-9);
same('ray touching the sphere: one point', G.distancesCareful(PT.shoulder, tangent.r.center, tangent.r.direction, S.upper).length, 1);
same('the longest on the screen is the tangent pose', Math.abs(D.special.longest_on_screen.psi_deg - D.special.psi_tangent_deg) < 0.05, true);
same('every swept pose is shorter on the screen than the tangent one', D.sweep.every((c) => c.length_px < D.special.tangent.length_px + 1e-9), true);
same('gap largest when the arm points at or away from the camera', D.sweep.every((c) => c.gap <= D.sweep[0].gap + 1e-12), true);

// ---- the elbow pixel moved away from the shoulder's pixel ----
const shiftCase = (delta) => {
  const px = add(D.pixels.elbow, mul(D.pixel_shift.direction, delta)), r = G.ray(P, px);
  return { px, w: G.inside(PT.shoulder, r.center, r.direction, S.upper), s: G.distancesCareful(PT.shoulder, r.center, r.direction, S.upper) };
};
near('direction away from the shoulder pixel', unit(sub(D.pixels.elbow, D.pixels.shoulder)), D.pixel_shift.direction);
for (const c of D.pixel_shift.cases) {
  const got = shiftCase(c.shift_px);
  near(`shift ${c.shift_px} px: h`, got.w.h, c.h);
  same(`shift ${c.shift_px} px: count`, got.s.length, c.count);
  near(`shift ${c.shift_px} px: distances`, got.s, c.s, 1e-7);
  if (c.gap !== null) near(`shift ${c.shift_px} px: gap`, got.s[1] - got.s[0], c.gap, 1e-7);
}
let lo = 0, hi = 3;
for (let i = 0; i < 60; i++) { const mid = (lo + hi) / 2; if (shiftCase(mid).w.disc > 0) lo = mid; else hi = mid; }
near('shift at which the ray leaves the sphere', hi, D.pixel_shift.limit_px, 1e-6);

// ---- tiny cases of section 6 ----
for (const [name, c] of Object.entries(D.cases)) {
  const careful = G.findByLengthCareful(c.start, c.center, c.direction, c.length);
  same(`case ${name}: careful count`, careful.length, c.careful.count);
  near(`case ${name}: careful points`, careful, c.careful.points);
  if (!name.startsWith('touch_')) {             // away from a touch the port of the class function gives the same points
    const cls = G.findByLength(c.start, c.center, c.direction, c.length);
    near(`case ${name}: class points`, cls, c.class.points);
  }
  near(`case ${name}: b and disc`, [G.inside(c.start, c.center, c.direction, c.length).b, G.inside(c.start, c.center, c.direction, c.length).disc], [c.b, c.disc], 1e-12);
}
same('behind_one: the class function keeps the root behind the camera', D.cases.behind_one.class.s[0] < 0, true);
same('touch cases of the class function: 2 equal points, no point, 2 points a hair apart',
  [D.cases.touch_equal.class.count, D.cases.touch_equal.class.apart, D.cases.touch_negative.class.count, D.cases.touch_positive.class.count,
    D.cases.touch_positive.class.apart < 1e-6], [2, 0, 0, 2, true]);

// ---- the simplified side view (sections 1 to 4) ----
const L = D.planar, origin = [0, 0, 0], sh2 = [L.shoulder_z, 0, 0];
near('tangent mark', G.tangentMark(L.shoulder_z, L.upper, L.focal_px), L.tangent_mark);
near('mark with the class distance to the ray', G.tangentMark(L.shoulder_z, D.elbow_ray.h, L.focal_px), L.class_like_mark);
const planarState = (st) => {
  const d = G.markDirection(st.elbow_mark, L.focal_px), w = G.inside(sh2, origin, d, L.upper);
  const tag = `planar elbow mark ${st.elbow_mark.toFixed(2)}${'wrist_mark' in st ? ', wrist mark ' + st.wrist_mark : ''}`;
  near(`${tag}: h, s0`, [w.h, w.s0], [st.h, st.s0]);
  const es = G.distancesCareful(sh2, origin, d, L.upper);
  near(`${tag}: elbow distances`, es, st.elbow_s);
  near(`${tag}: elbow points`, es.map((s) => mul(d, s).slice(0, 2)), st.elbows);
  near(`${tag}: mark of each elbow`, es.map((s) => G.markOf(d[0] * s, d[1] * s, L.focal_px)), es.map(() => st.elbow_mark), 1e-7);
  if (st.gap !== null) near(`${tag}: gap`, es.length === 2 ? es[1] - es[0] : 0, st.gap);
  near(`${tag}: upper arm to ray`, es.map((s) => angleDeg(sub(mul(d, s), sh2), d)), st.arm_to_ray_deg, 1e-5);
  if ('wrist_mark' in st) {
    const a2 = G.armPoses(origin, sh2, d, G.markDirection(st.wrist_mark, L.focal_px), L.upper, L.fore);
    near(`${tag}: wrist distances`, a2.elbows.map((e) => e.wrists.map((x) => x.s)), st.wrist_s);
    same(`${tag}: number of poses`, a2.poses.length, st.poses);
  }
};
[L.through_shoulder, L.tangent, L.class_like, L.miss, L.circle_default_state, L.arm_default_state, ...L.states].forEach(planarState);
same('planar: ray through the shoulder gives 2a', Math.abs(L.through_shoulder.gap - 2 * L.upper) < 1e-12, true);
near('planar: the class-like mark gives the class gap', L.class_like.gap, D.gap, 1e-9);
same('planar: a touch gives one elbow', L.tangent.elbow_s.length, 1);
same('planar: default arm has four poses', L.arm_default_state.poses, 4);
// the wrist marks at which poses drop out of the default arm (the text of section 4 and question 2 name them)
const posesAt = (wristMark) => G.armPoses(origin, sh2, G.markDirection(L.arm_default.elbow_mark, L.focal_px), G.markDirection(wristMark, L.focal_px), L.upper, L.fore).poses.length;
same('planar: poses just below and above the two limits', [-0.5, 0.5].flatMap((d) => L.arm_default_limits.map((m) => posesAt(m + d))), [4, 2, 2, 0]);
same('planar: poses at the whole marks the slider can reach', [Math.floor(L.arm_default_limits[0]), Math.ceil(L.arm_default_limits[0]), Math.floor(L.arm_default_limits[1]), Math.ceil(L.arm_default_limits[1])].map(posesAt), [4, 2, 2, 0]);
// every state the two sliders of section 4 can reach (whole pixels, 241 x 421 pairs): the text says that the figure
// shows four poses, two or none. Three or one would need a wrist ray that touches a small circle exactly.
const reached = {};
for (let e = L.elbow_mark_range[0]; e <= L.elbow_mark_range[1]; e++) {
  for (let w = L.wrist_mark_range[0]; w <= L.wrist_mark_range[1]; w++) {
    const n = G.armPoses(origin, sh2, G.markDirection(e, L.focal_px), G.markDirection(w, L.focal_px), L.upper, L.fore).poses.length;
    reached[n] = (reached[n] || 0) + 1;
  }
}
same('planar: pose counts over every pair of whole marks', Object.keys(reached).sort().join(','), '0,2,4');
same('planar: number of pairs of whole marks', Object.values(reached).reduce((a, b) => a + b, 0), 241 * 421);
// the class example laid flat into one plane (section 4, "이 그림이 단순하게 한 것"): the same six distances as in 3D
const U = D.unfolded, rad = Math.PI / 180;
const flat = G.armPoses(origin, [U.camera_to_shoulder, 0, 0], [Math.cos(U.angle_shoulder_elbow_deg * rad), Math.sin(U.angle_shoulder_elbow_deg * rad), 0],
  [Math.cos((U.angle_shoulder_elbow_deg + U.angle_elbow_wrist_deg) * rad), Math.sin((U.angle_shoulder_elbow_deg + U.angle_elbow_wrist_deg) * rad), 0], S.upper, S.fore);
near('flat drawing with the class angles: elbow distances', flat.elbows.map((e) => e.s), D.elbow_candidates.map((c) => c.s), 1e-9);
near('flat drawing with the class angles: wrist distances', flat.poses.map((p) => p.wristS), D.poses.map((p) => p.wrist_s), 1e-9);
near('angles of the flat drawing', [angleDeg(sr.direction, er.direction), angleDeg(er.direction, wr.direction)], [U.angle_shoulder_elbow_deg, U.angle_elbow_wrist_deg], 1e-6);
// numbers quoted in the text of sections 5, 7 and 8
near('size ratio of the two elbow places', cands[1] && D.elbow_candidates[1].s / D.elbow_candidates[0].s, D.size_ratio, 1e-12);
near('shoulder depth limit a / sin(gamma)', S.upper / Math.sin(D.elbow_ray.angle_at_camera_deg * rad), D.elbow_ray.shoulder_depth_limit, 1e-9);
near('heading of the elbow ray seen from above', Math.atan2(Math.abs(er.direction[1]), Math.abs(er.direction[0])) / rad, D.elbow_ray.heading_deg, 1e-9);
same('printed lines equal slide 80 and the manuscript (null = file not present when the data was made)', [D.output.same_as.slide, D.output.same_as.manuscript].every((v) => v !== false), true);

// ---- the viewpoints of the 3D sketch ----
const target = [0.05, -0.25, 1.6];
const fromFront = G.viewFromEye(S.camera, target);
const axes = G.viewAxes(fromFront.az, fromFront.el);
near('view axes = look_at axes', [axes.right, axes.down, axes.forward],
  [0, 1, 2].map((j) => G.lookAt(S.camera, target).map((row) => row[j])));
near('view eye = the front camera', add(target, mul(axes.out, fromFront.dist)), S.camera);
const vp = (view, X) => G.viewProject(view, target, X, 1000).slice(0, 2);
near('from the front camera the elbow candidates fall on one point', vp(fromFront, cands[0]), vp(fromFront, cands[1]), 1e-6);
near('from the front camera the four wrists fall on one point', arm.poses.map((p) => vp(fromFront, p.wrist)), arm.poses.map(() => vp(fromFront, PT.wrist)), 1e-6);
const fromSecond = G.viewFromEye(D.second_camera.position, target);
same('from the second camera the elbow candidates are apart', norm(sub(vp(fromSecond, cands[0]), vp(fromSecond, cands[1]))) > 10, true);
const top = G.viewAxes(90, 90);
near('top view: looking straight down, the front camera to the left', [top.forward, top.right], [[0, 0, -1], [-1, 0, 0]], 1e-12);

console.log(`${passed} checks passed, ${failed} failed`);
if (failed) process.exit(1);
console.log('ALL CHECKS PASSED');
