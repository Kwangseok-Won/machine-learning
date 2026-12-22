// Node check of the data behind the chapter 13 views (robotics/ch13/figures/data, written by gen_figures.py):
// shapes, ranges and decoding, the numbers the class scripts printed in the same run, and independent
// recomputations (joint-space grid, BFS, potential, distance field, inflation distance, arm kinematics).
// usage: node test_fig3d.js        last line: ALL CHECKS PASSED
'use strict';
const fs = require('fs');
const path = require('path');

const DATA = path.resolve(__dirname, '../robotics/ch13/figures/data');
const IMG = path.resolve(__dirname, '../robotics/ch13/figures/img');
const VIEWS = ['cspace', 'bfs', 'potential', 'potcut', 'navfn', 'inflate', 'arm3', 'sampling', 'smooth', 'armpot', 'cspace3'];
const DEG = Math.PI / 180;
let checks = 0;
let failures = 0;

function ok(cond, msg) {
  checks++;
  if (!cond) { failures++; console.log(`FAIL ${msg}`); }
}
const near = (a, b, tol, msg) => ok(Math.abs(a - b) <= tol, `${msg}: ${a} vs ${b} (tol ${tol})`);
const load = (v) => JSON.parse(fs.readFileSync(path.join(DATA, `${v}.json`), 'utf8'));
const bytes = (b64) => Buffer.from(b64, 'base64');
function bits(b64, n) {
  const by = bytes(b64);
  ok(by.length === Math.ceil(n / 8), `bit field length ${by.length} for ${n}`);
  const out = new Uint8Array(n);
  for (let k = 0; k < n; k++) out[k] = (by[k >> 3] >> (7 - (k & 7))) & 1;
  return out;
}
function u16(b64, n) {
  const by = bytes(b64);
  ok(by.length === 2 * n, `uint16 field length ${by.length} for ${n}`);
  const out = new Uint16Array(n);
  for (let i = 0; i < n; i++) out[i] = by.readUInt16LE(2 * i);
  return out;
}
function printed(d, file, re) {
  const line = (d.printed[file] || []).find((l) => re.test(l));
  ok(Boolean(line), `${d.view}: ${file} printed no line ${re}`);
  return line ? line.match(re) : [];
}
const clamp = (v, lo, hi) => Math.min(Math.max(v, lo), hi);
function segDist(ax, ay, bx, by, px, py) {  // arm_cspace.segment_distance for one point
  const abx = bx - ax;
  const aby = by - ay;
  const apx = px - ax;
  const apy = py - ay;
  const t = clamp((apx * abx + apy * aby) / Math.max(abx * abx + aby * aby, 1e-12), 0, 1);
  return Math.hypot(apx - t * abx, apy - t * aby);
}
const sum = (a) => a.reduce((s, v) => s + v, 0);
const section = (name) => console.log(`-- ${name}`);

// ---------------------------------------------------------------- common fields and sizes
section('files');
const all = {};
for (const v of VIEWS) {
  const file = path.join(DATA, `${v}.json`);
  const size = fs.statSync(file).size;
  ok(size < 300 * 1024, `${v}.json is ${size} bytes`);
  const d = load(v);
  all[v] = d;
  ok(d.view === v && ['path', 'path2'].includes(d.deck) && d.deck_pages.length > 0, `${v}: view, deck, pages`);
  for (const key of ['session', 'class_files', 'labels', 'title', 'caption', 'alt', 'printed', 'generator']) {
    ok(d[key] !== undefined && d[key] !== '', `${v}: field ${key}`);
  }
  ok(!/[—–!]/.test(d.caption + d.title + d.alt), `${v}: caption has no dash or exclamation mark`);
  ok(d.class_files.every((f) => /^[a-z0-9_]+\.py$/.test(f)), `${v}: class files by their English names ${d.class_files.join(' ')}`);
  // '교안 N쪽' means the deck path2 on the page, so a view of the deck path has to write '4일차 교안 N쪽'
  if (d.deck === 'path') ok(!/(?<!4일차 )교안 \d/.test(d.caption + ((d.fkpath || {}).caption || '')), `${v}: the caption names the deck path at its pages`);
  const png = fs.readFileSync(path.join(IMG, `${v}.png`));
  ok(png.readUInt32BE(0) === 0x89504e47 && png.length < 300 * 1024, `${v}.png is a PNG under 300 KB`);
  console.log(`${v}: json ${(size / 1024).toFixed(1)} KB, png ${(png.length / 1024).toFixed(1)} KB ${png.readUInt32BE(16)}x${png.readUInt32BE(20)}`);
}
for (const extra of ['fkpath']) {  // plane pictures of views that share another view's data
  const png = fs.readFileSync(path.join(IMG, `${extra}.png`));
  ok(png.readUInt32BE(0) === 0x89504e47 && png.length < 300 * 1024, `${extra}.png is a PNG under 300 KB`);
}

// ---------------------------------------------------------------- cspace (16th session)
section('cspace');
{
  const d = all.cspace;
  const n = d.grid.n;
  ok(n === 361 && d.grid.start_deg === -180 && d.grid.step_deg === 1, 'grid layout');
  const g = bits(d.grid.bits, n * n);
  const m = printed(d, 'b03_cspace_arm.py', /관절 공간 (\d+)칸 중 ([\d.]+)%가 장애물/);
  ok(Number(m[1]) === n * n, `cells ${n * n} vs printed ${m[1]}`);
  near(Math.round((sum(g) / (n * n)) * 1000) / 10, Number(m[2]), 1e-9, 'blocked percent');
  let seam = 0;
  for (let i = 0; i < n; i++) seam += (g[i] !== g[(n - 1) * n + i]) + (g[i * n] !== g[i * n + n - 1]);
  ok(seam === 0 && d.grid.seam_q1_equal && d.grid.seam_q2_equal, `seams differ in ${seam} cells`);

  const { L1, L2, link_radius: lr, obstacles } = d.arm;
  const clearance = (q1, q2) => {  // arm_cspace.clearance, rewritten
    const ex = L1 * Math.cos(q1);
    const ey = L1 * Math.sin(q1);
    const tx = ex + L2 * Math.cos(q1 + q2);
    const ty = ey + L2 * Math.sin(q1 + q2);
    let best = Infinity;
    for (const [x, y, r] of obstacles) best = Math.min(best, Math.min(segDist(0, 0, ex, ey, x, y), segDist(ex, ey, tx, ty, x, y)) - r - lr);
    return best;
  };
  let differ = 0;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) differ += (clearance((i - 180) * DEG, (j - 180) * DEG) < 0) !== (g[i * n + j] === 1);
  ok(differ === 0, `joint-space grid recomputed in JS: ${differ} cells differ`);
  console.log(`grid: ${sum(g)} of ${n * n} blocked, recomputation differs in ${differ}`);

  for (const p of d.poses) {
    const line = d.printed['b03_cspace_arm.py'].find((l) => l.startsWith(`자세 ${p.name} `)) || '';
    if (p.hit) ok(/부딪힘$/.test(line), `pose ${p.name}: printed ${line}`);
    else near(Number((line.match(/여유 ([\d.]+)m/) || [])[1]), Math.round(p.clearance * 1000) / 1000, 1e-9, `pose ${p.name} clearance`);
    near(clearance(p.q[0] * DEG, p.q[1] * DEG), p.clearance, 1e-4, `pose ${p.name} recomputed`);
    ok(g[(p.q[0] + 180) * n + p.q[1] + 180] === (p.hit ? 1 : 0), `pose ${p.name} on the grid`);
  }

  const s = d.straight;
  const A = d.poses.find((p) => p.name === s.from).q;
  const B = d.poses.find((p) => p.name === s.to).q;
  const len = Math.hypot((B[0] - A[0]) * DEG, (B[1] - A[1]) * DEG);
  near(len, s.length_rad, 5e-4, 'straight length');
  const count = Math.ceil(len / s.spacing_rad) + 1;
  ok(count === s.count && s.points.length === count && s.hit.length === count, `straight count ${count}`);
  ok(sum(s.hit) === s.hits && s.collides === s.hits > 0, 'straight hits');
  let off = 0;
  let hitDiffer = 0;
  s.points.forEach((q, k) => {
    const f = k / (count - 1);
    off = Math.max(off, Math.abs(q[0] - (A[0] + f * (B[0] - A[0]))), Math.abs(q[1] - (A[1] + f * (B[1] - A[1]))));
    hitDiffer += (clearance(q[0] * DEG, q[1] * DEG) < 0) !== (s.hit[k] === 1);
  });
  ok(off < 1e-3 && hitDiffer === 0, `straight points: max offset ${off}, hit flags differ ${hitDiffer}`);
  const sb = printed(d, 'b11_prm_rrt.py', /곧게 이으면 부딪히는가\? (True|False), 곧은 거리 ([\d.]+)rad/);
  ok((sb[1] === 'True') === s.collides && Number(sb[2]) === s.length_rad, 'straight vs printed');

  const prm = d.prm;
  const pm = printed(d, 'b11_prm_rrt.py', /PRM : 점 (\d+)개, 간선 (\d+)개, 경로 ([\d.]+)rad/);
  ok(prm.n_points === Number(pm[1]) && prm.points.length === prm.n_points, 'PRM points');
  ok(prm.n_edges === Number(pm[2]) && prm.edges.length === 2 * prm.n_edges, 'PRM edges');
  ok(prm.edges.every((v) => Number.isInteger(v) && v >= 0 && v < prm.n_points), 'PRM edge indices');
  let plen = 0;
  for (let k = 1; k < prm.path.length; k++) plen += Math.hypot((prm.path[k][0] - prm.path[k - 1][0]) * DEG, (prm.path[k][1] - prm.path[k - 1][1]) * DEG);
  near(plen, Number(pm[3]), 2e-3, 'PRM path length recomputed');
  ok(prm.length_rad === Number(pm[3]), 'PRM length vs printed');
  const idx = prm.path.map((q) => prm.points.findIndex((p) => Math.abs(p[0] - q[0]) < 6e-3 && Math.abs(p[1] - q[1]) < 6e-3));
  ok(idx.every((i) => i >= 0), 'PRM path vertices are roadmap points');
  const edgeSet = new Set();
  for (let k = 0; k < prm.edges.length; k += 2) edgeSet.add(`${prm.edges[k]}-${prm.edges[k + 1]}`).add(`${prm.edges[k + 1]}-${prm.edges[k]}`);
  ok(idx.slice(1).every((i, k) => edgeSet.has(`${idx[k]}-${i}`)), 'PRM path follows roadmap edges');
  ok(prm.path.every((q) => clearance(q[0] * DEG, q[1] * DEG) >= 0), 'PRM path vertices are free');
  ok(String(prm.path[0]) === String(A) && String(prm.path.at(-1)) === String(B), 'PRM path from 가 to 나');

  let fkErr = 0;
  for (const c of d.fk_checks) {
    const [a, b] = c.q.map((v) => v * DEG);
    const e = [L1 * Math.cos(a), L1 * Math.sin(a)];
    const t = [e[0] + L2 * Math.cos(a + b), e[1] + L2 * Math.sin(a + b)];
    fkErr = Math.max(fkErr, ...e.map((v, i) => Math.abs(v - c.elbow[i])), ...t.map((v, i) => Math.abs(v - c.tip[i])));
  }
  ok(fkErr < 1e-6, `forward kinematics differs by ${fkErr}`);
}

