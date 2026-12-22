// The page's own computation (page.js, part 1) must give the numbers of data.json, which gen_data.py made by
// running the committed class code; and dwa.html must hold what build.py promised.
// usage: node test_dwa.js        (run build.py first; last line: ALL CHECKS PASSED)
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const G = require('./page.js');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'data.json'), 'utf8'));
const HTML = fs.readFileSync(path.join(__dirname, 'dwa.html'), 'utf8');

let passed = 0, failed = 0;
const worst = {};
function near(label, got, want, tol = 1e-12) {
  const g = [got].flat(4), w = [want].flat(4);
  let ok = g.length === w.length, d = 0;
  if (ok) for (let i = 0; i < g.length; i++) {
    if (w[i] === null || g[i] === null) { ok = ok && w[i] === g[i]; continue; }
    const e = Math.abs(g[i] - w[i]);
    if (!(e <= tol)) ok = false;
    if (Number.isFinite(e)) d = Math.max(d, e);
  }
  const key = label.replace(/ \d+.*$/, '');
  worst[key] = Math.max(worst[key] || 0, d);
  if (ok) passed++; else { failed++; console.log(`FAIL ${label}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)} (tol ${tol})`); }
}
function same(label, got, want) {
  if (JSON.stringify(got) === JSON.stringify(want)) passed++;
  else { failed++; console.log(`FAIL ${label}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`); }
}
function truth(label, ok) { if (ok) passed++; else { failed++; console.log(`FAIL ${label}`); } }

const P = D.params, S = D.scene, GOAL = S.goal, PTS = S.points;
const reasonsOf = (res) => res.cands.map((c) => ({ kept: 'K', too_fast: 'T', contact: 'C' })[c.reason]).join('');

// ---- the helpers that copy numpy and Python ----
same('pyRound halves to even', [G.pyRound(2.5), G.pyRound(3.5), G.pyRound(-2.5), G.pyRound(15.000000000000002), G.pyRound(14.999999999999998)], [2, 4, -2, 15, 15]);
same('pyMod sign of the divisor', [G.pyMod(-1, 3), G.pyMod(1, -3), G.pyMod(4, 3)], [2, -2, 1]);
same('linspace = the grid of deck page 81 (v)', G.linspace(0.4 - 0.1, 0.5, 7), D.p81.grid_v);
near('pillar points from G.pillar = the class points', G.pillar(S.pillar_c[0], S.pillar_c[1], S.pillar_r, S.pillar_n), PTS, 4e-16);
same('loop constants of b10 = the page loop', [D.loop.dt, D.loop.call_every, D.loop.goal_tol], [0.01, 10, 0.1]);

// ---- the windows of section 2 ----
for (const [key, wdw] of Object.entries(D.windows)) {
  const g = G.window(wdw.now[0], wdw.now[1], P);
  near(`window ${key}`, [g.v, g.w], [wdw.v, wdw.w], 0);
}
// the grey grid of b09: how many of its speeds lie in deck page 81's window
const w81 = G.window(S.v, S.w, P);
let inside = 0;
for (const v of D.grey.v) for (const w of D.grey.w) if (v >= w81.v[0] && v <= w81.v[1] && w >= w81.w[0] && w <= w81.w[1]) inside++;
same('grey speeds inside the window', [D.grey.v.length * D.grey.w.length, inside], [D.grey.n, D.grey.inside]);

// ---- deck page 81: every candidate, every number the class function computes ----
const r81 = G.dwa(S.pose, S.v, S.w, GOAL, PTS, P);
same('p81 grid v', r81.gv, D.p81.grid_v);
same('p81 grid w', r81.gw, D.p81.grid_w);
same('p81 reasons', reasonsOf(r81), D.p81.reasons);
for (const c of D.p81.cand) {
  const j = r81.cands[c.i];
  same(`p81 cand ${c.i} index`, [j.i, j.iw, j.jv, j.reason, j.dStep, j.dPoint], [c.i, c.iw, c.jv, c.reason, c.d_step, c.d_point]);
  near(`p81 cand ${c.i} v w`, [j.v, j.w], [c.v, c.w], 0);
  near(`p81 cand ${c.i} trajectory`, j.traj, c.traj, 1e-9);
  near(`p81 cand ${c.i} clearance`, [j.d, j.vAllow, j.stop], [c.d, c.v_allow, c.stop]);
  near(`p81 cand ${c.i} end`, [j.end, j.endDist], [c.end, c.end_dist]);
  near(`p81 cand ${c.i} terms`, [j.tGoal, j.tClear, j.tSpeed, j.raw], [c.t_goal, c.t_clear, c.t_speed, c.raw]);
}
same('p81 choice', [r81.best, r81.runner, r81.rank.slice(0, 5)], [D.p81.best, D.p81.runner, D.p81.rank]);
near('p81 command and gap', [r81.cmd, r81.gap], [D.p81.cmd, D.p81.gap]);
same('p81 counts', [r81.nDropped, r81.nContact, r81.nTooFast, r81.nKept], [D.p81.n_dropped, D.p81.n_contact, D.p81.n_too_fast, D.p81.n_kept]);
same('p81 per row of v', r81.perV, D.p81.per_v);

