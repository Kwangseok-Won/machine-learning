// Every state the two sliders of section 4 can reach: elbow mark 0..240, wrist mark 0..420, whole pixels
// (the handles round to whole pixels too). Counts the poses with the page's own function G.armPoses.
// The text of section 4 says that the figure shows four poses, two or none: three or one would need a wrist ray
// that touches a small circle exactly.
// usage: node check/all_pairs.js [depth folder]      last line "OK: ..." and exit code 0
'use strict';
const fs = require('fs');
const path = require('path');
const depth = path.resolve(process.argv[2] || path.join(__dirname, '..'));
const G = require(path.join(depth, 'page.js'));
const D = JSON.parse(fs.readFileSync(path.join(depth, 'data.json'), 'utf8'));
const L = D.planar;
const origin = [0, 0, 0], shoulder = [L.shoulder_z, 0, 0];
const counts = {}, elbowCounts = {}, odd = [];
let nearest = { margin: Infinity };
const [e0, e1] = L.elbow_mark_range, [w0, w1] = L.wrist_mark_range;
for (let e = e0; e <= e1; e++) {
  const dE = G.markDirection(e, L.focal_px);
  const inE = G.inside(shoulder, origin, dE, L.upper);
  const nE = G.distancesCareful(shoulder, origin, dE, L.upper).length;
  elbowCounts[nE] = (elbowCounts[nE] || 0) + 1;
  if (Math.abs(inE.disc) < nearest.margin) nearest = { margin: Math.abs(inE.disc), what: 'elbow ray and big circle', e };
  for (let w = w0; w <= w1; w++) {
    const dW = G.markDirection(w, L.focal_px);
    const arm = G.armPoses(origin, shoulder, dE, dW, L.upper, L.fore);
    const n = arm.poses.length;
    counts[n] = (counts[n] || 0) + 1;
    if (n % 2) odd.push([e, w, n]);
    for (const el of arm.elbows) {
      const q = G.inside(el.point, origin, dW, L.fore);
      if (Math.abs(q.disc) < nearest.margin) nearest = { margin: Math.abs(q.disc), what: 'wrist ray and small circle ' + el.index, e, w };
      // a root at or behind the camera would drop a pose without a touch
      if (q.disc > 0 && -q.b - Math.sqrt(q.disc) <= 0) odd.push([e, w, 'root behind the camera']);
    }
  }
}
console.log('ranges: elbow mark', e0, 'to', e1, ', wrist mark', w0, 'to', w1, ', pairs', (e1 - e0 + 1) * (w1 - w0 + 1));
console.log('elbow candidates per elbow mark:', JSON.stringify(elbowCounts));
console.log('poses per pair:', JSON.stringify(counts));
console.log('odd or irregular states:', odd.length, JSON.stringify(odd.slice(0, 10)));
console.log('smallest |discriminant| met:', nearest.margin.toExponential(3), JSON.stringify(nearest), '(the careful version calls |discriminant| <= 1e-12 a touch)');
const ok = odd.length === 0 && Object.keys(counts).every((k) => ['0', '2', '4'].includes(k));
console.log(ok ? 'OK: every reachable state shows 4, 2 or 0 poses' : 'FAILED');
process.exit(ok ? 0 : 1);