// ---------------------------------------------------------------- bfs (17th session)
section('bfs');
{
  const d = all.bfs;
  const rows = d.printed['b04_bfs_wave.py'].slice(0, d.rows).map((l) => l.trim().split(/\s+/).map((t) => (t === '#' ? -1 : Number(t))));
  ok(JSON.stringify(rows) === JSON.stringify(d.steps), 'steps equal the printed table');
  const gm = printed(d, 'b04_bfs_wave.py', /목표까지 가장 적은 걸음 수: (\d+)/);
  ok(Number(gm[1]) === d.goal_steps && d.steps[d.goal[0]][d.goal[1]] === d.goal_steps, 'goal steps');
  const dist = d.steps.map((r) => r.map(() => Infinity));
  dist[d.start[0]][d.start[1]] = 0;
  const queue = [d.start];
  while (queue.length) {
    const [r, c] = queue.shift();
    for (const [dr, dc] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const a = r + dr;
      const b = c + dc;
      if (a >= 0 && a < d.rows && b >= 0 && b < d.cols && d.steps[a][b] >= 0 && dist[a][b] === Infinity) {
        dist[a][b] = dist[r][c] + 1;
        queue.push([a, b]);
      }
    }
  }
  ok(d.steps.every((r, i) => r.every((v, j) => v < 0 || v === dist[i][j])), 'BFS recomputed in JS');
  ok(d.max_steps === Math.max(...d.steps.flat()), 'max steps');
}

// ---------------------------------------------------------------- potential (18th session)
section('potential');
const wallDist = (walls, x, y) => Math.min(...walls.map(([x0, x1, y0, y1]) => Math.hypot(x - clamp(x, x0, x1), y - clamp(y, y0, y1))));
{
  const d = all.potential;
  const G = d.grid;
  const N = G.nx * G.ny;
  const hq = u16(G.heights_u16, N);
  const clip = bits(G.clipped_bits, N);
  const inside = bits(G.inside_wall_bits, N);
  const { k_attract: k, eta_repel: eta, d0 } = d.constants;
  const [gx, gy] = d.goal;
  const U = (x, y) => {  // potential_field.potential, rewritten
    let u = 0.5 * k * ((x - gx) ** 2 + (y - gy) ** 2);
    const w = wallDist(d.walls, x, y);
    if (w < d0) u += 0.5 * eta * (1 / Math.max(w, 1e-3) - 1 / d0) ** 2;
    return u;
  };
  let hErr = 0;
  let clipDiffer = 0;
  let insideDiffer = 0;
  let topShown = 0;
  for (let i = 0; i < G.nx; i++) {
    for (let j = 0; j < G.ny; j++) {
      const x = Math.round((G.x0 + i * G.dx) * 1e6) / 1e6;
      const y = Math.round((G.y0 + j * G.dy) * 1e6) / 1e6;
      const bowl = 0.5 * k * ((x - gx) ** 2 + (y - gy) ** 2);
      const wall = U(x, y) - bowl;
      const shown = bowl + Math.min(wall, d.clip.wall_term_max);
      topShown = Math.max(topShown, shown);
      const m = i * G.ny + j;
      hErr = Math.max(hErr, Math.abs((hq[m] / 65535) * G.height_max - shown));
      clipDiffer += (wall > d.clip.wall_term_max) !== (clip[m] === 1);
      insideDiffer += (wallDist(d.walls, x, y) === 0) !== (inside[m] === 1);
    }
  }
  near(topShown, G.height_max, 1e-5, 'highest shown height');
  ok(hErr <= G.height_max / 65535 + 1e-9, `heights recomputed: max error ${hErr}`);
  ok(clipDiffer === 0 && insideDiffer === 0, `clip bits differ ${clipDiffer}, inside bits differ ${insideDiffer}`);
  ok(sum(clip) === d.clip.cells && inside.every((v, m) => !v || clip[m]), 'clipped cells include the wall insides');
  near(1 / (1 / d0 + Math.sqrt((2 * d.clip.wall_term_max) / eta)), d.clip.wall_distance_m, 5e-5, 'clip distance');
  const sm = printed(d, 'b08_potential.py', /60초 뒤 위치 \[([\d.]+)\s+([\d.]+)\s*\], 목표까지 ([\d.]+)m, 벽까지 ([\d.]+)m/);
  near(d.stop.xy[0], Number(sm[1]), 5e-4, 'stop x');
  near(d.stop.xy[1], Number(sm[2]), 5e-4, 'stop y');
  ok(d.stop.to_goal === Number(sm[3]) && d.stop.to_wall === Number(sm[4]), 'stop distances vs printed');
  const um = printed(d, 'b08_potential.py', /높이: 그 자리 ([\d.]+), 둘레 1cm 중 가장 낮은 곳 ([\d.]+)/);
  ok(d.stop.U === Number(um[1]), 'stop U vs printed');
  near(U(...d.stop.xy), d.stop.U, 2e-5, 'stop U recomputed');
  near(U(...d.start), d.start_U, 1e-9, 'start U');
  const bp = d.ball_path;
  ok(String(bp.xy[0]) === String(d.start) && String(bp.xy.at(-1)) === String(d.stop.xy), 'ball path ends');
  let rise = 0;
  let uErr = 0;
  bp.U.forEach((u, i) => {
    if (i) rise = Math.max(rise, u - bp.U[i - 1]);
    uErr = Math.max(uErr, Math.abs(u - U(...bp.xy[i])));
  });
  ok(rise <= 1e-5, `ball path never climbs (largest rise ${rise})`);
  ok(uErr < 2e-4, `ball path heights recomputed (max error ${uErr})`);
  ok(bp.xy.length === 601 && d.rule_path.xy.length === 601, 'path lengths');
  console.log(`grid ${G.nx}x${G.ny}: height error ${hErr.toExponential(2)}, clipped ${sum(clip)} (inside walls ${sum(inside)})`);
}