// ---- section 4 and 5: the variants (87쪽, a 3 s horizon) ----
const PILLAR_DN = G.pillar(S.pillar_c[0], D.var.pillar_dn.pillar_y, S.pillar_r, S.pillar_n);
const variants = {
  pillar_dn: G.dwa(S.pose, D.var.pillar_dn.v_now, 0, GOAL, PILLAR_DN, P),
  start_v02: G.dwa(S.pose, D.var.start_v02.v_now, 0, GOAL, PTS, P),
  both: G.dwa(S.pose, D.var.both.v_now, 0, GOAL, PILLAR_DN, P),
  horizon3: G.dwa(S.pose, S.v, S.w, GOAL, PTS, P, { horizon: 3.0 }),
};
for (const [key, res] of Object.entries(variants)) {
  const want = D.var[key];
  same(`variant ${key} reasons`, reasonsOf(res), want.reasons);
  same(`variant ${key} counts`, [res.nDropped, res.nContact, res.nTooFast, res.nKept, res.best, res.runner, res.rank.slice(0, 5)],
    [want.n_dropped, want.n_contact, want.n_too_fast, want.n_kept, want.best, want.runner === undefined ? res.runner : want.runner, want.rank.slice(0, 5)]);
  near(`variant ${key} command`, res.cmd, want.cmd);
  if (want.gap !== undefined && want.gap !== null) near(`variant ${key} gap`, res.gap, want.gap);
}
same('horizon 3 s rolls 30 steps', variants.horizon3.steps, D.var.horizon3.steps);

// ---- weights: the sliders of section 5 rescore without rolling again ----
const rw = G.dwa(S.pose, S.v, S.w, GOAL, PTS, P);
G.score(rw, { goal: 0, clear: 0.6, speed: 0.4 }, P);
const fresh = G.dwa(S.pose, S.v, S.w, GOAL, PTS, P, { weights: { goal: 0, clear: 0.6, speed: 0.4 } });
same('rescoring = scoring afresh', [rw.best, rw.rank, rw.gap], [fresh.best, fresh.rank, fresh.gap]);
G.score(rw, P.weights, P);
same('back to the class weights', [rw.best, rw.rank.slice(0, 5)], [D.p81.best, D.p81.rank]);

// ---- section 4: exact arcs in place of the Euler rollout (gen_data.py does the same with the class step) ----
const eulerRollout = G.rollout;
G.rollout = (pose, v, w, horizon, step) => {
  const n = G.pyRound(horizon / step), out = new Array(n);
  let p = pose.slice();
  for (let k = 0; k < n; k++) { p = G.unicycle(p, v, w, step); out[k] = p; }
  return out;
};
const rex = G.dwa(S.pose, S.v, S.w, GOAL, PTS, P);
G.rollout = eulerRollout;
const changed = rex.cands.filter((c) => c.reason !== r81.cands[c.i].reason).map((c) => [c.i, r81.cands[c.i].reason, c.reason]);
same('exact arcs: counts and the changed candidate', [rex.nDropped, rex.nContact, rex.nTooFast, changed], [D.exact.n_dropped, D.exact.n_contact, D.exact.n_too_fast, D.exact.changed]);
near('exact arcs: command', rex.cmd, D.exact.cmd);
const endDiff = rex.cands.map((c) => Math.hypot(c.end[0] - r81.cands[c.i].end[0], c.end[1] - r81.cands[c.i].end[1]));
near('exact arcs: end point differences', [Math.max(...endDiff), endDiff.reduce((a, b) => a + b, 0) / endDiff.length], [D.exact.end_diff_max, D.exact.end_diff_mean], 1e-12);

