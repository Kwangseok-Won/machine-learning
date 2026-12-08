// Node check of the data behind the chapter 13 views (robotics/ch13/figures/data, written by gen_figures.py):
// shapes, ranges and decoding, the numbers the class scripts printed in the same run, and independent
// recomputations (joint-space grid, BFS, potential, distance field, inflation distance, arm kinematics).
// usage: node test_fig3d.js        last line: ALL CHECKS PASSED
'use strict';
const fs = require('fs');
const path = require('path');

const DATA = path.resolve(__dirname, '../robotics/ch13/figures/data');
const IMG = path.resolve(__dirname, '../robotics/ch13/figures/img');
const VIEWS = ['cspace', 'bfs', 'potential', 'potcut', 'navfn', 'inflate', 'arm3'];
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
function segDist(ax, ay, bx, by, px, py) {  // 팔공간.선분_거리 for one point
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
  ok(d.view === v && d.deck === 'path2' && d.deck_pages.length > 0, `${v}: view, deck, pages`);
  for (const key of ['session', 'class_files', 'labels', 'title', 'caption', 'alt', 'printed', 'generator']) {
    ok(d[key] !== undefined && d[key] !== '', `${v}: field ${key}`);
  }
  ok(!/[—–!]/.test(d.caption + d.title + d.alt), `${v}: caption has no dash or exclamation mark`);
  const png = fs.readFileSync(path.join(IMG, `${v}.png`));
  ok(png.readUInt32BE(0) === 0x89504e47 && png.length < 300 * 1024, `${v}.png is a PNG under 300 KB`);
  console.log(`${v}: json ${(size / 1024).toFixed(1)} KB, png ${(png.length / 1024).toFixed(1)} KB ${png.readUInt32BE(16)}x${png.readUInt32BE(20)}`);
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
  const clearance = (q1, q2) => {  // 팔공간.여유, rewritten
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
  const U = (x, y) => {  // 퍼텐셜.퍼텐셜, rewritten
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
  // 디귿장면.벽까지 and 퍼텐셜.퍼텐셜 with the same operations in the same order (np.linalg.norm is sqrt(a² + b²))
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
  const nbrs = (i, j) => {  // 격자탐색.갈_수_있는_이웃, in its order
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
  ok([plan['RRT 반복'], plan['나무 점'], plan['RRT 꼭짓점'], plan['지름길 꼭짓점'], plan['경로 길이(rad)'], plan['충돌 검사'], plan.total_s]
    .every((v, i) => v === Number(pl[i + 1])), 'plan vs printed');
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

console.log(`${checks} checks, ${failures} failed`);
if (failures) {
  console.log('FAILURES');
  process.exit(1);
}
console.log('ALL CHECKS PASSED');