// ---------------------------------------------------------------- potcut (18th session, deck page 57)
section('potcut');
{
  const d = all.potcut;
  ok(fs.statSync(path.join(DATA, 'potcut.json')).size < 150 * 1024, 'potcut.json under 150 KB');
  const P = all.potential;
  ok(JSON.stringify(d.walls) === JSON.stringify(P.walls) && JSON.stringify(d.constants) === JSON.stringify(P.constants)
    && String(d.start) === String(P.start) && String(d.goal) === String(P.goal), 'same scene as the potential view');
  const { k_attract: k, eta_repel: eta, d0 } = d.constants;
  const [gx, gy] = d.goal;
  // u_wall_scene.distance_to_wall and potential_field.potential with the same operations in the same order (np.linalg.norm is sqrt(a² + b²))
  const nearest = (x, y) => {
    let best = Infinity;
    let ux = 0;
    let uy = 0;
    for (const [x0, x1, y0, y1] of d.walls) {
      const dx = x - clamp(x, x0, x1);
      const dy = y - clamp(y, y0, y1);
      const dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < best) { best = dist; ux = dx / Math.max(dist, 1e-9); uy = dy / Math.max(dist, 1e-9); }
    }
    return [best, ux, uy];
  };
  const U = (x, y) => {
    let u = 0.5 * k * ((x - gx) ** 2 + (y - gy) ** 2);
    const w = nearest(x, y)[0];
    if (w < d0) u += 0.5 * eta * (1 / Math.max(w, 1e-3) - 1 / d0) ** 2;
    return u;
  };
  const r6 = (v) => Math.round(v * 1e6) / 1e6;
  const inWall = (x, y) => nearest(x, y)[0] === 0;
  const bandsOf = (coords, inside, fixed, alongX) => {  // runs inside a wall, named by the rectangle that covers them
    const out = [];
    for (let s = 0; s < inside.length; s++) {
      if (!inside[s]) continue;
      let e = s;
      while (e + 1 < inside.length && inside[e + 1]) e++;
      const [a, b] = [coords[s], coords[e]];
      const w = d.walls.findIndex(([x0, x1, y0, y1]) => (alongX ? x0 <= a && b <= x1 && y0 <= fixed && fixed <= y1
        : y0 <= a && b <= y1 && x0 <= fixed && fixed <= x1));
      out.push([r6(a), r6(b), w >= 0 ? d.wall_names[w] : '벽']);
      s = e;
    }
    return out;
  };
  near(U(...d.start), d.start_U, 1e-9, 'start U');
  ok(d.goal_U === 0 && d.start[1] === d.goal[1] && d.line.y === d.start[1], 'the line of page 57 joins the start and the goal');

  // the line y = 1 on a 1 mm grid: heights (uint16 over [0, cap]), the wall band, the window crossings, the minimum
  const L = d.line;
  const lq = u16(L.u16, L.n);
  const xs = Array.from({ length: L.n }, (_, i) => r6(L.x0 + i * L.dx));
  const prof = xs.map((x) => U(x, L.y));
  const lErr = Math.max(...prof.map((u, i) => Math.abs((lq[i] / 65535) * L.cap - Math.min(u, L.cap))));
  ok(lErr <= L.cap / 65535 / 2 + 1e-9, `line heights recomputed: max error ${lErr}`);
  const lIn = xs.map((x) => inWall(x, L.y));
  ok(JSON.stringify(bandsOf(xs, lIn, L.y, true)) === JSON.stringify(L.bands), `line bands ${JSON.stringify(L.bands)}`);
  const top = d.window.U[1];
  const cross4 = [];
  for (let i = 0; i + 1 < L.n; i++) if ((prof[i] > top) !== (prof[i + 1] > top)) cross4.push([xs[i], xs[i + 1]]);
  ok(JSON.stringify(cross4) === JSON.stringify(L.crossings), `window crossings ${JSON.stringify(cross4)}`);
  let kMin = 0;
  for (let i = 0; i < L.n; i++) if (xs[i] < L.bands[0][0] && prof[i] < prof[kMin]) kMin = i;
  ok(xs[kMin] === L.grid_min.x && r6(prof[kMin]) === L.grid_min.U, `grid minimum x ${xs[kMin]} U ${prof[kMin]}`);
  ok(r6(prof[0]) === L.ends[0] && r6(prof[L.n - 1]) === L.ends[1], 'line ends');

  // b08's stop and ring against its own prints
  const S = d.stop;
  const sm = printed(d, 'b08_potential.py', /60초 뒤 위치 \[([\d.]+)\s+([\d.]+)\s*\], 목표까지 ([\d.]+)m, 벽까지 ([\d.]+)m/);
  ok(Number(sm[1]) === Math.round(S.xy[0] * 1000) / 1000 && Number(sm[2]) === S.xy[1], `stop ${S.xy} vs printed [${sm[1]} ${sm[2]}]`);
  ok(S.to_goal === Number(sm[3]) && S.to_wall === Number(sm[4]), 'stop distances vs printed');
  const um = printed(d, 'b08_potential.py', /높이: 그 자리 ([\d.]+), 둘레 1cm 중 가장 낮은 곳 ([\d.]+)/);
  ok(S.U.toFixed(5) === um[1] && Math.min(...S.ring_U).toFixed(5) === um[2], `stop U ${S.U} and ring ${Math.min(...S.ring_U)} vs printed`);
  near(U(...S.xy), S.U, 1e-6, 'stop U recomputed');
  ok(Math.abs(S.xy[0] - L.grid_min.x) < 1e-3 && Math.abs(S.U - L.grid_min.U) < 1e-6, 'the stop is the grid minimum of the line');
  {
    const rise = Math.min(...S.ring_U) - S.U;
    near(rise, S.ring_rise_min, 1e-6, 'ring rise');
    ok(rise > 0 && printed(d, 'b08_potential.py', /둘레 여덟 곳이 모두 더 높은가\? (True|False)/)[1] === 'True', 'all eight ring points higher');
    // b08's 둘레: 위치 + 0.01 (cos a, sin a) for a = 2πi/8 (np.linspace(0, 2π, 8, endpoint=False)); S.xy keeps 6 decimals
    const ringErr = Math.max(...S.ring_U.map((u, i) => {
      const a = i * ((2 * Math.PI) / 8);
      return Math.abs(U(S.xy[0] + 0.01 * Math.cos(a), S.xy[1] + 0.01 * Math.sin(a)) - u);
    }));
    ok(S.ring_U.length === 8 && ringErr <= 2e-6, `ring heights recomputed: max error ${ringErr}`);
  }

  // the ball: b08's loop again (내리막, 속도_제한, 0.01 s), from the start for 6000 steps; y never leaves 1
  const R = d.roll;
  const down = (x, y) => {
    let fx = k * (gx - x);
    let fy = k * (gy - y);
    const [w, ux, uy] = nearest(x, y);
    if (w < d0) {
      const dm = Math.max(w, 1e-3);
      fx += (eta * (1 / dm - 1 / d0)) / dm ** 2 * ux;
      fy += (eta * (1 / dm - 1 / d0)) / dm ** 2 * uy;
    }
    const m = Math.sqrt(fx * fx + fy * fy);
    return m > R.max_speed ? [fx * (R.max_speed / m), fy * (R.max_speed / m)] : [fx, fy];
  };
  let [bx, by] = d.start;
  const run = [[bx, by]];
  for (let s = 0; s < R.steps; s++) {
    const [vx, vy] = down(bx, by);
    bx += vx * R.dt;
    by += vy * R.dt;
    run.push([bx, by]);
  }
  ok(run.length === R.steps + 1 && R.x.length === R.n && R.U.length === R.n, 'roll lengths');
  const xErr = Math.max(...R.x.map((x, i) => Math.abs(x - run[i][0])));
  const yOff = Math.max(...run.map((p) => Math.abs(p[1] - d.line.y)));
  ok(xErr <= 5e-7 && yOff === 0 && R.y_max_offset === 0, `roll recomputed: x error ${xErr}, |y - 1| max ${yOff}`);
  near(run.at(-1)[0], S.xy[0], 5e-7, 'roll ends at b08\'s stop');
  ok(R.final_x === S.xy[0] && Math.max(...R.U.map((u, i) => Math.abs(u - U(R.x[i], d.line.y)))) <= 2e-6, 'roll heights');
  let still = R.steps;
  while (still > 0 && Math.abs(run[still - 1][0] - run.at(-1)[0]) < 1e-5) still--;
  ok(Math.abs(still * R.dt - R.still_from_s) < 1e-9 && R.still_from_s < (R.n - 1) * R.dt, `still from ${still * R.dt} s`);
  const pb = P.ball_path;  // the potential view keeps every tenth position of the same loop (4 decimals)
  ok(pb.xy.every((p) => p[1] === d.line.y) && pb.xy.slice(0, 61).every((p, i) => Math.abs(p[0] - R.x[10 * i]) <= 5e-5), 'roll agrees with the potential view');
  ok(R.x.every((x, i) => i === 0 || (x >= R.x[i - 1] && x - R.x[i - 1] <= R.max_speed * R.dt + 1e-12)), 'the ball never goes back or faster than the limit');

  // the cut across the line at the stop's x
  const C = d.cross;
  const cq = u16(C.u16, C.n);
  const ys = Array.from({ length: C.n }, (_, i) => r6(C.y0 + i * C.dy));
  const cprof = ys.map((y) => U(C.x, y));
  const cErr = Math.max(...cprof.map((u, i) => Math.abs((cq[i] / 65535) * C.cap - Math.min(u, C.cap))));
  ok(C.x === S.xy[0] && cErr <= C.cap / 65535 / 2 + 1e-9, `cross heights recomputed: max error ${cErr}`);
  ok(JSON.stringify(bandsOf(ys, ys.map((y) => inWall(C.x, y)), C.x, false)) === JSON.stringify(C.bands), `cross bands ${JSON.stringify(C.bands)}`);
  let kc = -1;
  ys.forEach((y, i) => { if (y > C.bands[0][1] && y < C.bands.at(-1)[0] && (kc < 0 || cprof[i] < cprof[kc])) kc = i; });
  ok(ys[kc] === C.grid_min.y && Math.abs(cprof[kc] - C.grid_min.U) <= 2e-6 && C.grid_min.y === d.line.y, `cross minimum y ${ys[kc]}`);
  ok(Object.entries(C.samples).every(([y, u]) => Math.abs(U(C.x, Number(y)) - u) <= 2e-6), 'cross samples');

  // the slider lines y = c: heights on 12.5 mm, and the bands, dips and lowest point of a 1 mm scan
  const Ls = d.lines;
  const sq = u16(Ls.u16, Ls.nc * Ls.nx);
  const cs = Array.from({ length: Ls.nc }, (_, j) => r6(Ls.c0 + j * Ls.dc));
  const xl = Array.from({ length: Ls.nx }, (_, i) => r6(Ls.x0 + i * Ls.dx));
  let sErr = 0;
  const infoBad = [];
  cs.forEach((c, j) => {
    xl.forEach((x, i) => { sErr = Math.max(sErr, Math.abs((sq[j * Ls.nx + i] / 65535) * Ls.cap - Math.min(U(x, c), Ls.cap))); });
    const p = xs.map((x) => U(x, c));
    const ins = xs.map((x) => inWall(x, c));
    const dips = [];
    for (let i = 1; i + 1 < xs.length; i++) {
      if (!ins[i] && xs[i] < 2.5 && p[i] < p[i - 1] && p[i] <= p[i + 1]) {
        dips.push([xs[i], r6(p[i]), r6(U(xs[i], c + 0.01) - p[i]), r6(U(xs[i], c - 0.01) - p[i])]);
      }
    }
    let lo = 0;
    p.forEach((u, i) => { if (u < p[lo]) lo = i; });
    const I = Ls.info[j];
    const dipsOk = I.dips.length === dips.length && I.dips.every((q, n) => q.every((v, m) => Math.abs(v - dips[n][m]) <= 1.5e-6));
    if (I.c !== c || JSON.stringify(I.bands) !== JSON.stringify(bandsOf(xs, ins, c, true)) || !dipsOk
      || I.lowest[0] !== xs[lo] || Math.abs(I.lowest[1] - p[lo]) > 1e-6) infoBad.push(c);
    near(C.at_lines[j], U(C.x, c), 2e-6, `cross height at line ${c}`);  // C.x keeps 6 decimals of the stop's x
  });
  ok(sErr <= Ls.cap / 65535 / 2 + 1e-9, `line stack recomputed: max error ${sErr}`);
  ok(infoBad.length === 0, `line info recomputed (bad: ${infoBad.join(', ')})`);
  ok(cs[Ls.line_index] === d.line.y, 'the stack holds the line of the slide');
  ok(xl.every((x, i) => i % 2 === 1 || sq[Ls.line_index * Ls.nx + i] === lq[Math.round((x - L.x0) / L.dx)]), 'stack row of y = 1 equals the 1 mm line (every 25 mm)');
  const one = Ls.info[Ls.line_index];
  ok(one.dips.length === 1 && one.dips[0][0] === L.grid_min.x && one.dips[0][2] > 0 && one.dips[0][3] > 0, 'on y = 1 the dip rises on both sides');
  const sideways = Ls.info.filter((I) => I.c !== d.line.y && I.dips.some((q) => Math.abs(q[0] - L.grid_min.x) < 2e-3));
  ok(sideways.length > 0 && sideways.every((I) => I.dips.some((q) => Math.min(q[2], q[3]) < 0)), 'off y = 1 the dip at 1.702 falls on one side');

  // the surface over the room: min(U, 4), cut and inside bits
  const F = d.surface;
  const NF = F.nx * F.ny;
  const fq = u16(F.heights_u16, NF);
  const cut = bits(F.cut_bits, NF);
  const fin = bits(F.inside_wall_bits, NF);
  let fErr = 0;
  let cutBad = 0;
  let inBad = 0;
  for (let i = 0; i < F.nx; i++) {
    for (let j = 0; j < F.ny; j++) {
      const x = r6(F.x0 + i * F.dx);
      const y = r6(F.y0 + j * F.dy);
      const u = U(x, y);
      const m = i * F.ny + j;
      fErr = Math.max(fErr, Math.abs((fq[m] / 65535) * F.top - Math.min(u, F.top)));
      cutBad += (u > F.top) !== (cut[m] === 1);
      inBad += inWall(x, y) !== (fin[m] === 1);
    }
  }
  ok(F.top === top && fErr <= F.top / 65535 / 2 + 1e-9, `surface recomputed: max error ${fErr}`);
  ok(cutBad === 0 && inBad === 0 && sum(cut) === F.cut_cells, `cut bits differ ${cutBad}, inside bits differ ${inBad}`);
  ok(d.slide.page === 57 && d.slide.title && d.slide.xlabel && d.slide.ylabel && d.deck_pages.includes(57), 'slide words quoted');
  console.log(`line ${L.n} points: min x ${L.grid_min.x} U ${L.grid_min.U}, band ${JSON.stringify(L.bands)}; roll still from `
    + `${R.still_from_s} s, |y - 1| max ${yOff}; surface cut ${F.cut_cells} of ${NF}`);
}

// ---------------------------------------------------------------- navfn (18th session)
section('navfn');
{
  const d = all.navfn;
  const G = d.grid;
  const N = G.nx * G.ny;
  const mm = u16(G.mm_u16, N);
  const cellOf = (p) => [Math.floor((p[0] - G.x0) / G.cell), Math.floor((p[1] - G.y0) / G.cell)];
  const pass = new Uint8Array(N);
  for (let i = 0; i < G.nx; i++) {
    for (let j = 0; j < G.ny; j++) pass[i * G.ny + j] = wallDist(d.walls, G.x0 + (i + 0.5) * G.cell, G.y0 + (j + 0.5) * G.cell) > d.margin_m;
  }
  const nbrs = (i, j) => {  // grid_search.passable_neighbors, in its order
    const out = [];
    for (const [di, dj, c] of [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, Math.SQRT2], [1, -1, Math.SQRT2], [-1, 1, Math.SQRT2], [-1, -1, Math.SQRT2]]) {
      const a = i + di;
      const b = j + dj;
      if (a >= 0 && a < G.nx && b >= 0 && b < G.ny && pass[a * G.ny + b] && pass[(i + di) * G.ny + j] && pass[i * G.ny + j + dj]) out.push([a, b, c]);
    }
    return out;
  };
  const goal = cellOf(d.goal);
  const dist = new Float64Array(N).fill(Infinity);
  dist[goal[0] * G.ny + goal[1]] = 0;
  const done = new Uint8Array(N);
  for (;;) {  // Dijkstra with a plain scan (4800 cells)
    let best = -1;
    for (let m = 0; m < N; m++) if (!done[m] && dist[m] < Infinity && (best < 0 || dist[m] < dist[best])) best = m;
    if (best < 0) break;
    done[best] = 1;
    const i = Math.floor(best / G.ny);
    const j = best % G.ny;
    for (const [a, b, c] of nbrs(i, j)) {
      const m = a * G.ny + b;
      if (dist[best] + c < dist[m]) dist[m] = dist[best] + c;
    }
  }
  let differ = 0;
  for (let m = 0; m < N; m++) {
    const expect = Number.isFinite(dist[m]) ? Math.round(dist[m] * G.cell * 1000) : G.blocked;
    differ += expect !== mm[m];
  }
  ok(differ === 0, `distance field recomputed in JS: ${differ} cells differ`);
  let minima = 0;
  for (let i = 0; i < G.nx; i++) {
    for (let j = 0; j < G.ny; j++) {
      const v = mm[i * G.ny + j];
      if (v === G.blocked || v === 0) continue;
      if (!nbrs(i, j).some(([a, b]) => mm[a * G.ny + b] < v)) minima++;
    }
  }
  ok(minima === 0, `cells without a lower neighbour: ${minima}`);
  const P = d.path;
  ok(String(P.cells[0]) === String(cellOf(d.start)) && String(P.cells.at(-1)) === String(goal), 'path ends');
  let steepest = true;
  for (let s = 1; s < P.cells.length; s++) {
    const [i, j] = P.cells[s - 1];
    const options = nbrs(i, j);
    const pick = options.reduce((a, o) => (dist[o[0] * G.ny + o[1]] < dist[a[0] * G.ny + a[1]] ? o : a));
    steepest = steepest && pick[0] === P.cells[s][0] && pick[1] === P.cells[s][1];
  }
  ok(steepest, 'each path step goes to the lowest neighbour (first in the class order)');
  let plen = 0;
  for (let s = 1; s < P.xy.length; s++) plen += Math.hypot(P.xy[s][0] - P.xy[s - 1][0], P.xy[s][1] - P.xy[s - 1][1]);
  const pm = printed(d, 'b09_navfn.py', /거리장 따라 내려가기: (\d+)걸음 만에 목표 칸 도착, 길이 ([\d.]+)m/);
  ok(P.steps === Number(pm[1]) && P.cells.length === P.steps + 1, 'path steps vs printed');
  near(plen, Number(pm[2]), 5e-4, 'path length recomputed');
  const rm = printed(d, 'b09_navfn.py', /시작 칸의 '남은 거리' ([\d.]+)m/);
  ok(d.start_remaining_m === Number(rm[1]), 'start remaining vs printed');
  ok(P.h.every((v, s) => s === 0 || v < P.h[s - 1]) && P.h.at(-1) === 0, 'path heights fall to 0');
  console.log(`grid ${G.nx}x${G.ny}: Dijkstra recomputation differs in ${differ}, cells without a lower neighbour ${minima}`);
}