// ---- section 3: the Euler points of the choice lie on one circle ----
const pick = r81.cands[D.p81.best], E = D.euler;
const onCircle = [[0, 0]].concat(pick.traj.map((p) => [p[0], p[1]])).map((p) => Math.hypot(p[0] - E.centre[0], p[1] - E.centre[1]));
near('Euler points on one circle', onCircle, onCircle.map(() => E.radius), 1e-12);
near('Euler circle radius formula', P.step * pick.v / (2 * Math.sin(Math.abs(pick.w) * P.step / 2)), E.radius, 1e-12);

// ---- section 4: the paper's rule; the touching points that the discard widget draws ----
let dropV = 0;
for (const c of D.p81.cand) {
  if (c.arc40 === null) continue;
  const p = G.arcPoint(c.v, c.w, c.arc40);
  const gap = Math.min(...PTS.map((q) => Math.hypot(p[0] - q[0], p[1] - q[1])));
  near(`arc point ${c.i} touches the pillar at the body radius`, gap, P.body_r, 1e-6);
  if (c.v > Math.sqrt(2 * P.acc_v * c.arc40)) dropV++;
}
same('paper rule: candidates dropped by the v condition', dropV, D.paper.n_dropped_v);
same('paper rule: arcs that never touch', D.p81.cand.filter((c) => c.arc40 === null).map((c) => c.i), D.paper.never);

// ---- section 6: every cycle of the loop, then the whole loop ----
const C1 = D.cycle1, r1 = G.dwa(C1.pose, C1.now[0], C1.now[1], GOAL, PTS, P);
near('second cycle window', [r1.win.v, r1.win.w], [C1.window_v, C1.window_w], 0);
same('second cycle counts', [r1.nDropped, r1.nContact, r1.nTooFast], [C1.n_dropped, C1.n_contact, C1.n_too_fast]);
near('second cycle command', r1.cmd, C1.cmd);
let cycleMiss = 0;
for (const c of D.loop.cycles) {
  const r = G.dwa(c.pose, c.now[0], c.now[1], GOAL, PTS, P);
  const ok = r.best === c.best && r.blocked === c.blocked && r.nDropped === c.n_dropped && r.nContact === c.n_contact
    && r.nTooFast === c.n_too_fast && r.cmd[0] === c.cmd[0] && r.cmd[1] === c.cmd[1]
    && r.win.v[0] === c.window_v[0] && r.win.v[1] === c.window_v[1] && r.win.w[0] === c.window_w[0] && r.win.w[1] === c.window_w[1];
  if (!ok) cycleMiss++;
}
same(`all ${D.loop.n_calls} cycles at their stored pose and velocity`, cycleMiss, 0);
const L = G.runLoop(P, S, PTS);
same('loop: number of calls', L.cycles.length, D.loop.n_calls);
near('loop: stop time', L.stopT, D.loop.stop_t, 1e-12);
near('loop: final pose', L.pose, D.loop.final_pose, 1e-9);
near('loop: closest gap and its time', [L.gapMin, L.gapT], [D.loop.gap_min, D.loop.gap_t], 1e-9);
near('loop: path', L.path, D.loop.path, 1e-6);
same('loop: commands of every cycle', L.cycles.map((c) => c.best), D.loop.cycles.map((c) => c.best));
same('loop: drops per cycle', L.cycles.map((c) => c.nContact + c.nTooFast), D.loop.drops);