// ---------------------------------------------------------------- inflate (16th session)
section('inflate');
{
  const d = all.inflate;
  const G = d.grid;
  const N = G.nx * G.ny;
  const k2 = u16(G.d2_cells_u16, N);
  const blocked = bits(G.blocked_bits, N);
  ok(blocked.every((b, m) => (b === 1) === (k2[m] === 0)), 'blocked cells are the cells at distance 0');
  const tm = printed(d, 'b02_inflate.py', /칸 한 변 ([\d.]+)m, 전체 (\d+)칸/);
  ok(Number(tm[1]) === G.cell && Number(tm[2]) === N && d.counts.cells === N, 'cells vs printed');
  const free = N - sum(blocked);
  const r2 = (d.robot_radius / G.cell) ** 2;
  let passCount = 0;
  for (let m = 0; m < N; m++) passCount += k2[m] > r2;
  const cm = printed(d, 'b02_inflate.py', /빈칸 (\d+)칸 → 부풀린 뒤 로봇 중심을 둘 수 있는 칸 (\d+)칸/);
  ok(free === Number(cm[1]) && free === d.counts.free, `free cells ${free}`);
  ok(passCount === Number(cm[2]) && passCount === d.counts.pass, `passable cells ${passCount}`);
  for (const p of d.points) {
    const m = p.cell[0] * G.ny + p.cell[1];
    near(Math.sqrt(k2[m]) * G.cell, p.d, 5e-5, `${p.name} distance`);
    ok(p.pass === k2[m] > r2 && p.free === (blocked[m] === 0), `${p.name} flags`);
    const word = p.name === 'gap' ? '틈' : '통로';
    const line = d.printed['b02_inflate.py'].find((l) => l.includes(word)) || '';
    ok(line.endsWith(p.pass ? '통과' : '막힘'), `${p.name} vs printed: ${line}`);
  }
  const blockedCells = [];
  for (let m = 0; m < N; m++) if (blocked[m]) blockedCells.push([Math.floor(m / G.ny), m % G.ny]);
  let edtDiffer = 0;
  let sampled = 0;
  for (let m = 0; m < N; m += 97) {
    if (blocked[m]) continue;
    const i = Math.floor(m / G.ny);
    const j = m % G.ny;
    let best = Infinity;
    for (const [a, b] of blockedCells) best = Math.min(best, (a - i) ** 2 + (b - j) ** 2);
    edtDiffer += best !== k2[m];
    sampled++;
  }
  ok(edtDiffer === 0, `distance transform spot check: ${edtDiffer} of ${sampled} differ`);
  console.log(`grid ${G.nx}x${G.ny}: free ${free}, pass ${passCount}, EDT spot check ${sampled} cells`);
}

// ---------------------------------------------------------------- arm3 (20th session)
section('arm3');
{
  const d = all.arm3;
  const A = d.arm;
  const pl = printed(d, 'b20_execute.py', /계획: RRT 반복 (\d+), 나무 점 (\d+), RRT 꼭짓점 (\d+), 지름길 꼭짓점 (\d+), 경로 길이\(rad\) ([\d.]+), 충돌 검사 (\d+) \/ 걸리는 시간 ([\d.]+)초/);
  const plan = d.plan;
  ok([plan['RRT iterations'], plan['tree points'], plan['RRT vertices'], plan['shortcut vertices'], plan['path length (rad)'],
    plan['collision checks'], plan.total_s].every((v, i) => v === Number(pl[i + 1])), 'plan vs printed');
  const joints = (q) => {
    const pts = [[0, 0]];
    let a = 0;
    for (let i = 0; i < 3; i++) {
      a += q[i];
      pts.push([pts[i][0] + A.lengths[i] * Math.cos(a), pts[i][1] + A.lengths[i] * Math.sin(a)]);
    }
    return pts;
  };
  for (const [name, label] of [['planned', '계획한 궤적'], ['direct', '한 번에 목표']]) {
    const R = d.runs[name];
    const n = R.t.length;
    ok(['q', 'ctrl', 'tip', 'contact', 'dist_mm'].every((key) => R[key].length === n), `${name}: field lengths`);
    ok(R.t.every((t, i) => i === 0 || t > R.t[i - 1]), `${name}: time increases`);
    near(R.t.at(-1), R.steps * 0.002, 1e-9, `${name}: last time`);
    let tipErr = 0;
    let distErr = 0;
    R.q.forEach((q, i) => {
      const pts = joints(q);
      tipErr = Math.max(tipErr, Math.abs(pts[3][0] - R.tip[i][0]), Math.abs(pts[3][1] - R.tip[i][1]));
      let best = Infinity;
      for (const p of d.pillars) {
        for (let s = 0; s < 3; s++) best = Math.min(best, segDist(...pts[s], ...pts[s + 1], ...p.xy) - A.radii[s] - p.r);
      }
      distErr = Math.max(distErr, Math.abs(best * 1000 - R.dist_mm[i]));
    });
    ok(tipErr < 2e-4, `${name}: tip from the joint angles differs by ${tipErr}`);
    ok(distErr < 1.0, `${name}: planar arm-pillar distance differs from MuJoCo by ${distErr.toFixed(3)} mm`);
    const line = d.printed['b20_execute.py'].find((l) => l.startsWith(`[${label}] 기둥과`)) || '';
    const m = line.match(/닿은 시간 ([\d.]+)초, 가장 좁은 거리 (-?[\d.]+)mm, 가장 빠른 관절 ([\d.]+)rad\/s, 마지막 관절 \[\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\]도/) || [];
    ok(R.contact_s === Number(m[1]) && R.min_dist_mm === Number(m[2]) && R.max_joint_speed === Number(m[3]), `${name}: run numbers vs printed`);
    ok(R.end_q_deg.every((v, i) => v === Number(m[4 + i])), `${name}: end angles vs printed`);
    const k = R.t.findIndex((t) => Math.abs(t - R.min_dist_t) < 1e-9);
    ok(k >= 0 && Math.abs(R.dist_mm[k] - R.min_dist_mm) < 0.06, `${name}: the closest frame is kept`);
    ok(Math.min(...R.dist_mm) >= R.min_dist_mm - 0.06, `${name}: no kept frame is closer than the minimum`);
    if (name === 'direct') ok(R.contact[k] > 0, 'direct: contact at the closest frame');
    if (name === 'planned') ok(R.min_dist_mm > 30, 'planned: keeps the 30 mm planning margin');
    ok(String(R.trail[0]) === String(R.tip[0].map((v) => Math.round(v * 1e4) / 1e4)), `${name}: trail starts at the first tip`);
    const gaps = R.trail.slice(1, -1).map((p, i) => Math.hypot(p[0] - R.trail[i][0], p[1] - R.trail[i][1]));
    ok(gaps.every((g) => g >= 0.003 - 1.5e-4), `${name}: trail points 3 mm apart`);
    console.log(`${name}: ${n} frames, tip error ${tipErr.toExponential(2)}, distance vs MuJoCo ${distErr.toFixed(3)} mm, trail ${R.trail.length} points`);
  }
}

// ---------------------------------------------------------------- the math block of fig3d.js (used by the views)
// The views compute curves, clearances and trees in the browser with the functions between MATH:BEGIN and
// MATH:END in fig3d.js; this block runs them in Node on the same data and compares with the class code's numbers.
const SRC = fs.readFileSync(path.join(__dirname, 'fig3d.js'), 'utf8');
const MB = SRC.slice(SRC.indexOf('// MATH:BEGIN'), SRC.indexOf('// MATH:END'));
ok(MB.length > 1000 && !/\b(document|window|React|THREE)\b/.test(MB.replace(/\/\/.*$/gm, '')), 'math block is pure');
const M = new Function('DEG', 'TAU', `${MB}\nreturn { clamp, bitsOf, u16All, i16All, cdegPairs, armJointsRad, segDistance,
  armClearance, armPenetration, detJ, pathLength, clampedSpline, densify, pathSamples, indexAt, treeTrace, treeAt,
  bestGoalPath, recordAt, f64All, bfsSteps, navDescent, wallDistance, wallTerm, potentialU, downhill, limitSpeed,
  rollBall, rollEnd, armControl, armPotentialU, armForce, armRoll, cdegTriples, arm3Points, arm3Distance, polyline3,
  poseAlong };`)(DEG, 2 * Math.PI);
const toRad = (p) => p.map(([a, b]) => [a * DEG, b * DEG]);
const maxDiff = (a, b) => Math.max(...a.map((p, i) => Math.max(Math.abs(p[0] - b[i][0]), Math.abs(p[1] - b[i][1]))));