// ---- dwa.html: what build.py promised ----
truth('page is built (no marks left)', !/\{\{/.test(HTML.replace(/<script\b[\s\S]*?<\/script>/g, '')));
const ids = [...HTML.matchAll(/<h2 id="([^"]+)"/g)].map((m) => m[1]);
same('sections in order', ids, ['glance', 'window', 'rollout', 'discard', 'score', 'loop', 'fixes', 'check', 'more']);
same('widgets', [...HTML.matchAll(/<figure class="widget" data-fig="([^"]+)"/g)].map((m) => m[1]), ['window', 'rollout', 'discard', 'score', 'loop']);
truth('one 3D view with a fallback paragraph', /<div class="fig3d" data-fig="score3d">\s*<p class="fig3d-fallback">[^<]{20,}<\/p>/.test(HTML));
const map = JSON.parse(HTML.match(/<script type="importmap">([\s\S]*?)<\/script>/)[1]).imports;
same('import map pins the kit versions', [map.react, map['@react-three/fiber'], map.three],
  ['https://cdn.jsdelivr.net/npm/react@19.3.1/+esm', 'https://cdn.jsdelivr.net/npm/@react-three/fiber@9.8.2/+esm', 'https://cdn.jsdelivr.net/npm/three@0.182.0/+esm']);
const embedded = JSON.parse(HTML.match(/<script type="application\/json" id="dwa-data">([\s\S]*?)<\/script>/)[1]);
same('embedded data: params, scene, windows', [embedded.params, embedded.scene, embedded.windows], [D.params, D.scene, D.windows]);
same('embedded data: arc lengths', embedded.arc40, D.p81.cand.map((c) => c.arc40));
same('embedded data: loop cycles', embedded.loop.cycles, D.loop.cycles);
for (const m of HTML.matchAll(/<input[^>]*\bid="([^"]+)"/g)) {
  truth(`input ${m[1]} has a label and an output`, HTML.includes(`<label for="${m[1]}"`) && HTML.includes(`id="${m[1]}-out"`));
}
// the tables build.py writes must equal what page.js writes there (its own fx, sg, pairOf, taken from its source)
const SRC = fs.readFileSync(path.join(__dirname, 'page.js'), 'utf8');
const grab = (name) => SRC.match(new RegExp(`const ${name} = [^\\n]*;`))[0];
const fmt = new Function(`${grab('MINUS')}\n${grab('fx')}\n${grab('sg')}\n${grab('pairOf')}\nreturn { fx, sg, pairOf };`)();
const cellText = (row) => [...row.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map((m) => m[1]);
const rankRows = [...HTML.match(/<tbody data-role="rank">([\s\S]*?)<\/tbody>/)[1].matchAll(/<tr[^>]*>([\s\S]*?)<\/tr>/g)].map((m) => cellText(m[1]));
const first = r81.cands[r81.best].raw;
same('rank table = page.js rows', rankRows, r81.rank.slice(0, 5).map((i, k) => {
  const c = r81.cands[i];
  return [String(k + 1), fmt.pairOf(c.v, c.w), fmt.sg(c.tGoal, 3), fmt.sg(c.tClear, 3), fmt.sg(c.tSpeed, 3), fmt.fx(c.raw, 5), fmt.fx(first - c.raw, 5)];
}));
const vRows = [...HTML.match(/<tbody data-role="rows">([\s\S]*?)<\/tbody>/)[1].matchAll(/<tr>([\s\S]*?)<\/tr>/g)].map((m) => cellText(m[1]));
same('rows table = page.js rows', vRows, r81.perV.slice().reverse().map((r) => [fmt.fx(r.v, 3), String(r.kept), String(r.too_fast), String(r.contact)]));
const gridShapes = [...HTML.matchAll(/<td class="s s-([KTC])">/g)].map((m) => m[1]).join('');
const byRows = [];
for (let jv = r81.gv.length - 1; jv >= 0; jv--) for (let iw = 0; iw < r81.gw.length; iw++) byRows.push(reasonsOf(r81)[iw * r81.gv.length + jv]);
same('judgement table = the reasons of every candidate', gridShapes, byRows.join(''));
same('candidate pairs as the page writes them', [fmt.pairOf(0.4, -0.30000000000000004), fmt.pairOf(0.5, 0), fmt.pairOf(0.4, 0.30000000000000004)],
  ['(0.400, −0.300)', '(0.500, 0.000)', '(0.400, +0.300)']);
truth('the page text names the choice as the class code does', HTML.includes(`고른 명령 ${fmt.pairOf(D.p81.cmd[0], D.p81.cmd[1])}`));
// both scripts parse
for (const f of ['page.js', 'score3d.js']) {
  try { execFileSync(process.execPath, ['--check', path.join(__dirname, f)], { stdio: 'pipe' }); passed++; } catch (e) { failed++; console.log(`FAIL ${f} does not parse: ${e.stderr}`); }
}

console.log('largest differences: ' + Object.entries(worst).filter(([, v]) => v > 0).map(([k, v]) => `${k} ${v.toExponential(1)}`).join(', '));
console.log(`${passed} passed, ${failed} failed`);
if (failed) { console.log('SOME CHECKS FAILED'); process.exit(1); }
console.log('ALL CHECKS PASSED');