// ---------------------------------------------------------------- sampling (18th session, deck path page 51)
section('sampling');
{
  const d = all.sampling;
  const n = d.grid.n;
  const g = M.bitsOf(d.grid.bits, n * n);
  ok(String(g) === String(bits(all.cspace.grid.bits, n * n)), 'the grid is the one of cspace.json (1 degree)');
  let differ = 0;
  for (let i = 0; i < n; i += 3) for (let j = 0; j < n; j += 3) differ += (M.armClearance(d.arm, (i - 180) * DEG, (j - 180) * DEG) < 0) !== (g[i * n + j] === 1);
  ok(differ === 0, `math block clearance against the grid: ${differ} cells differ`);
  // the deck's numbers (page 51 and 52), in the run that gives them
  const P = d.runs.patched;
  const C = d.runs.class;
  ok(d.straight.collides && d.straight.length_rad.toFixed(3) === '1.841', 'straight line ga to na collides, 1.841 rad');
  ok(P.prm['300'].n_points === 302 && P.prm['300'].n_edges === 1491 && P.prm['300'].length_rad.toFixed(3) === '3.684', 'PRM 302, 1491, 3.684');
  const r = P.rrt['0.2'];
  ok(r.iterations === 599 && r.n_points === 201 && r.length_rad.toFixed(3) === '6.623' && r.vertices === 35, 'RRT 599, 201, 6.623, 35 vertices');
  ok(P.star.marks.map((m) => (m.best === null ? 'inf' : m.best.toFixed(3))).join(' ') === 'inf 4.873 3.653 3.528', 'RRT* inf 4.873 3.653 3.528');
  const st = P.seed_stats;
  ok(st.iterations.join() === '206,788' && st.min.toFixed(2) === '3.95' && st.max.toFixed(2) === '8.17' && st.mean.toFixed(2) === '5.72' && st.below === 5,
    'seeds 206~788, 3.95~8.17, mean 5.72, 5 below');
  ok(C.prm === 'patched' && d.same_prm, 'PRM is the same in both runs');
  ok(C.rrt['0.2'].iterations === 617 && C.rrt['0.2'].n_points === 204 && C.rrt['0.2'].length_rad.toFixed(3) === '7.601'
    && C.rrt['0.2'].vertices === 40, 'class run: RRT 617, 204, 7.601, 40 vertices');
  ok(C.star.marks.map((m) => (m.best === null ? 'inf' : m.best.toFixed(3))).join(' ') === 'inf 6.168 3.674 3.536', 'class run: RRT* inf 6.168 3.674 3.536');
  ok(C.seed_stats.mean.toFixed(2) === '5.77' && C.seed_stats.below === 6, 'class run: seeds mean 5.77, 6 below');
  // the same numbers in the lines that the class script printed in each run
  const b11 = (k) => d.printed[`b11_prm_rrt.py (${k})`].join('\n');
  ok(b11('patched').includes('599') && b11('patched').includes('6.623') && b11('patched').includes('3.528'), 'b11 patched printed 599, 6.623, 3.528');
  ok(b11('class').includes('617') && b11('class').includes('7.601') && b11('class').includes('3.536'), 'b11 class printed 617, 7.601, 3.536');
  ok(d.printed['b12_rrt_seeds.py (patched)'].join('\n').includes('5.72'), 'b12 patched printed mean 5.72');
  // trees: decoding, the growth rule and the replay of RRT* in the math block
  for (const [rk, R] of Object.entries(d.runs)) {
    for (const [step, T] of Object.entries(R.rrt)) {
      const tr = M.treeTrace(T);
      const tree = M.treeAt(tr, tr.iterations);
      ok(tr.iterations === T.iterations && tree.count === T.n_points && tr.pts.length === T.n_points, `${rk} RRT ${step}: counts`);
      ok(String(Array.from(tree.parent)) === String(T.final_parent), `${rk} RRT ${step}: parents after the last iteration`);
      const back = [];
      for (let j = tree.count - 1; j >= 0; j = tree.parent[j]) back.push(tr.pts[j]);
      ok(back.length === T.path.length && maxDiff(back.reverse(), T.path) < 0.006, `${rk} RRT ${step}: path from the parents`);
      const stepDeg = Number(step) / DEG;
      let bad = 0;
      for (let i = 0, m = 0; i < tr.iterations; i++) {
        if (!(tr.flags[i] & 2)) continue;
        m++;
        const a = tr.pts[tr.nearest[i]];
        const s = tr.samples[i];
        const dd = Math.hypot(s[0] - a[0], s[1] - a[1]);
        const want = dd <= stepDeg ? s : [a[0] + ((s[0] - a[0]) / dd) * stepDeg, a[1] + ((s[1] - a[1]) / dd) * stepDeg];
        if (Math.abs(want[0] - tr.pts[m][0]) > 0.011 || Math.abs(want[1] - tr.pts[m][1]) > 0.011 || tr.parentAdd[m - 1] !== tr.nearest[i]) bad++;
      }
      ok(bad === 0, `${rk} RRT ${step}: every new point is one step from its nearest point (${bad} differ)`);
    }
    const T = R.star;
    const tr = M.treeTrace(T);
    ok(tr.star && tr.iterations === 3000 && tr.pts.length === T.n_points, `${rk} RRT*: 3000 iterations, ${T.n_points} points`);
    const fin = M.treeAt(tr, 3000);
    let psum = 0;
    fin.parent.forEach((p, k) => { if (p >= 0) psum += (k + 1) * p; });
    ok(psum === T.final_parent_sum, `${rk} RRT*: parents after rewiring (checksum)`);
    for (const mk of T.marks) {
      const tree = M.treeAt(tr, mk.iteration);
      const best = M.bestGoalPath(tr, tree, d.goal);
      ok(tree.count === mk.n_points, `${rk} RRT* at ${mk.iteration}: ${tree.count} points`);
      if (mk.best === null) { ok(best === null, `${rk} RRT* at ${mk.iteration}: no path yet`); continue; }
      const want = mk.path.filter((q, i) => i === 0 || Math.max(Math.abs(q[0] - mk.path[i - 1][0]), Math.abs(q[1] - mk.path[i - 1][1])) > 0.006);
      ok(best && best.path.length === want.length && maxDiff(best.path, want) < 0.006, `${rk} RRT* at ${mk.iteration}: the same best path`);
      near(best.cost, mk.best, 5e-3, `${rk} RRT* at ${mk.iteration}: cost from the stored angles`);
      near(M.recordAt(T.record_steps, mk.iteration), mk.best, 1e-9, `${rk} RRT* at ${mk.iteration}: record`);
    }
    const prm = R.prm === 'patched' ? d.runs.patched.prm : R.prm;
    for (const [nk, Q] of Object.entries(prm)) {
      const pts = M.cdegPairs(Q.points_cdeg_i16);
      const e = M.u16All(Q.edges_u16);
      ok(pts.length === Q.n_points && e.length === 2 * Q.n_edges && Math.max(...e) < pts.length, `${rk} PRM ${nk}: points and edges`);
    }
    for (const sd of R.seeds) {
      near(M.pathLength(toRad(sd.path)), sd.length_rad, 2e-5, `${rk} seed ${sd.seed}: length`);
      ok(sd.below === sd.path.some((p) => p[1] < 0), `${rk} seed ${sd.seed}: below`);
    }
  }
  console.log(`sampling: patched RRT ${r.iterations}/${r.n_points}/${r.length_rad}, RRT* ${P.star.marks.map((m) => m.best).join(' ')}, seeds mean ${st.mean}`);
}

// ---------------------------------------------------------------- smooth and fkpath (19th session, deck pages 61 and 67)
section('smooth');
{
  const d = all.smooth;
  ok(d.rrt.vertices === 35 && d.rrt.length_rad.toFixed(3) === '6.623', 'RRT 35 vertices, 6.623 rad');
  ok(d.shortcut.vertices === 4 && d.shortcut.length_rad.toFixed(3) === '4.953', 'shortcut 4 vertices, 4.953 rad');
  ok(d.safe_rounds === 3 && d.rounds.map((x) => x.n_waypoints).join() === '4,7,13,25', 'three rounds: 4, 7, 13, 25 waypoints');
  ok(d.rounds[0].length_rad.toFixed(3) === '5.369' && d.rounds[0].min_clearance_mm.toFixed(1) === '-36.6', 'spline 5.369 rad, -36.6 mm');
  ok(d.rounds[3].length_rad.toFixed(3) === '4.975' && d.rounds[3].min_clearance_mm.toFixed(1) === '4.7', 'safe spline 4.975 rad, 4.7 mm');
  ok(d.rounds.slice(0, 3).every((x) => x.collides) && !d.rounds[3].collides, 'rounds 0 to 2 collide, round 3 does not');
  ok(d.tip.length_m.toFixed(3) === '1.348' && d.tip.straight_m.toFixed(3) === '1.029' && d.tip.closest_m.toFixed(3) === '0.371', 'tip 1.348, 1.029, 0.371 m');
  ok(d.tip.detj_min.toFixed(4) === '0.0600' && d.tip.detj_elbow_deg.toFixed(1) === '30.0', 'det J 0.0600 at elbow 30.0');
  const b13 = d.printed['b13_smooth.py (patched)'].join('\n');
  ok(b13.includes('6.623') && b13.includes('4.953') && b13.includes('5.369') && b13.includes('4.975'), 'b13 patched printed the four lengths');
  ok(d.class_run['b13_smooth.py'].returncode === 1 && /RuntimeError/.test(d.class_run['b13_smooth.py'].error), 'b13 stops with RuntimeError as the class code runs here');
  ok(d.class_run['b16_fk_path.py'].returncode === 1, 'b16 stops too');
  ok(d.fkpath && d.fkpath.title && d.fkpath.caption && !/[—–!]/.test(d.fkpath.caption + d.fkpath.title + d.fkpath.alt), 'fkpath title, caption, alt');
  // the shortcut waypoints are the shortcut path; every round inserts the midpoints
  ok(maxDiff(d.shortcut.waypoints.map(([a, b]) => [a / DEG, b / DEG]), d.shortcut.path) < 1e-4, 'shortcut waypoints = path');
  for (let k = 1; k < d.rounds.length; k++) {
    const prev = d.rounds[k - 1].waypoints;
    const cur = d.rounds[k].waypoints;
    let bad = 0;
    prev.forEach((p, i) => { if (cur[2 * i][0] !== p[0] || cur[2 * i][1] !== p[1]) bad++; });
    for (let i = 0; i + 1 < prev.length; i++) {
      if (Math.abs(cur[2 * i + 1][0] - (prev[i][0] + prev[i + 1][0]) / 2) > 1e-15) bad++;
    }
    ok(bad === 0 && cur.length === 2 * prev.length - 1, `round ${k}: midpoints inserted`);
  }
  // the spline, the clearance and the tip numbers in the math block, against the class code's run
  for (const rd of d.rounds) {
    const curve = M.clampedSpline(rd.waypoints, d.spline.count);
    const err = Math.max(...rd.sample.map(([i, a, b]) => Math.max(Math.abs(curve[i][0] / DEG - a), Math.abs(curve[i][1] / DEG - b))));
    ok(curve.length === 2000 && err < 1e-7, `round ${rd.round}: JS spline vs scipy at ${rd.sample.length} points, ${err.toExponential(1)} deg`);
    const c = curve.map(([a, b]) => M.armClearance(d.arm, a, b));
    let mi = 0;
    c.forEach((v, i) => { if (v < c[mi]) mi = i; });
    near(c[mi] * 1000, rd.min_clearance_mm, 1e-3, `round ${rd.round}: smallest clearance (mm)`);
    ok(mi === rd.argmin, `round ${rd.round}: where (${mi} vs ${rd.argmin})`);
    near(M.pathLength(curve), rd.length_rad, 2e-6, `round ${rd.round}: length (rad)`);
  }
  const safe = M.clampedSpline(d.rounds[d.safe_rounds].waypoints, 2000);
  const tips = safe.map(([a, b]) => M.armJointsRad(d.arm, a, b)[2]);
  near(M.pathLength(tips), d.tip.length_m, 2e-6, 'tip path length');
  near(Math.hypot(tips[1999][0] - tips[0][0], tips[1999][1] - tips[0][1]), d.tip.straight_m, 2e-6, 'tip straight distance');
  near(Math.min(...tips.map((p) => Math.hypot(p[0], p[1]))), d.tip.closest_m, 2e-6, 'tip closest to the base');
  const dets = safe.map(([, b]) => Math.abs(M.detJ(d.arm, b)));
  near(Math.min(...dets), d.tip.detj_min, 2e-6, 'smallest |det J|');
  // the penetration drawn in red: where the round-0 spline is deepest the forearm is inside one obstacle
  const deep = M.clampedSpline(d.rounds[0].waypoints, 2000)[d.rounds[0].argmin];
  const pen = M.armPenetration(d.arm, deep[0], deep[1]);
  ok(pen.length >= 1, `deepest pose: ${pen.length} red part(s)`);
  near(Math.max(...pen.map((p) => p.depth)) * 1000, -d.rounds[0].min_clearance_mm, 1e-3, 'red depth = minus the clearance');
  const pathRaw = M.pathSamples(d.rrt.path, 0.5);
  ok(pathRaw.frac[0] === 0 && pathRaw.frac.at(-1) === 1 && M.indexAt(pathRaw.frac, 0.5) > 0, 'path samples and their shares');
  console.log(`smooth: spline ${d.rounds.map((x) => x.min_clearance_mm).join(' / ')} mm, tip ${d.tip.length_m} m`);
}

// ---------------------------------------------------------------- extensions of the first pairs (codex-1214)
// cspace-probe (deck path page 20), bfs-hole (page 36), potential-explore (pages 44 and 55) and navfn-anywhere
// (page 45): the views compute these in the browser; the generator stored the class code's own results.
section('cspace probe poses');
{
  const d = all.cspace;
  ok(d.probe_poses && d.probe_poses.deck_page === 20 && d.probe_poses.poses.length === 4, 'four probe poses of page 20');
  ok(JSON.stringify(d.probe_poses.poses.map((p) => p.q)) === '[[0,90],[45,45],[-90,0],[85,100]]', 'the poses of page 20');
  const n = d.grid.n;
  const blocked = M.bitsOf(d.grid.bits, n * n);
  for (const p of [...d.probe_poses.poses, ...d.poses]) {
    const c = M.armClearance(d.arm, p.q[0] * DEG, p.q[1] * DEG);
    near(c, p.clearance, p.name ? 5e-5 : 5e-7, `clearance at (${p.q})`);
    ok((c < 0) === (blocked[(p.q[0] + 180) * n + (p.q[1] + 180)] === 1), `clearance sign = grid at (${p.q})`);
  }
  // every degree of the grid: the sign of the JS clearance agrees with the class grid (ties at 0 aside)
  let disagree = 0;
  for (let a = -180; a <= 180; a += 3) {
    for (let b = -180; b <= 180; b += 3) {
      const c = M.armClearance(d.arm, a * DEG, b * DEG);
      if (Math.abs(c) > 1e-12 && (c < 0) !== (blocked[(a + 180) * n + (b + 180)] === 1)) disagree++;
    }
  }
  ok(disagree === 0, `JS clearance sign = class grid on 121 x 121 poses (${disagree} differ)`);
  console.log(`cspace probe: ${d.probe_poses.poses.map((p) => `(${p.q}) ${p.clearance}`).join(', ')}`);
}

section('bfs hole');
{
  const d = all.bfs;
  ok(Array.isArray(d.map) && d.map.length === d.rows && d.map.every((r) => r.length === d.cols), 'map rows');
  ok(JSON.stringify(M.bfsSteps(d.map)) === JSON.stringify(d.steps), 'JS BFS = class steps on the class map');
  const hh = d.hole;
  ok(hh.deck_page === 36 && hh.from === '.S..#..G..' && hh.to === '.S.....G..' && hh.map[2] === hh.to, 'the row of page 36');
  ok(hh.map.every((r, i) => i === 2 || r === d.map[i]), 'only the third row changes');
  ok(JSON.stringify(M.bfsSteps(hh.map)) === JSON.stringify(hh.steps), 'JS BFS = class steps with the hole');
  ok(hh.goal_steps === hh.steps[d.goal[0]][d.goal[1]] && hh.goal_steps < d.goal_steps, 'fewer steps to G with the hole');
  ok(hh.printed.at(-1).endsWith(` ${hh.goal_steps}`), 'the class run prints the goal steps');
  const rowsPrinted = hh.printed.slice(0, d.rows).map((line) => line.trim().split(/\s+/).map((v) => (v === '#' ? -1 : Number(v))));
  ok(JSON.stringify(rowsPrinted) === JSON.stringify(hh.steps), 'stored steps = the printed table');
  console.log(`bfs hole: goal ${d.goal_steps} -> ${hh.goal_steps} steps, max ${d.max_steps} -> ${hh.max_steps}`);
}

section('potential explore');
{
  const d = all.potential;
  const e = d.explore;
  const P = { k: d.constants.k_attract, eta: d.constants.eta_repel, d0: d.constants.d0, goal: d.goal, walls: d.walls,
    vmax: e.max_speed };
  ok(e.steps === 6000 && e.period === 0.01 && e.max_speed === 0.5, 'walk of b08: 6000 steps of 0.01 s, 0.5 m/s');
  ok(JSON.stringify(e.deck_starts.map((r) => r.start)) === '[[0,1],[0,2.3],[1.5,2.2],[2.5,0]]', 'starts of page 55');
  // the JS walk from the class start passes through the stored ball path (every 10th step)
  const roll = M.rollBall(P, d.start, 0.01, 6000);
  let worst = 0;
  d.ball_path.xy.forEach(([x, y], i) => { worst = Math.max(worst, Math.abs(roll.xs[10 * i] - x), Math.abs(roll.ys[10 * i] - y)); });
  ok(worst < 6e-5, `JS walk = stored ball path (max diff ${worst.toExponential(1)} m; path rounded to 4 decimals)`);
  for (const r of [...e.deck_starts, ...e.funnel_starts]) {
    const end = M.rollEnd(P, M.rollBall(P, r.start, 0.01, 6000));
    near(end.x, r.end[0], 1e-9, `end x from (${r.start})`);
    near(end.y, r.end[1], 1e-9, `end y from (${r.start})`);
    near(end.toGoal, r.to_goal, 1e-9, `to goal from (${r.start})`);
    near(end.U, r.U, 1e-9, `U at the end from (${r.start})`);
    ok(end.kind === (r.to_goal < 0.01 ? 'goal' : 'stuck'), `end kind from (${r.start}): ${end.kind}`);
  }
  const first = M.rollEnd(P, M.rollBall(P, d.start, 0.01, 6000));
  near(first.x, d.stop.xy[0], 5e-5, 'stop x (page 44)');
  near(first.toGoal, d.stop.to_goal, 5e-4, 'stop to goal (page 44)');
  near(first.toWall, d.stop.to_wall, 5e-4, 'stop to wall (page 44)');
  near(first.U, d.stop.U, 5e-6, 'stop U (page 44)');
  for (const r of e.periods) {
    const ro = M.rollBall(P, d.start, r.period, r.steps);
    near(ro.xs[r.steps], r.end[0], 1e-9, `period ${r.period}: end x`);
    r.last_x.forEach((x, i) => near(ro.xs[r.steps - r.last_x.length + 1 + i], x, 1e-9, `period ${r.period}: last x ${i}`));
  }
  const kinds = e.periods.map((r) => M.rollEnd(P, M.rollBall(P, d.start, r.period, r.steps)).kind);
  ok(JSON.stringify(kinds) === '["stuck","stuck","stuck","moving","moving"]', `periods 0.01 to 0.1 end as ${kinds}`);
  const A = { ...P, k: e.alt.gains.k, eta: e.alt.gains.eta, d0: e.alt.gains.d0 };
  for (const r of e.alt.runs) {
    const end = M.rollEnd(A, M.rollBall(A, r.start, 0.01, 6000));
    near(end.x, r.end[0], 1e-9, `other gains: end x from (${r.start})`);
    near(end.y, r.end[1], 1e-9, `other gains: end y from (${r.start})`);
  }
  for (const [probe, Q] of [[e.probe, P], [e.alt.probe, A]]) {
    for (const [x, y, U, fx, fy] of probe) {
      near(M.potentialU(Q, x, y), U, 1e-12 * Math.max(1, U), `U at (${x}, ${y})`);
      const f = M.downhill(Q, x, y);
      near(f[0], fx, 1e-12 * Math.max(1, Math.abs(fx)), `force x at (${x}, ${y})`);
      near(f[1], fy, 1e-12 * Math.max(1, Math.abs(fy)), `force y at (${x}, ${y})`);
    }
  }
  // the surface the view computes for other gains: with the class gains it equals the stored heights
  const G = d.grid;
  const hu = M.u16All(G.heights_u16);
  const cap = d.clip.wall_term_max;
  let hw = 0;
  for (let i = 0; i < G.nx; i += 4) {
    for (let j = 0; j < G.ny; j += 4) {
      const x = G.x0 + i * G.dx;
      const y = G.y0 + j * G.dy;
      const bowl = 0.5 * P.k * ((x - P.goal[0]) ** 2 + (y - P.goal[1]) ** 2);
      const shown = bowl + Math.min(M.wallTerm(P, M.wallDistance(P.walls, x, y)[0]), cap);
      hw = Math.max(hw, Math.abs(shown - (hu[i * G.ny + j] / 65535) * G.height_max));
    }
  }
  ok(hw <= 0.6 * G.height_max / 65535, `JS surface = stored heights (max diff ${hw.toExponential(1)})`);
  console.log(`potential explore: ${e.deck_starts.map((r) => `(${r.start}) ${r.to_goal < 0.01 ? 'goal' : `stuck ${r.to_goal.toFixed(3)} m`}`).join(', ')}`);
}

section('navfn anywhere');
{
  const d = all.navfn;
  const G = d.grid;
  const rem = M.f64All(G.rem_f64);
  const pass = M.bitsOf(G.passable_bits, G.nx * G.ny);
  ok(rem.length === G.nx * G.ny, 'remaining distances, one per cell');
  const mm = M.u16All(G.mm_u16);
  let agree = 0;
  for (let k = 0; k < mm.length; k++) {
    if (mm[k] === G.blocked) ok(!Number.isFinite(rem[k]), `blocked cell ${k} has no distance`);
    else if (Math.abs(Math.round(rem[k] * G.cell * 1000) - mm[k]) <= 0) agree++;
  }
  ok(agree === mm.filter((v) => v !== G.blocked).length, `float64 distances round to the stored mm (${agree} cells)`);
  const cellOf = ([x, y]) => [Math.floor((x - G.x0) / G.cell), Math.floor((y - G.y0) / G.cell)];
  const cells = M.navDescent(rem, pass, G.nx, G.ny, cellOf(d.start));
  ok(JSON.stringify(cells) === JSON.stringify(d.path.cells), 'JS descent from the class start = class path (page 45)');
  ok(d.descents.length >= 6, `${d.descents.length} stored descents`);
  for (const r of d.descents) {
    const c = M.navDescent(rem, pass, G.nx, G.ny, cellOf(r.start));
    ok(c && JSON.stringify(c) === JSON.stringify(r.cells), `JS descent from (${r.start}) = class loop (${r.steps} steps)`);
    const pts = c.map(([i, j]) => [G.x0 + (i + 0.5) * G.cell, G.y0 + (j + 0.5) * G.cell]);
    near(M.pathLength(pts), r.length_m, 1e-6, `descent length from (${r.start})`);
    near(rem[c[0][0] * G.ny + c[0][1]] * G.cell, r.remaining_m, 1e-6, `remaining at (${r.start})`);
  }
  ok(M.navDescent(rem, pass, G.nx, G.ny, cellOf([1.95, 1.0])) === null, 'a cell inside the wall band has no descent');
  ok(d.potential.k === all.potential.constants.k_attract && d.potential.eta === all.potential.constants.eta_repel
    && d.potential.d0 === all.potential.constants.d0 && d.potential.max_speed === 0.5, 'potential constants as in potential.json');
  console.log(`navfn anywhere: ${d.descents.map((r) => `(${r.start}) ${r.steps}`).join(', ')}`);
}

section('armpot');
{
  const d = all.armpot;
  const C = d.constants;
  ok(d.not_in_class_code === true && /arm_potential\.py$/.test(d.model_script), 'armpot: marked as not in the class code');
  ok(C.k === all.potential.constants.k_attract && C.eta === all.potential.constants.eta_repel && C.d0 === all.potential.constants.d0,
    'armpot: the gains of potential_field');
  ok(JSON.stringify(C.fractions) === '[[0,0.5],[0,1],[1,0.5],[1,1]]' && C.speed_limit === 1 && C.period === 0.01 && C.steps === 6000,
    'armpot: control points, 1 rad/s, 0.01 s x 6000');
  ok(d.grid.bits === all.cspace.grid.bits, 'armpot: the joint-space map of cspace');
  const model = (d0) => ({ ...d.arm, k: C.k, eta: C.eta, d0 });
  const goal = d.goal.map((v) => v * DEG);
  let worstU = 0;
  let worstF = 0;
  for (const [d0, a, b, U, f1, f2] of d.probes) {
    const M0 = model(d0);
    worstU = Math.max(worstU, Math.abs(M.armPotentialU(M0, a, b, goal) - U) / Math.max(1, Math.abs(U)));
    const f = M.armForce(M0, a, b, goal);
    worstF = Math.max(worstF, Math.abs(f[0] - f1) / Math.max(1, Math.abs(f1)), Math.abs(f[1] - f2) / Math.max(1, Math.abs(f2)));
  }
  ok(d.probes.length === 50 && worstU < 1e-12 && worstF < 1e-12, `armpot: JS U and force = Python at 50 poses (${worstU.toExponential(1)}, ${worstF.toExponential(1)})`);
  // the tip control point is the tip of arm_cspace.joint_points
  const tipJ = M.armControl(model(0.4), 0.3, -1.1)[3].p;
  const tipA = M.armJointsRad(d.arm, 0.3, -1.1)[2];
  near(Math.hypot(tipJ[0] - tipA[0], tipJ[1] - tipA[1]), 0, 1e-15, 'armpot: tip control point = joint_points tip');
  for (const key of ['0.4', '0.1']) {
    const R = d.runs[key];
    const M0 = model(Number(key));
    for (const name of ['ga_na', 'na_ga', 'na_na']) {
      const r = R[name];
      const ro = M.armRoll(M0, r.start.map((v) => v * DEG), r.goal.map((v) => v * DEG), C.steps, C.period, C.speed_limit);
      const e = [ro.q1[C.steps] / DEG, ro.q2[C.steps] / DEG];
      ok(Math.abs(e[0] - r.end[0]) < 1e-4 && Math.abs(e[1] - r.end[1]) < 1e-4, `armpot d0 ${key} ${name}: JS end ${e.map((v) => v.toFixed(4))} = ${r.end}`);
      near(ro.lowest, r.lowest, 1e-6, `armpot d0 ${key} ${name}: lowest clearance`);
      const path = M.cdegPairs(r.path_cdeg_i16);
      let worst = 0;
      path.forEach(([a, b], i) => { worst = Math.max(worst, Math.abs(ro.q1[10 * i] / DEG - a), Math.abs(ro.q2[10 * i] / DEG - b)); });
      ok(path.length === 601 && worst <= 0.0051, `armpot d0 ${key} ${name}: JS path = stored path (${worst.toFixed(4)} deg)`);
    }
    // the basin: every free start of the 10-degree grid ends where the stored label says
    const B = R.basin;
    const starts = M.cdegPairs(B.starts_cdeg_i16);
    const labels = [...Buffer.from(B.labels_u8, 'base64')];
    ok(starts.length === B.count && labels.length === B.count, `armpot d0 ${key}: ${B.count} basin starts`);
    const rest = R.na_na.end;
    let agree = 0;
    starts.forEach(([a, b], i) => {
      const ro = M.armRoll(M0, [a * DEG, b * DEG], goal, C.steps, C.period, C.speed_limit);
      const e = [ro.q1[C.steps] / DEG, ro.q2[C.steps] / DEG];
      const target = labels[i] === 0 ? rest : B.clusters[labels[i] - 1].end;
      if (Math.hypot((e[0] - target[0]) * DEG, (e[1] - target[1]) * DEG) < 0.01) agree++;
    });
    ok(agree === B.count, `armpot d0 ${key}: JS rolls end in the stored basin for ${agree} of ${B.count} starts`);
    const free = starts.every(([a, b]) => M.armClearance(d.arm, a * DEG, b * DEG) >= 0);
    ok(free, `armpot d0 ${key}: basin starts are free poses`);
  }
  const R4 = d.runs['0.4'];
  ok(R4.basin.count === 935 && R4.basin.rest === 90 && R4.basin.clusters.length === 8 && d.runs['0.1'].basin.rest === 92
    && d.runs['0.1'].basin.clusters.length === 10, 'armpot: the counts of potential/draft.md');
  ok(JSON.stringify(R4.ga_na.hessian_eig) === '[1.442,16.818]', 'armpot: Hessian eigenvalues at the stop');
  console.log(`armpot: ga -> na stops at ${R4.ga_na.end} (${R4.ga_na.to_goal} rad), basin ${R4.basin.rest}/${R4.basin.count}`);
}

// ---------------------------------------------------------------- arm3 labs (since 2026-12-15, 2026-12-15)
// The runs of the two lab answers of session 20 and the straight line of path2 page 128, added to arm3.json.
section('arm3 labs');
{
  const d = all.arm3;
  const A = d.arm;
  const joints = (q) => {
    const pts = [[0, 0]];
    let a = 0;
    for (let i = 0; i < 3; i++) {
      a += q[i];
      pts.push([pts[i][0] + A.lengths[i] * Math.cos(a), pts[i][1] + A.lengths[i] * Math.sin(a)]);
    }
    return pts;
  };
  const pillarDist = (q) => {
    const pts = joints(q);
    let best = Infinity;
    for (const p of d.pillars) for (let s = 0; s < 3; s++) best = Math.min(best, segDist(...pts[s], ...pts[s + 1], ...p.xy) - A.radii[s] - p.r);
    return best;
  };
  ok(['planned', 'direct', 'straight', 'margin0', 'margin60', 'kp200'].every((k) => d.runs[k]), 'arm3: the six runs');
  // the class scripts printed these lines (gen_figures.py asserts that its own runs print the same)
  const la = d.printed['lab20a_margin.py'];
  const lb = d.printed['lab20b_kp.py'];
  ok(la.length === 3 && lb.length === 2, 'arm3: printed lines of lab20a and lab20b');
  const runLine = /RRT 반복 (\d+), 경로 ([\d.]+)rad, ([\d.]+)초 \/ 실행 중 가장 좁은 거리 (-?[\d.]+)mm, 기둥과 닿은 걸음 (\d+)번/;
  const m0 = la[0].match(runLine) || [];
  const M0 = d.runs.margin0;
  ok(la[0].startsWith('여유  0mm') && M0.plan.iterations === Number(m0[1]) && M0.plan.path_rad === Number(m0[2])
    && M0.plan.total_s.toFixed(2) === m0[3] && M0.min_dist_mm === Number(m0[4]) && M0.plan.touch_steps === Number(m0[5]),
    'margin 0: run numbers vs lab20a_margin.py');
  const m30 = la[1].match(runLine) || [];
  const P = d.runs.planned;
  ok(la[1].startsWith('여유 30mm') && P.plan.iterations === Number(m30[1]) && P.plan.iterations === d.plan['RRT iterations']
    && P.plan.path_rad === Number(m30[2]) && P.plan.path_rad === d.plan['path length (rad)'] && P.min_dist_mm === Number(m30[4])
    && P.plan.touch_steps === 0, 'margin 30: the planned run of b20 (lab20a line 2)');
  const m60 = la[2].match(/(\d+)번 안에 길을 못 찾음 \(나무 점 (\d+)개\)/) || [];
  ok(la[2].startsWith('여유 60mm') && d.runs.margin60.iterations === Number(m60[1]) && d.runs.margin60.tree_n === Number(m60[2]),
    'margin 60: no path, tree size vs lab20a_margin.py');
  for (const [i, R] of [[0, P], [1, d.runs.kp200]]) {
    const m = lb[i].match(/kp\s+(\d+): 목표와 실제 관절의 차이 가장 클 때 \[\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\]도, 가장 좁은 거리 (-?[\d.]+)mm/) || [];
    ok(Number(m[1]) === [50, 200][i] && R.lag_max_deg.every((v, j) => v === Number(m[2 + j])) && R.min_dist_mm === Number(m[5]),
      `kp ${[50, 200][i]}: lag and distance vs lab20b_kp.py`);
  }
  ok(d.runs.kp200.kp === 200 && P.kp === 50, 'kp of the runs');
  // the numbers of the plan (deck path page 81 and outputs/lab20a_margin.txt, lab20b_kp.txt)
  ok(JSON.stringify(d.kv['50'].map((v) => Number(v.toFixed(3)))) === '[1.732,0.581,0.245]', `kv at kp 50 = deck page 81: ${d.kv['50']}`);
  ok(d.kv['200'].every((v, j) => Math.abs(v - 2 * d.kv['50'][j]) < 2e-4), 'kv doubles when kp is four times larger (damping ratio 1)');
  const E = d.lag_example;
  ok(E.qd[0].toFixed(3) === '0.946' && E.lag_deg[0].toFixed(2) === '1.85' && E.estimate_deg[0].toFixed(1) === '1.9',
    `lag example = deck page 81 (q̇ 0.946, 1.85 and 1.9 degrees): ${JSON.stringify(E)}`);
  near(E.estimate_deg[0], (d.kv['50'][0] * E.qd[0]) / 50 / DEG, 2e-3, 'lag example: estimate = kv q̇ / kp');
  ok(M0.lag_max_deg.length === 3, 'margin 0: lag present');
  for (const name of ['margin0', 'kp200', 'planned', 'direct']) {
    const R = d.runs[name];
    const n = R.t.length;
    ok(['q', 'ctrl', 'tip', 'contact', 'dist_mm', 'qd'].every((key) => R[key].length === n), `${name}: field lengths with qd`);
    ok(R.t.every((t, i) => i === 0 || t > R.t[i - 1]), `${name}: time increases`);
    near(R.t.at(-1), R.steps * 0.002, 1e-9, `${name}: last time`);
    let tipErr = 0;
    let distErr = 0;
    let lagMax = [0, 0, 0];
    R.q.forEach((q, i) => {
      const pts = joints(q);
      tipErr = Math.max(tipErr, Math.abs(pts[3][0] - R.tip[i][0]), Math.abs(pts[3][1] - R.tip[i][1]));
      distErr = Math.max(distErr, Math.abs(pillarDist(q) * 1000 - R.dist_mm[i]));
      lagMax = lagMax.map((v, j) => Math.max(v, Math.abs(R.ctrl[i][j] - q[j]) / DEG));
    });
    ok(tipErr < 2e-4, `${name}: tip from the joint angles differs by ${tipErr}`);
    ok(distErr < 1.0, `${name}: planar arm-pillar distance differs from MuJoCo by ${distErr.toFixed(3)} mm`);
    ok(lagMax.every((v, j) => v <= R.lag_max_deg[j] + 0.006), `${name}: no kept frame lags more than lag_max_deg`);
    const qdMax = Math.max(...R.qd.flat().map(Math.abs));
    ok(qdMax <= R.max_joint_speed + 0.006, `${name}: joint speeds within the printed fastest joint (${qdMax} vs ${R.max_joint_speed})`);
    console.log(`${name}: ${n} frames, distance vs MuJoCo ${distErr.toFixed(3)} mm, lag of kept frames ${lagMax.map((v) => v.toFixed(2))}`);
  }
  ok(d.runs.margin0.min_dist_mm < 0 && d.runs.margin0.contact.some((c) => c > 0), 'margin 0: the arm grazes a pillar');
  ok(d.runs.kp200.lag_max_deg.every((v, j) => v < P.lag_max_deg[j]), 'kp 200: less lag than kp 50');
  // the straight line of path2 page 128
  const S = d.runs.straight;
  const s0 = A.start_deg.map((v) => v * DEG);
  const g0 = A.goal_deg.map((v) => v * DEG);
  ok(S.kind === 'line' && S.steps === 201 && S.t.length === 201 && S.collides === true, 'straight: 201 poses, b18 says it collides');
  let lineErr = 0;
  let lineDist = 0;
  S.q.forEach((q, i) => {
    lineErr = Math.max(lineErr, ...q.map((v, j) => Math.abs(v - (s0[j] + S.t[i] * (g0[j] - s0[j])))));
    lineDist = Math.max(lineDist, Math.abs(pillarDist(q) * 1000 - S.dist_mm[i]));
  });
  ok(lineErr < 1e-5, `straight: poses on the straight line (${lineErr})`);
  ok(lineDist < 1.0, `straight: planar distance vs CollisionChecker.distance ${lineDist.toFixed(3)} mm`);
  // path2 page 128 writes 66 % and 17~82 %: the pose is at 66.5 % and the last exit at 81.5 %, which Python's
  // format rounds half to even (66.5 -> 66, 81.5 -> 82)
  ok(S.min_dist_mm === -62.7 && Math.abs(S.min_dist_t - 0.665) < 1e-9, `straight: deepest -62.7 mm at 66.5 % (path2 page 128: 66 %): ${S.min_dist_mm} at ${S.min_dist_t}`);
  ok(S.below_margin[0][0] === 0.17 && Math.abs(S.below_margin.at(-1)[1] - 0.815) < 1e-9, `straight: below 30 mm from 17 to 82 % (path2 page 128): ${JSON.stringify(S.below_margin)}`);
  ok(S.below_zero.length === 2, 'straight: two dips below 0 (path2 page 128: twice)');
  near(S.dist_mm[0], 179, 0.5, 'straight: start 179 mm (b18)');
  near(S.dist_mm[200], 83, 0.5, 'straight: goal 83 mm (b18)');
  // the tree of margin 60 (no path)
  const Tr = d.runs.margin60;
  const tq = M.cdegTriples(Tr.tree_cdeg_i16);
  const parents = M.u16All(Tr.parents_u16);
  ok(tq.length === Tr.tree_n && parents.length === Tr.tree_n, 'margin 60: tree decodes');
  ok(tq[0].every((v, j) => Math.abs(v - A.start_deg[j]) < 0.006), 'margin 60: the root is the start pose');
  ok(parents.every((p, i) => i === 0 || p < i), 'margin 60: every parent comes before its child');
  ok(tq.every((p) => p.every((v, j) => v >= A.limits_deg[j][0] - 0.01 && v <= A.limits_deg[j][1] + 0.01)), 'margin 60: nodes within the joint limits');
  const steps = tq.slice(1).map((p, i) => Math.hypot(...p.map((v, j) => (v - tq[parents[i + 1]][j]) * DEG)));
  ok(Math.max(...steps) <= 0.3 + 1e-3, `margin 60: no edge longer than the RRT step 0.3 rad (${Math.max(...steps).toFixed(4)})`);
  console.log(`arm3 labs: margin 0 ${M0.min_dist_mm} mm, kp 200 lag ${d.runs.kp200.lag_max_deg}, line ${S.min_dist_mm} mm at ${S.min_dist_t}, tree ${tq.length}`);
}

// ---------------------------------------------------------------- cspace3 (plan item cspace3, 2026-12-15)
// The joint space of the three-joint arm: the grid that gen_figures.py measured with the class CollisionChecker
// (MuJoCo), against the planar distance that the view computes in the browser.
section('cspace3');
{
  const d = all.cspace3;
  const G = d.grid;
  const A = d.arm;
  const [n1, n2, n3] = G.shape;
  ok(n1 === 69 && n2 === 61 && n3 === 61 && G.count === 256749 && G.step_deg === 5, 'cspace3: 5 degree grid 69 x 61 x 61');
  ok(JSON.stringify(G.axes_deg) === JSON.stringify(A.limits_deg), 'cspace3: the grid spans the joint limits (deck page 77)');
  ok(JSON.stringify(A.limits_deg) === '[[-170,170],[-150,150],[-150,150]]' && JSON.stringify(A.start_deg) === '[-70,25,35]'
    && JSON.stringify(A.goal_deg) === '[100,-115,45]', 'cspace3: limits, start and goal of deck page 77');
  const blocked = M.bitsOf(G.blocked_bits, G.count);
  const touch = M.bitsOf(G.touch_bits, G.count);
  let nb = 0;
  let nt = 0;
  let flips = 0;
  let worst = 0;
  const own = { blocked: 0, touch: 0, q2: 180, q3: 180, sameSide: true, shoulders: new Set() };  // poses that count without any pillar near
  for (let i = 0; i < n1; i++) {
    for (let j = 0; j < n2; j++) {
      for (let k = 0; k < n3; k++) {
        const id = (i * n2 + j) * n3 + k;
        const q = [-170 + 5 * i, -150 + 5 * j, -150 + 5 * k].map((v) => v * DEG);
        const dd = M.arm3Distance(A, d.pillars, q).d;
        const selfOnly = blocked[id] && M.arm3Distance(A, d.pillars, q).pillar < 0 && d.pillars.every((pl) => M.arm3Distance(A, [pl], q).pillar < 0);
        if (selfOnly) {
          own.blocked++;
          own.touch += touch[id];
          own.q2 = Math.min(own.q2, Math.abs(-150 + 5 * j));
          own.q3 = Math.min(own.q3, Math.abs(-150 + 5 * k));
          own.sameSide = own.sameSide && (-150 + 5 * j) * (-150 + 5 * k) > 0;
          own.shoulders.add(i);
        }
        nb += blocked[id];
        nt += touch[id];
        if ((dd < 0.03 ? 1 : 0) !== blocked[id] || (dd < 0 ? 1 : 0) !== touch[id]) flips++;
        if (touch[id] && !blocked[id]) worst++;
      }
    }
  }
  ok(nb === G.blocked && nt === G.touch, `cspace3: bit counts ${nb} ${nt} vs ${G.blocked} ${G.touch}`);
  ok(flips === 0, `cspace3: the browser's planar distance puts every grid pose on the same side of 30 mm and 0 mm (${flips} differ)`);
  ok(worst === 0, 'cspace3: every touching pose is also inside the 30 mm margin');
  ok(own.blocked === G.own_pair_only.blocked && own.touch === G.own_pair_only.touch && own.blocked > 0,
    `cspace3: poses near only the arm itself ${own.blocked} ${own.touch} vs ${JSON.stringify(G.own_pair_only)}`);
  ok(own.sameSide && own.q2 === 125 && own.q3 === 65 && own.shoulders.size === n1,
    `cspace3: they fold the elbow (from ${own.q2}) and the wrist (from ${own.q3}) to the same side, at ${own.shoulders.size} shoulder angles`);
  ok(d.caption.includes(`${(G.blocked - G.own_pair_only.blocked).toLocaleString('en-US')}곳은 팔이 기둥에`)
    && d.caption.includes(`${G.own_pair_only.blocked.toLocaleString('en-US')}곳은 팔꿈치와`), 'cspace3: the caption gives both counts');
  let sampleErr = 0;
  let deepErr = 0;
  d.samples.index.forEach((id, s) => {
    const i = Math.floor(id / (n2 * n3));
    const j = Math.floor((id % (n2 * n3)) / n3);
    const k = id % n3;
    const q = [-170 + 5 * i, -150 + 5 * j, -150 + 5 * k].map((v) => v * DEG);
    const e = Math.abs(M.arm3Distance(A, d.pillars, q).d * 1000 - d.samples.dist_mm[s]);
    if (d.samples.dist_mm[s] > -50) sampleErr = Math.max(sampleErr, e); else deepErr = Math.max(deepErr, e);
  });
  ok(sampleErr < 0.002, `cspace3: ${d.samples.index.length} sampled MuJoCo distances vs the planar formula, ${sampleErr.toFixed(5)} mm`);
  ok(deepErr <= G.planar_vs_mujoco.max_mm + 1e-4, `cspace3: deep samples within the recorded ${G.planar_vs_mujoco.max_mm} mm (${deepErr.toFixed(4)})`);
  ok(G.planar_vs_mujoco.flips === 0 && G.planar_vs_mujoco.max_above_minus50_mm <= 0.001, 'cspace3: generator found no flips');
  // the plan of b20 (deck page 79: RRT 1083, tree 596, 32 vertices, shortcut 5, 7.127 rad) and its paths
  const arm3 = all.arm3;
  ok(d.plan.iterations === arm3.plan['RRT iterations'] && d.plan.tree_n === arm3.plan['tree points'] && d.plan.raw_n === arm3.plan['RRT vertices']
    && d.plan.short_n === arm3.plan['shortcut vertices'] && d.plan.path_rad === arm3.plan['path length (rad)']
    && d.plan.checks === arm3.plan['collision checks'],
    'cspace3: the plan equals b20_execute.py (deck page 79)');
  const rad = (deg) => deg.map((p) => p.map((v) => v * DEG));
  const raw = rad(d.paths.raw_deg);
  const short = rad(d.paths.short_deg);
  ok(raw.length === 32 && short.length === 5, 'cspace3: 32 and 5 vertices');
  near(M.polyline3(short).at(-1), d.plan.path_rad, 6e-4, 'cspace3: shortcut length');
  near(M.polyline3(raw).at(-1), d.plan.raw_rad, 6e-4, 'cspace3: RRT path length');
  const ends = (P) => P[0].every((v, j) => Math.abs(v / DEG - A.start_deg[j]) < 1e-3) && P.at(-1).every((v, j) => Math.abs(v / DEG - A.goal_deg[j]) < 1e-3);
  ok(ends(raw) && ends(short), 'cspace3: both paths run from start to goal');
  // the class checker tests a segment every 0.03 rad; the browser's distance says the same along both paths
  let pathMin = Infinity;
  for (const P of [raw, short]) {
    for (let i = 1; i < P.length; i++) {
      const len = Math.hypot(...P[i].map((v, j) => v - P[i - 1][j]));
      const count = Math.ceil(len / 0.03) + 1;
      for (let c = 0; c < count; c++) {
        const t = count === 1 ? 0 : c / (count - 1);
        pathMin = Math.min(pathMin, M.arm3Distance(A, d.pillars, P[i - 1].map((v, j) => v + t * (P[i][j] - v))).d);
      }
    }
  }
  ok(pathMin >= 0.03 - 2e-6, `cspace3: both paths keep 30 mm at the class checker's points (${(pathMin * 1000).toFixed(2)} mm)`);
  // the straight line of b18 and path2 page 128
  const s0 = A.start_deg.map((v) => v * DEG);
  const g0 = A.goal_deg.map((v) => v * DEG);
  let lineMin = Infinity;
  let lineAt = -1;
  for (let i = 0; i <= 200; i++) {
    const dd = M.arm3Distance(A, d.pillars, s0.map((v, j) => v + (i / 200) * (g0[j] - v))).d;
    if (dd < lineMin) { lineMin = dd; lineAt = i / 200; }
  }
  ok(Math.abs(lineMin * 1000 - d.line.min_dist_mm) < 0.06 && lineAt === d.line.min_dist_t && d.line.min_dist_mm === -62.7,
    `cspace3: straight line deepest ${(lineMin * 1000).toFixed(2)} mm at ${lineAt} (path2 page 128: -62.7 mm)`);
  near(M.arm3Distance(A, d.pillars, s0).d * 1000, 179, 0.5, 'cspace3: start 179 mm (deck page 77)');
  near(M.arm3Distance(A, d.pillars, g0).d * 1000, 83, 0.5, 'cspace3: goal 83 mm (deck page 77)');
  ok(d.line.collides === true, 'cspace3: the class checker says the straight line collides (deck page 77: True)');
  const mid = M.poseAlong(short, M.polyline3(short), 0.5);
  ok(mid.length === 3 && M.poseAlong(short, M.polyline3(short), 0).every((v, j) => v === short[0][j])
    && M.poseAlong(short, M.polyline3(short), 1).every((v, j) => Math.abs(v - short[4][j]) < 1e-12), 'cspace3: poseAlong ends');
  ok(d.deck_p47.cells === 5832000 && d.deck_p47.seconds === 5.8, 'cspace3: deck page 47 numbers for 3 joints');
  console.log(`cspace3: blocked ${nb}, touch ${nt}, samples ${sampleErr.toFixed(5)} mm (deep ${deepErr.toFixed(4)}), paths keep ${(pathMin * 1000).toFixed(2)} mm, line ${(lineMin * 1000).toFixed(2)} mm, ${G.per_check_us} us per check`);
}

console.log(`${checks} checks, ${failures} failed`);
if (failures) {
  console.log('FAILURES');
  process.exit(1);
}
console.log('ALL CHECKS PASSED');
