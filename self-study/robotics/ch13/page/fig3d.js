// fig3d.js: three-dimensional views that stand beside the plane figures of chapter 13
// (React Three Fiber, no build step, components written with React.createElement).
//
// Page contract (README.md has the import map and the rules):
//   <div class="fig3d" data-fig="cspace" data-src="../robotics/ch13/figures/data/cspace.json">
//     <p class="fig3d-fallback">Plain text that stays when WebGL or the libraries are missing.</p>
//   </div>
//   <script type="module" src="fig3d.js"></script>
// The libraries (react, react-dom/client, three, @react-three/fiber, OrbitControls) load through the page's
// import map only when the first view comes near the screen, and each view pauses while it is off screen.
// Views: cspace and inflate (16th session), bfs (17th), potential, potcut, navfn, sampling and armpot (18th),
// smooth and fkpath (19th), arm3 and cspace3 (20th). armpot is not in the class code (the model of
// potential/runs/arm_potential.py). fkpath is the view smooth opened in its tip mode (data smooth.json).
// The data files are written by robotics/ch13/figures/gen_figures.py from the class code and its runs.

const TEST = Boolean(window.__FIG3D_TEST__);
const TAU = Math.PI * 2;
const DEG = Math.PI / 180;
const registry = window.__fig3d || (window.__fig3d = { views: {}, react: null, three: null });

// MATH:BEGIN pure functions (no DOM, React or three.js): test_fig3d.js runs this block in Node with DEG and TAU.
const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const minus = (s) => String(s).replace(/^-/, '−');
const fmtDeg = (v) => minus(v) + '°';
const fmtFix = (v, n) => minus(Number(v).toFixed(n));
const fmtInt = (v) => Number(v).toLocaleString('ko-KR');

// ---------------------------------------------------------------- data decoding (the formats of gen_figures.py)

function bytesOf(b64) {
  const s = atob(b64);
  const out = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
  return out;
}

function bitsOf(b64, n) {  // np.packbits: row-major, most significant bit first
  const by = bytesOf(b64);
  const out = new Uint8Array(n);
  for (let k = 0; k < n; k++) out[k] = (by[k >> 3] >> (7 - (k & 7))) & 1;
  return out;
}

function u16Of(b64, n) {  // little-endian uint16
  const by = bytesOf(b64);
  const dv = new DataView(by.buffer, by.byteOffset, by.byteLength);
  const out = new Uint16Array(n);
  for (let i = 0; i < n; i++) out[i] = dv.getUint16(2 * i, true);
  return out;
}

function u16All(b64) {  // little-endian uint16, as many as the field holds
  const by = bytesOf(b64);
  return u16Of(b64, by.length >> 1);
}

function i16All(b64) {  // little-endian int16, as many as the field holds
  const by = bytesOf(b64);
  const dv = new DataView(by.buffer, by.byteOffset, by.byteLength);
  const out = new Int16Array(by.length >> 1);
  for (let i = 0; i < out.length; i++) out[i] = dv.getInt16(2 * i, true);
  return out;
}

function cdegPairs(b64) {  // joint angles stored as int16 hundredths of a degree -> [[q1, q2], ...] in degrees
  const v = i16All(b64);
  const out = [];
  for (let i = 0; i + 1 < v.length; i += 2) out.push([v[i] / 100, v[i + 1] / 100]);
  return out;
}

function cdegTriples(b64) {  // three joint angles per pose, int16 hundredths of a degree -> [[q1, q2, q3], ...] in degrees
  const v = i16All(b64);
  const out = [];
  for (let i = 0; i + 2 < v.length; i += 3) out.push([v[i] / 100, v[i + 1] / 100, v[i + 2] / 100]);
  return out;
}

// ---------------------------------------------------------------- the two-link arm of arm_cspace.py (angles in rad)

function armJointsRad(arm, a1, a2) {  // arm_cspace.joint_points for one pose: base, elbow, tip
  const ex = arm.L1 * Math.cos(a1);
  const ey = arm.L1 * Math.sin(a1);
  return [[0, 0], [ex, ey], [ex + arm.L2 * Math.cos(a1 + a2), ey + arm.L2 * Math.sin(a1 + a2)]];
}

function segDistance(a, b, p) {  // arm_cspace.segment_distance for one point, in the order of the class code
  const abx = b[0] - a[0];
  const aby = b[1] - a[1];
  const apx = p[0] - a[0];
  const apy = p[1] - a[1];
  const t = clamp((apx * abx + apy * aby) / Math.max(abx * abx + aby * aby, 1e-12), 0, 1);
  const dx = apx - t * abx;
  const dy = apy - t * aby;
  return Math.sqrt(dx * dx + dy * dy);
}

function armClearance(arm, a1, a2) {  // arm_cspace.clearance for one pose (m; below 0 the arm is in an obstacle)
  const [o, e, t] = armJointsRad(arm, a1, a2);
  let best = Infinity;
  for (const [x, y, r] of arm.obstacles) {
    const c = [x, y];
    const d = Math.min(segDistance(o, e, c), segDistance(e, t, c)) - r - arm.link_radius;
    if (d < best) best = d;
  }
  return best;
}

// The parts of the two links (thick bars of radius link_radius) that lie inside an obstacle, with their depth (m).
function armPenetration(arm, a1, a2) {
  const pts = armJointsRad(arm, a1, a2);
  const out = [];
  for (let k = 0; k < 2; k++) {
    const a = pts[k];
    const b = pts[k + 1];
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const ll = dx * dx + dy * dy;
    arm.obstacles.forEach(([x, y, r], i) => {
      const R = r + arm.link_radius;
      const fx = a[0] - x;
      const fy = a[1] - y;
      const B = 2 * (fx * dx + fy * dy);
      const disc = B * B - 4 * ll * (fx * fx + fy * fy - R * R);
      if (ll < 1e-12 || disc <= 0) return;
      const sq = Math.sqrt(disc);
      const s0 = Math.max(0, (-B - sq) / (2 * ll));
      const s1 = Math.min(1, (-B + sq) / (2 * ll));
      if (s0 >= s1) return;
      out.push({ link: k, obstacle: i, from: [a[0] + s0 * dx, a[1] + s0 * dy], to: [a[0] + s1 * dx, a[1] + s1 * dy],
        depth: R - segDistance(a, b, [x, y]) });
    });
  }
  return out;
}

const detJ = (arm, a2) => arm.L1 * arm.L2 * Math.sin(a2);  // det of two_link.jacobian2

function pathLength(pts) {  // sum of straight pieces (sampling_planners.path_length), in the units of the points
  let s = 0;
  for (let i = 1; i < pts.length; i++) {
    let d2 = 0;
    for (let k = 0; k < pts[i].length; k++) d2 += (pts[i][k] - pts[i - 1][k]) ** 2;
    s += Math.sqrt(d2);
  }
  return s;
}

// time_parameterization.spline: the cubic spline through all waypoints, parameterized by the summed distance
// between them, with zero slope at both ends (scipy CubicSpline, bc_type="clamped"), sampled at count points
// spread evenly over the parameter (np.linspace). Solved here for the second derivatives (Thomas algorithm).
function clampedSpline(way, count) {
  const n = way.length;
  const dim = way[0].length;
  const x = [0];
  for (let i = 1; i < n; i++) {
    let d2 = 0;
    for (let k = 0; k < dim; k++) d2 += (way[i][k] - way[i - 1][k]) ** 2;
    x.push(x[i - 1] + Math.sqrt(d2));
  }
  const hh = [];
  for (let i = 0; i < n - 1; i++) hh.push(x[i + 1] - x[i]);
  const M = [];
  for (let k = 0; k < dim; k++) {
    const y = way.map((p) => p[k]);
    const A = new Float64Array(n);
    const B = new Float64Array(n);
    const C = new Float64Array(n);
    const D = new Float64Array(n);
    B[0] = 2 * hh[0]; C[0] = hh[0]; D[0] = (6 * (y[1] - y[0])) / hh[0];
    for (let i = 1; i < n - 1; i++) {
      A[i] = hh[i - 1]; B[i] = 2 * (hh[i - 1] + hh[i]); C[i] = hh[i];
      D[i] = 6 * ((y[i + 1] - y[i]) / hh[i] - (y[i] - y[i - 1]) / hh[i - 1]);
    }
    A[n - 1] = hh[n - 2]; B[n - 1] = 2 * hh[n - 2]; D[n - 1] = (-6 * (y[n - 1] - y[n - 2])) / hh[n - 2];
    for (let i = 1; i < n; i++) {
      const w = A[i] / B[i - 1];
      B[i] -= w * C[i - 1];
      D[i] -= w * D[i - 1];
    }
    const m = new Float64Array(n);
    m[n - 1] = D[n - 1] / B[n - 1];
    for (let i = n - 2; i >= 0; i--) m[i] = (D[i] - C[i] * m[i + 1]) / B[i];
    M.push(m);
  }
  const total = x[n - 1];
  const step = total / (count - 1);
  const out = [];
  let i = 0;
  for (let j = 0; j < count; j++) {
    const t = j === count - 1 ? total : j * step;
    while (i < n - 2 && t > x[i + 1]) i++;
    const hi = hh[i];
    const u = x[i + 1] - t;
    const v = t - x[i];
    const p = new Array(dim);
    for (let k = 0; k < dim; k++) {
      const m = M[k];
      p[k] = (m[i] * u * u * u + m[i + 1] * v * v * v) / (6 * hi) + (way[i][k] / hi - (m[i] * hi) / 6) * u
        + (way[i + 1][k] / hi - (m[i + 1] * hi) / 6) * v;
    }
    out.push(p);
  }
  return out;
}

function densify(path, maxStep) {  // a polyline in degrees, split into pieces of at most maxStep
  const out = [path[0]];
  for (let i = 1; i < path.length; i++) {
    const [a, b] = [path[i - 1], path[i]];
    const m = Math.max(1, Math.ceil(Math.max(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1])) / maxStep));
    for (let s = 1; s <= m; s++) out.push([a[0] + ((b[0] - a[0]) * s) / m, a[1] + ((b[1] - a[1]) * s) / m]);
  }
  return out;
}

function pathSamples(path, maxStep) {  // points at most maxStep apart and the share of the length up to each
  const pts = densify(path, maxStep);
  const cum = [0];
  for (let i = 1; i < pts.length; i++) {
    cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  }
  const total = cum[cum.length - 1] || 1;
  return { pts, frac: cum.map((c) => c / total), total };
}

function indexAt(frac, s) {  // the first sample at or past the share s of the length
  let lo = 0;
  let hi = frac.length - 1;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (frac[mid] < s) lo = mid + 1; else hi = mid;
  }
  return lo;
}

// ---------------------------------------------------------------- the trace of RRT and RRT* (gen_figures.rrt_trace)

function treeTrace(T) {
  const flags = bytesOf(T.flags_u8);
  const rc = T.rewired_count_u8 ? bytesOf(T.rewired_count_u8) : null;
  const tr = {
    pts: cdegPairs(T.points_cdeg_i16), samples: cdegPairs(T.samples_cdeg_i16), flags, nearest: u16All(T.nearest_u16),
    parentAdd: u16All(T.parent_u16), rc, rw: T.rewired_u16 ? u16All(T.rewired_u16) : null, iterations: flags.length,
    accAt: new Int32Array(flags.length + 1), rwStart: null, found: T.found, star: Boolean(rc),
  };
  for (let i = 0; i < flags.length; i++) tr.accAt[i + 1] = tr.accAt[i] + ((flags[i] >> 1) & 1);
  if (rc) {
    tr.rwStart = new Int32Array(rc.length + 1);
    for (let m = 0; m < rc.length; m++) tr.rwStart[m + 1] = tr.rwStart[m] + rc[m];
  }
  return tr;
}

function treeAt(tr, k) {  // the tree after k iterations: number of points and the parent of each (-1: the start)
  const added = tr.accAt[k];
  const goalAdded = !tr.star && tr.found && k === tr.iterations;  // RRT appends the goal itself when it gets there
  const count = 1 + added + (goalAdded ? 1 : 0);
  const parent = new Int32Array(count).fill(-1);
  for (let m = 0; m < added; m++) {
    parent[m + 1] = tr.parentAdd[m];
    if (tr.rc) for (let r = tr.rwStart[m]; r < tr.rwStart[m + 1]; r++) parent[tr.rw[r]] = m + 1;  // rewired to it
  }
  if (goalAdded) parent[count - 1] = added;
  return { count, parent };
}

// RRT*: the cheapest point that sits on the goal after k iterations, and the path back to the start
// (costs from the stored angles, so within a few thousandths of a radian of the class code's costs).
function bestGoalPath(tr, tree, goal) {
  const gx = Math.round(goal[0] * 100);
  const gy = Math.round(goal[1] * 100);
  const cost = new Float64Array(tree.count).fill(NaN);
  cost[0] = 0;
  const edge = (a, b) => {
    const dx = (tr.pts[a][0] - tr.pts[b][0]) * DEG;
    const dy = (tr.pts[a][1] - tr.pts[b][1]) * DEG;
    return Math.sqrt(dx * dx + dy * dy);
  };
  const costOf = (i) => {
    const chain = [];
    for (let j = i; Number.isNaN(cost[j]); j = tree.parent[j]) chain.push(j);
    for (let s = chain.length - 1; s >= 0; s--) {
      const c = chain[s];
      cost[c] = cost[tree.parent[c]] + edge(c, tree.parent[c]);
    }
    return cost[i];
  };
  let best = -1;
  for (let i = 1; i < tree.count; i++) {
    const p = tr.pts[i];
    if (Math.round(p[0] * 100) === gx && Math.round(p[1] * 100) === gy && (best < 0 || costOf(i) < costOf(best))) best = i;
  }
  if (best < 0) return null;
  const path = [];  // a copy of the goal hanging from another copy adds no length: it is left out
  for (let j = best; j >= 0; j = tree.parent[j]) {
    const p = tr.pts[j];
    const prev = path[path.length - 1];
    if (!prev || prev[0] !== p[0] || prev[1] !== p[1]) path.push(p);
  }
  return { id: best, cost: costOf(best), path: path.reverse() };
}

function recordAt(steps, k) {  // RRT*: the best goal cost after k iterations, from its change points (null: none yet)
  let v = null;
  for (const [it, val] of steps) {
    if (it > k) break;
    v = val;
  }
  return v;
}

function f64All(b64) {  // little-endian float64, as many as the field holds (np.inf comes back as Infinity)
  const by = bytesOf(b64);
  const dv = new DataView(by.buffer, by.byteOffset, by.byteLength);
  const out = new Float64Array(by.length >> 3);
  for (let i = 0; i < out.length; i++) out[i] = dv.getFloat64(8 * i, true);
  return out;
}

// ---------------------------------------------------------------- grids of the 17th and 18th sessions

function bfsSteps(map) {  // the loop of b04_bfs_wave.py: fewest steps from S over four neighbours (-1: wall or not reached)
  const rows = map.length;
  const cols = map[0].length;
  const steps = map.map((row) => Array.from(row, () => -1));
  let s = null;
  for (let r = 0; r < rows && !s; r++) {
    for (let c = 0; c < cols; c++) if (map[r][c] === 'S') { s = [r, c]; break; }
  }
  steps[s[0]][s[1]] = 0;
  const queue = [s];
  for (let k = 0; k < queue.length; k++) {  // first in, first out (the deque of the class code)
    const [r, c] = queue[k];
    for (const [dr, dc] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const a = r + dr;
      const b = c + dc;
      if (a >= 0 && a < rows && b >= 0 && b < cols && map[a][b] !== '#' && steps[a][b] < 0) {
        steps[a][b] = steps[r][c] + 1;
        queue.push([a, b]);
      }
    }
  }
  return steps;
}

const NAV_NEIGHBORS = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];  // grid_search.NEIGHBORS

function navDescent(rem, pass, nx, ny, cell) {
  // The loop of b09_navfn.py: go to the passable neighbour with the least remaining distance (the first of equals,
  // as Python's min), with grid_search.passable_neighbors (no cutting corners). Grids are x-major; null: no descent.
  let [i, j] = cell;
  const at = (a, b) => a * ny + b;
  if (!(i >= 0 && i < nx && j >= 0 && j < ny) || !pass[at(i, j)] || !Number.isFinite(rem[at(i, j)])) return null;
  const cells = [[i, j]];
  while (rem[at(i, j)] > 0) {
    let best = null;
    for (const [di, dj] of NAV_NEIGHBORS) {
      const a = i + di;
      const b = j + dj;
      if (a >= 0 && a < nx && b >= 0 && b < ny && pass[at(a, b)] && pass[at(a, j)] && pass[at(i, b)]
        && (best === null || rem[at(a, b)] < rem[at(best[0], best[1])])) best = [a, b];
    }
    if (best === null || cells.length > nx * ny) return null;
    [i, j] = best;
    cells.push(best);
  }
  return cells;
}

// ---------------------------------------------------------------- the U-wall scene and the potential (18th session)

function wallDistance(walls, x, y) {  // u_wall_scene.distance_to_wall: [distance, unit vector away from the nearest wall]
  let best = Infinity;
  let ux = 0;
  let uy = 0;
  for (const [x0, x1, y0, y1] of walls) {
    const dx = x - Math.min(Math.max(x, x0), x1);
    const dy = y - Math.min(Math.max(y, y0), y1);
    const d = Math.sqrt(dx * dx + dy * dy);
    if (d < best) { best = d; ux = dx; uy = dy; }  // the first of equals, as np.argmin
  }
  const s = Math.max(best, 1e-9);
  return [best, ux / s, uy / s];
}

// P = { k, eta, d0, goal, walls, vmax }: ATTRACTIVE_GAIN, REPULSIVE_GAIN, REPULSIVE_RANGE, GOAL, WALLS, MAX_SPEED
function wallTerm(P, d) {  // the wall part of potential_field.potential (0 beyond d0)
  return d < P.d0 ? 0.5 * P.eta * (1 / Math.max(d, 1e-3) - 1 / P.d0) ** 2 : 0;
}

function potentialU(P, x, y) {  // potential_field.potential
  const gx = x - P.goal[0];
  const gy = y - P.goal[1];
  return 0.5 * P.k * (gx * gx + gy * gy) + wallTerm(P, wallDistance(P.walls, x, y)[0]);
}

function downhill(P, x, y) {  // potential_field.negative_gradient: -grad U
  let fx = P.k * (P.goal[0] - x);
  let fy = P.k * (P.goal[1] - y);
  let [d, ox, oy] = wallDistance(P.walls, x, y);
  if (d < P.d0) {
    d = Math.max(d, 1e-3);
    const s = P.eta * (1 / d - 1 / P.d0) / d ** 2;
    fx += s * ox;
    fy += s * oy;
  }
  return [fx, fy];
}

function limitSpeed(vx, vy, vmax) {  // pointbot.limit_speed: keep the direction, cut the size to vmax
  const s = Math.sqrt(vx * vx + vy * vy);
  return s > vmax ? [vx * (vmax / s), vy * (vmax / s)] : [vx, vy];
}

function rollBall(P, start, period, steps) {  // the walk of b08_potential.py: pos += limit_speed(-grad U) * period
  const xs = new Float64Array(steps + 1);
  const ys = new Float64Array(steps + 1);
  xs[0] = start[0];
  ys[0] = start[1];
  for (let n = 1; n <= steps; n++) {
    const [fx, fy] = downhill(P, xs[n - 1], ys[n - 1]);
    const [vx, vy] = limitSpeed(fx, fy, P.vmax);
    xs[n] = xs[n - 1] + vx * period;
    ys[n] = ys[n - 1] + vy * period;
  }
  return { xs, ys };
}

function rollEnd(P, roll, toleranceM = 0.01) {  // how a roll ends: 'goal', 'stuck' (no push left) or 'moving'
  const n = roll.xs.length - 1;
  const x = roll.xs[n];
  const y = roll.ys[n];
  const toGoal = Math.hypot(P.goal[0] - x, P.goal[1] - y);
  const [fx, fy] = downhill(P, x, y);
  const kind = toGoal < toleranceM ? 'goal' : Math.hypot(fx, fy) < 1e-3 ? 'stuck' : 'moving';
  return { kind, x, y, toGoal, toWall: wallDistance(P.walls, x, y)[0], U: potentialU(P, x, y) };
}

// ---------------------------------------------------------------- a potential for the two-link arm (not in the class code)
// The model of robotics/ch13/potential/runs/arm_potential.py (after Modern Robotics 10.6.3):
// M = { L1, L2, obstacles, link_radius, k, eta, d0 }; angles in rad, not wrapped.

const ARMPOT_FRACTIONS = [[0, 0.5], [0, 1], [1, 0.5], [1, 1]];  // control points: (link, share along it)

function armControl(M, a1, a2) {  // the control points and their Jacobians (rows x, y; columns q1, q2)
  const s1 = Math.sin(a1);
  const c1 = Math.cos(a1);
  const s12 = Math.sin(a1 + a2);
  const c12 = Math.cos(a1 + a2);
  return ARMPOT_FRACTIONS.map(([link, s]) => (link === 0
    ? { p: [s * M.L1 * c1, s * M.L1 * s1], J: [[-s * M.L1 * s1, 0], [s * M.L1 * c1, 0]] }
    : { p: [M.L1 * c1 + s * M.L2 * c12, M.L1 * s1 + s * M.L2 * s12],
      J: [[-M.L1 * s1 - s * M.L2 * s12, -s * M.L2 * s12], [M.L1 * c1 + s * M.L2 * c12, s * M.L2 * c12]] }));
}

function armPotentialU(M, a1, a2, goal) {  // 1/2 k |q - goal|^2 plus the hill at every control point and obstacle
  let hill = 0;
  for (const { p } of armControl(M, a1, a2)) {
    for (const [x, y, r] of M.obstacles) {
      const vx = p[0] - x;
      const vy = p[1] - y;
      const d = Math.sqrt(vx * vx + vy * vy) - r - M.link_radius;
      if (d < M.d0) hill += 0.5 * M.eta * (1 / Math.max(d, 1e-3) - 1 / M.d0) ** 2;
    }
  }
  const g1 = a1 - goal[0];
  const g2 = a2 - goal[1];
  return 0.5 * M.k * (g1 * g1 + g2 * g2) + hill;
}

function armForce(M, a1, a2, goal) {  // -grad U: k (goal - q) plus J_i^T F'_ij
  let f1 = M.k * (goal[0] - a1);
  let f2 = M.k * (goal[1] - a2);
  for (const { p, J } of armControl(M, a1, a2)) {
    let lx = 0;
    let ly = 0;
    for (const [x, y, r] of M.obstacles) {
      const vx = p[0] - x;
      const vy = p[1] - y;
      const centre = Math.sqrt(vx * vx + vy * vy);
      const d = centre - r - M.link_radius;
      if (d < M.d0) {
        const dd = Math.max(d, 1e-3);
        const size = M.eta * (1 / dd - 1 / M.d0) / dd ** 2;
        lx += size * (vx / centre);
        ly += size * (vy / centre);
      }
    }
    f1 += J[0][0] * lx + J[1][0] * ly;
    f2 += J[0][1] * lx + J[1][1] * ly;
  }
  return [f1, f2];
}

function armRoll(M, start, goal, steps, period, speed) {  // q_dot = F(q) cut at speed; the lowest clearance on the way
  const q1 = new Float64Array(steps + 1);
  const q2 = new Float64Array(steps + 1);
  q1[0] = start[0];
  q2[0] = start[1];
  let lowest = Infinity;
  for (let n = 1; n <= steps; n++) {
    const [f1, f2] = armForce(M, q1[n - 1], q2[n - 1], goal);
    const size = Math.sqrt(f1 * f1 + f2 * f2);
    const cut = size > speed;
    q1[n] = q1[n - 1] + (cut ? f1 * speed / Math.max(size, 1e-12) : f1) * period;
    q2[n] = q2[n - 1] + (cut ? f2 * speed / Math.max(size, 1e-12) : f2) * period;
    lowest = Math.min(lowest, armClearance(M, q1[n], q2[n]));
  }
  return { q1, q2, lowest };
}
// ---------------------------------------------------------------- the three-joint arm of lab_scene.py (cspace3)

function arm3Points(lengths, q) {  // planar forward kinematics (q in radians): base, the two inner joints, the tip
  const pts = [[0, 0]];
  let a = 0;
  for (let i = 0; i < 3; i++) {
    a += q[i];
    pts.push([pts[i][0] + lengths[i] * Math.cos(a), pts[i][1] + lengths[i] * Math.sin(a)]);
  }
  return pts;
}

function segPoint(a, b, p) {  // distance from the point p to the segment ab
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const t = Math.min(1, Math.max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)));
  return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
}

function segSeg(a, b, c, d) {  // distance between the segments ab and cd (0 when they cross)
  const cr = (u, v) => u[0] * v[1] - u[1] * v[0];
  const sub = (u, v) => [u[0] - v[0], u[1] - v[1]];
  const d1 = cr(sub(d, c), sub(a, c));
  const d2 = cr(sub(d, c), sub(b, c));
  const d3 = cr(sub(b, a), sub(c, a));
  const d4 = cr(sub(b, a), sub(d, a));
  if (d1 * d2 < 0 && d3 * d4 < 0) return 0;
  return Math.min(segPoint(c, d, a), segPoint(c, d, b), segPoint(a, b, c), segPoint(a, b, d));
}

// lab_scene.CollisionChecker.distance in the plane (m): the arm moves at the height of the pillars, so a
// capsule-cylinder pair is a segment-point distance minus both radii and the upper arm-wrist pair a segment-segment
// distance minus both radii. Returns the distance and its pair (pillar -1: the upper arm and the wrist link).
function arm3Distance(arm, pillars, q) {
  const p = arm3Points(arm.lengths, q);
  let best = { d: Infinity, link: -1, pillar: -1 };
  pillars.forEach((pl, j) => {
    for (let s = 0; s < 3; s++) {
      const d = segPoint(p[s], p[s + 1], pl.xy) - arm.radii[s] - pl.r;
      if (d < best.d) best = { d, link: s, pillar: j };
    }
  });
  const self = segSeg(p[0], p[1], p[2], p[3]) - arm.radii[0] - arm.radii[2];
  if (self < best.d) best = { d: self, link: 2, pillar: -1 };
  return best;
}

function polyline3(points) {  // cumulative lengths of a joint-space polyline (the norm of the angle differences)
  const cum = [0];
  for (let i = 1; i < points.length; i++) cum.push(cum[i - 1] + Math.hypot(...points[i].map((v, j) => v - points[i - 1][j])));
  return cum;
}

function poseAlong(points, cum, s) {  // the pose at the share s of the length of the polyline
  const target = Math.min(1, Math.max(0, s)) * cum[cum.length - 1];
  let i = 1;
  while (i < cum.length - 1 && cum[i] < target) i++;
  const seg = cum[i] - cum[i - 1];
  const f = seg > 0 ? (target - cum[i - 1]) / seg : 0;
  return points[i - 1].map((v, j) => v + f * (points[i][j] - v));
}

// MATH:END

// ---------------------------------------------------------------- colours

const VIRIDIS = ['#440154', '#472d7b', '#3b528b', '#2c728e', '#21918c', '#28ae80', '#5ec962', '#addc30', '#fde725'];
const YLGNBU = ['#ffffd9', '#edf8b1', '#c7e9b4', '#7fcdbb', '#41b6c4', '#1d91c0', '#225ea8', '#253494', '#081d58'];
const TAB = { blue: '#1f77b4', orange: '#ff7f0e', green: '#2ca02c', red: '#d62728', purple: '#9467bd' };
const POSE_COLOR = { 가: TAB.blue, 나: TAB.green, 다: TAB.red, 라: TAB.purple };
const SEAM_Q1 = '#8c5a2b';
const SEAM_Q2 = '#00897b';
const CS_FREE = '#eef2f5';  // the joint-space surface keeps the colours of the plane figure in every theme
const CS_BLOCKED = '#6c757d';
const PAL = {
  light: { bg: '#eef2f4', ink: '#14202a', muted: '#4b5a66', grid: '#778591', free: '#e3eaef', blocked: '#8f99a1',
    wall: '#6b6b6b', table: '#c9a57f', base: '#4d4d4d', ghost: '#7f8e9b', plane: '#ffffff', planeOpacity: 0.5,
    sky: '#ffffff', ground: '#8a96a0', paleMix: 0.6, path: '#ffffff', gold: '#f2c200' },
  dark: { bg: '#0e151a', ink: '#e5ecf0', muted: '#a2b1bb', grid: '#758493', free: '#2c3842', blocked: '#8d99a3',
    wall: '#9a9a9a', table: '#7d6449', base: '#b0b0b0', ghost: '#b4c0cb', plane: '#ffffff', planeOpacity: 0.3,
    sky: '#ffffff', ground: '#3a4650', paleMix: 0.5, path: '#ffffff', gold: '#f2c200' },
};

const hexRgb = (hx) => [1, 3, 5].map((i) => parseInt(hx.slice(i, i + 2), 16) / 255);

function ramp(stops) {  // sRGB values in [0, 1], linear between the stops
  const rgb = stops.map(hexRgb);
  return (t, out) => {
    const x = clamp(t, 0, 1) * (rgb.length - 1);
    const i = Math.min(Math.floor(x), rgb.length - 2);
    const f = x - i;
    for (let k = 0; k < 3; k++) out[k] = rgb[i][k] + (rgb[i + 1][k] - rgb[i][k]) * f;
    return out;
  };
}
const viridis = ramp(VIRIDIS);
const ylgnbuR = ramp(YLGNBU.slice().reverse());
const cssRgb = (c) => `rgb(${c.map((v) => Math.round(v * 255)).join(',')})`;

// ---------------------------------------------------------------- theme and motion (shared by all views)

const darkQuery = matchMedia('(prefers-color-scheme: dark)');
const motionQuery = matchMedia('(prefers-reduced-motion: reduce)');

function makeStore(read, hook) {
  const subs = new Set();
  let cur = read();
  const update = () => {
    const next = read();
    if (next !== cur) { cur = next; subs.forEach((f) => f()); }
  };
  hook(update);
  return { get: () => cur, subscribe: (f) => { subs.add(f); return () => subs.delete(f); } };
}

const themeStore = makeStore(() => {
  const t = document.documentElement.getAttribute('data-theme');  // the site's own choice wins
  const palette = document.documentElement.getAttribute('data-palette');
  if (t === 'dark' && (palette === 'black' || palette === 'catppuccin')) return palette;
  if (t === 'dark' || t === 'light') return t;
  return darkQuery.matches ? 'dark' : 'light';
}, (update) => {
  new MutationObserver(update).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-palette'] });
  darkQuery.addEventListener('change', update);
});
const motionStore = makeStore(() => motionQuery.matches, (update) => motionQuery.addEventListener('change', update));

// ---------------------------------------------------------------- styles

const CSS = `
:where(.fig3d){--f3-bg:#eef2f4;--f3-panel:#ffffff;--f3-ink:#14202a;--f3-muted:#4b5a66;--f3-rule:#c9d3d9;
  --f3-accent:#0f6b8c;--f3-accent-soft:#dceef4;--f3-label:rgba(255,255,255,.88);--f3-hit:#b3261e;--f3-safe:#1f6fb0}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) :where(.fig3d){--f3-bg:#0e151a;--f3-panel:#162028;
  --f3-ink:#e5ecf0;--f3-muted:#a2b1bb;--f3-rule:#33424d;--f3-accent:#5cc2e0;--f3-accent-soft:#113745;
  --f3-label:rgba(14,21,26,.9);--f3-hit:#ff8a80;--f3-safe:#8cc8f0}}
:root[data-theme="dark"] :where(.fig3d){--f3-bg:#0e151a;--f3-panel:#162028;--f3-ink:#e5ecf0;--f3-muted:#a2b1bb;
  --f3-rule:#33424d;--f3-accent:#5cc2e0;--f3-accent-soft:#113745;--f3-label:rgba(14,21,26,.9);--f3-hit:#ff8a80;
  --f3-safe:#8cc8f0}
:root[data-theme="dark"][data-palette] :where(.fig3d){
  --f3-bg:var(--paper);--f3-panel:var(--sheet);--f3-ink:var(--ink);--f3-muted:var(--ink-2);--f3-rule:var(--rule);
  --f3-accent:var(--accent);--f3-accent-soft:var(--accent-soft);--f3-label:color-mix(in srgb,var(--paper) 90%,transparent)}
:where(.fig3d){display:block;min-width:0;color:var(--f3-ink)}
:where(.fig3d) .fig3d-fallback{margin:0;padding:12px 14px;border:1px dashed var(--f3-rule);border-radius:8px;
  color:var(--f3-muted);font-size:14px;line-height:1.6}
:where(.fig3d) .fig3d-error{margin:8px 0 0;color:var(--f3-muted);font-size:13px}
:where(.fig3d) .fig3d-title{margin:0 0 6px;font-weight:600;font-size:15px}
:where(.fig3d) .fig3d-stage{position:relative;width:100%;aspect-ratio:4/3;max-height:72vh;overflow:hidden;
  border:1px solid var(--f3-rule);border-radius:8px;background:var(--f3-bg);touch-action:pan-y}
:where(.fig3d) .fig3d-stage:focus-visible{outline:2px solid var(--f3-accent);outline-offset:2px}
:where(.fig3d) .fig3d-labels{position:absolute;inset:0;pointer-events:none;overflow:hidden}
:where(.fig3d) .fig3d-label{position:absolute;left:0;top:0;visibility:hidden;white-space:nowrap;font-size:12px;
  line-height:1.35;padding:0 5px;border-radius:4px;background:var(--f3-label);color:var(--f3-ink)}
:where(.fig3d) .fig3d-label.is-strong{font-weight:600;border-bottom:2px solid currentColor}
:where(.fig3d) .fig3d-label.is-tick{font-size:11px;color:var(--f3-muted);padding:0;
  text-shadow:0 0 3px var(--f3-bg),0 0 2px var(--f3-bg),0 0 1px var(--f3-bg)}
:where(.fig3d) .fig3d-label.is-num{font-size:11px;padding:0 3px;font-variant-numeric:tabular-nums}
:where(.fig3d) .fig3d-label.is-probe{font-size:11px;border:1px solid var(--f3-ink)}
:where(.fig3d) .fig3d-label.is-pre{white-space:pre;line-height:1.3}
:where(.fig3d) .fig3d-label.is-back{opacity:.28}
:where(.fig3d) .fig3d-reset{position:absolute;top:8px;right:8px}
:where(.fig3d) .fig3d-help{margin:6px 0 0;font-size:12px;line-height:1.5;color:var(--f3-muted)}
:where(.fig3d) .fig3d-controls{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin:10px 0 0}
:where(.fig3d) .fig3d-range{display:flex;align-items:center;gap:8px;flex:1 1 230px;min-width:0;font-size:14px}
:where(.fig3d) .fig3d-range>span{white-space:nowrap}
:where(.fig3d) .fig3d-range input{flex:1 1 auto;min-width:0;accent-color:var(--f3-accent)}
:where(.fig3d) .fig3d-range output{min-width:5.2em;font-variant-numeric:tabular-nums;color:var(--f3-muted);
  font-size:13px}
:where(.fig3d) .fig3d-buttons{display:flex;flex-wrap:wrap;gap:6px}
:where(.fig3d) .fig3d-check,:where(.fig3d) .fig3d-select{display:inline-flex;align-items:center;gap:6px;
  font-size:14px}
:where(.fig3d) fieldset.fig3d-radios{display:flex;flex-wrap:wrap;gap:4px 14px;margin:0;padding:0;border:0;
  font-size:14px}
:where(.fig3d) fieldset.fig3d-radios legend{float:left;margin-right:10px;padding:0;color:var(--f3-muted)}
:where(.fig3d) button{font:inherit;font-size:13px;line-height:1.3;min-height:32px;padding:4px 10px;
  border:1px solid var(--f3-rule);border-radius:6px;background:var(--f3-panel);color:var(--f3-ink);cursor:pointer}
:where(.fig3d) button:hover{border-color:var(--f3-accent)}
:where(.fig3d) button:focus-visible,:where(.fig3d) input:focus-visible,:where(.fig3d) select:focus-visible{
  outline:2px solid var(--f3-accent);outline-offset:2px}
:where(.fig3d) button[aria-pressed="true"]{background:var(--f3-accent-soft);border-color:var(--f3-accent)}
:where(.fig3d) select{font:inherit;font-size:13px;min-height:32px;border:1px solid var(--f3-rule);
  border-radius:6px;background:var(--f3-panel);color:var(--f3-ink)}
:where(.fig3d) .fig3d-readout{margin:8px 0 0;font-size:14px;line-height:1.55;font-variant-numeric:tabular-nums}
:where(.fig3d) .fig3d-readout strong.is-hit{color:var(--f3-hit)}
:where(.fig3d) .fig3d-readout strong.is-safe{color:var(--f3-safe)}
:where(.fig3d) .fig3d-work{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;margin:10px 0 0}
:where(.fig3d) .fig3d-work figure{margin:0;flex:0 0 auto}
:where(.fig3d) .fig3d-work figcaption{font-size:12px;color:var(--f3-muted);text-align:center}
:where(.fig3d) .fig3d-sketch{display:block;width:150px;height:150px;border:1px solid var(--f3-rule);
  border-radius:6px;background:var(--f3-bg)}
:where(.fig3d) .fig3d-work .fig3d-readout{flex:1 1 180px;margin:0}
:where(.fig3d) .fig3d-caption{margin:10px 0 0;font-size:14px;line-height:1.65;color:var(--f3-muted)}
:where(.fig3d) .fig3d-sketch.is-large{width:220px;height:220px}
:where(.fig3d) .fig3d-readout p{margin:0 0 6px}
:where(.fig3d) .fig3d-range input:disabled,:where(.fig3d) button:disabled{opacity:.45;cursor:default}
:where(.fig3d) .fig3d-strip{display:grid;grid-template-columns:auto minmax(0,1fr);gap:2px 6px;margin:10px 0 0;
  font-size:12px;color:var(--f3-muted);font-variant-numeric:tabular-nums}
:where(.fig3d) .fig3d-strip-y{display:flex;flex-direction:column;justify-content:space-between;text-align:right}
:where(.fig3d) .fig3d-strip svg{display:block;width:100%;height:96px;border:1px solid var(--f3-rule);border-radius:4px;
  background:var(--f3-bg);cursor:pointer}
:where(.fig3d) .fig3d-strip-x{grid-column:2;display:flex;justify-content:space-between;gap:8px}
:where(.fig3d) .fig3d-strip .is-line{fill:none;stroke:var(--f3-ink);stroke-width:1.6;vector-effect:non-scaling-stroke}
:where(.fig3d) .fig3d-strip .is-zero{stroke:var(--f3-muted);stroke-dasharray:4 3;vector-effect:non-scaling-stroke}
:where(.fig3d) .fig3d-strip .is-below{fill:var(--f3-hit);opacity:.12}
:where(.fig3d) .fig3d-strip .is-band{fill:#f2c200;opacity:.3}
:where(.fig3d) .fig3d-strip .is-at{stroke:var(--f3-accent);stroke-width:2;vector-effect:non-scaling-stroke}
:where(.fig3d) .fig3d-strip .is-mark{stroke:var(--f3-hit);stroke-dasharray:3 3;vector-effect:non-scaling-stroke}
:where(.fig3d) .fig3d-seeds svg{display:block;width:100%;max-width:600px;height:auto;margin:10px 0 0}
:where(.fig3d) .fig3d-seeds-note{margin:4px 0 0;font-size:12px;line-height:1.5;color:var(--f3-muted)}
:where(.fig-pair){display:grid;gap:18px;align-items:start}
@media (min-width:900px){:where(.fig-pair){grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
:where(.fig-pair)>figure{margin:0;min-width:0}
:where(.fig-pair) img{display:block;max-width:100%;height:auto}
`;

function injectCss() {
  if (document.getElementById('fig3d-css')) return;
  const s = document.createElement('style');
  s.id = 'fig3d-css';
  s.textContent = CSS;
  document.head.appendChild(s);
}

// ---------------------------------------------------------------- start: WebGL check, lazy loading

function hasWebGL() {
  try {
    const c = document.createElement('canvas');
    return Boolean(c.getContext('webgl2') || c.getContext('webgl'));
  } catch {
    return false;
  }
}

let kitPromise = null;
function loadKit() {
  if (!kitPromise) {
    kitPromise = Promise.all([
      import('react'), import('react-dom/client'), import('three'), import('@react-three/fiber'),
      import('three/examples/jsm/controls/OrbitControls.js'),
    ]).then(([React, ReactDOM, THREE, Fiber, OC]) => {
      registry.react = React.version;
      registry.three = THREE.REVISION;
      return buildKit({ React, createRoot: ReactDOM.createRoot, THREE, Fiber, OrbitControls: OC.OrbitControls });
    });
  }
  return kitPromise;
}

async function mount(el) {
  const name = el.dataset.fig;
  const fallback = el.querySelector('.fig3d-fallback');
  try {
    const [kit, data] = await Promise.all([loadKit(), fetch(el.dataset.src).then((r) => {
      if (!r.ok) throw new Error(`${r.status} ${el.dataset.src}`);
      return r.json();
    })]);
    if (!kit.has(name)) throw new Error(`unknown view ${name}`);
    let key = name;
    for (let i = 2; registry.views[key]; i++) key = `${name}-${i}`;
    // uid is the key in the registry (sampling, sampling-2, ...): radio groups are named with it, so two views of
    // one kind on a page (a deck viewer can show one view beside several slides) do not share a group.
    const entry = { el, uid: key, canvas: null, ready: false, invalidate: () => {}, api: {} };
    registry.views[key] = entry;
    const host = document.createElement('div');
    host.className = 'fig3d-root';
    el.appendChild(host);
    if (fallback) fallback.hidden = true;
    kit.render(host, name, data, entry);
  } catch (err) {
    if (fallback) fallback.hidden = false;
    const p = document.createElement('p');
    p.className = 'fig3d-error';
    p.textContent = '3차원 그림을 불러오지 못했습니다. 옆의 평면 그림이 같은 내용을 보여 줍니다.';
    el.appendChild(p);
    console.error('fig3d:', name, err);
  }
}

function start() {
  injectCss();
  const els = [...document.querySelectorAll('.fig3d[data-fig][data-src]')];
  if (!els.length || !hasWebGL()) return;  // the page's fallback text stays
  // A view is built once it has been near the screen for 150 ms. A reader who jumps or flicks past twelve views does not
  // wait for twelve canvases, and what is passed does not grow and push the page under a scroll that is still going on.
  const waiting = new Map();
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      clearTimeout(waiting.get(e.target));
      if (e.isIntersecting) waiting.set(e.target, setTimeout(() => { io.unobserve(e.target); mount(e.target); }, 150));
    }
  }, { rootMargin: '250px 0px' });
  els.forEach((el) => io.observe(el));
}

// ---------------------------------------------------------------- the React Three Fiber kit

function buildKit({ React, createRoot, THREE, Fiber, OrbitControls }) {
  const h = React.createElement;
  const { useState, useEffect, useLayoutEffect, useMemo, useRef, useSyncExternalStore, useId } = React;

  // The standalone demo supplies light and dark. The site also supplies two dark palettes through CSS.
  function usePalette(theme) {
    return useMemo(() => {
      if (theme === 'light' || theme === 'dark') return PAL[theme];
      const css = getComputedStyle(document.documentElement);
      const token = (name) => css.getPropertyValue(name).trim();
      return { ...PAL.dark, bg: token('--paper'), ink: token('--ink'), muted: token('--ink-2'),
        grid: token('--ink-2'), free: token('--sheet') };
    }, [theme]);
  }

  const { Canvas, useFrame, useThree } = Fiber;
  const UP = new THREE.Vector3(0, 1, 0);
  const ANCHOR = { above: 'translate(-50%, calc(-100% - 7px))', below: 'translate(-50%, 7px)',
    left: 'translate(calc(-100% - 7px), -50%)', right: 'translate(7px, -50%)', center: 'translate(-50%, -50%)',
    belowLeft: 'translate(calc(-100% + 4px), 7px)' };  // below the point, ending at it (clear of ticks to its right)

  const setSrgb = (c, rgb) => c.setRGB(rgb[0], rgb[1], rgb[2], THREE.SRGBColorSpace);
  const setHex = (c, hx) => setSrgb(c, hexRgb(hx));

  function useLoop(active, fn) {  // requestAnimationFrame loop while active; fn(dt) returns false to stop
    const ref = useRef(fn);
    ref.current = fn;
    useEffect(() => {
      if (!active) return undefined;
      let id = 0;
      let last = performance.now();
      const step = (now) => {
        const dt = Math.min(Math.max(now - last, 0) / 1000, 0.1);  // the first frame can carry a time before this effect
        last = now;
        if (ref.current(dt) !== false) id = requestAnimationFrame(step);
      };
      id = requestAnimationFrame(step);
      return () => cancelAnimationFrame(id);
    }, [active]);
  }

  function useDisposable(make, deps) {
    const obj = useMemo(make, deps);
    useEffect(() => () => obj.dispose(), [obj]);
    return obj;
  }

  // ---------------------------------------------------------------- scene helpers (inside the Canvas)

  function orbitBy(ctl, dAz, dPol, scale) {
    const off = ctl.object.position.clone().sub(ctl.target);
    const sph = new THREE.Spherical().setFromVector3(off);
    sph.theta += dAz;
    sph.phi = clamp(sph.phi + dPol, 0.08, Math.PI - 0.08);
    sph.radius = clamp(sph.radius * scale, ctl.minDistance, ctl.maxDistance);
    off.setFromSpherical(sph);
    ctl.object.position.copy(ctl.target).add(off);
    ctl.object.lookAt(ctl.target);
    ctl.update();
  }

  function Orbit({ target, dist, reduced, zoom, ctlRef }) {
    const { camera, gl, invalidate } = useThree();
    const ctl = useMemo(() => new OrbitControls(camera, gl.domElement), [camera, gl]);
    useEffect(() => {
      ctl.target.set(target[0], target[1], target[2]);
      ctl.minDistance = dist[0];
      ctl.maxDistance = dist[1];
      ctl.update();
      ctl.saveState();
      gl.domElement.style.touchAction = 'pan-y';  // a vertical swipe scrolls the page on a phone
      const onChange = () => invalidate();
      ctl.addEventListener('change', onChange);
      ctlRef.current = ctl;
      return () => { ctl.removeEventListener('change', onChange); ctl.dispose(); };
    }, [ctl]);
    useEffect(() => { ctl.enableDamping = !reduced; ctl.dampingFactor = 0.14; }, [ctl, reduced]);
    useEffect(() => { ctl.enableZoom = zoom; }, [ctl, zoom]);
    useFrame(() => { if (ctl.enableDamping) ctl.update(); });
    return null;
  }

  function LabelSync({ layerRef, labels }) {
    const { invalidate } = useThree();
    const tmp = useMemo(() => ({ v: new THREE.Vector3(), d: new THREE.Vector3(), n: new THREE.Vector3() }), []);
    useEffect(() => { invalidate(); }, [labels, invalidate]);
    useFrame((state) => {
      const layer = layerRef.current;
      if (!layer) return;
      const byId = new Map(labels.map((l) => [l.id, l]));
      const { width, height } = state.size;
      for (const el of layer.children) {
        const l = byId.get(el.dataset.id);
        if (!l) continue;
        tmp.v.set(l.pos[0], l.pos[1], l.pos[2]);
        let back = false;
        if (l.normal) {
          tmp.d.copy(tmp.v).sub(state.camera.position).normalize();
          back = tmp.d.dot(tmp.n.set(l.normal[0], l.normal[1], l.normal[2])) > 0.05;
        }
        tmp.v.project(state.camera);
        const off = tmp.v.z > 1 || Math.abs(tmp.v.x) > 1.02 || Math.abs(tmp.v.y) > 1.02;
        el.style.visibility = off ? 'hidden' : 'visible';
        el.classList.toggle('is-back', back);
        const x = ((tmp.v.x + 1) / 2) * width;
        const y = ((1 - tmp.v.y) / 2) * height;
        el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) ${ANCHOR[l.anchor || 'above']}`;
      }
    });
    return null;
  }

  function ReadyFlag({ entry }) {
    useFrame(() => { if (!entry.ready) entry.ready = true; });
    return null;
  }

  // A polyline drawn as instanced cylinders with a sphere at every joint (WebGL lines are one pixel wide).
  function PolyTube({ points, radius, color, opacity = 1, joints = true }) {
    const segRef = useRef();
    const jointRef = useRef();
    const { invalidate } = useThree();
    const nSeg = Math.max(points.length - 1, 1);
    const nJoint = Math.max(points.length, 1);
    useLayoutEffect(() => {
      const o = new THREE.Object3D();
      const a = new THREE.Vector3();
      const b = new THREE.Vector3();
      const dir = new THREE.Vector3();
      const seg = segRef.current;
      for (let i = 0; i < points.length - 1; i++) {
        a.fromArray(points[i]);
        b.fromArray(points[i + 1]);
        dir.subVectors(b, a);
        const len = dir.length();
        o.position.addVectors(a, b).multiplyScalar(0.5);
        if (len > 1e-9) o.quaternion.setFromUnitVectors(UP, dir.divideScalar(len));
        o.scale.set(radius, Math.max(len, 1e-6), radius);
        o.updateMatrix();
        seg.setMatrixAt(i, o.matrix);
      }
      seg.count = Math.max(points.length - 1, 0);
      seg.instanceMatrix.needsUpdate = true;
      if (jointRef.current) {
        const jm = jointRef.current;
        o.quaternion.identity();
        o.scale.setScalar(radius);
        for (let i = 0; i < points.length; i++) {
          o.position.fromArray(points[i]);
          o.updateMatrix();
          jm.setMatrixAt(i, o.matrix);
        }
        jm.count = points.length;
        jm.instanceMatrix.needsUpdate = true;
      }
      invalidate();
    }, [points, radius]);
    const mat = { color, roughness: 0.55, transparent: opacity < 1, opacity, depthWrite: opacity >= 1 };
    return h('group', null,
      h('instancedMesh', { ref: segRef, key: `s${nSeg}`, args: [null, null, nSeg], frustumCulled: false },
        h('cylinderGeometry', { args: [1, 1, 1, 8, 1, true] }), h('meshStandardMaterial', mat)),
      joints ? h('instancedMesh', { ref: jointRef, key: `j${nJoint}`, args: [null, null, nJoint], frustumCulled: false },
        h('sphereGeometry', { args: [1, 10, 8] }), h('meshStandardMaterial', mat)) : null);
  }

  function Ball({ pos, r, color, opacity = 1 }) {
    return h('mesh', { position: pos },
      h('sphereGeometry', { args: [r, 20, 14] }),
      h('meshStandardMaterial', { color, roughness: 0.45, transparent: opacity < 1, opacity }));
  }

  function Polyline({ points, color, opacity = 1, loop = false }) {
    const geo = useDisposable(() => new THREE.BufferGeometry().setFromPoints(
      points.map((p) => new THREE.Vector3(p[0], p[1], p[2]))), [points]);
    return h(loop ? 'lineLoop' : 'line', { geometry: geo },
      h('lineBasicMaterial', { color, transparent: opacity < 1, opacity }));
  }

  // Height surface on a grid: vertex (i, j) at index i * ny + j (x-major, as in the data files).
  function gridGeometry(nx, ny, posAt, colorAt, valid) {
    const m = nx * ny;
    const pos = new Float32Array(m * 3);
    const col = new Float32Array(m * 3);
    const p = [0, 0, 0];
    const c = new THREE.Color();
    for (let i = 0; i < nx; i++) {
      for (let j = 0; j < ny; j++) {
        const k = i * ny + j;
        posAt(i, j, p);
        pos[3 * k] = p[0]; pos[3 * k + 1] = p[1]; pos[3 * k + 2] = p[2];
        colorAt(i, j, c);
        col[3 * k] = c.r; col[3 * k + 1] = c.g; col[3 * k + 2] = c.b;
      }
    }
    const idx = [];
    for (let i = 0; i < nx - 1; i++) {
      for (let j = 0; j < ny - 1; j++) {
        const a = i * ny + j;
        const b = a + ny;
        const cc = b + 1;
        const d = a + 1;
        if (valid && !(valid(a) && valid(b) && valid(cc) && valid(d))) continue;
        idx.push(a, b, cc, a, cc, d);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    g.computeBoundingSphere();
    return g;
  }

  // Base rectangle and tick labels of a height map whose plane is (X(x), Y, Z(y)). The labels sit on the
  // front and left edges of the surface (heightAt), so that they stay next to what they name.
  function planeFrame({ xr, yr, X, Z, xticks, yticks, xname, yname, heightAt = () => 0, prefix = 'f' }) {
    const corners = [[xr[0], yr[0]], [xr[1], yr[0]], [xr[1], yr[1]], [xr[0], yr[1]]].map(([x, y]) => [X(x), 0, Z(y)]);
    const at = (x, y) => [X(x), heightAt(x, y), Z(y)];
    const labels = [
      ...xticks.map((v) => ({ id: `${prefix}x${v}`, text: minus(v), pos: at(v, yr[0]), cls: 'is-tick', anchor: 'below' })),
      ...yticks.map((v) => ({ id: `${prefix}y${v}`, text: minus(v), pos: at(xr[0], v), cls: 'is-tick', anchor: 'left' })),
      { id: `${prefix}xn`, text: xname, pos: at(xr[1], yr[0]), cls: 'is-tick', anchor: 'right' },
      { id: `${prefix}yn`, text: yname, pos: at(xr[0], yr[1]), cls: 'is-tick', anchor: 'right' },
    ];
    return { corners, labels };
  }

  // ---------------------------------------------------------------- the stage shared by every view

  // ctlRef (optional) receives the OrbitControls, onReset (optional) runs after "처음 시점", and help (optional) is
  // a sentence added to the help line under the canvas.
  function Stage({ entry, data, theme, reduced, visible, camera, target, dist, labels = [], children, controls,
    below, frameloop = 'demand', ctlRef: outerCtl, onReset, help }) {
    const pal = usePalette(theme);
    const stageRef = useRef(null);
    const layerRef = useRef(null);
    const innerCtl = useRef(null);
    const ctlRef = outerCtl || innerCtl;
    const [focused, setFocused] = useState(false);
    // A browser keeps a limited number of WebGL contexts (16 on a desktop, 8 on Android). When a page asks for more, it
    // takes one away from a view that has rested: on a phone, a page with twelve views loses the first ones on the way
    // down. Such a view gets a new canvas, and with it a new context, as soon as it is near the screen again.
    const [canvasNo, setCanvasNo] = useState(0);
    const lost = useRef(false);
    const near = useRef(visible);
    near.current = visible;
    const renew = () => {
      if (!lost.current || !near.current) return;
      lost.current = false;
      entry.canvas = null;  // the old canvas reports a loss once more when it is taken down
      setCanvasNo((n) => n + 1);
    };
    useEffect(renew, [visible]);
    const onCreated = (st) => {
      const canvas = st.gl.domElement;
      entry.canvas = canvas;
      entry.invalidate = () => st.invalidate();
      canvas.addEventListener('webglcontextlost', () => {
        if (entry.canvas !== canvas) return;
        lost.current = true;
        setTimeout(() => { if (entry.canvas === canvas) renew(); }, 1000);  // on screen: the browser may restore it first
      });
      canvas.addEventListener('webglcontextrestored', () => {
        if (entry.canvas !== canvas) return;
        lost.current = false;
        st.invalidate();
      });
    };
    const onKeyDown = (e) => {
      const ctl = ctlRef.current;
      if (!ctl || e.target !== e.currentTarget) return;
      const step = Math.PI / 18;
      const moves = { ArrowLeft: [step, 0, 1], ArrowRight: [-step, 0, 1], ArrowUp: [0, -0.8 * step, 1],
        ArrowDown: [0, 0.8 * step, 1], '+': [0, 0, 0.85], '=': [0, 0, 0.85], '-': [0, 0, 1 / 0.85], _: [0, 0, 1 / 0.85] };
      const mv = moves[e.key];
      if (!mv) return;
      e.preventDefault();
      orbitBy(ctl, mv[0], mv[1], mv[2]);
    };
    const reset = () => {
      const ctl = ctlRef.current;
      if (ctl) ctl.reset();
      if (onReset) onReset();
      entry.invalidate();
    };
    const onPointerDown = () => {
      const st = stageRef.current;
      if (st && !st.contains(document.activeElement)) st.focus({ preventScroll: true });
    };
    return h('div', { className: 'fig3d-body' },
      data.title ? h('p', { className: 'fig3d-title' }, data.title) : null,
      h('div', {
        className: 'fig3d-stage', ref: stageRef, tabIndex: 0, role: 'group', 'aria-roledescription': '3차원 그림',
        'aria-label': `${data.alt}. 화살표 키로 돌리고 +, - 키로 크기를 바꿉니다.`, onKeyDown, onPointerDown,
        onFocus: () => setFocused(true),
        onBlur: (e) => { if (!e.currentTarget.contains(e.relatedTarget)) setFocused(false); },
      },
      h(Canvas, {
        key: canvasNo, flat: true, dpr: [1, 2], frameloop: visible ? frameloop : 'never',
        camera: { position: camera, fov: 40, near: 0.02, far: 400 },
        gl: { antialias: true, preserveDrawingBuffer: TEST },
        onCreated,
      },
      h('color', { attach: 'background', args: [pal.bg] }),
      h('hemisphereLight', { args: [pal.sky, pal.ground, 1.5] }),
      h('directionalLight', { position: [4, 9, 6], intensity: 1.5 }),
      h(Orbit, { target, dist, reduced, zoom: focused, ctlRef }),
      h(LabelSync, { layerRef, labels }),
      h(ReadyFlag, { entry }),
      children),
      h('div', { className: 'fig3d-labels', ref: layerRef, 'aria-hidden': 'true' },
        labels.map((l) => h('span', {
          key: l.id, 'data-id': l.id, className: `fig3d-label${l.cls ? ` ${l.cls}` : ''}`,
          style: l.color ? { color: l.color } : undefined,
        }, l.text))),
      h('button', { type: 'button', className: 'fig3d-reset', onClick: reset }, '처음 시점')),
      h('p', { className: 'fig3d-help' },
        '끌어서 돌립니다(휴대폰은 가로로 끕니다). 그림을 한 번 누른 뒤에는 휠이나 두 손가락으로 크기를 바꿉니다. '
        + '그림을 고른 뒤 화살표 키와 +, - 키도 씁니다.' + (help ? ` ${help}` : '')),
      controls ? h('div', { className: 'fig3d-controls' }, controls) : null,
      below || null,
      h('p', { className: 'fig3d-caption' }, data.caption));
  }

  function Range({ label, min, max, step, value, onChange, text, valueText, list, disabled }) {
    return h('label', { className: 'fig3d-range' },
      h('span', null, label),
      h('input', { type: 'range', min, max, step, value, list, disabled, 'aria-valuetext': valueText || text,
        onChange: (e) => onChange(Number(e.target.value)) }),
      h('output', null, text));
  }

  // ---------------------------------------------------------------- 16th session: joint space folded into a torus

  // (u, v) in [0, 1]^2 is (q1, q2) from -180 to 180 degrees; t in [0, 2]: 0 square, 1 cylinder, 2 torus.
  // The flat square lies in the x-z plane (q1 to the right, q2 away from the viewer). First the v (q2)
  // direction rolls downward (radius 1/a) into a cylinder along x, so the near and far edges meet; then
  // the cylinder's axis, held at its left end (q1 = -180), bends backward into a ring (radius (1+b)/b)
  // and is stretched by (1 + b) so that its two ends meet at the front. The far half of the square
  // (q2 > 0) becomes the inner side of the ring, and around q1 = 0, at the back, it faces the viewer.
  // The torus is therefore not an isometric copy of the square: it shows only which edges join.
  function foldAt(u, v, t, o) {
    const a = clamp(t, 0, 1);
    const b = clamp(t - 1, 0, 1);
    const sv = (v - 0.5) * TAU;
    let cz;
    let cy;
    let nz;
    let ny;
    if (a < 1e-6) { cz = -sv; cy = 0; nz = 0; ny = 1; } else {
      const rho = 1 / a;
      const phi = sv * a;
      const s = Math.sin(phi);
      const c = Math.cos(phi);
      cz = -rho * s; cy = -rho * (1 - c); nz = -s; ny = c;
    }
    const len = TAU * (1 + b);
    if (b < 1e-6) {
      o[0] = (u - 0.5) * len; o[1] = cy; o[2] = cz; o[3] = 0; o[4] = ny; o[5] = nz;
    } else {
      const P = (1 + b) / b;
      const psi = (u * len) / P;  // arc length from the left end over the ring radius
      const sp = Math.sin(psi);
      const cp = Math.cos(psi);
      const R = P + cz;
      o[0] = -len / 2 + R * sp; o[1] = cy; o[2] = -P + R * cp;
      o[3] = nz * sp; o[4] = ny; o[5] = nz * cp;
    }
    return o;
  }

  function foldModel(t) {
    const o = new Float64Array(6);
    const lo = [Infinity, Infinity, Infinity];
    const hi = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i <= 48; i++) {
      for (let j = 0; j <= 48; j++) {
        foldAt(i / 48, j / 48, t, o);
        for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], o[k]); hi[k] = Math.max(hi[k], o[k]); }
      }
    }
    const c = [0, 1, 2].map((k) => (lo[k] + hi[k]) / 2);
    const uvOf = (q1, q2) => [(q1 + 180) / 360, (q2 + 180) / 360];
    return {
      t, c,
      at(q1, q2, lift = 0) {
        const [u, v] = uvOf(q1, q2);
        foldAt(u, v, t, o);
        return [o[0] + o[3] * lift - c[0], o[1] + o[4] * lift - c[1], o[2] + o[5] * lift - c[2]];
      },
      normal(q1, q2) {
        const [u, v] = uvOf(q1, q2);
        foldAt(u, v, t, o);
        return [o[3], o[4], o[5]];
      },
    };
  }

  const CS_N = 120;

  function foldGeometry(n) {
    const m = (n + 1) * (n + 1);
    const uv = new Float32Array(m * 2);
    for (let j = 0; j <= n; j++) {
      for (let i = 0; i <= n; i++) { const k = j * (n + 1) + i; uv[2 * k] = i / n; uv[2 * k + 1] = j / n; }
    }
    const idx = [];
    for (let j = 0; j < n; j++) {
      for (let i = 0; i < n; i++) {
        const a = j * (n + 1) + i;
        const c = a + n + 1;
        idx.push(a, a + 1, c + 1, a, c + 1, c);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(m * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(m * 3), 3));
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setIndex(idx);
    return g;
  }

  function applyFold(g, n, fm) {
    const p = g.attributes.position.array;
    const nr = g.attributes.normal.array;
    const o = new Float64Array(6);
    for (let j = 0; j <= n; j++) {
      for (let i = 0; i <= n; i++) {
        const k = 3 * (j * (n + 1) + i);
        foldAt(i / n, j / n, fm.t, o);
        p[k] = o[0] - fm.c[0]; p[k + 1] = o[1] - fm.c[1]; p[k + 2] = o[2] - fm.c[2];
        nr[k] = o[3]; nr[k + 1] = o[4]; nr[k + 2] = o[5];
      }
    }
    g.attributes.position.needsUpdate = true;
    g.attributes.normal.needsUpdate = true;
    g.computeBoundingSphere();
    g.computeBoundingBox();
  }

  // 360 x 360 texels: texel i is q = -180 + i degrees (q = 180 is the same pose); a half-texel offset puts
  // every texel centre on its grid angle and RepeatWrapping joins the seam.
  function cspaceTexture(blocked, n, tint) {  // tint(q1, q2, isBlocked) may return another [r, g, b] (0 to 255)
    const N = n - 1;
    const buf = new Uint8Array(N * N * 4);
    const free = hexRgb(CS_FREE).map((x) => Math.round(x * 255));
    const blk = hexRgb(CS_BLOCKED).map((x) => Math.round(x * 255));
    for (let i = 0; i < N; i++) {
      for (let j = 0; j < N; j++) {
        const b = blocked[i * n + j] === 1;
        const c = (tint && tint(i - 180, j - 180, b)) || (b ? blk : free);
        const k = (j * N + i) * 4;
        buf[k] = c[0]; buf[k + 1] = c[1]; buf[k + 2] = c[2]; buf[k + 3] = 255;
      }
    }
    const tx = new THREE.DataTexture(buf, N, N, THREE.RGBAFormat);
    tx.colorSpace = THREE.SRGBColorSpace;
    tx.wrapS = THREE.RepeatWrapping;
    tx.wrapT = THREE.RepeatWrapping;
    tx.magFilter = THREE.NearestFilter;
    tx.minFilter = THREE.LinearFilter;
    tx.generateMipmaps = false;
    tx.offset.set(0.5 / N, 0.5 / N);
    tx.needsUpdate = true;
    return tx;
  }

  const range = (a, b, s) => { const out = []; for (let v = a; v <= b + 1e-9; v += s) out.push(v); return out; };

  function foldText(f) {
    if (f <= 0) return '평면';
    if (f < 100) return '원기둥으로 접는 중';
    if (f === 100) return '원기둥';
    if (f < 200) return '고리로 접는 중';
    return '고리';
  }

  function ArmSketch({ arm, q, hit, pal }) {
    const a = q[0] * DEG;
    const b = (q[0] + q[1]) * DEG;
    const e = [arm.L1 * Math.cos(a), arm.L1 * Math.sin(a)];
    const t = [e[0] + arm.L2 * Math.cos(b), e[1] + arm.L2 * Math.sin(b)];
    const col = hit ? TAB.red : TAB.blue;
    const w = 2 * arm.link_radius;
    return h('svg', { className: 'fig3d-sketch', viewBox: '-0.8 -0.8 1.6 1.6', role: 'img',
      'aria-label': `위에서 본 팔: 어깨 ${fmtDeg(q[0])}, 팔꿈치 ${fmtDeg(q[1])} 자세와 장애물 세 개` },
    h('g', { transform: 'scale(1,-1)' },
      h('circle', { cx: 0, cy: 0, r: arm.L1 + arm.L2, fill: 'none', stroke: pal.grid, strokeWidth: 0.006,
        strokeDasharray: '0.03 0.03' }),
      arm.obstacles.map(([x, y, r], i) => h('circle', { key: i, cx: x, cy: y, r, fill: pal.blocked })),
      h('line', { x1: 0, y1: 0, x2: e[0], y2: e[1], stroke: col, strokeWidth: w, strokeLinecap: 'round' }),
      h('line', { x1: e[0], y1: e[1], x2: t[0], y2: t[1], stroke: col, strokeWidth: w, strokeLinecap: 'round' }),
      h('circle', { cx: 0, cy: 0, r: 0.03, fill: pal.ink }),
      h('circle', { cx: e[0], cy: e[1], r: 0.016, fill: pal.bg, stroke: col, strokeWidth: 0.008 })));
  }

  function CspaceView({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const n = data.grid.n;
    const blocked = useMemo(() => bitsOf(data.grid.bits, n * n), [data]);
    const isBlocked = (q1, q2) => blocked[(q1 + 180) * n + (q2 + 180)] === 1;
    const [fold, setFold] = useState(200);
    const [probe, setProbeState] = useState(data.poses[0].q);
    const [roadmap, setRoadmap] = useState(false);
    const foldRef = useRef(fold);
    foldRef.current = fold;
    const probeRef = useRef(probe);
    probeRef.current = probe;
    const tween = useRef(0);
    const stopTween = () => { cancelAnimationFrame(tween.current); tween.current = 0; };
    useEffect(() => stopTween, []);
    const setProbe = (a, b) => {
      const q = [clamp(Math.round(a), -180, 180), clamp(Math.round(b), -180, 180)];
      if (q[0] !== probeRef.current[0] || q[1] !== probeRef.current[1]) setProbeState(q);
    };
    const animateTo = (target) => {
      stopTween();
      const from = foldRef.current;
      if (reduced || from === target) { setFold(target); return; }
      const dur = 450 + 9 * Math.abs(target - from);
      const t0 = performance.now();
      const step = (now) => {
        const s = clamp((now - t0) / dur, 0, 1);
        const e = s < 0.5 ? 2 * s * s : 1 - 2 * (1 - s) * (1 - s);
        setFold(s < 1 ? Math.round((from + (target - from) * e) * 10) / 10 : target);
        tween.current = s < 1 ? requestAnimationFrame(step) : 0;
      };
      tween.current = requestAnimationFrame(step);
    };
    useEffect(() => {
      entry.api = {
        setFold: (f) => { stopTween(); setFold(clamp(Number(f), 0, 200)); },
        setProbe: (a, b) => setProbe(a, b),
        state: () => ({ fold: foldRef.current, probe: probeRef.current.slice(),
          clearance: armClearance(data.arm, probeRef.current[0] * DEG, probeRef.current[1] * DEG) }),
      };
    });

    const fm = useMemo(() => foldModel(fold / 100), [fold]);
    const geom = useDisposable(() => foldGeometry(CS_N), []);
    useLayoutEffect(() => { applyFold(geom, CS_N, fm); entry.invalidate(); }, [geom, fm]);
    const tex = useDisposable(() => cspaceTexture(blocked, n), [blocked]);

    const ov = useMemo(() => {
      const along = range(-180, 180, 3);
      return {
        seamQ1: [-180, 180].map((q1) => along.map((q2) => fm.at(q1, q2, 0.02))),
        seamQ2: [-180, 180].map((q2) => along.map((q1) => fm.at(q1, q2, 0.02))),
        straight: data.straight.points.map(([a, b]) => fm.at(a, b, 0.045)),
        prm: densify(data.prm.path, 2).map(([a, b]) => fm.at(a, b, 0.05)),
        poses: data.poses.map((p) => fm.at(p.q[0], p.q[1], 0.1)),
      };
    }, [fm, data]);
    const road = useMemo(() => {
      if (!roadmap) return null;
      const pts = data.prm.points;
      const E = data.prm.edges;
      const seg = [];
      for (let k = 0; k < E.length; k += 2) {
        const piece = densify([pts[E[k]], pts[E[k + 1]]], 4).map(([a, b]) => fm.at(a, b, 0.02));
        for (let s = 1; s < piece.length; s++) seg.push(...piece[s - 1], ...piece[s]);
      }
      const nodes = [];
      for (const [a, b] of pts) nodes.push(...fm.at(a, b, 0.03));
      return { seg: new Float32Array(seg), nodes: new Float32Array(nodes) };
    }, [roadmap, fm, data]);

    const hit = isBlocked(probe[0], probe[1]);
    const clr = armClearance(data.arm, probe[0] * DEG, probe[1] * DEG);
    const probePos = fm.at(probe[0], probe[1], 0.11);
    const nrm = (q1, q2) => fm.normal(q1, q2);
    const tick = (id, q1, q2, text) => ({ id, text, pos: fm.at(q1, q2, 0.06), normal: nrm(q1, q2), cls: 'is-tick', anchor: 'center' });
    // tick labels run along q2 = -90 (for q1) and q1 = -90 (for q2), away from the poses of the class code
    const s1 = L.q1.split(' ').pop();
    const s2 = L.q2.split(' ').pop();
    const q2Joined = fold >= 90;  // the first step joins q2 = -180 and 180
    const q1Joined = fold >= 190;  // the second step joins q1 = -180 and 180
    const onPose = data.poses.some((p) => p.q[0] === probe[0] && p.q[1] === probe[1]);
    const labels = [
      tick('tc', -90, -90, `${s1} ${fmtDeg(-90)}, ${s2} ${fmtDeg(-90)}`),
      tick('t1z', 0, -90, `${s1} 0°`), tick('t1p', 90, -90, `${s1} ${fmtDeg(90)}`),
      ...(q1Joined ? [tick('t1j', -180, -90, `${s1} ±180°`)]
        : [tick('t1m', -180, -90, `${s1} ${fmtDeg(-180)}`), tick('t1e', 180, -90, `${s1} ${fmtDeg(180)}`)]),
      tick('t2z', -90, 0, `${s2} 0°`), tick('t2p', -90, 90, `${s2} ${fmtDeg(90)}`),
      ...(q2Joined ? [tick('t2j', -90, -180, `${s2} ±180°`)]
        : [tick('t2m', -90, -180, `${s2} ${fmtDeg(-180)}`), tick('t2e', -90, 180, `${s2} ${fmtDeg(180)}`)]),
      ...data.poses.map((p, i) => ({
        id: `pose${p.name}`, text: p.name === '가' ? L.start : p.name === '나' ? L.goal : p.name,
        pos: ov.poses[i], normal: nrm(p.q[0], p.q[1]), cls: 'is-strong', color: theme !== 'light' ? undefined : POSE_COLOR[p.name],
      })),
      ...(onPose ? [] : [{ id: 'probe', text: `${fmtDeg(probe[0])}, ${fmtDeg(probe[1])}`, pos: probePos,
        normal: nrm(probe[0], probe[1]), cls: 'is-probe', anchor: 'below' }]),
    ];

    const pick = (uv) => { if (uv) setProbe(uv.x * 360 - 180, uv.y * 360 - 180); };
    const surface = h('mesh', {
      key: 'surface', geometry: geom,
      onPointerMove: (e) => {
        const ne = e.nativeEvent;
        if (ne && ne.pointerType === 'mouse' && ne.buttons === 0) pick(e.uv);
      },
      onClick: (e) => { if (!(e.delta > 6)) pick(e.uv); },
    }, h('meshLambertMaterial', { map: tex, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1,
      polygonOffsetUnits: 1 }));
    const hitColors = useMemo(() => data.straight.hit.map((x) => (x ? TAB.red : TAB.blue)), [data]);
    const straightBalls = h(InstancedBalls, { points: ov.straight, colors: hitColors, r: 0.068 });

    const scene = [
      surface,
      ...ov.seamQ1.map((pts, i) => h(PolyTube, { key: `s1${i}`, points: pts, radius: 0.028, color: SEAM_Q1, joints: false })),
      ...ov.seamQ2.map((pts, i) => h(PolyTube, { key: `s2${i}`, points: pts, radius: 0.028, color: SEAM_Q2, joints: false })),
      h(PolyTube, { key: 'line', points: ov.straight, radius: 0.022, color: '#33414c', joints: false }),
      h(React.Fragment, { key: 'balls' }, straightBalls),
      h(PolyTube, { key: 'prm', points: ov.prm, radius: 0.045, color: TAB.orange }),
      ...data.poses.map((p, i) => h(Ball, { key: `p${p.name}`, pos: ov.poses[i], r: 0.12, color: POSE_COLOR[p.name] })),
      h('mesh', { key: 'probe', position: probePos },
        h('sphereGeometry', { args: [0.09, 20, 14] }),
        h('meshStandardMaterial', { color: hit ? TAB.red : '#ffffff', emissive: hit ? '#400000' : '#202020', roughness: 0.35 })),
      road ? h('lineSegments', { key: `road${fold}`, frustumCulled: false },
        h('bufferGeometry', null, h('bufferAttribute', { attach: 'attributes-position', args: [road.seg, 3] })),
        h('lineBasicMaterial', { color: pal.ink, transparent: true, opacity: 0.35 })) : null,
      road ? h('points', { key: `nodes${fold}`, frustumCulled: false },
        h('bufferGeometry', null, h('bufferAttribute', { attach: 'attributes-position', args: [road.nodes, 3] })),
        h('pointsMaterial', { color: pal.ink, size: 3, sizeAttenuation: false })) : null,
    ];

    const controls = [
      h('div', { key: 'fold', className: 'fig3d-range-row', style: { display: 'contents' } },
        h(Range, { label: L.fold, min: 0, max: 200, step: 1, value: Math.round(fold), text: foldText(Math.round(fold)),
          onChange: (v) => { stopTween(); setFold(v); } }),
        h('div', { className: 'fig3d-buttons', role: 'group', 'aria-label': '접기 단계' },
          [[0, L.flat], [100, L.cylinder], [200, L.torus]].map(([v, txt]) => h('button', {
            key: v, type: 'button', 'aria-pressed': fold === v, onClick: () => animateTo(v) }, txt)))),
      h(Range, { key: 'q1', label: L.q1, min: -180, max: 180, step: 1, value: probe[0], text: fmtDeg(probe[0]),
        onChange: (v) => setProbe(v, probe[1]) }),
      h(Range, { key: 'q2', label: L.q2, min: -180, max: 180, step: 1, value: probe[1], text: fmtDeg(probe[1]),
        onChange: (v) => setProbe(probe[0], v) }),
      h('div', { key: 'poses', className: 'fig3d-buttons', role: 'group', 'aria-label': '수업 코드의 네 자세' },
        data.poses.map((p) => h('button', { key: p.name, type: 'button',
          'aria-pressed': probe[0] === p.q[0] && probe[1] === p.q[1], onClick: () => setProbe(p.q[0], p.q[1]) },
        `${p.name} (${fmtDeg(p.q[0])}, ${fmtDeg(p.q[1])})`))),
      data.probe_poses ? buttonSet('deckposes', `4일차 교안 ${data.probe_poses.deck_page}쪽 자세`,
        data.probe_poses.poses.map((p) => [p.q.join(','), `(${fmtDeg(p.q[0])}, ${fmtDeg(p.q[1])})`,
          probe[0] === p.q[0] && probe[1] === p.q[1], () => setProbe(p.q[0], p.q[1])])) : null,
      h('label', { key: 'road', className: 'fig3d-check' },
        h('input', { type: 'checkbox', checked: roadmap, onChange: (e) => setRoadmap(e.target.checked) }), L.roadmap),
    ];
    const below = h('div', { className: 'fig3d-work' },
      h('figure', null, h(ArmSketch, { arm: data.arm, q: probe, hit, pal }), h('figcaption', null, '작업 공간(위에서 본 팔)')),
      h('p', { className: 'fig3d-readout fig3d-probe-text', 'aria-live': 'polite' },
        `${L.q1} ${fmtDeg(probe[0])}, ${L.q2} ${fmtDeg(probe[1])}: `,
        h('strong', { className: hit ? 'is-hit' : 'is-safe' }, hit ? L.hit : L.safe),
        hit ? '. 이 자세의 팔은 장애물에 닿습니다.' : '. 이 자세의 팔은 장애물에 닿지 않습니다.',
        ` 여유(clearance) ${fmtFix(clr, 3)}m: 두 링크와 가장 가까운 장애물 사이의 거리에서 장애물 반지름과 `
        + `링크 반지름 ${data.arm.link_radius}m를 뺀 값입니다. 0보다 작으면 부딪힙니다.`,
        h('br'), '위 그림의 면을 가리키거나 누르면 그 자리의 자세로 바뀝니다.'));

    return h(Stage, { entry, data, theme, reduced, visible, camera: [0, 7.6, 7.4], target: [0, -0.4, 0.1], dist: [3.5, 30],
      labels, controls, below }, scene);
  }

  function InstancedBalls({ points, colors, r }) {
    const ref = useRef();
    const { invalidate } = useThree();
    useLayoutEffect(() => {
      const m = ref.current;
      const o = new THREE.Object3D();
      const c = new THREE.Color();
      for (let i = 0; i < points.length; i++) {
        o.position.fromArray(points[i]);
        o.scale.setScalar(r);
        o.updateMatrix();
        m.setMatrixAt(i, o.matrix);
        m.setColorAt(i, setHex(c, colors[i]));
      }
      m.instanceMatrix.needsUpdate = true;
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
      invalidate();
    }, [points, colors, r]);
    return h('instancedMesh', { ref, key: `b${points.length}`, args: [null, null, points.length], frustumCulled: false },
      h('sphereGeometry', { args: [1, 12, 10] }), h('meshStandardMaterial', { roughness: 0.4 }));
  }

  // ---------------------------------------------------------------- 17th session: BFS steps as columns

  function BfsView({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const { rows, cols, start, goal } = data;
    const [hole, setHoleState] = useState(false);
    const holeSteps = useMemo(() => (data.hole ? bfsSteps(data.hole.map) : null), [data]);
    const steps = hole && holeSteps ? holeSteps : data.steps;
    const top = Math.max(...steps.map((r) => Math.max(...r)));
    const goalSteps = steps[goal[0]][goal[1]];
    const [wave, setWave] = useState(top);
    const [playing, setPlaying] = useState(false);
    const waveRef = useRef(wave);
    waveRef.current = wave;
    const acc = useRef(0);
    useLoop(playing && visible, (dt) => {
      acc.current += dt;
      if (acc.current < 0.6) return true;
      acc.current = 0;
      const next = waveRef.current + 1;
      setWave(Math.min(next, top));
      if (next >= top) { setPlaying(false); return false; }
      return true;
    });
    const setHole = (on) => { setPlaying(false); setHoleState(Boolean(on)); setWave(Math.max(...(on && holeSteps ? holeSteps : data.steps).map((r) => Math.max(...r)))); };
    useEffect(() => {
      entry.api = { setWave: (k) => { setPlaying(false); setWave(clamp(k, 0, top)); }, setHole,
        state: () => ({ hole, wave: waveRef.current, top, goalSteps }) };
    });
    const X = (c) => c - (cols - 1) / 2;
    const Z = (r) => r - (rows - 1) / 2;
    const H = (s) => 0.15 + s * 0.18;
    const rgb = [0, 0, 0];
    const scene = [];
    const labels = [];
    let reached = 0;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const s = steps[r][c];
        if (s < 0) {
          scene.push(h('mesh', { key: `w${r}-${c}`, position: [X(c), 0.45, Z(r)] },
            h('boxGeometry', { args: [0.98, 0.9, 0.98] }), h('meshStandardMaterial', { color: pal.wall, roughness: 0.8 })));
          continue;
        }
        const shown = s <= wave;
        if (shown) reached++;
        const hh = shown ? H(s) : 0.04;
        const color = shown ? cssRgb(ylgnbuR(s / (top + 2), rgb)) : pal.free;
        scene.push(h('mesh', { key: `c${r}-${c}`, position: [X(c), hh / 2, Z(r)] },
          h('boxGeometry', { args: [0.9, hh, 0.9] }), h('meshStandardMaterial', { color, roughness: 0.7 })));
        const isS = r === start[0] && c === start[1];
        const isG = r === goal[0] && c === goal[1];
        if (shown && !isS && !isG) {
          labels.push({ id: `n${r}-${c}`, text: String(s), pos: [X(c), hh, Z(r)], cls: 'is-num', anchor: 'above' });
        }
      }
    }
    const goalText = L.goal.replace(/\(\d+\)/, `(${goalSteps})`);
    for (const [cell, text, color, id] of [[start, L.start, TAB.orange, 'S'], [goal, goalText, TAB.red, 'G']]) {
      const s = steps[cell[0]][cell[1]];
      const hh = s <= wave ? H(s) : 0.04;
      const x = X(cell[1]);
      const z = Z(cell[0]);
      const sq = [[x - 0.47, hh + 0.01, z - 0.47], [x + 0.47, hh + 0.01, z - 0.47], [x + 0.47, hh + 0.01, z + 0.47],
        [x - 0.47, hh + 0.01, z + 0.47], [x - 0.47, hh + 0.01, z - 0.47]];
      scene.push(h(PolyTube, { key: `frame${id}`, points: sq, radius: 0.035, color }));
      labels.push({ id: `lab${id}`, text, pos: [x, hh + 0.05, z], cls: 'is-strong', color: theme !== 'light' ? undefined : color });
    }
    labels.push({ id: 'wall', text: L.wall, pos: [X(4), 0.9, Z(1)], cls: 'is-tick', anchor: 'above' });
    const controls = [
      h(Range, { key: 'wave', label: '물결 걸음', min: 0, max: top, step: 1, value: wave, text: `${wave}걸음까지`,
        onChange: (v) => { setPlaying(false); setWave(v); } }),
      h('button', { key: 'play', type: 'button', 'aria-pressed': playing, onClick: () => {
        if (playing) { setPlaying(false); return; }
        if (waveRef.current >= top) setWave(0);
        acc.current = 0;
        setPlaying(true);
      } }, playing ? '멈춤' : '물결 퍼뜨리기'),
      data.hole ? h('label', { key: 'hole', className: 'fig3d-check' },
        h('input', { type: 'checkbox', checked: hole, onChange: (e) => setHole(e.target.checked) }),
        `벽에 구멍 내기 (4일차 교안 ${data.hole.deck_page}쪽)`) : null,
    ];
    const below = h('div', { className: 'fig3d-readout' },
      h('p', null, `${wave}걸음 안에 닿는 칸 ${reached}칸. 목표 G는 ${goalSteps}걸음, 가장 먼 칸은 ${top}걸음입니다.`),
      data.hole ? h('p', null, hole
        ? `지도 셋째 줄을 "${data.hole.from}"에서 "${data.hole.to}"로 바꿔 벽에 구멍을 냈습니다. `
          + `걸음 수는 이 페이지에서 수업 코드와 같은 BFS로 다시 셉니다. 목표 G까지 ${data.goal_steps}걸음이 ${goalSteps}걸음으로 줄어듭니다.`
        : `구멍 내기를 켜면 4일차 교안 ${data.hole.deck_page}쪽 직접 실행처럼 지도 셋째 줄의 벽 한 칸을 지우고 걸음 수를 다시 셉니다.`) : null);
    return h(Stage, { entry, data, theme, reduced, visible, camera: [0, 9.6, 11.2], target: [0, 0.6, 0.4], dist: [4, 40],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 18th session: potential U(x, y) as a height

  function PotentialView({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const G = data.grid;
    const E = data.explore || null;
    const zs = 0.25;
    const xr = [G.x0, G.x0 + (G.nx - 1) * G.dx];
    const yr = [G.y0, G.y0 + (G.ny - 1) * G.dy];
    const cx = (xr[0] + xr[1]) / 2;
    const cy = (yr[0] + yr[1]) / 2;
    const X = (x) => x - cx;
    const Z = (y) => -(y - cy);
    const C = data.constants;
    const CLASS = { k: C.k_attract, eta: C.eta_repel, d0: C.d0 };
    const [rule, setRule] = useState(true);
    const [gains, setGains] = useState(CLASS);
    const [start, setStartState] = useState(data.start);
    const [period, setPeriod] = useState(E ? E.period : 0.01);
    const player = usePlayer(visible, 6, 1);  // 60 s of rolling in 6 s; the whole roll at first
    const t = 60 * player.s;
    const isClass = gains.k === CLASS.k && gains.eta === CLASS.eta && gains.d0 === CLASS.d0;
    const P = useMemo(() => ({ ...gains, goal: data.goal, walls: data.walls, vmax: E ? E.max_speed : 0.5 }), [gains, data]);
    const dec = useMemo(() => ({
      u: u16Of(G.heights_u16, G.nx * G.ny), clip: bitsOf(G.clipped_bits, G.nx * G.ny),
      inside: bitsOf(G.inside_wall_bits, G.nx * G.ny),
    }), [data]);
    const cap = data.clip.wall_term_max;
    // the drawn height: the bowl plus the wall term cut at cap (the stored surface, or the same in the browser)
    const shown = (x, y) => 0.5 * P.k * ((x - P.goal[0]) ** 2 + (y - P.goal[1]) ** 2)
      + Math.min(wallTerm(P, wallDistance(P.walls, x, y)[0]), cap);
    const surf = useMemo(() => {
      const n = G.nx * G.ny;
      const hgt = new Float32Array(n);
      const clip = new Uint8Array(n);
      for (let i = 0; i < G.nx; i++) {
        for (let j = 0; j < G.ny; j++) {
          const m = i * G.ny + j;
          if (isClass) { hgt[m] = (dec.u[m] / 65535) * G.height_max; clip[m] = dec.clip[m]; continue; }
          const x = G.x0 + i * G.dx;
          const y = G.y0 + j * G.dy;
          const w = wallTerm(P, wallDistance(P.walls, x, y)[0]);
          hgt[m] = 0.5 * P.k * ((x - P.goal[0]) ** 2 + (y - P.goal[1]) ** 2) + Math.min(w, cap);
          clip[m] = w > cap ? 1 : 0;
        }
      }
      return { hgt, clip };
    }, [dec, isClass, P]);
    const geom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(G.nx, G.ny, (i, j, o) => {
        o[0] = X(G.x0 + i * G.dx);
        o[1] = surf.hgt[i * G.ny + j] * zs;
        o[2] = Z(G.y0 + j * G.dy);
      }, (i, j, c) => {
        const m = i * G.ny + j;
        if (dec.inside[m]) { setHex(c, pal.wall); return; }
        viridis(Math.min(surf.hgt[m], 4) / 4, rgb);
        if (surf.clip[m]) for (let q = 0; q < 3; q++) rgb[q] += (1 - rgb[q]) * pal.paleMix;
        setSrgb(c, rgb);
      });
    }, [surf, theme]);

    // the walk of b08_potential.py from the chosen start, with the chosen gains and period
    const steps = Math.round(60 / period);
    const roll = useMemo(() => rollBall(P, start, period, steps), [P, start, period]);
    const end = useMemo(() => rollEnd(P, roll), [P, roll]);
    const every = Math.max(1, Math.round(0.1 / period));
    const nAt = Math.min(steps, Math.round(t / period));
    const at3 = (x, y, lift) => [X(x), shown(x, y) * zs + lift, Z(y)];
    const ballPts = useMemo(() => {
      const out = [];
      for (let n = 0; n <= nAt; n += every) out.push(at3(roll.xs[n], roll.ys[n], 0.03));
      if (nAt % every) out.push(at3(roll.xs[nAt], roll.ys[nAt], 0.03));
      return out;
    }, [roll, nAt, every]);
    const rulePts = useMemo(() => data.rule_path.xy.map(([x, y]) => at3(x, y, 0.015)), [data, P]);
    const isClassStart = start[0] === data.start[0] && start[1] === data.start[1];
    const nowX = roll.xs[nAt];
    const nowY = roll.ys[nAt];
    const startU = potentialU(P, start[0], start[1]);
    const startP = at3(start[0], start[1], 0.05);
    const goalP = [X(data.goal[0]), 0.06, Z(data.goal[1])];
    const nowP = at3(nowX, nowY, 0.05);
    const endP = at3(end.x, end.y, 0.05);
    const clipPt = [1.2, 1.74];  // outer side of the far wall arm, 4 cm from it: inside the clipped band
    const heightAt = (x, y) => {
      const i = clamp(Math.round((x - G.x0) / G.dx), 0, G.nx - 1);
      const j = clamp(Math.round((y - G.y0) / G.dy), 0, G.ny - 1);
      return surf.hgt[i * G.ny + j] * zs;
    };
    const frame = useMemo(() => planeFrame({ xr, yr, X, Z, xticks: [0, 1, 2, 3], yticks: [0, 1, 2], xname: L.x, yname: L.y,
      heightAt }), [surf]);
    const num = (v) => minus(String(Number(v.toFixed(3))));
    const startText = isClassStart ? L.start : `출발 (${num(start[0])}, ${num(start[1])})`;
    const labels = [
      ...frame.labels,
      { id: 'start', text: `${startText} U ${num(startU)}`, pos: startP, cls: 'is-strong', anchor: 'above' },
      { id: 'goal', text: `${L.goal} U 0`, pos: goalP, cls: 'is-strong', anchor: 'above' },
      ...(end.kind === 'goal' ? [] : [{ id: 'stop', text: end.kind === 'stuck' ? `${L.stop} U ${fmtFix(end.U, 3)}` : '60초 뒤 (아직 움직임)',
        pos: endP, cls: 'is-strong', anchor: 'below', color: theme !== 'light' ? undefined : end.kind === 'stuck' ? TAB.red : TAB.orange }]),
      ...(isClass && isClassStart ? [{ id: 'clip', text: `벽 언덕을 U ${cap}에서 자른 곳`, pos: at3(clipPt[0], clipPt[1], 0), anchor: 'above' }] : []),
    ];
    const pickStart = (pt) => {
      const snap = (v, lo, hi) => Number((Math.round(clamp(v, lo, hi) * 20) / 20).toFixed(2));
      setStartState([snap(pt.x + cx, xr[0], xr[1]), snap(cy - pt.z, yr[0], yr[1])]);
    };
    const scene = [
      h('mesh', { key: 'surf', geometry: geom, onClick: (e) => { if (!(e.delta > 6)) pickStart(e.point); } },
        h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide, polygonOffset: true,
          polygonOffsetFactor: 1, polygonOffsetUnits: 1 })),
      ballPts.length > 1 ? h(PolyTube, { key: 'ball', points: ballPts, radius: 0.02, color: TAB.red }) : null,
      rule ? h(PolyTube, { key: 'rule', points: rulePts, radius: 0.014, color: TAB.orange }) : null,
      h(Ball, { key: 'sb', pos: startP, r: 0.05, color: pal.ink }),
      h('mesh', { key: 'gb', position: goalP }, h('octahedronGeometry', { args: [0.075] }),
        h('meshStandardMaterial', { color: pal.gold, roughness: 0.35 })),
      end.kind === 'goal' ? null : h(Ball, { key: 'stb', pos: endP, r: 0.055, color: end.kind === 'stuck' ? TAB.red : TAB.orange }),
      h(Ball, { key: 'now', pos: nowP, r: 0.07, color: '#ffffff' }),
    ];
    useEffect(() => {
      entry.api = {
        setStart: (x, y) => setStartState([Number(x), Number(y)]),
        setGains: (k, eta, d0) => setGains({ k: Number(k), eta: Number(eta), d0: Number(d0) }),
        setPeriod: (v) => setPeriod(Number(v)),
        setTime: (v) => { player.setPlaying(false); player.setS(clamp(Number(v) / 60, 0, 1)); },
        state: () => ({ start, gains, period, t, isClass, end: { ...end }, now: [nowX, nowY] }),
      };
    });
    const rangeRow = (key, label, min, max, step, value, text, onChange) => h(Range, { key, label, min, max, step, value, text, onChange });
    const controls = [
      E ? buttonSet('starts', '출발점', [...E.deck_starts, ...E.funnel_starts].map((r, i) => [`s${i}`,
        `(${num(r.start[0])}, ${num(r.start[1])})`, start[0] === r.start[0] && start[1] === r.start[1],
        () => setStartState(r.start.slice())])) : null,
      rangeRow('sx', '출발 x (m)', xr[0], xr[1], 0.05, start[0], `${num(start[0])}m`, (v) => setStartState([v, start[1]])),
      rangeRow('sy', '출발 y (m)', yr[0], yr[1], 0.05, start[1], `${num(start[1])}m`, (v) => setStartState([start[0], v])),
      h('div', { key: 'time', style: { display: 'contents' } },
        rangeRow('t', '굴린 시간', 0, 60, 0.1, Math.round(t * 10) / 10, `${fmtFix(t, 1)}초`,
          (v) => { player.setPlaying(false); player.setS(v / 60); }),
        h('button', { type: 'button', 'aria-pressed': player.playing,
          onClick: () => { if (reduced) { player.setS(1); return; } player.toggle(); } }, player.playing ? '멈춤' : '굴리기')),
      rangeRow('k', '끌기 세기 k', 0.25, 2, 0.05, gains.k, num(gains.k), (v) => setGains({ ...gains, k: v })),
      rangeRow('eta', '밀기 세기 η', 0.005, 0.1, 0.005, gains.eta, num(gains.eta), (v) => setGains({ ...gains, eta: v })),
      rangeRow('d0', '밀기 범위 d₀', 0.1, 0.8, 0.05, gains.d0, `${num(gains.d0)}m`, (v) => setGains({ ...gains, d0: v })),
      h('button', { key: 'cls', type: 'button', disabled: isClass, onClick: () => setGains(CLASS) }, '수업 값으로'),
      E ? radios(`fig3d-pot-${entry.uid}-period`, '주기', String(period), E.periods.map((r) => [String(r.period), `${r.period}초`]),
        (v) => setPeriod(Number(v))) : null,
      h('label', { key: 'rule', className: 'fig3d-check' },
        h('input', { type: 'checkbox', checked: rule, onChange: (e) => setRule(e.target.checked) }), `${L.rule} 길 보기`),
    ];
    const endText = end.kind === 'goal' ? '목표에 닿았습니다.'
      : end.kind === 'stuck' ? `목표에서 ${fmtFix(end.toGoal, 3)}m 떨어진 우묵한 곳(국소 최소점, local minimum)에 멈췄습니다. `
        + `벽까지 ${fmtFix(end.toWall, 3)}m, 높이 U ${fmtFix(end.U, 5)}입니다.`
        : '아직 멈추지 못하고 움직입니다. 주기가 길면 한 걸음이 우묵한 곳을 건너뛰어 두 점 사이를 오갑니다.';
    const below = h('div', { className: 'fig3d-readout' },
      h('p', null, `${startText}, 주기 ${period}초(${fmtInt(steps)}걸음), k ${num(gains.k)}, η ${num(gains.eta)}, `
        + `d₀ ${num(gains.d0)}m${isClass ? '(수업 값)' : ''}. ${fmtFix(t, 1)}초: 위치 (${fmtFix(nowX, 3)}, ${fmtFix(nowY, 3)}), `
        + `높이 U ${fmtFix(potentialU(P, nowX, nowY), 3)}, 목표까지 ${fmtFix(Math.hypot(P.goal[0] - nowX, P.goal[1] - nowY), 3)}m.`),
      h('p', null, `60초 뒤: ${endText}`),
      h('p', null, `빨간 선: ${L.ball}(흰 공은 지금 자리), 주황 선: ${L.rule}. 면을 누르면 그 자리에서 굴립니다. `
        + `벽 언덕 항은 벽에 붙을수록 끝없이 커지므로 ${cap}에서 잘랐습니다. 잘린 곳은 옅은 색입니다.`
        + (isClass ? ` 수업 값에서는 벽 안과 벽에서 ${data.clip.wall_distance_m}m 이내의 ${fmtInt(data.clip.cells)}칸입니다.` : '')));
    return h(Stage, { entry, data, theme, reduced, visible, camera: [-2.9, 4.5, 4.4], target: [0.15, 0.45, 0], dist: [1.5, 20],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 18th session: distance field (navfn) as a height

  function NavfnView({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const G = data.grid;
    const zs = 0.3;
    const xr = [G.x0, G.x0 + G.nx * G.cell];
    const yr = [G.y0, G.y0 + G.ny * G.cell];
    const cx = (xr[0] + xr[1]) / 2;
    const cy = (yr[0] + yr[1]) / 2;
    const X = (x) => x - cx;
    const Z = (y) => -(y - cy);
    const mm = useMemo(() => u16Of(G.mm_u16, G.nx * G.ny), [data]);
    const exact = useMemo(() => (G.rem_f64 ? { rem: f64All(G.rem_f64), pass: bitsOf(G.passable_bits, G.nx * G.ny) } : null), [data]);
    const geom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(G.nx, G.ny, (i, j, o) => {
        const v = mm[i * G.ny + j];
        o[0] = X(G.x0 + (i + 0.5) * G.cell);
        o[1] = v === G.blocked ? 0 : (v / 1000) * zs;
        o[2] = Z(G.y0 + (j + 0.5) * G.cell);
      }, (i, j, c) => {
        const v = mm[i * G.ny + j];
        setSrgb(c, viridis(v === G.blocked ? 0 : v / 1000 / data.max_m, rgb));
      }, (k) => mm[k] !== G.blocked);
    }, [mm, theme]);
    const cellH = (i, j) => { const v = mm[i * G.ny + j]; return v === G.blocked ? null : (v / 1000) * zs; };
    const heightAt = (x, y) => cellH(clamp(Math.floor((x - G.x0) / G.cell), 0, G.nx - 1), clamp(Math.floor((y - G.y0) / G.cell), 0, G.ny - 1)) ?? 0;
    const frame = useMemo(() => planeFrame({ xr, yr, X, Z, xticks: [0, 1, 2, 3], yticks: [0, 1, 2], xname: L.x, yname: L.y,
      heightAt }), [mm]);
    // walls rise to the mean height of the surface cells within 0.3 m, so that they stand in the blocked band
    const wallTop = useMemo(() => data.walls.map(([x0, x1, y0, y1]) => {
      let sum = 0;
      let cnt = 0;
      for (let i = 0; i < G.nx; i++) {
        for (let j = 0; j < G.ny; j++) {
          const x = G.x0 + (i + 0.5) * G.cell;
          const y = G.y0 + (j + 0.5) * G.cell;
          const hh = cellH(i, j);
          if (hh !== null && x > x0 - 0.3 && x < x1 + 0.3 && y > y0 - 0.3 && y < y1 + 0.3) { sum += hh; cnt++; }
        }
      }
      return (cnt ? sum / cnt : 0) + 0.05;
    }), [mm]);

    // the start point and its cell, as b09_navfn.py's cell() computes it
    const [pt, setPt] = useState(data.start);
    const cell = [Math.floor((pt[0] - G.x0) / G.cell), Math.floor((pt[1] - G.y0) / G.cell)];
    const isClassStart = pt[0] === data.start[0] && pt[1] === data.start[1];
    const desc = useMemo(() => (exact ? navDescent(exact.rem, exact.pass, G.nx, G.ny, cell)
      : isClassStart ? data.path.cells : null), [exact, cell[0], cell[1]]);
    const center = ([i, j]) => [G.x0 + (i + 0.5) * G.cell, G.y0 + (j + 0.5) * G.cell];
    const remAt = ([i, j]) => (exact ? exact.rem[i * G.ny + j] * G.cell : mm[i * G.ny + j] / 1000);
    const descPts = desc ? desc.map(center) : [];
    const descLen = desc ? pathLength(descPts) : 0;
    const path = useMemo(() => descPts.map(([x, y], i) => [X(x), remAt(desc[i]) * zs + 0.025, Z(y)]), [desc]);
    const nSteps = desc ? desc.length - 1 : 0;
    const player = usePlayer(visible, Math.max(1.5, nSteps / 12), 1);
    const kAt = Math.round(player.s * nSteps);
    // the potential ball of b08_potential.py from the same point, for comparison
    const Pot = data.potential ? { k: data.potential.k, eta: data.potential.eta, d0: data.potential.d0, goal: data.goal,
      walls: data.walls, vmax: data.potential.max_speed } : null;
    const roll = useMemo(() => (Pot ? rollBall(Pot, pt, data.potential.period, data.potential.steps) : null), [pt[0], pt[1], data]);
    const potEnd = useMemo(() => (roll ? rollEnd(Pot, roll) : null), [roll]);
    const ballLine = useMemo(() => {
      if (!roll) return [];
      const out = [];
      for (let n = 0; n < roll.xs.length; n += 10) out.push([X(roll.xs[n]), heightAt(roll.xs[n], roll.ys[n]) + 0.035, Z(roll.ys[n])]);
      return out;
    }, [roll]);
    const valid = Boolean(desc);
    const startP = [X(pt[0]), (valid ? remAt(cell) * zs : 0) + 0.06, Z(pt[1])];
    const goalP = [X(data.goal[0]), 0.08, Z(data.goal[1])];
    const nowP = desc ? path[kAt] : null;
    const num = (v) => minus(String(Number(v.toFixed(3))));
    const startText = isClassStart ? L.start : `출발 (${num(pt[0])}, ${num(pt[1])})`;
    const mid = path.length ? path[Math.floor(path.length * (isClassStart ? 0.4 : 0.65))] : null;
    const labels = [
      ...frame.labels,
      { id: 'start', text: valid ? `${startText}: ${fmtFix(remAt(cell), 3)}m` : `${startText}: 막은 칸`, pos: startP, cls: 'is-strong' },
      { id: 'goal', text: L.goal, pos: goalP, cls: 'is-strong' },
      ...(mid ? [{ id: 'path', text: `${L.path} ${nSteps}걸음 ${fmtFix(descLen, 3)}m`, pos: mid, anchor: isClassStart ? 'above' : 'below' }] : []),
    ];
    const pick = (p3) => {
      const snap = (v, lo, hi) => Number((Math.round(clamp(v, lo, hi) * 20) / 20).toFixed(2));
      setPt([snap(p3.x + cx, xr[0], xr[1] - G.cell), snap(cy - p3.z, yr[0], yr[1] - G.cell)]);
    };
    const scene = [
      h('mesh', { key: 'surf', geometry: geom, onClick: (e) => { if (!(e.delta > 6)) pick(e.point); } },
        h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide, polygonOffset: true,
          polygonOffsetFactor: 1, polygonOffsetUnits: 1 })),
      ...data.walls.map(([x0, x1, y0, y1], i) => h('mesh', { key: `w${i}`, position: [X((x0 + x1) / 2), wallTop[i] / 2, Z((y0 + y1) / 2)] },
        h('boxGeometry', { args: [x1 - x0, wallTop[i], y1 - y0] }), h('meshStandardMaterial', { color: pal.wall, roughness: 0.8 }))),
      path.length > 1 ? h(PolyTube, { key: 'path', points: path, radius: 0.024, color: pal.path }) : null,
      ballLine.length > 1 ? h(PolyTube, { key: 'pot', points: ballLine, radius: 0.012, color: TAB.red, joints: false }) : null,
      h(Ball, { key: 'sb', pos: startP, r: 0.05, color: valid ? pal.ink : TAB.red }),
      nowP ? h(Ball, { key: 'now', pos: nowP, r: 0.06, color: '#ffffff' }) : null,
      h('mesh', { key: 'gb', position: goalP }, h('octahedronGeometry', { args: [0.075] }),
        h('meshStandardMaterial', { color: pal.gold, roughness: 0.35 })),
    ];
    useEffect(() => {
      entry.api = {
        setStart: (x, y) => setPt([Number(x), Number(y)]),
        setStep: (k) => { player.setPlaying(false); player.setS(nSteps ? clamp(Number(k), 0, nSteps) / nSteps : 1); },
        state: () => ({ start: pt.slice(), cell, valid, steps: nSteps, length: descLen, k: kAt,
          potential: potEnd ? { ...potEnd } : null }),
      };
    });
    const starts = (data.descents || []).slice(0, 4).map((r) => r.start);
    const controls = [
      starts.length ? buttonSet('starts', '출발점', starts.map((s0, i) => [`s${i}`, `(${num(s0[0])}, ${num(s0[1])})`,
        pt[0] === s0[0] && pt[1] === s0[1], () => setPt(s0.slice())])) : null,
      h(Range, { key: 'sx', label: '출발 x (m)', min: xr[0], max: xr[1] - G.cell, step: 0.05, value: pt[0], text: `${num(pt[0])}m`,
        onChange: (v) => setPt([v, pt[1]]) }),
      h(Range, { key: 'sy', label: '출발 y (m)', min: yr[0], max: yr[1] - G.cell, step: 0.05, value: pt[1], text: `${num(pt[1])}m`,
        onChange: (v) => setPt([pt[0], v]) }),
      h('div', { key: 'walk', style: { display: 'contents' } },
        h(Range, { label: '내려간 걸음', min: 0, max: Math.max(nSteps, 1), step: 1, value: kAt, disabled: !valid,
          text: valid ? `${kAt} / ${nSteps}걸음` : '없음', onChange: (v) => { player.setPlaying(false); player.setS(nSteps ? v / nSteps : 1); } }),
        h('button', { type: 'button', disabled: !valid, 'aria-pressed': player.playing,
          onClick: () => { if (reduced) { player.setS(1); return; } player.toggle(); } }, player.playing ? '멈춤' : '내려가기')),
    ];
    const potText = !potEnd ? '' : potEnd.kind === 'goal' ? '목표에 닿습니다.'
      : potEnd.kind === 'stuck' ? `목표에서 ${fmtFix(potEnd.toGoal, 3)}m 떨어진 우묵한 곳(${fmtFix(potEnd.x, 3)}, ${fmtFix(potEnd.y, 3)})에 멈춥니다.`
        : '60초 뒤에도 멈추지 않고 움직입니다.';
    const below = h('div', { className: 'fig3d-readout' },
      h('p', null, valid
        ? `${startText}의 칸 [${cell[0]}, ${cell[1]}]: ${L.h} ${fmtFix(remAt(cell), 3)}m. 이웃 중 가장 낮은 칸으로 `
          + `${nSteps}걸음 내려가 목표 칸에 닿습니다(길이 ${fmtFix(descLen, 3)}m). 지금 ${kAt}걸음째입니다.`
        : `${startText}의 칸 [${cell[0]}, ${cell[1]}]은 벽에서 ${data.margin_m}m 안쪽이라 막은 칸입니다. 다른 곳을 고르세요.`),
      Pot ? h('p', null, `같은 곳에서 퍼텐셜 공(b08_potential.py와 같은 걷기, ${fmtInt(data.potential.steps)}걸음 × `
        + `${data.potential.period}초)을 굴리면 ${potText} 빨간 가는 선이 그 길입니다.`) : null,
      h('p', null, `${L.h}: 가장 먼 칸 ${data.max_m}m, 목표 0m. 목표가 아닌 칸에는 늘 더 낮은 이웃이 있어 어디서 출발해도 `
        + `목표에 닿습니다. 면을 누르면 그 칸에서 출발합니다. 빈 곳은 벽에서 ${data.margin_m}m 안쪽의 막은 칸입니다.`));
    return h(Stage, { entry, data, theme, reduced, visible, camera: [-2.2, 5.0, 3.6], target: [0.2, 0.3, 0], dist: [1.5, 20],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 16th session: inflation distance d(p) as a height

  function InflateView({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const G = data.grid;
    const zs = 1.5;
    const n = G.nx * G.ny;
    const xr = [G.x0, G.x0 + G.nx * G.cell];
    const yr = [G.y0, G.y0 + G.ny * G.cell];
    const cx = (xr[0] + xr[1]) / 2;
    const cy = (yr[0] + yr[1]) / 2;
    const X = (x) => x - cx;
    const Z = (y) => -(y - cy);
    const k2 = useMemo(() => u16Of(G.d2_cells_u16, n), [data]);
    const dmax = useMemo(() => { let m = 0; for (let i = 0; i < n; i++) m = Math.max(m, k2[i]); return Math.sqrt(m) * G.cell; }, [k2]);
    const [m, setM] = useState(Math.round(data.robot_radius / G.cell));  // robot radius in cells
    const r = m * G.cell;
    const passCount = useMemo(() => { let c = 0; for (let i = 0; i < n; i++) if (k2[i] > m * m) c++; return c; }, [k2, m]);
    useEffect(() => { entry.api = { setRadiusCells: (v) => setM(clamp(Math.round(v), 1, 10)), passCount: () => passCount }; });
    const geom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(G.nx, G.ny, (i, j, o) => {
        o[0] = X(G.x0 + (i + 0.5) * G.cell);
        o[1] = Math.sqrt(k2[i * G.ny + j]) * G.cell * zs;
        o[2] = Z(G.y0 + (j + 0.5) * G.cell);
      }, (i, j, c) => setSrgb(c, viridis((Math.sqrt(k2[i * G.ny + j]) * G.cell) / dmax, rgb)));
    }, [k2, theme]);
    const pts = data.points.map((p, i) => {
      const d = Math.sqrt(k2[p.cell[0] * G.ny + p.cell[1]]) * G.cell;
      return { ...p, dNow: d, passNow: k2[p.cell[0] * G.ny + p.cell[1]] > m * m, color: i === 0 ? TAB.red : TAB.blue,
        pos: [X(p.xy[0]), d * zs + 0.12, Z(p.xy[1])] };
    });
    const frame = useMemo(() => planeFrame({ xr, yr, X, Z, xticks: [0, 2, 4, 6, 8, 10], yticks: [0, 2, 4, 6, 8], xname: L.x, yname: L.y }), [data]);
    const labels = [
      ...frame.labels,
      ...pts.map((p) => ({ id: p.name, text: `${L[p.name]}: d ${fmtFix(p.d, 3)}m`, pos: p.pos, cls: 'is-strong',
        anchor: p.name === 'gap' ? 'below' : 'above', color: theme !== 'light' ? undefined : p.color })),
      { id: 'plane', text: `r = ${r.toFixed(2)}m`, pos: [X(xr[1]), r * zs, Z(yr[1])], cls: 'is-tick', anchor: 'right' },
    ];
    const scene = [
      h('mesh', { key: 'surf', geometry: geom },
        h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide })),
      h(Polyline, { key: 'base', points: frame.corners, color: pal.grid, loop: true }),
      h('mesh', { key: 'plane', position: [0, r * zs, 0], rotation: [-Math.PI / 2, 0, 0], renderOrder: 2 },
        h('planeGeometry', { args: [xr[1] - xr[0], yr[1] - yr[0]] }),
        h('meshBasicMaterial', { color: pal.plane, transparent: true, opacity: pal.planeOpacity, side: THREE.DoubleSide,
          depthWrite: false })),
      ...pts.map((p) => h(Ball, { key: p.name, pos: p.pos, r: 0.13, color: p.color })),
    ];
    const controls = [
      h(Range, { key: 'r', label: '로봇 반지름 r', min: 1, max: 10, step: 1, value: m, text: `${r.toFixed(2)}m`,
        valueText: `${r.toFixed(2)}미터`, onChange: setM }),
    ];
    const below = h('p', { className: 'fig3d-readout' },
      `r = ${r.toFixed(2)}m일 때 로봇 중심을 둘 수 있는 칸(d > r)은 빈칸 ${fmtInt(data.counts.free)}칸 중 `,
      h('strong', null, `${fmtInt(passCount)}칸`), '입니다. ',
      pts.map((p) => `${L[p.name]}: d ${fmtFix(p.dNow, 3)}m, ${p.passNow ? '통과' : '막힘'}. `).join(''),
      `수업 코드(b02_inflate.py)는 r = ${data.robot_radius}m로 ${fmtInt(data.counts.pass)}칸을 얻습니다.`);
    return h(Stage, { entry, data, theme, reduced, visible, camera: [0, 11.6, 12.6], target: [0, 0.2, 0.4], dist: [3, 45],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 20th session: three-joint arm replay

  function frameAt(ts, t) {  // last index with ts[i] <= t
    let lo = 0;
    let hi = ts.length - 1;
    if (t < ts[0]) return 0;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (ts[mid] <= t + 1e-9) lo = mid; else hi = mid - 1;
    }
    return lo;
  }

  function jointsOf(arm, q) {  // planar forward kinematics: points of the base, the two inner joints and the tip
    const pts = [[0, 0]];
    let a = 0;
    for (let i = 0; i < 3; i++) {
      a += q[i];
      const [x, y] = pts[i];
      pts.push([x + arm.lengths[i] * Math.cos(a), y + arm.lengths[i] * Math.sin(a)]);
    }
    return pts;
  }

  function segDist(p, a, b) {
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const t = clamp(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy), 0, 1);
    return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
  }

  function Arm3({ arm, q, ghost, pal }) {
    const colors = ['#3380e6', '#33b380', '#e69933'];
    const mat = (i) => (ghost
      ? h('meshStandardMaterial', { color: pal.ghost, transparent: true, opacity: 0.32, depthWrite: false })
      : h('meshStandardMaterial', { color: colors[i], roughness: 0.4 }));
    const link = (i) => h('mesh', { position: [arm.lengths[i] / 2, 0, 0], rotation: [0, 0, -Math.PI / 2] },
      h('capsuleGeometry', { args: [arm.radii[i], arm.lengths[i], 6, 16] }), mat(i));
    return h('group', { position: [0, arm.base_z, 0], rotation: [0, q[0], 0] }, link(0),
      h('group', { position: [arm.lengths[0], 0, 0], rotation: [0, q[1], 0] }, link(1),
        h('group', { position: [arm.lengths[1], 0, 0], rotation: [0, q[2], 0] }, link(2),
          ghost ? null : h(Ball, { pos: [arm.lengths[2], 0, 0], r: 0.012, color: '#ff3333' }))));
  }

  // The runs of arm3.json: the two of b20_execute.py and, since 2026-12-15, the two lab
  // answers of session 20 (lab20a_margin.py: margins 0 and 60 mm; lab20b_kp.py: kp 200) and the straight line of
  // path2 page 128 (201 poses, kinematics only). A run of kind 'tree' found no path: only its RRT tree is drawn.
  const ARM3_RUNS = ['planned', 'direct', 'straight', 'margin0', 'margin60', 'kp200'];
  const ARM3_COLORS = { planned: TAB.blue, direct: TAB.red, straight: TAB.purple, margin0: TAB.orange, kp200: TAB.green,
    margin60: '#7f7f7f' };
  const JOINT_NAMES = ['어깨', '팔꿈치', '손목'];
  const LINE_SECONDS = 4;  // the straight line is played as if it took 4 s at speed 1

  function Arm3View({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const A = data.arm;
    const runs = ARM3_RUNS.filter((k) => data.runs[k]);
    const [run, setRun] = useState('planned');
    const [t, setT] = useState(0);
    const [playing, setPlaying] = useState(false);
    const [speed, setSpeed] = useState(0.5);
    const tRef = useRef(0);
    const runRef = useRef(run);
    runRef.current = run;
    const setTime = (v) => { tRef.current = v; setT(v); };
    const R = data.runs[run];
    const kind = R.kind || 'run';
    const endOf = (rr) => ((rr.kind || 'run') === 'tree' ? 0 : rr.t[rr.t.length - 1]);
    const tEnd = endOf(R);
    const tt = Math.min(t, tEnd);
    const idx = kind === 'tree' ? 0 : frameAt(R.t, tt);
    useLoop(playing && visible, (dt) => {
      const rr = data.runs[runRef.current];
      const end = endOf(rr);
      const nv = Math.min(tRef.current, end) + (dt * speed) / ((rr.kind || 'run') === 'line' ? LINE_SECONDS : 1);
      if (nv >= end) { setTime(end); setPlaying(false); return false; }
      setTime(nv);
      return true;
    });
    const T = (x, y, z) => [x, z, -y];
    const startRad = A.start_deg.map((v) => v * DEG);
    const goalRad = A.goal_deg.map((v) => v * DEG);
    // the tree of a run that found no path: joint angles, parents, and the node nearest the goal in joint space
    const tree = useMemo(() => {
      if (kind !== 'tree') return null;
      const q = cdegTriples(R.tree_cdeg_i16).map((p) => p.map((v) => v * DEG));
      const parents = u16Of(R.parents_u16, R.tree_n);
      const tips = q.map((p) => { const j = jointsOf(A, p)[3]; return T(j[0], j[1], A.base_z); });
      let near = 0;
      let best = Infinity;
      q.forEach((p, i) => { const d = Math.hypot(p[0] - goalRad[0], p[1] - goalRad[1], p[2] - goalRad[2]); if (d < best) { best = d; near = i; } });
      const seg = [];
      for (let i = 1; i < q.length; i++) seg.push(...tips[parents[i]], ...tips[i]);
      return { q, tips, near, toGoal: best, seg: new Float32Array(seg) };
    }, [R, kind]);
    const treeGeo = useDisposable(() => {
      if (!tree) return { pts: null, seg: null, dispose: () => {} };
      const pts = new THREE.BufferGeometry();
      pts.setAttribute('position', new THREE.BufferAttribute(new Float32Array(tree.tips.flat()), 3));
      const seg = new THREE.BufferGeometry();
      seg.setAttribute('position', new THREE.BufferAttribute(tree.seg, 3));
      return { pts, seg, dispose: () => { pts.dispose(); seg.dispose(); } };
    }, [tree]);
    const q = kind === 'tree' ? startRad : R.q[idx];
    const ctrl = kind === 'tree' ? tree.q[tree.near] : R.ctrl[idx];
    const dist = kind === 'tree' ? null : R.dist_mm[idx];
    const contact = kind !== 'tree' && R.contact[idx] > 0;
    const kp = R.kp || 50;
    const kv = data.kv ? data.kv[String(kp)] : null;
    const lag = kind === 'run' ? [0, 1, 2].map((j) => (R.ctrl[idx][j] - R.q[idx][j]) / DEG) : null;
    const estimate = kind === 'run' && kv && R.qd ? [0, 1, 2].map((j) => (kv[j] * R.qd[idx][j]) / kp / DEG) : null;
    useEffect(() => {
      entry.api = {
        setTime: (v) => { setPlaying(false); setTime(Math.max(0, Number(v))); },
        setRun: (name) => { if (data.runs[name]) { runRef.current = name; setPlaying(false); setRun(name); } },
        state: () => ({ run, kind, t: tt, end: tEnd, idx, dist_mm: dist, contact, q: q.map((v) => v / DEG),
          lag_deg: lag, estimate_deg: estimate, tree_n: tree ? tree.q.length : null,
          nearest_rad: tree ? tree.toGoal : null }),
      };
    });
    const pts2 = jointsOf(A, q);
    let near = 0;
    let best = Infinity;
    data.pillars.forEach((p, i) => {
      const d = Math.min(...[0, 1, 2].map((s) => segDist(p.xy, pts2[s], pts2[s + 1]) - A.radii[s])) - p.r;
      if (d < best) { best = d; near = i; }
    });
    const trails = useMemo(() => Object.fromEntries(Object.entries(data.runs).filter(([, rr]) => rr.trail).map(([k, rr]) => [k,
      rr.trail.map(([x, y]) => T(x, y, A.base_z))])), [data]);
    const shownTrails = run === 'planned' || run === 'direct' ? ['planned', 'direct']
      : [run, 'planned'].filter((k) => trails[k]);
    const tipOf = (deg) => { const p = jointsOf(A, deg.map((v) => v * DEG))[3]; return T(p[0], p[1], A.base_z); };
    const startTip = tipOf(A.start_deg);
    const goalTip = tipOf(A.goal_deg);
    const pz = data.pillar_z;
    const table = data.table;
    const labels = [
      { id: 'start', text: L.start, pos: startTip, cls: 'is-strong', anchor: 'below' },
      { id: 'goal', text: L.goal, pos: goalTip, cls: 'is-strong', anchor: 'above' },
      ...(contact ? [{ id: 'hit', text: L.contact, pos: T(data.pillars[near].xy[0], data.pillars[near].xy[1], pz[0]),
        cls: 'is-strong', anchor: 'below', color: theme !== 'light' ? undefined : TAB.red }] : []),  // at the foot: the goal label sits above
    ];
    const scene = [
      h('mesh', { key: 'table', position: T(table.pos[0], table.pos[1], table.pos[2]) },
        h('boxGeometry', { args: [2 * table.half[0], 2 * table.half[2], 2 * table.half[1]] }),
        h('meshStandardMaterial', { color: pal.table, roughness: 0.9 })),
      ...data.pillars.map((p, i) => h('mesh', { key: `p${i}`, position: T(p.xy[0], p.xy[1], (pz[0] + pz[1]) / 2) },
        h('cylinderGeometry', { args: [p.r, p.r, pz[1] - pz[0], 32] }),
        h('meshStandardMaterial', { color: contact && i === near ? '#e53935' : '#cc734d', roughness: 0.6,
          emissive: contact && i === near ? '#5a0000' : '#000000' }))),
      h('mesh', { key: 'base', position: [0, A.base_z - 0.025, 0] },
        h('cylinderGeometry', { args: [0.04, 0.04, 0.05, 24] }), h('meshStandardMaterial', { color: pal.base })),
      ...shownTrails.map((k) => h(PolyTube, { key: `tr${k}`, points: trails[k], radius: 0.0035,
        color: ARM3_COLORS[k], opacity: k === run ? 1 : 0.35, joints: false })),
      treeGeo.seg ? h('lineSegments', { key: 'treeSeg', geometry: treeGeo.seg, frustumCulled: false },
        h('lineBasicMaterial', { color: pal.ink, transparent: true, opacity: 0.18 })) : null,
      treeGeo.pts ? h('points', { key: 'treePts', geometry: treeGeo.pts, frustumCulled: false },
        h('pointsMaterial', { color: ARM3_COLORS.margin60, size: 3, sizeAttenuation: false })) : null,
      h(Ball, { key: 'st', pos: startTip, r: 0.01, color: pal.ink }),
      h(Ball, { key: 'gt', pos: goalTip, r: 0.01, color: pal.ink }),
      kind === 'line' ? null : h(Arm3, { key: 'ghost', arm: A, q: ctrl, ghost: true, pal }),
      h(Arm3, { key: 'arm', arm: A, q, ghost: false, pal }),
    ];
    const name = `fig3d-run-${entry.uid}`;
    const isLine = kind === 'line';
    const timeText = isLine ? `${fmtFix(tt * 100, 1)}%` : `${tt.toFixed(3)}초`;
    const controls = [
      h('fieldset', { key: 'runs', className: 'fig3d-radios' },
        h('legend', null, '실행 기록'),
        runs.map((k) => h('label', { key: k, className: 'fig3d-check' },
          h('input', { type: 'radio', name, value: k, checked: run === k, onChange: () => { setPlaying(false); setRun(k); setTime(0); } }),
          L[k]))),
      h('button', { key: 'play', type: 'button', 'aria-pressed': playing, disabled: kind === 'tree', onClick: () => {
        if (playing) { setPlaying(false); return; }
        if (reduced) { setTime(tEnd); return; }
        if (tRef.current >= tEnd - 1e-9) setTime(0);
        setPlaying(true);
      } }, playing ? L.pause : L.play),
      h(Range, { key: 'time', label: isLine ? L.progress : L.time, min: 0, max: Math.max(tEnd, 0.002),
        step: isLine ? 0.005 : 0.002, value: tt, text: timeText, valueText: timeText, disabled: kind === 'tree',
        onChange: (v) => { setPlaying(false); setTime(v); } }),
      h('label', { key: 'speed', className: 'fig3d-select' }, '빠르기',
        h('select', { value: String(speed), onChange: (e) => setSpeed(Number(e.target.value)) },
          [0.1, 0.25, 0.5, 1].map((v) => h('option', { key: v, value: String(v) }, `${v}배`)))),
    ];
    const fix2 = (v) => fmtFix(Math.abs(v) < 0.005 ? 0 : v, 2);  // no −0.00
    const deg3 = (v) => v.map((x) => `${fix2(x)}°`).join(', ');
    const span = (rs) => rs.map(([a, b]) => `${fmtFix(a * 100, 1)}~${fmtFix(b * 100, 1)}%`).join('와 ');
    const P = data.runs.planned.plan;
    let summary;
    if (run === 'planned' || run === 'direct') {
      summary = `${L[run]}: 가장 좁은 거리 ${fmtFix(R.min_dist_mm, 1)}mm(${R.min_dist_t}초), 기둥에 닿은 시간 ${R.contact_s}초, `
        + `가장 빠른 관절 ${R.max_joint_speed}rad/s. 계획: RRT 꼭짓점 ${data.plan['RRT vertices']}개, 지름길 꼭짓점 `
        + `${data.plan['shortcut vertices']}개, 걸리는 시간 ${data.plan.total_s}초.`
        + (run === 'planned' && R.lag_max_deg ? ` 여유 ${P ? P.margin_mm : 30}mm, kp 50. 목표와 실제의 차이는 가장 클 때 `
          + `${deg3(R.lag_max_deg)}입니다.` : '');
    } else if (kind === 'tree') {
      summary = `${L[run]}: ${R.iterations}번 안에 길을 못 찾았습니다(lab20a_margin.py). 나무 점 ${R.tree_n}개의 손끝 자리를 `
        + `회색 점으로, 나무의 가지를 옅은 선으로 그렸습니다. 반투명 팔은 관절 공간에서 목표에 가장 가까운 나무 점이며, `
        + `목표까지 ${fmtFix(tree.toGoal, 3)}rad 남습니다. 팔은 시작 자세에 서 있습니다.`;
    } else if (isLine) {
      summary = `${L[run]}: 시작과 목표를 관절 공간에서 곧게 이은 ${R.steps}곳을 충돌 검사기(CollisionChecker)의 거리로 쟀습니다. `
        + `시뮬레이션 없이 자세만 바꿉니다. 가장 깊이 ${minus(fmtFix(R.min_dist_mm, 1))}mm(진행 ${fmtFix(R.min_dist_t * 100, 1)}%), `
        + `30mm 아래는 ${span(R.below_margin)}, 0 아래는 ${span(R.below_zero)}입니다.`;
    } else if (run === 'margin0') {
      const M = R.plan;
      summary = `${L[run]}로 계획: RRT 반복 ${M.iterations}, 나무 점 ${M.tree_n}, 지름길 꼭짓점 ${M.short_n}, 경로 ${M.path_rad}rad, `
        + `${M.total_s}초. 실행 중 가장 좁은 거리 ${minus(fmtFix(R.min_dist_mm, 1))}mm(${R.min_dist_t}초), 기둥과 닿은 걸음 `
        + `${M.touch_steps}번(${R.contact_s}초). 계획한 길은 기둥에 닿지 않지만 실제 팔이 조금 늦게 따라가며 스칩니다.`;
    } else {
      summary = `${L[run]}: 계획은 그대로 두고 kp만 ${kp}로 키웠습니다(lab20b_kp.py). 목표와 실제의 차이는 가장 클 때 `
        + `${deg3(R.lag_max_deg)}, 가장 좁은 거리 ${fmtFix(R.min_dist_mm, 1)}mm입니다. 감쇠비 1을 지키느라 kv도 `
        + `${kv ? kv.map((v) => fmtFix(v, 3)).join(' / ') : ''}로 2배가 되어, 어림 kv·q̇/kp가 절반쯤이 됩니다.`;
    }
    const lagText = lag ? `${L.lag}(목표 − 실제): ${JOINT_NAMES.map((j, i) => `${j} ${fix2(lag[i])}°`).join(', ')}`
      + (estimate && run !== 'direct' ? ` · 어림 kv·q̇/kp: ${JOINT_NAMES.map((j, i) => `${j} ${fix2(estimate[i])}°`).join(', ')}`
        + ` (kp ${kp}, kv ${kv.map((v) => fmtFix(v, 3)).join(' / ')})` : '') : null;
    const below = h('div', null,
      h('p', { className: 'fig3d-readout' },
        kind === 'tree' ? `${L[run]}: 나무만 있습니다` : `${isLine ? L.progress : L.time} ${timeText} · ${L.dist} ${minus(fmtFix(dist, 1))}mm`,
        contact ? [' · ', h('strong', { key: 'c', className: 'is-hit' }, L.contact)] : null),
      lagText ? h('p', { className: 'fig3d-readout' }, lagText) : null,
      h('p', { className: 'fig3d-readout' }, summary));
    return h(Stage, { entry, data, theme, reduced, visible, camera: [1.02, 1.22, 0.98], target: [0.13, 0.43, 0], dist: [0.35, 4],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 18th session: the cut of deck page 57 (potcut)

  // The surface U(x, y) of the ㄷ scene up to the window top of deck page 57 (U = 4), cut by a vertical curtain
  // along the line y = c (c = 1 is the slide's line from the start to the goal) or, on demand, across it at the
  // stop x = 1.702. The part of the surface between the camera and the curtain is clipped away, so the curtain
  // stands on the cut edge and the profile is that edge. Facing the curtain turns the view into the plane figure.
  const PC = {
    zs: 0.5,  // U = 4 is 2 units high over the 4 m of the room: the proportions of the slide's window
    light: { curtain: '#ffffff', grid: '#c3ccd2', frame: '#4b5a66', band: '#5b6567', curve: '#0b6b70', cross: '#7b4fb0',
      min: '#c8462e', ball: '#1f5fa8' },
    dark: { curtain: '#1b252d', grid: '#46555f', frame: '#a2b1bb', band: '#8d99a3', curve: '#5cc2c4', cross: '#c39bdf',
      min: '#ff7a63', ball: '#8cc8f0' },
  };

  // Runs of a sampled profile where U <= top; a run that meets the top ends exactly there (linear interpolation),
  // as the curve of the plane figure leaves its window at the top edge.
  function profileRuns(n, sAt, uAt, top) {
    const runs = [];
    let cur = null;
    for (let i = 0; i < n; i++) {
      const s = sAt(i);
      const u = uAt(i);
      if (u <= top) {
        if (!cur) {
          cur = [];
          if (i > 0) {
            const s0 = sAt(i - 1);
            const u0 = uAt(i - 1);
            cur.push([s0 + ((s - s0) * (u0 - top)) / (u0 - u), top]);
          }
          runs.push(cur);
        }
        cur.push([s, u]);
      } else if (cur) {
        const s0 = sAt(i - 1);
        const u0 = uAt(i - 1);
        cur.push([s0 + ((s - s0) * (top - u0)) / (u - u0), top]);
        cur = null;
      }
    }
    return runs;
  }

  function thinPath(points, step) {  // keeps both ends and every point at least step away from the last one kept
    if (points.length <= 2) return points;
    const out = [points[0]];
    let last = points[0];
    for (let i = 1; i < points.length - 1; i++) {
      const p = points[i];
      if (Math.hypot(p[0] - last[0], p[1] - last[1], p[2] - last[2]) >= step) { out.push(p); last = p; }
    }
    out.push(points[points.length - 1]);
    return out;
  }

  function segmentsGeometry(pairs) {  // [[a, b], ...] of [x, y, z] points, drawn as one lineSegments
    const pos = new Float32Array(pairs.length * 6);
    pairs.forEach(([a, b], i) => { pos.set(a, 6 * i); pos.set(b, 6 * i + 3); });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    return g;
  }

  function ClipOn() {  // the clipping planes of this view's materials need the renderer's local clipping
    const { gl, invalidate } = useThree();
    useLayoutEffect(() => { gl.localClippingEnabled = true; invalidate(); }, [gl]);
    return null;
  }

  // Opacity of a curtain's materials from the angle between the view and the curtain's normal: faint from an
  // oblique view (the surface behind shows through), nearly opaque when the camera faces it (the plane figure).
  function CurtainFade({ normal, mats, faceRef, name }) {
    const tmp = useMemo(() => ({ d: new THREE.Vector3(), n: new THREE.Vector3() }), []);
    useFrame((state) => {
      state.camera.getWorldDirection(tmp.d);
      const f = clamp((Math.abs(tmp.d.dot(tmp.n.fromArray(normal))) - 0.85) / 0.14, 0, 1);
      faceRef.current[name] = f;
      for (const [ref, lo, hi] of mats) if (ref.current) ref.current.opacity = lo + (hi - lo) * f;
    });
    return null;
  }

  // Moves the camera to move.pos looking at move.target: the target in a straight line, the offset around it
  // (angle and distance), in 0.9 s; at once when the reader asks for reduced motion. A drag stops the move.
  function CamMove({ ctlRef, move, reduced, tweenRef }) {
    const { invalidate } = useThree();
    useEffect(() => {
      const ctl = ctlRef.current;
      if (!move || !ctl) return undefined;
      const t1 = new THREE.Vector3().fromArray(move.target);
      if (reduced) {
        tweenRef.current = null;
        ctl.target.copy(t1);
        ctl.object.position.fromArray(move.pos);
        ctl.object.lookAt(t1);
        ctl.update();
        invalidate();
        return undefined;
      }
      const t0 = ctl.target.clone();
      const o0 = new THREE.Spherical().setFromVector3(ctl.object.position.clone().sub(t0));
      const o1 = new THREE.Spherical().setFromVector3(new THREE.Vector3().fromArray(move.pos).sub(t1));
      const dTheta = Math.atan2(Math.sin(o1.theta - o0.theta), Math.cos(o1.theta - o0.theta));
      tweenRef.current = { start: performance.now(), dur: 900, t0, t1, o0, o1, dTheta };
      const stop = () => { tweenRef.current = null; };
      ctl.addEventListener('start', stop);
      invalidate();
      return () => ctl.removeEventListener('start', stop);
    }, [move]);
    useFrame((state) => {
      const s = tweenRef.current;
      const ctl = ctlRef.current;
      if (!s || !ctl) return;
      const a = clamp((performance.now() - s.start) / s.dur, 0, 1);
      const e = a < 0.5 ? 2 * a * a : 1 - ((2 - 2 * a) ** 2) / 2;
      const sph = new THREE.Spherical(s.o0.radius + (s.o1.radius - s.o0.radius) * e,
        s.o0.phi + (s.o1.phi - s.o0.phi) * e, s.o0.theta + s.dTheta * e);
      ctl.target.copy(s.t0).lerp(s.t1, e);
      ctl.object.position.copy(ctl.target).add(new THREE.Vector3().setFromSpherical(sph));
      ctl.object.lookAt(ctl.target);
      ctl.update();
      if (a >= 1) tweenRef.current = null;
      else state.invalidate();
    });
    return null;
  }

  const GOAL_TAG = [0.3, 1.3];  // the goal's leader line runs from U 0.3 (above the star) to its label at U 1.3

  function PotcutView({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const col = PC[theme] || { ...PC.dark, curtain: pal.bg, frame: pal.muted, grid: pal.grid };
    const zs = PC.zs;
    const L = data.labels;
    const S = data.surface;
    const Ls = data.lines;
    const R = data.roll;
    const stop = data.stop;
    const top = data.window.U[1];
    const xr = data.window.x;
    const yr = [S.y0, S.y0 + (S.ny - 1) * S.dy];
    const cx = (xr[0] + xr[1]) / 2;
    const yLine = data.line.y;
    const xc = data.cross.x;
    const X = (x) => x - cx;
    const Z = (y) => -(y - yLine);
    const tEnd = (R.n - 1) * R.dt;
    const [mode, setMode] = useState('free');
    const [jc, setJc] = useState(Ls.line_index);
    const [t, setT] = useState(0);
    const [playing, setPlaying] = useState(false);
    const [move, setMove] = useState(null);
    const listId = `fig3d-lines${useId()}`;
    const ctlRef = useRef(null);
    const tweenRef = useRef(null);
    const faceRef = useRef({ main: 0, cross: 0 });
    const tRef = useRef(0);
    const jcRef = useRef(Ls.line_index);
    const modeRef = useRef('free');
    const info = Ls.info[jc];
    const cv = info.c;
    const onLine = jc === Ls.line_index;
    const dec = useMemo(() => ({
      surf: u16Of(S.heights_u16, S.nx * S.ny), cut: bitsOf(S.cut_bits, S.nx * S.ny),
      inside: bitsOf(S.inside_wall_bits, S.nx * S.ny), line: u16Of(data.line.u16, data.line.n),
      cross: u16Of(data.cross.u16, data.cross.n), lines: u16Of(Ls.u16, Ls.nc * Ls.nx),
    }), [data]);
    const crossU = (y) => (dec.cross[clamp(Math.round((y - data.cross.y0) / data.cross.dy), 0, data.cross.n - 1)] / 65535)
      * data.cross.cap;

    // the surface, shown as min(U, 4): cells above the window top are paled, cells inside a wall are grey
    const geom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(S.nx, S.ny, (i, j, o) => {
        o[0] = X(S.x0 + i * S.dx);
        o[1] = (dec.surf[i * S.ny + j] / 65535) * top * zs;
        o[2] = Z(S.y0 + j * S.dy);
      }, (i, j, c) => {
        const m = i * S.ny + j;
        if (dec.inside[m]) { setHex(c, pal.wall); return; }
        viridis(dec.surf[m] / 65535, rgb);
        if (dec.cut[m]) for (let q = 0; q < 3; q++) rgb[q] += (1 - rgb[q]) * pal.paleMix;
        setSrgb(c, rgb);
      });
    }, [dec, theme]);
    const floor = useDisposable(() => segmentsGeometry([[xr[0], yr[0]], [xr[1], yr[0]], [xr[1], yr[1]], [xr[0], yr[1]]]
      .map(([x, y], i, a) => [[X(x), 0, Z(y)], [X(a[(i + 1) % 4][0]), 0, Z(a[(i + 1) % 4][1])]])), []);

    // clipping: keep y >= c (the curtain along the line) or x <= x_stop (the cross curtain); the marks keep 0.1
    // more, so that a mark standing on the curtain stays whole
    const planes = useMemo(() => ({ surf: new THREE.Plane(), mark: new THREE.Plane() }), []);
    const surfClip = useMemo(() => [planes.surf], [planes]);
    const markClip = useMemo(() => [planes.mark], [planes]);
    useLayoutEffect(() => {
      if (mode === 'cross') {
        planes.surf.normal.set(-1, 0, 0); planes.surf.constant = X(xc);
        planes.mark.normal.set(-1, 0, 0); planes.mark.constant = X(xc) + 0.1;
      } else {
        planes.surf.normal.set(0, 0, -1); planes.surf.constant = Z(cv);
        planes.mark.normal.set(0, 0, -1); planes.mark.constant = Z(cv) + 0.1;
      }
      entry.invalidate();
    }, [mode, cv]);

    // the profiles: the 1 mm line of the slide for c = 1, the 12.5 mm stack for the other lines
    const mainRuns = useMemo(() => {
      const runs = onLine
        ? profileRuns(data.line.n, (i) => data.line.x0 + i * data.line.dx, (i) => (dec.line[i] / 65535) * data.line.cap, top)
        : profileRuns(Ls.nx, (i) => Ls.x0 + i * Ls.dx, (i) => (dec.lines[jc * Ls.nx + i] / 65535) * Ls.cap, top);
      return runs.map((r) => thinPath(r.map(([x, u]) => [X(x), u * zs, 0]), 0.012));
    }, [dec, jc]);
    const crossRuns = useMemo(() => profileRuns(data.cross.n, (i) => data.cross.y0 + i * data.cross.dy,
      (i) => (dec.cross[i] / 65535) * data.cross.cap, top).map((r) => thinPath(r.map(([y, u]) => [0, u * zs, Z(y)]), 0.012)),
    [dec]);
    const xTicks = range(xr[0], xr[1], 0.5);
    const yTicks = range(yr[0], yr[1], 0.5);
    const uTicks = range(0, top, 1);
    const mainGrid = useDisposable(() => segmentsGeometry([
      ...xTicks.map((x) => [[X(x), 0, 0], [X(x), top * zs, 0]]), ...uTicks.map((u) => [[X(xr[0]), u * zs, 0], [X(xr[1]), u * zs, 0]]),
    ]), []);
    const crossGrid = useDisposable(() => segmentsGeometry([
      ...yTicks.map((y) => [[0, 0, Z(y)], [0, top * zs, Z(y)]]), ...uTicks.map((u) => [[0, u * zs, Z(yr[0])], [0, u * zs, Z(yr[1])]]),
    ]), []);
    const mainFrame = useDisposable(() => segmentsGeometry([[xr[0], 0], [xr[1], 0], [xr[1], top], [xr[0], top]]
      .map(([x, u], i, a) => [[X(x), u * zs, 0], [X(a[(i + 1) % 4][0]), a[(i + 1) % 4][1] * zs, 0]])), []);
    const crossFrame = useDisposable(() => segmentsGeometry([[yr[0], 0], [yr[1], 0], [yr[1], top], [yr[0], top]]
      .map(([y, u], i, a) => [[0, u * zs, Z(y)], [0, a[(i + 1) % 4][1] * zs, Z(a[(i + 1) % 4][0])]])), []);

    const goalLead = useDisposable(() => segmentsGeometry([[[X(data.goal[0]), (GOAL_TAG[1] - 0.06) * zs, 0],
      [X(data.goal[0]), GOAL_TAG[0] * zs, 0]]]), []);

    // the camera: the controls' saved state (처음 시점), facing the curtain along y = c, facing the cross curtain
    const goalOf = (m, j) => {
      const ctl = ctlRef.current;
      if (m === 'line') {
        const z = Z(Ls.info[j].c);
        return { pos: [-0.05, 0.92, z + 5.0], target: [-0.05, 0.92, z] };
      }
      if (m === 'cross') return { pos: [X(xc) + 4.1, 0.92, 0], target: [X(xc), 0.92, 0] };
      return { pos: ctl.position0.toArray(), target: ctl.target0.toArray() };
    };
    const go = (m) => {
      modeRef.current = m;
      setMode(m);
      if (ctlRef.current) setMove({ ...goalOf(m, jcRef.current) });
    };
    const changeC = (v) => {
      const j = clamp(Math.round((v - Ls.c0) / Ls.dc), 0, Ls.nc - 1);
      const ctl = ctlRef.current;
      if (modeRef.current === 'line' && ctl) {  // the camera keeps its angle and moves with the curtain
        const dz = Z(Ls.info[j].c) - Z(Ls.info[jcRef.current].c);
        const tw = tweenRef.current;
        if (tw) { tw.t0.z += dz; tw.t1.z += dz; }
        ctl.object.position.z += dz;
        ctl.target.z += dz;
        ctl.update();
      }
      jcRef.current = j;
      setJc(j);
    };
    const onReset = () => {
      tweenRef.current = null;
      modeRef.current = 'free';
      setMode('free');
      jcRef.current = Ls.line_index;
      setJc(Ls.line_index);
    };

    // b08's ball: the positions of its loop, 0.01 s apart, played at the speed of the run
    const setTime = (v) => { tRef.current = v; setT(v); };
    useLoop(playing && visible, (dt) => {
      const nv = tRef.current + dt;
      if (nv >= tEnd) { setTime(tEnd); setPlaying(false); return false; }
      setTime(nv);
      return true;
    });
    const play = () => {
      if (playing) { setPlaying(false); return; }
      if (jcRef.current !== Ls.line_index) changeC(yLine);
      if (modeRef.current === 'cross') go('line');
      if (tRef.current >= tEnd - 1e-9) setTime(0);
      setPlaying(true);
    };
    const fi = clamp(t / R.dt, 0, R.n - 1);
    const i0 = Math.floor(fi);
    const i1 = Math.min(i0 + 1, R.n - 1);
    const bx = R.x[i0] + (R.x[i1] - R.x[i0]) * (fi - i0);
    const bu = R.U[i0] + (R.U[i1] - R.U[i0]) * (fi - i0);
    const ballOn = onLine && mode !== 'cross';
    const ballShown = ballOn && (t > 0 || playing);  // at 0 s the ball would hide the start mark

    useEffect(() => {
      entry.api = {
        setMode: (m) => { if (['free', 'line', 'cross'].includes(m)) go(m); },
        setC: (v) => changeC(Number(v)),
        setTime: (v) => { setPlaying(false); setTime(clamp(Number(v), 0, tEnd)); },
        state: () => {
          const ctl = ctlRef.current;
          return { mode: modeRef.current, c: Ls.info[jcRef.current].c, t: tRef.current, moving: Boolean(tweenRef.current),
            face: { ...faceRef.current }, camera: ctl ? ctl.object.position.toArray() : null,
            target: ctl ? ctl.target.toArray() : null, home: ctl ? ctl.position0.toArray() : null,
            clip: [...planes.surf.normal.toArray(), planes.surf.constant], ring: cRing };
        },
      };
    });

    // marks: on the line y = 1 (start, goal, b08's stop, the ball), on the curtain (wall bands, dips), on the cross
    const curtainRef = useRef();
    const gridRef = useRef();
    const bandRefs = [useRef(), useRef(), useRef()];
    const cCurtainRef = useRef();
    const cGridRef = useRef();
    const cBandRefs = [useRef(), useRef()];
    const startP = [X(data.start[0]), top * zs, Z(data.start[1])];
    const goalP = [X(data.goal[0]), data.goal_U * zs + 0.06, Z(data.goal[1])];
    const stopP = [X(stop.xy[0]), stop.U * zs, Z(stop.xy[1])];
    const atM = (x, u) => [X(x), u * zs, Z(cv)];
    const atC = (y, u) => [X(xc), u * zs, Z(y)];
    const fmt1 = (v) => fmtFix(v, 1);
    const cText = fmtFix(cv, 2);
    const minText = `${L.min} (${fmtFix(stop.xy[0], 3)}, ${fmt1(stop.xy[1])})\n높이 ${fmtFix(stop.U, 3)}`;
    // where the line y = c crosses the cross cut: inside an arm (the class function clamps d there and gives about
    // 9950), above the window top, or on the drawn profile (only then the ring). The ring has no scene label: placed
    // next to it, a label covered the cross profile at 42 (1280 px) and 45 (400 px) of the 50 slider values that draw
    // a ring, so the readout names the ring instead
    const cBand = data.cross.bands.find(([a, b]) => cv >= a - 1e-9 && cv <= b + 1e-9);
    const cU = data.cross.at_lines[jc];
    const cRing = !onLine && !cBand && cU <= top;
    const labels = [];
    if (mode !== 'cross') {
      const face = mode === 'line';
      (face ? xTicks : [0, 1, 2, 3]).forEach((v) => labels.push({ id: `mx${v}`, text: face ? fmt1(v) : minus(v),
        pos: atM(v, 0), cls: 'is-tick', anchor: 'below' }));
      uTicks.forEach((v) => labels.push({ id: `mu${v}`, text: String(v), pos: atM(xr[0], v), cls: 'is-tick', anchor: 'left' }));
      if (face) {
        labels.push({ id: 'mxn', text: onLine ? data.slide.xlabel : `x (m), y = ${cText}m 줄을 따라`,
          pos: atM((xr[0] + xr[1]) / 2, -0.5), cls: 'is-tick', anchor: 'below' });
      } else {
        labels.push({ id: 'mxn', text: L.x, pos: atM(xr[1], 0), cls: 'is-tick', anchor: 'right' });
      }
      labels.push(face ? { id: 'mun', text: data.slide.ylabel, pos: atM(xr[0], top), cls: 'is-tick', anchor: 'above' }
        : { id: 'mun', text: data.slide.ylabel, pos: atM(xr[0], 2.5), anchor: 'left' });  // clear of the plateau
      info.bands.forEach(([, b, name], k) => labels.push({ id: `mb${k}`, text: `← ${name}`, pos: atM(b + 0.03, face ? 3.72 : 3.3),
        anchor: 'right' }));
      if (onLine) {
        // below-left of the minimum in both views: centred below it, the label covered the valley behind the wall
        // (x 2.1 to 2.6) in the face-on view, and in the oblique view the x ticks 2 and 3 lie just below and right of it
        labels.push({ id: 'min', text: minText, pos: stopP, cls: 'is-strong is-pre', anchor: 'belowLeft', color: col.min });
        labels.push({ id: 'goal', text: `목표: 높이 ${data.goal_U}`, pos: atM(data.goal[0], GOAL_TAG[1]), cls: 'is-strong',
          anchor: 'above' });
        // face-on, the top-left corner is too narrow at 400 px (the label covered the curve from x 0.19 to 0.51): the
        // label goes lower, under the start's x and left of the curve, and its arrow points up to the start
        labels.push({ id: 'start', text: `${L.start}\n높이 ${data.start_U} ↑`, pos: atM(xr[0] + 0.03, face ? 2.2 : 3.55),
          cls: 'is-pre', anchor: 'right' });
      } else {
        // below-left of each dip, where the curve is higher (the dip is a low point of the line): centred below it,
        // the label met the curve and the wall label at 400 px (y = 0.2, 0.45, 0.5 and their mirrors)
        info.dips.forEach(([x, u], k) => labels.push({ id: `md${k}`, text: '우묵한 곳', pos: atM(x, u), cls: 'is-num',
          anchor: 'belowLeft', color: col.min }));
      }
      if (!face) {
        // ends at the curtain's top-right corner, so it stays inside the canvas when the curtain comes nearer (c < 1)
        labels.push({ id: 'line', text: `줄 y = ${cText}m`, pos: atM(xr[1], top), cls: 'is-strong', anchor: 'belowLeft' });
        if (cv <= 2.0) labels.push({ id: 'cut', text: L.cut, pos: [X(xr[0] + 0.05), top * zs, Z(2.35)], anchor: 'right' });
      }
    } else {
      yTicks.forEach((v) => labels.push({ id: `cy${v}`, text: fmt1(v), pos: atC(v, 0), cls: 'is-tick', anchor: 'below' }));
      uTicks.forEach((v) => labels.push({ id: `cu${v}`, text: String(v), pos: atC(yr[0], v), cls: 'is-tick', anchor: 'left' }));
      labels.push({ id: 'cyn', text: `y (m), x = ${fmtFix(xc, 3)}m 줄을 따라`, pos: atC((yr[0] + yr[1]) / 2, -0.5),
        cls: 'is-tick', anchor: 'below' });
      labels.push({ id: 'cun', text: data.slide.ylabel, pos: atC(yr[0], top), cls: 'is-tick', anchor: 'above' });
      data.cross.bands.forEach(([a, b, name], k) => labels.push({ id: `cb${k}`, text: name, pos: atC((a + b) / 2, top),
        anchor: 'above' }));
      labels.push({ id: 'cmin', text: minText, pos: stopP, cls: 'is-strong is-pre', anchor: 'below', color: col.min });
    }

    // the curtain, its grid, bands and frame are all drawn after the opaque scene, in this order (renderOrder)
    const basic = (ref, color) => h('meshBasicMaterial', { ref, color, transparent: true, depthWrite: false,
      side: THREE.DoubleSide });
    const frameMat = () => h('lineBasicMaterial', { color: col.frame, transparent: true, depthWrite: false });
    const ring = (key, pos, rotY) => h('mesh', { key, position: pos, rotation: [0, rotY, 0] },
      h('torusGeometry', { args: [0.05, 0.011, 10, 28] }), h('meshStandardMaterial', { color: col.min, roughness: 0.5 }));
    const scene = [
      h(ClipOn, { key: 'clip' }),
      h(CamMove, { key: 'cam', ctlRef, move, reduced, tweenRef }),
      h(CurtainFade, { key: 'fadeM', name: 'main', normal: [0, 0, 1], faceRef,
        mats: [[curtainRef, 0.22, 0.96], [gridRef, 0.35, 0.9], ...bandRefs.map((r) => [r, 0.45, 0.95])] }),
      h(CurtainFade, { key: 'fadeC', name: 'cross', normal: [1, 0, 0], faceRef,
        mats: [[cCurtainRef, 0.22, 0.96], [cGridRef, 0.35, 0.9], ...cBandRefs.map((r) => [r, 0.45, 0.95])] }),
      h('mesh', { key: 'surf', geometry: geom },
        h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1,
          polygonOffsetUnits: 1, clippingPlanes: surfClip })),
      h('lineSegments', { key: 'floor', geometry: floor }, h('lineBasicMaterial', { color: pal.grid, clippingPlanes: surfClip })),
      h('group', { key: 'main', position: [0, 0, Z(cv)], visible: mode !== 'cross' },
        h('mesh', { position: [0, (top * zs) / 2, 0], renderOrder: 1 },
          h('planeGeometry', { args: [xr[1] - xr[0], top * zs] }), basic(curtainRef, col.curtain)),
        h('lineSegments', { geometry: mainGrid, renderOrder: 2 },
          h('lineBasicMaterial', { ref: gridRef, color: col.grid, transparent: true, depthWrite: false })),
        h('lineSegments', { geometry: mainFrame, renderOrder: 3 }, frameMat()),
        ...info.bands.slice(0, 3).map(([a, b], k) => h('mesh', { key: `b${jc}-${k}`, position: [(X(a) + X(b)) / 2, (top * zs) / 2, 0],
          renderOrder: 2 }, h('planeGeometry', { args: [b - a, top * zs] }), basic(bandRefs[k], col.band))),
        ...mainRuns.map((r, k) => h(PolyTube, { key: `p${jc}-${k}`, points: r, radius: 0.016, color: col.curve })),
        ...(onLine ? [] : info.dips.map(([x, u], k) => ring(`d${jc}-${k}`, [X(x), u * zs, 0], 0))),
        onLine ? h('lineSegments', { key: 'lead', geometry: goalLead, renderOrder: 3 },
          h('lineBasicMaterial', { color: pal.ink, transparent: true, depthWrite: false })) : null),
      h('group', { key: 'cross', position: [X(xc), 0, 0], visible: mode === 'cross' },
        h('mesh', { position: [0, (top * zs) / 2, 0], rotation: [0, Math.PI / 2, 0], renderOrder: 1 },
          h('planeGeometry', { args: [yr[1] - yr[0], top * zs] }), basic(cCurtainRef, col.curtain)),
        h('lineSegments', { geometry: crossGrid, renderOrder: 2 },
          h('lineBasicMaterial', { ref: cGridRef, color: col.grid, transparent: true, depthWrite: false })),
        h('lineSegments', { geometry: crossFrame, renderOrder: 3 }, frameMat()),
        ...data.cross.bands.slice(0, 2).map(([a, b], k) => h('mesh', { key: `cb${k}`, position: [0, (top * zs) / 2, (Z(a) + Z(b)) / 2],
          rotation: [0, Math.PI / 2, 0], renderOrder: 2 }, h('planeGeometry', { args: [b - a, top * zs] }), basic(cBandRefs[k], col.band))),
        ...crossRuns.map((r, k) => h(PolyTube, { key: `q${k}`, points: r, radius: 0.016, color: col.cross })),
        cRing ? ring('cring', [0, crossU(cv) * zs, Z(cv)], Math.PI / 2) : null),
      h('mesh', { key: 'start', position: [startP[0], startP[1] + 0.035, startP[2]] },
        h('coneGeometry', { args: [0.04, 0.07, 20] }), h('meshStandardMaterial', { color: pal.ink, clippingPlanes: markClip })),
      h('mesh', { key: 'goal', position: goalP }, h('octahedronGeometry', { args: [0.075] }),
        h('meshStandardMaterial', { color: pal.gold, roughness: 0.35, clippingPlanes: markClip })),
      h('mesh', { key: 'stop', position: stopP }, h('sphereGeometry', { args: [0.045, 20, 14] }),
        h('meshStandardMaterial', { color: col.min, roughness: 0.45, clippingPlanes: markClip })),
      ballShown ? h('mesh', { key: 'ball', position: [X(bx), Math.min(bu, top) * zs + 0.05, Z(yLine)] },
        h('sphereGeometry', { args: [0.05, 20, 14] }),
        h('meshStandardMaterial', { color: col.ball, roughness: 0.4, clippingPlanes: markClip })) : null,
    ];

    const pressedLine = mode === 'line';
    const pressedCross = mode === 'cross';
    const controls = [
      h('div', { key: 'views', className: 'fig3d-buttons' },
        h('button', { type: 'button', 'aria-pressed': pressedLine, onClick: () => go(pressedLine ? 'free' : 'line') },
          '평면 그림처럼 보기'),
        h('button', { type: 'button', 'aria-pressed': pressedCross, onClick: () => go(pressedCross ? 'free' : 'cross') },
          `가로 단면 보기(x = ${fmtFix(xc, 3)})`),
        h('button', { type: 'button', 'aria-pressed': playing, onClick: play }, playing ? '멈춤' : '공 굴리기')),
      h(Range, { key: 'c', label: '줄 y =', min: Ls.c0, max: Ls.c0 + (Ls.nc - 1) * Ls.dc, step: Ls.dc, value: cv,
        list: listId, text: `${cText}m`, valueText: `y = ${cText}m${onLine ? ', 4일차 보충판 57쪽의 줄' : ''}`, onChange: changeC }),
      h('datalist', { key: 'dl', id: listId }, h('option', { value: yLine, label: '교안의 줄' })),
      h(Range, { key: 'time', label: '시간', min: 0, max: tEnd, step: R.dt, value: t, text: `${t.toFixed(2)}초`,
        valueText: `${t.toFixed(2)}초`, onChange: (v) => { setPlaying(false); setTime(v); } }),
    ];

    // the readout: the line (its walls, its lowest point, its dips and what 1 cm across the line does), the cross cut,
    // the ball
    const f3 = (v) => fmtFix(v, 3);
    const f5 = (v) => fmtFix(v, 5);
    const ringMin = Math.min(...stop.ring_U);
    const lineParts = [`줄 y = ${cText}m${onLine ? '(4일차 보충판 57쪽의 줄)' : ''}: `,
      info.bands.length ? `벽을 지나는 구간 ${info.bands.map(([a, b, n]) => `x ${f3(a)}~${f3(b)}m(${n})`).join(', ')}. `
        : '벽을 지나지 않습니다. ',
      `가장 낮은 곳 x = ${f3(info.lowest[0])}m, U = ${f3(info.lowest[1])}. `];
    if (!info.dips.length) lineParts.push('벽 앞(x < 2.5m)에는 우묵한 곳이 없습니다.');
    for (const [x, u, up, down] of info.dips) {
      const lo = Math.min(up, down);
      if (lo > 0 && onLine) {
        lineParts.push(`우묵한 곳 x = ${f3(x)}m, U = ${f3(u)}: 줄을 가로질러 1cm 옮기면 양쪽 모두 ${f5(lo)} 높아집니다. `
          + `b08_potential.py가 잰 둘레 1cm 여덟 곳도 모두 더 높아(가장 낮은 곳 ${f5(ringMin)}) 공이 멈추는 곳(국소 최소점)입니다. `);
      } else if (lo > 0) {
        lineParts.push(`우묵한 곳 x = ${f3(x)}m, U = ${f3(u)}: 줄을 가로질러 1cm 옮겨도 양쪽 모두 ${f5(lo)} 이상 높아집니다. `);
      } else {
        lineParts.push(`우묵한 곳 x = ${f3(x)}m, U = ${f3(u)}: 줄을 가로질러 1cm 옮기면 ${up < down ? 'y가 커지는' : 'y가 작아지는'} `
          + `쪽으로 ${f5(-lo)} 낮아집니다. 이 줄 위에서만 우묵하고, 공은 그쪽으로 더 내려갑니다. `);
      }
    }
    const [b0, b1] = data.cross.bands;
    const gm = data.cross.grid_min;
    const crossParts = [`가로 단면 x = ${f3(xc)}m: ${b0[2]}(y ${f3(b0[0])}~${f3(b0[1])}m)과 ${b1[2]}(y ${f3(b1[0])}~${f3(b1[1])}m) `
      + `사이에서 가장 낮은 곳은 y = ${f3(gm.y)}m, U = ${f3(gm.U)}입니다. `
      + Object.entries(data.cross.samples).map(([y, u]) => `y = ${y}m에서는 U = ${f3(u)}`).join(', ')
      + '입니다. 줄을 따라 보아도 가로질러 보아도 둘레보다 낮고, b08_potential.py가 잰 둘레 1cm 여덟 곳도 모두 더 높아서 '
      + '공은 여기서 멈춥니다(4일차 보충판 61~62쪽). '];
    if (cBand && !onLine) {
      crossParts.push(`줄 y = ${cText}m는 이 단면에서 ${cBand[2]}(y ${f3(cBand[0])}~${f3(cBand[1])}m) 안을 지납니다.`);
    } else if (!onLine) {
      crossParts.push(`줄 y = ${cText}m는 이 단면의 y = ${cText}m${cRing ? '(빈 동그라미)' : ''}를 지나고, 그곳의 높이는 U = ${f3(cU)}입니다.`
        + (cU > top ? ` 창 위 끝 ${top}보다 높아서 그림에는 표시하지 않습니다.` : ''));
    }
    const printedStop = (data.printed['b08_potential.py'][0].match(/위치 \[([^\]]+)\]/) || ['', ''])[1].trim().replace(/\s+/g, ' ');
    let rollText = `공: ${t.toFixed(2)}초, x = ${f3(bx)}m, y = ${f3(yLine)}m, U = ${f3(bu)}. `;
    if (!onLine) {
      rollText = `공은 줄 y = ${yLine}m 위를 굴러갑니다. 막대를 ${yLine}로 두면 보이고, "공 굴리기"를 누르면 막대가 저절로 `
        + `${yLine}이 됩니다. `;
    } else if (mode === 'cross') {
      rollText = `공은 줄 y = ${yLine}m 위를 굴러가므로 가로 단면에서는 그리지 않습니다. "공 굴리기"를 누르면 줄 정면으로 돌아갑니다. `;
    }
    const below = h('div', null,
      h('p', { className: 'fig3d-readout' }, mode === 'cross' ? crossParts.join('') : lineParts.join('')),
      h('p', { className: 'fig3d-readout' }, rollText,
        `b08_potential.py와 같은 걸음(0.01초, ${R.steps}걸음)입니다. ${R.still_from_s}초부터는 멈춘 자리 x = ${f3(R.final_x)}m에서 `
        + `0.01mm 안에 있고, ${R.steps}걸음 내내 y는 ${yLine}에서 벗어나지 않습니다(가장 큰 차이 ${R.y_max_offset}m). `
        + `b08_potential.py는 60초 뒤 위치를 [${printedStop}]로 찍습니다.`));
    const help = '"평면 그림처럼 보기"는 카메라를 줄 y = c의 커튼 정면으로 돌려 평면 그림과 같은 모습을 만들고, 한 번 더 누르면 '
      + '처음의 비스듬한 시점으로 돌아갑니다. "가로 단면 보기"는 줄을 가로지르는 커튼을 세우고 그 정면으로 돌립니다.';
    return h(Stage, { entry, data, theme, reduced, visible, camera: [-3.05, 3.65, 3.78], target: [-0.25, 0.6, -0.7], dist: [1.5, 20],
      labels, controls, below, ctlRef, onReset, help }, scene);
  }

  // ---------------------------------------------------------------- 18th and 19th sessions: paths in the joint space

  const TREE_COLOR = '#17becf';  // tab:cyan, the tree and the roadmap of the plane figures
  const CURVES = ['raw', 'short', 'spline', 'safe'];
  const CURVE_COLOR = { raw: TREE_COLOR, short: TAB.orange, spline: TAB.purple, safe: TAB.red };
  const BAND_RGB = { free: [246, 211, 122], blocked: [156, 122, 44] };  // singular band over free and blocked texels

  // The fold of CspaceView (0 square, 100 cylinder, 200 torus) as a hook for the joint-space views below.
  function useFold(initial, reduced) {
    const [fold, setFoldState] = useState(initial);
    const foldRef = useRef(fold);
    foldRef.current = fold;
    const tween = useRef(0);
    const stop = () => { cancelAnimationFrame(tween.current); tween.current = 0; };
    useEffect(() => stop, []);
    const animateTo = (target) => {
      stop();
      const from = foldRef.current;
      if (reduced || from === target) { setFoldState(target); return; }
      const dur = 450 + 9 * Math.abs(target - from);
      const t0 = performance.now();
      const step = (now) => {
        const s = clamp((now - t0) / dur, 0, 1);
        const e = s < 0.5 ? 2 * s * s : 1 - 2 * (1 - s) * (1 - s);
        setFoldState(s < 1 ? Math.round((from + (target - from) * e) * 10) / 10 : target);
        tween.current = s < 1 ? requestAnimationFrame(step) : 0;
      };
      tween.current = requestAnimationFrame(step);
    };
    const fm = useMemo(() => foldModel(fold / 100), [fold]);
    return { fold, fm, animateTo, setFold: (v) => { stop(); setFoldState(clamp(Number(v), 0, 200)); } };
  }

  function foldControls(F, L, disabled = false) {
    return h('div', { key: 'fold', style: { display: 'contents' } },
      h(Range, { label: L.fold, min: 0, max: 200, step: 1, value: Math.round(F.fold), text: foldText(Math.round(F.fold)),
        onChange: (v) => F.setFold(v), disabled }),
      h('div', { className: 'fig3d-buttons', role: 'group', 'aria-label': '접기 단계' },
        [[0, L.flat], [100, L.cylinder], [200, L.torus]].map(([v, txt]) => h('button', {
          key: v, type: 'button', disabled, 'aria-pressed': F.fold === v, onClick: () => F.animateTo(v) }, txt))));
  }

  // Tick labels of the joint-space surface: q1 values along the line q2 = q1At, q2 values along q1 = q2At.
  function jointTicks(fm, L, fold, { q1s = [-180, -90, 0, 90, 180], q2s = [-180, 0, 90, 180], q1At = -90, q2At = -90 } = {}) {
    const s1 = L.q1.split(' ').pop();
    const s2 = L.q2.split(' ').pop();
    const tick = (id, q1, q2, text) => ({ id, text, pos: fm.at(q1, q2, 0.06), normal: fm.normal(q1, q2), cls: 'is-tick',
      anchor: 'center' });
    const out = [];
    for (const v of q1s) {
      if (v === 180 && fold >= 190) continue;
      out.push(tick(`t1${v}`, v, q1At, `${s1} ${v === -180 && fold >= 190 ? '±180°' : fmtDeg(v)}`));
    }
    for (const v of q2s) {
      if (v === 180 && fold >= 90) continue;
      out.push(tick(`t2${v}`, q2At, v, `${s2} ${v === -180 && fold >= 90 ? '±180°' : fmtDeg(v)}`));
    }
    return out;
  }

  // The folded joint-space surface (the colours of the plane figure) with its two seams; tint(q1, q2, blocked)
  // may return another colour for a texel.
  function JointSurface({ blocked, n, fm, tint, onPick }) {
    const { invalidate } = useThree();
    const geom = useDisposable(() => foldGeometry(CS_N), []);
    useLayoutEffect(() => { applyFold(geom, CS_N, fm); invalidate(); }, [geom, fm]);
    const tex = useDisposable(() => cspaceTexture(blocked, n, tint), [blocked, tint]);
    const seams = useMemo(() => {
      const along = range(-180, 180, 3);
      return { q1: [-180, 180].map((q1) => along.map((q2) => fm.at(q1, q2, 0.02))),
        q2: [-180, 180].map((q2) => along.map((q1) => fm.at(q1, q2, 0.02))) };
    }, [fm]);
    return h('group', null,
      h('mesh', { geometry: geom, onClick: (e) => { if (onPick && e.uv && !(e.delta > 6)) onPick(e.uv.x * 360 - 180, e.uv.y * 360 - 180); } },
        h('meshLambertMaterial', { map: tex, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1,
          polygonOffsetUnits: 1 })),
      seams.q1.map((pts, i) => h(PolyTube, { key: `s1${i}`, points: pts, radius: 0.028, color: SEAM_Q1, joints: false })),
      seams.q2.map((pts, i) => h(PolyTube, { key: `s2${i}`, points: pts, radius: 0.028, color: SEAM_Q2, joints: false })));
  }

  // Straight pieces [[q1, q2], [q1, q2]] in degrees, drawn on the surface through place([q1, q2]) -> [x, y, z].
  function SurfaceSegments({ pairs, place, color, opacity = 1, maxStep = 4 }) {
    const geo = useDisposable(() => {
      const seg = [];
      for (const [a, b] of pairs) {
        const piece = densify([a, b], maxStep).map(place);
        for (let i = 1; i < piece.length; i++) seg.push(...piece[i - 1], ...piece[i]);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(seg), 3));
      return g;
    }, [pairs, place]);
    return h('lineSegments', { geometry: geo, frustumCulled: false },
      h('lineBasicMaterial', { color, transparent: opacity < 1, opacity }));
  }

  function SurfacePoints({ pts, place, color, size = 3 }) {
    const geo = useDisposable(() => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts.flatMap(place)), 3));
      return g;
    }, [pts, place]);
    return h('points', { geometry: geo, frustumCulled: false },
      h('pointsMaterial', { color, size, sizeAttenuation: false }));
  }

  // The arm seen from above (the workspace of arm_cspace.py), drawn to scale: the parts of a link inside an
  // obstacle are red. trail: tip points drawn faint; done: the part of the trail already travelled.
  function ArmWork({ arm, q, pal, trail, done, ghosts, label }) {
    const a1 = q[0] * DEG;
    const a2 = q[1] * DEG;
    const [o, e, t] = armJointsRad(arm, a1, a2);
    const pen = armPenetration(arm, a1, a2);
    const w = 2 * arm.link_radius;
    const bar = (p, r, key, stroke, opacity = 1) => h('line', { key, x1: p[0], y1: p[1], x2: r[0], y2: r[1], stroke,
      strokeWidth: w, strokeLinecap: 'round', opacity });
    const poly = (pts, key, stroke, width, opacity) => h('polyline', { key, fill: 'none', stroke, strokeWidth: width, opacity,
      strokeLinejoin: 'round', points: pts.map((p) => `${p[0].toFixed(4)},${p[1].toFixed(4)}`).join(' ') });
    return h('svg', { className: 'fig3d-sketch is-large', viewBox: '-0.8 -0.8 1.6 1.6', role: 'img', 'aria-label': label },
      h('g', { transform: 'scale(1,-1)' },
        h('circle', { cx: 0, cy: 0, r: arm.L1 + arm.L2, fill: 'none', stroke: pal.grid, strokeWidth: 0.006,
          strokeDasharray: '0.03 0.03' }),
        arm.obstacles.map(([x, y, r], i) => h('circle', { key: `o${i}`, cx: x, cy: y, r, fill: pal.blocked })),
        trail ? poly(trail, 'trail', TAB.red, 0.008, 0.35) : null,
        done && done.length > 1 ? poly(done, 'done', TAB.red, 0.012, 1) : null,
        (ghosts || []).map((g, i) => h('g', { key: `g${i}` }, bar(g[0], g[1], 'a', pal.ghost, 0.45), bar(g[1], g[2], 'b', pal.ghost, 0.45))),
        bar(o, e, 'l1', TAB.blue), bar(e, t, 'l2', TAB.blue),
        pen.map((p, i) => bar(p.from, p.to, `p${i}`, TAB.red)),
        h('circle', { cx: 0, cy: 0, r: 0.03, fill: pal.ink }),
        h('circle', { cx: e[0], cy: e[1], r: 0.016, fill: pal.bg, stroke: pen.length ? TAB.red : TAB.blue, strokeWidth: 0.008 })));
  }

  // Values along a path as a line under the view: the SVG stretches to the width, the labels are HTML.
  function Strip({ values, lo, hi, at, mark, band, label, unit, onPick, fmt = (v) => fmtFix(v, 1) }) {
    const W = 1000;
    const H = 100;
    const X = (i) => (values.length < 2 ? 0 : (i / (values.length - 1)) * W);
    const Y = (v) => H - ((clamp(v, lo, hi) - lo) / (hi - lo)) * H;
    const every = Math.max(1, Math.floor(values.length / 600));
    let d = '';
    for (let i = 0; i < values.length; i += every) d += `${d ? 'L' : 'M'}${X(i).toFixed(1)},${Y(values[i]).toFixed(1)}`;
    d += `L${W},${Y(values[values.length - 1]).toFixed(1)}`;
    const pick = (e) => {
      if (!onPick) return;
      const r = e.currentTarget.getBoundingClientRect();
      onPick(clamp((e.clientX - r.left) / r.width, 0, 1));
    };
    const zero = lo < 0 && hi > 0;
    return h('div', { className: 'fig3d-strip' },
      h('div', { className: 'fig3d-strip-y', 'aria-hidden': 'true' }, h('span', null, fmt(hi)), h('span', null, fmt(lo))),
      h('svg', { viewBox: `0 0 ${W} ${H}`, preserveAspectRatio: 'none', role: 'img', 'aria-label': label, onPointerDown: pick },
        band ? h('rect', { x: 0, y: Y(band[1]), width: W, height: Y(band[0]) - Y(band[1]), className: 'is-band' }) : null,
        zero && !band ? h('rect', { x: 0, y: Y(0), width: W, height: H - Y(0), className: 'is-below' }) : null,
        zero ? h('line', { x1: 0, x2: W, y1: Y(0), y2: Y(0), className: 'is-zero' }) : null,
        h('path', { d, className: 'is-line' }),
        mark != null ? h('line', { x1: X(mark), x2: X(mark), y1: 0, y2: H, className: 'is-mark' }) : null,
        at != null ? h('line', { x1: X(at), x2: X(at), y1: 0, y2: H, className: 'is-at' }) : null),
      h('div', { className: 'fig3d-strip-x', 'aria-hidden': 'true' },
        h('span', null, '0%'), h('span', null, `${label} (${unit})`), h('span', null, '100%')));
  }

  // The twenty seeds of b12_rrt_seeds.py: path length per seed (circle: over the obstacle, square: elbow folded below)
  function SeedChart({ seeds, mean, sel, onPick, pal }) {
    const lo = 3.5;
    const hi = 8.5;
    const X = (i) => 24 + (i * 552) / 19;
    const Y = (v) => 110 - ((v - lo) / (hi - lo)) * 100;
    return h('div', { className: 'fig3d-seeds' },
      h('svg', { viewBox: '0 0 600 120', role: 'img', 'aria-label': `씨앗 스무 개의 경로 길이, 평균 ${fmtFix(mean, 2)}rad` },
        [4, 5, 6, 7, 8].map((v) => h('line', { key: v, x1: 14, x2: 586, y1: Y(v), y2: Y(v), stroke: pal.grid, strokeWidth: 0.6 })),
        h('line', { x1: 14, x2: 586, y1: Y(mean), y2: Y(mean), stroke: pal.muted, strokeWidth: 1.4, strokeDasharray: '6 4' }),
        seeds.map((s, i) => {
          const c = s.below ? '#b8860b' : '#0b6b70';
          const r = i === sel ? 8 : 5.5;
          const shape = s.below
            ? h('rect', { x: X(i) - r, y: Y(s.length_rad) - r, width: 2 * r, height: 2 * r, fill: c })
            : h('circle', { cx: X(i), cy: Y(s.length_rad), r, fill: c });
          return h('g', { key: i, onClick: () => onPick(i), style: { cursor: 'pointer' } }, shape,
            i === sel ? h('circle', { cx: X(i), cy: Y(s.length_rad), r: r + 4, fill: 'none', stroke: pal.ink, strokeWidth: 1.5 }) : null);
        })),
      h('p', { className: 'fig3d-seeds-note' }, `가로: 씨앗 0~19, 세로: 경로 길이 3.5~8.5rad, 점선: 평균 ${fmtFix(mean, 2)}rad. `
        + '동그라미는 장애물 위로, 네모는 팔꿈치를 음수로 접어 아래로 돈 경로입니다. 점을 누르면 그 씨앗을 고릅니다.'));
  }

  function usePlayer(visible, seconds, initial = 0) {  // a position s in [0, 1] that plays from where it stands to the end
    const [s, setSState] = useState(initial);
    const [playing, setPlaying] = useState(false);
    const sRef = useRef(initial);
    const setS = (v) => { sRef.current = v; setSState(v); };
    useLoop(playing && visible, (dt) => {
      const nv = sRef.current + dt / seconds;
      if (nv >= 1) { setS(1); setPlaying(false); return false; }
      setS(nv);
      return true;
    });
    const toggle = () => {
      if (playing) { setPlaying(false); return; }
      if (sRef.current >= 1 - 1e-9) setS(0);
      setPlaying(true);
    };
    return { s, setS, playing, setPlaying, toggle };
  }

  function buttonSet(key, legend, items) {  // items: [id, text, pressed, onClick]
    return h('fieldset', { key, className: 'fig3d-radios' },
      h('legend', null, legend),
      items.map(([id, text, pressed, onClick]) => h('button', { key: id, type: 'button', 'aria-pressed': pressed, onClick }, text)));
  }

  function radios(name, legend, value, options, onChange) {
    return h('fieldset', { key: name, className: 'fig3d-radios' },
      h('legend', null, legend),
      options.map(([v, txt, disabled]) => h('label', { key: v, className: 'fig3d-check' },
        h('input', { type: 'radio', name, value: v, checked: value === v, disabled: Boolean(disabled),
          onChange: () => onChange(v) }), txt)));
  }

  const flatPlace = (lift) => ([a, b]) => [a * DEG, lift, -b * DEG];  // the unfolded square (fold 0)

  function SamplingView({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const n = data.grid.n;
    const blocked = useMemo(() => bitsOf(data.grid.bits, n * n), [data]);
    const F = useFold(200, reduced);
    // data-mode on the element picks the first method (a deck viewer opens path page 52 with data-mode="seeds")
    const [method, setMethodState] = useState(() => (['prm', 'rrt', 'star', 'seeds'].includes(entry.el.dataset.mode)
      ? entry.el.dataset.mode : 'rrt'));
    const [run, setRunState] = useState('patched');
    const [prmN, setPrmN] = useState('300');
    const [step, setStep] = useState('0.2');
    const [seed, setSeed] = useState(0);
    const [showTree, setShowTree] = useState(true);
    const [iter, setIterState] = useState(-1);  // -1: the end of the run
    const [growing, setGrowing] = useState(false);
    const iterRef = useRef(-1);
    const setIter = (v) => { iterRef.current = v; setIterState(v); };
    const P = usePlayer(visible, 8);
    const traces = useRef(new Map());
    const R = data.runs[run];
    const prmRuns = R.prm === 'patched' ? data.runs.patched.prm : R.prm;
    const prm = prmRuns[prmN];
    const T = method === 'rrt' ? R.rrt[step] : method === 'star' ? R.star : null;
    const tkey = `${run} ${method} ${method === 'rrt' ? step : ''}`;
    if (T && !traces.current.has(tkey)) traces.current.set(tkey, treeTrace(T));
    const tr = T ? traces.current.get(tkey) : null;
    const kEnd = tr ? tr.iterations : 0;
    const k = tr ? (iter < 0 ? kEnd : Math.min(iter, kEnd)) : 0;
    const tree = useMemo(() => (tr ? treeAt(tr, k) : null), [tr, k]);
    const best = useMemo(() => (tr && tr.star && k < kEnd ? bestGoalPath(tr, tree, data.goal) : null), [tr, tree, k]);
    const prmDec = useMemo(() => {
      const pts = cdegPairs(prm.points_cdeg_i16);
      const e = u16All(prm.edges_u16);
      const pairs = [];
      for (let i = 0; i < e.length; i += 2) pairs.push([pts[e[i]], pts[e[i + 1]]]);
      return { pts, pairs };
    }, [prm]);
    const seedRun = R.seeds[seed];
    let pathDeg = null;
    if (method === 'prm') pathDeg = prm.path;
    else if (method === 'seeds') pathDeg = seedRun.path;
    else if (k === kEnd) pathDeg = T.path;
    else if (best) pathDeg = best.path;
    const track = useMemo(() => {
      if (!pathDeg) return null;
      const ps = pathSamples(pathDeg, 0.5);
      const mm = ps.pts.map(([a, b]) => armClearance(data.arm, a * DEG, b * DEG) * 1000);
      let mi = 0;
      mm.forEach((v, i) => { if (v < mm[mi]) mi = i; });
      return { ...ps, mm, min: mi };
    }, [pathDeg, data]);
    const idx = track ? indexAt(track.frac, P.s) : 0;
    const q = track ? track.pts[idx] : data.start;
    const qc = armClearance(data.arm, q[0] * DEG, q[1] * DEG);

    useLoop(growing && visible && Boolean(tr), (dt) => {
      const cur = iterRef.current < 0 ? kEnd : iterRef.current;
      const nv = Math.min(kEnd, cur + Math.max(1, Math.round((kEnd / 12) * dt)));
      if (nv >= kEnd) { setIter(-1); setGrowing(false); return false; }
      setIter(nv);
      return true;
    });
    const reset = () => { setGrowing(false); setIter(-1); P.setPlaying(false); P.setS(0); };
    const setMethod = (m) => { reset(); setMethodState(m); };
    const setRun = (r) => { reset(); setRunState(r); };
    useEffect(() => {
      entry.api = {
        setFold: (f) => F.setFold(f),
        setMethod: (m) => { if (['prm', 'rrt', 'star', 'seeds'].includes(m)) setMethod(m); },
        setRun: (r) => { if (data.runs[r]) setRun(r); },
        setVariant: (v) => { reset(); if (method === 'prm') setPrmN(String(v)); else setStep(String(v)); },
        setIteration: (v) => { setGrowing(false); setIter(Number(v)); },
        setSeed: (v) => { reset(); setSeed(clamp(Math.round(Number(v)), 0, 19)); },
        setPos: (v) => { P.setPlaying(false); P.setS(clamp(Number(v), 0, 1)); },
        state: () => ({ method, run, k, kEnd, fold: F.fold, points: tree ? tree.count : prmDec.pts.length, path: pathDeg ? pathDeg.length : 0,
          length: pathDeg ? pathLength(pathDeg.map(([a, b]) => [a * DEG, b * DEG])) : null, q, clearance: qc }),
      };
    });

    const fm = F.fm;
    const place = useMemo(() => (p) => fm.at(p[0], p[1], 0.025), [fm]);
    const placeHi = useMemo(() => (p) => fm.at(p[0], p[1], 0.04), [fm]);
    const pairs = useMemo(() => {
      if (method === 'prm') return prmDec.pairs;
      if (!tree) return [];
      const out = [];
      for (let i = 1; i < tree.count; i++) if (tree.parent[i] >= 0) out.push([tr.pts[tree.parent[i]], tr.pts[i]]);
      return out;
    }, [method, prmDec, tree, tr]);
    const nodes = useMemo(() => (method === 'prm' ? prmDec.pts : tree ? tr.pts.slice(0, tree.count) : []), [method, prmDec, tree, tr]);
    // the iteration on the slider (deck page 49: 1 draw a sample, 2 nearest point, 3 step toward it)
    let cur = null;
    if (tr && iter >= 1) {
      const i = k - 1;
      const sample = tr.samples[i];
      const nearest = tr.pts[tr.nearest[i]];
      const accepted = (tr.flags[i] & 2) > 0;
      const added = tr.accAt[k];
      const stepDeg = (method === 'star' ? data.rrt_defaults.step : Number(step)) / DEG;
      const dist = Math.hypot(sample[0] - nearest[0], sample[1] - nearest[1]);
      const cand = accepted ? tr.pts[added] : dist <= stepDeg ? sample
        : [nearest[0] + ((sample[0] - nearest[0]) / dist) * stepDeg, nearest[1] + ((sample[1] - nearest[1]) / dist) * stepDeg];
      cur = { sample, nearest, cand, accepted, goal: (tr.flags[i] & 1) > 0, parent: accepted ? tr.pts[tr.parentAdd[added - 1]] : null,
        rewired: tr.rc ? tr.rc[added - 1] || 0 : 0 };
      if (!accepted) cur.rewired = 0;
    }
    const pathPts = useMemo(() => (pathDeg ? densify(pathDeg, 2).map(([a, b]) => fm.at(a, b, 0.05)) : null), [pathDeg, fm]);
    const qPos = fm.at(q[0], q[1], 0.1);
    const startPos = fm.at(data.start[0], data.start[1], 0.1);
    const goalPos = fm.at(data.goal[0], data.goal[1], 0.1);
    const labels = [
      ...jointTicks(fm, L, F.fold),
      { id: 'start', text: L.start, pos: startPos, normal: fm.normal(...data.start), cls: 'is-strong', anchor: 'below',
        color: theme !== 'light' ? undefined : POSE_COLOR.가 },
      { id: 'goal', text: L.goal, pos: goalPos, normal: fm.normal(...data.goal), cls: 'is-strong',
        color: theme !== 'light' ? undefined : POSE_COLOR.나 },
      ...(cur ? [{ id: 'sample', text: cur.goal ? '표본 = 목표' : '표본', pos: fm.at(cur.sample[0], cur.sample[1], 0.1),
        normal: fm.normal(...cur.sample), cls: 'is-num', anchor: 'right' }] : []),
    ];
    const scene = [
      h(JointSurface, { key: 'surf', blocked, n, fm }),
      showTree && pairs.length ? h(SurfaceSegments, { key: `tree${method}`, pairs, place, color: TREE_COLOR,
        opacity: method === 'prm' ? 0.75 : 0.95 }) : null,
      showTree && nodes.length ? h(SurfacePoints, { key: `nodes${method}`, pts: nodes, place: placeHi, color: TREE_COLOR, size: 3 }) : null,
      pathPts ? h(PolyTube, { key: 'path', points: pathPts, radius: 0.04, color: TAB.red }) : null,
      h(Ball, { key: 'start', pos: startPos, r: 0.11, color: POSE_COLOR.가 }),
      h(Ball, { key: 'goal', pos: goalPos, r: 0.11, color: POSE_COLOR.나 }),
      track ? h('mesh', { key: 'q', position: qPos }, h('sphereGeometry', { args: [0.085, 20, 14] }),
        h('meshStandardMaterial', { color: qc < 0 ? TAB.red : '#ffffff', emissive: qc < 0 ? '#400000' : '#202020', roughness: 0.35 })) : null,
      cur ? h(React.Fragment, { key: 'cur' },
        h(Polyline, { points: densify([cur.nearest, cur.sample], 2).map(([a, b]) => fm.at(a, b, 0.07)), color: pal.ink, opacity: 0.8 }),
        h(Ball, { pos: fm.at(cur.sample[0], cur.sample[1], 0.07), r: 0.07, color: cur.goal ? pal.gold : '#9e9e9e' }),
        h(Ball, { pos: fm.at(cur.nearest[0], cur.nearest[1], 0.07), r: 0.065, color: pal.ink }),
        h(Ball, { pos: fm.at(cur.cand[0], cur.cand[1], 0.07), r: 0.075, color: cur.accepted ? TAB.green : TAB.red }),
        cur.parent ? h(PolyTube, { points: densify([cur.parent, cur.cand], 2).map(([a, b]) => fm.at(a, b, 0.07)), radius: 0.02,
          color: TAB.green, joints: false }) : null) : null,
    ];

    const name = `fig3d-sampling-${entry.uid}`;
    const listId = useId();
    const stepOf = (m) => (m === 'star' ? data.rrt_defaults.step : Number(step));
    const methodName = { prm: 'PRM', rrt: 'RRT', star: 'RRT*', seeds: 'RRT 씨앗' }[method];
    const controls = [
      radios(`${name}-m`, '방법', method, [['prm', 'PRM'], ['rrt', 'RRT'], ['star', 'RRT*'], ['seeds', '씨앗 20개']], setMethod),
      radios(`${name}-r`, '실행', run, [['patched', L.patched], ['class', L.class]], setRun),
      method === 'prm' ? h('label', { key: 'var', className: 'fig3d-select' }, '표본 수',
        h('select', { value: prmN, onChange: (e) => { reset(); setPrmN(e.target.value); } },
          ['300', '100', '30'].map((v) => h('option', { key: v, value: v }, `${v}개${v === '300' ? ' (수업 값)' : ''}`)))) : null,
      method === 'rrt' ? h('label', { key: 'var', className: 'fig3d-select' }, '걸음',
        h('select', { value: step, onChange: (e) => { reset(); setStep(e.target.value); } },
          ['0.2', '0.1', '0.4'].map((v) => h('option', { key: v, value: v }, `${v}rad${v === '0.2' ? ' (수업 값)' : ''}`)))) : null,
      method === 'seeds' ? h('label', { key: 'var', className: 'fig3d-select' }, '씨앗',
        h('select', { value: String(seed), onChange: (e) => { reset(); setSeed(Number(e.target.value)); } },
          R.seeds.map((sd) => h('option', { key: sd.seed, value: String(sd.seed) }, String(sd.seed))))) : null,
      tr ? h('div', { key: 'grow', style: { display: 'contents' } },
        h(Range, { label: '반복', min: 0, max: kEnd, step: 1, value: k, list: tr.star ? listId : undefined,
          text: `${fmtInt(k)} / ${fmtInt(kEnd)}`, valueText: `반복 ${k}번째, 끝은 ${kEnd}번째`,
          onChange: (v) => { setGrowing(false); P.setPlaying(false); setIter(v); } }),
        tr.star ? h('datalist', { id: listId }, data.star_marks.map((m) => h('option', { key: m, value: m }))) : null,
        h('button', { type: 'button', 'aria-pressed': growing, onClick: () => {
          if (growing) { setGrowing(false); return; }
          P.setPlaying(false);
          if (k >= kEnd) setIter(0);
          setGrowing(true);
        } }, growing ? '자라기 멈춤' : '나무 자라기')) : null,
      method !== 'seeds' ? h('label', { key: 'tree', className: 'fig3d-check' },
        h('input', { type: 'checkbox', checked: showTree, onChange: (e) => setShowTree(e.target.checked) }),
        method === 'prm' ? '길 지도 보기' : '나무 보기') : null,
      foldControls(F, L),
      h('button', { key: 'play', type: 'button', disabled: !track, 'aria-pressed': P.playing, onClick: P.toggle },
        P.playing ? '멈춤' : '경로 따라가기'),
      h(Range, { key: 'pos', label: '경로 위 자세', min: 0, max: 1, step: 0.001, value: P.s, disabled: !track,
        text: `${Math.round(P.s * 100)}%`, valueText: `경로의 ${Math.round(P.s * 100)}%`,
        onChange: (v) => { P.setPlaying(false); P.setS(v); } }),
    ];

    // reading of the state
    const len = pathDeg ? pathLength(pathDeg.map(([a, b]) => [a * DEG, b * DEG])) : null;
    let status;
    if (method === 'prm') {
      status = `PRM, 표본 ${prmN}개: 길 지도 점 ${prm.n_points}개, 간선 ${fmtInt(prm.n_edges)}개, `
        + (prm.found ? `경로 ${fmtFix(prm.length_rad, 3)}rad(꼭짓점 ${prm.path.length}개).` : '길을 찾지 못했습니다.')
        + (data.same_prm ? ' PRM은 두 실행에서 같습니다.' : '');
    } else if (method === 'seeds') {
      status = `RRT 씨앗 ${seed}: ${seedRun.iterations}번 뽑아 경로 ${fmtFix(seedRun.length_rad, 3)}rad`
        + `${seedRun.below ? ', 팔꿈치를 음수로 접어 장애물 아래로 돕니다' : ', 장애물 위로 갑니다'}. 스무 씨앗은 모두 길을 찾았고 `
        + `길이 ${fmtFix(R.seed_stats.min, 2)}~${fmtFix(R.seed_stats.max, 2)}rad, 평균 ${fmtFix(R.seed_stats.mean, 2)}rad입니다.`;
    } else {
      const head = `${methodName}${method === 'rrt' ? `, 걸음 ${step}rad` : ''}: 반복 ${fmtInt(k)} / ${fmtInt(kEnd)}, 나무 점 ${fmtInt(tree.count)}개. `;
      let found;
      if (method === 'rrt') {
        found = k === kEnd && T.found ? `목표에 닿아 경로 ${fmtFix(T.length_rad, 3)}rad(꼭짓점 ${T.vertices}개)를 돌려줍니다.`
          : T.found ? `${fmtInt(kEnd)}번째 반복에서 목표에 닿습니다.` : '최대 반복 안에 길을 찾지 못했습니다.';
      } else {
        const rec = recordAt(T.record_steps, k);
        found = rec === null ? '아직 목표에 닿은 가지가 없습니다(가장 좋은 길이 inf).'
          : `지금까지 가장 좋은 경로 ${fmtFix(rec, 3)}rad. 4일차 교안 51쪽의 눈금: ${T.marks.map((m) => `${m.iteration}번째 ${m.best === null ? 'inf' : fmtFix(m.best, 3)}`).join(', ')}.`;
      }
      status = head + found;
    }
    let step3 = null;
    if (cur) {
      step3 = `이 반복: 표본 (${fmtFix(cur.sample[0], 1)}°, ${fmtFix(cur.sample[1], 1)}°)${cur.goal ? '(목표 자체를 뽑음)' : ''}, `
        + `가장 가까운 점 (${fmtFix(cur.nearest[0], 1)}°, ${fmtFix(cur.nearest[1], 1)}°)에서 표본 쪽으로 많아야 ${stepOf(method)}rad 간 `
        + `새 점 (${fmtFix(cur.cand[0], 1)}°, ${fmtFix(cur.cand[1], 1)}°)은 `
        + (cur.accepted ? `곧은 선이 부딪히지 않아 나무에 붙습니다${method === 'star' ? '(부모는 반경 0.5rad 안에서 시작부터 가장 싼 점, 초록 선)' : ''}`
          + `${cur.rewired ? `. 이웃 ${cur.rewired}개의 부모를 새 점으로 바꿉니다(다시 잇기)` : ''}.`
          : '곧은 선이 장애물을 지나서 버립니다.');
    }
    const work = h('div', { className: 'fig3d-work' },
      h('figure', null, h(ArmWork, { arm: data.arm, q, pal, label: `위에서 본 팔: 어깨 ${fmtDeg(Math.round(q[0]))}, 팔꿈치 ${fmtDeg(Math.round(q[1]))}` }),
        h('figcaption', null, '작업 공간(위에서 본 팔)')),
      h('div', { className: 'fig3d-readout' },
        h('p', { 'aria-live': 'polite' }, status),
        step3 ? h('p', null, step3) : null,
        track ? h('p', null, `경로 위 ${Math.round(P.s * 100)}%의 자세: 어깨 ${fmtFix(q[0], 1)}°, 팔꿈치 ${fmtFix(q[1], 1)}°, 여유 `,
          h('strong', { className: qc < 0 ? 'is-hit' : 'is-safe' }, `${fmtFix(qc * 1000, 1)}mm`),
          `. 이 경로에서 가장 좁은 여유는 ${fmtFix(track.mm[track.min], 1)}mm입니다.`) : null,
        len !== null && method !== 'prm' && method !== 'seeds' && k < kEnd && best
          ? h('p', null, `그림의 경로는 지금 나무에서 목표에 닿은 점 가운데 가장 싼 점까지의 길입니다(${fmtFix(len, 3)}rad).`) : null));
    const below = h('div', null,
      work,
      track ? h(Strip, { values: track.mm, lo: Math.min(-20, Math.floor(Math.min(...track.mm) / 20) * 20), hi: 200,
        at: idx, mark: track.min, label: '경로를 따라 잰 여유', unit: 'mm', fmt: (v) => fmtFix(v, 0),
        onPick: (f) => { P.setPlaying(false); P.setS(f); } }) : null,
      method === 'seeds' ? h(SeedChart, { seeds: R.seeds, mean: R.seed_stats.mean, sel: seed, pal,
        onPick: (i) => { reset(); setSeed(i); } }) : null);
    const help = '"방법"으로 PRM, RRT, RRT*와 씨앗 스무 개를 고르고, "반복" 막대로 나무가 자라는 순서를 봅니다. '
      + '"경로 따라가기"는 빨간 경로 위의 흰 공을 움직이고, 아래 그림은 그 자세의 팔과 경로를 따라 잰 여유입니다.';
    return h(Stage, { entry, data, theme, reduced, visible, camera: [0, 7.6, 7.4], target: [0, -0.4, 0.1], dist: [3.5, 30],
      labels, controls, below, help }, scene);
  }

  // ---------------------------------------------------------------- 19th session: shortcut, spline and the tip

  const C_LO = -0.05;  // height mode: clearance shown from -5 cm (deeper pits are cut flat) to 12 cm (a flat top)
  const C_HI = 0.12;
  const HS = 8;  // height mode: scene units per metre of clearance
  const clearRamp = ramp(['#41b6c4', '#7fcdbb', '#c7e9b4', '#edf8b1', '#ffffd9']);  // 0 m to C_HI

  function clearanceGrid(arm, win) {  // clearance (m) at every degree of the window, q1-major
    const nx = win.q1[1] - win.q1[0] + 1;
    const ny = win.q2[1] - win.q2[0] + 1;
    const c = new Float32Array(nx * ny);
    for (let i = 0; i < nx; i++) {
      for (let j = 0; j < ny; j++) c[i * ny + j] = armClearance(arm, (win.q1[0] + i) * DEG, (win.q2[0] + j) * DEG);
    }
    return { nx, ny, c };
  }

  function SmoothView({ data, entry, theme, reduced, visible, initialMode = 'clear' }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const n = data.grid.n;
    const win = data.window;
    const blocked = useMemo(() => bitsOf(data.grid.bits, n * n), [data]);
    const last = data.rounds.length - 1;
    const splines = useMemo(() => data.rounds.map((r) => clampedSpline(r.waypoints, data.spline.count)
      .map(([a, b]) => [a / DEG, b / DEG])), [data]);
    const isTip = initialMode === 'tip';
    const [mode, setModeState] = useState(initialMode);
    const [surf, setSurf] = useState(isTip ? 'fold' : 'height');
    const F = useFold(0, reduced);
    const [shown, setShown] = useState({ raw: true, short: true, spline: true, safe: true });
    const [round, setRound] = useState(0);
    const [follow, setFollow] = useState(isTip ? 'safe' : 'spline');
    const [bands, setBandsState] = useState(isTip);
    const [move, setMove] = useState(null);
    const [top, setTop] = useState(false);
    const ctlRef = useRef(null);
    const tweenRef = useRef(null);
    const P = usePlayer(visible, 8);
    const cx = ((win.q1[0] + win.q1[1]) / 2) * DEG;
    const cz = (-(win.q2[0] + win.q2[1]) / 2) * DEG;
    const CAM = { pos: [cx, 4.3, cz + 5.0], target: [cx, 0, cz + 0.15] };
    const TOP = { pos: [cx, 6.2, cz + 0.004], target: [cx, 0, cz] };
    const curveOf = (key) => (key === 'raw' ? data.rrt.path : key === 'short' ? data.shortcut.path
      : key === 'spline' ? splines[round] : splines[last]);
    const fcurve = curveOf(follow);
    const track = useMemo(() => {
      const ps = pathSamples(fcurve, 0.5);
      const cl = ps.pts.map(([a, b]) => armClearance(data.arm, a * DEG, b * DEG));
      const tips = ps.pts.map(([a, b]) => armJointsRad(data.arm, a * DEG, b * DEG)[2]);
      const dets = ps.pts.map((p) => detJ(data.arm, p[1] * DEG));
      const tipCum = [0];
      for (let i = 1; i < tips.length; i++) tipCum.push(tipCum[i - 1] + Math.hypot(tips[i][0] - tips[i - 1][0], tips[i][1] - tips[i - 1][1]));
      let mi = 0;
      let md = 0;
      cl.forEach((v, i) => { if (v < cl[mi]) mi = i; });
      dets.forEach((v, i) => { if (Math.abs(v) < Math.abs(dets[md])) md = i; });
      return { ...ps, mm: cl.map((v) => v * 1000), tips, dets, tipCum, min: mi, minDet: md };
    }, [fcurve, data]);
    // start where the round-0 spline cuts deepest into an obstacle (deck page 61), or at the start in tip mode
    const started = useRef(false);
    useEffect(() => {
      if (started.current) return;
      started.current = true;
      if (!isTip) P.setS(track.frac[track.min]);
    }, []);
    const idx = indexAt(track.frac, P.s);
    const q = track.pts[idx];
    const qc = track.mm[idx] / 1000;
    const pen = armPenetration(data.arm, q[0] * DEG, q[1] * DEG);
    const toggleTop = () => {
      if (top) { setTop(false); setMove({ pos: CAM.pos, target: CAM.target }); return; }
      if (surf === 'fold' && F.fold !== 0) F.animateTo(0);
      setTop(true);
      setMove({ pos: TOP.pos, target: TOP.target });
    };
    const setMode = (m) => { setModeState(m); if (m === 'tip') setFollow('safe'); };
    const setBands = (b) => { setBandsState(b); if (b) setSurf('fold'); };
    useEffect(() => {
      entry.api = {
        setFold: (f) => { setSurf('fold'); F.setFold(f); },
        setSurface: (s) => { if (s === 'fold' || s === 'height') setSurf(s); },
        setMode: (m) => { if (m === 'clear' || m === 'tip') setMode(m); },
        setRound: (r) => setRound(clamp(Math.round(Number(r)), 0, last)),
        setFollow: (c) => { if (CURVES.includes(c)) setFollow(c); },
        setPos: (v) => { P.setPlaying(false); P.setS(clamp(Number(v), 0, 1)); },
        setBands: (b) => setBands(Boolean(b)),
        faceOn: () => toggleTop(),
        state: () => ({ mode, surf, round, follow, fold: F.fold, s: P.s, q, clearance_mm: qc * 1000, min_mm: track.mm[track.min],
          tip_m: track.tipCum[track.tipCum.length - 1], top,
          camera: ctlRef.current ? ctlRef.current.object.position.toArray() : null,
          target: ctlRef.current ? ctlRef.current.target.toArray() : null }),
      };
    });

    const grid = useMemo(() => clearanceGrid(data.arm, win), [data]);
    const heightAt = (a, b) => {
      const i = clamp(Math.round(a - win.q1[0]), 0, grid.nx - 1);
      const j = clamp(Math.round(b - win.q2[0]), 0, grid.ny - 1);
      return clamp(grid.c[i * grid.ny + j], C_LO, C_HI) * HS;
    };
    const hgeom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(grid.nx, grid.ny, (i, j, o) => {
        o[0] = (win.q1[0] + i) * DEG; o[1] = clamp(grid.c[i * grid.ny + j], C_LO, C_HI) * HS; o[2] = -(win.q2[0] + j) * DEG;
      }, (i, j, c) => {
        const v = grid.c[i * grid.ny + j];
        if (v < 0) setHex(c, CS_BLOCKED); else setSrgb(c, clearRamp(v / C_HI, rgb));
      });
    }, [grid]);
    const height = surf === 'height';
    const fm = F.fm;
    const place = useMemo(() => (height
      ? ([a, b]) => [a * DEG, clamp(armClearance(data.arm, a * DEG, b * DEG), C_LO, C_HI) * HS + 0.015, -b * DEG]
      : ([a, b]) => fm.at(a, b, 0.05)), [height, fm, data]);
    const tint = useMemo(() => (bands ? (q1, q2, isBlocked) => {
      const b = Math.abs(q2) <= data.singular_band_deg || Math.abs(q2) >= 180 - data.singular_band_deg;
      return b ? BAND_RGB[isBlocked ? 'blocked' : 'free'] : null;
    } : null), [bands, data]);
    const curvePts = useMemo(() => Object.fromEntries(CURVES.map((key) => [key, densify(curveOf(key), 1).map(place)])),
      [place, round, splines]);
    const qPos = height ? place(q).map((v, i) => (i === 1 ? v + 0.06 : v)) : fm.at(q[0], q[1], 0.1);
    const ticks = height
      ? planeFrame({ xr: win.q1, yr: win.q2, X: (v) => v * DEG, Z: (v) => -v * DEG, xticks: [-60, 0, 60, 120],
        yticks: [0, 60, 120, 180], xname: L.q1, yname: L.q2, heightAt }).labels
      : jointTicks(fm, L, F.fold, { q1s: [-60, 0, 60, 120], q2s: [0, 60, 120, 180], q1At: win.q2[0], q2At: win.q1[0] });
    const startPos = height ? place(data.start) : fm.at(data.start[0], data.start[1], 0.1);
    const goalPos = height ? place(data.goal) : fm.at(data.goal[0], data.goal[1], 0.1);
    const deep = splines[round][data.rounds[round].argmin];
    const labels = [
      ...ticks,
      { id: 'start', text: L.start, pos: startPos, cls: 'is-strong', anchor: 'below', color: theme !== 'light' ? undefined : POSE_COLOR.가 },
      { id: 'goal', text: L.goal, pos: goalPos, cls: 'is-strong', color: theme !== 'light' ? undefined : POSE_COLOR.나 },
      ...(shown.spline && mode === 'clear' ? [{ id: 'deep', text: `여유 ${fmtFix(data.rounds[round].min_clearance_mm, 1)}mm`,
        pos: height ? place(deep) : fm.at(deep[0], deep[1], 0.08), cls: 'is-num', anchor: 'left',
        color: theme !== 'light' ? undefined : TAB.purple }] : []),
    ];
    const scene = [
      height ? h('group', { key: 'h' },
        h('mesh', { geometry: hgeom }, h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide, polygonOffset: true,
          polygonOffsetFactor: 1, polygonOffsetUnits: 1 })),
        h('mesh', { position: [cx, 0, cz], rotation: [-Math.PI / 2, 0, 0] },
          h('planeGeometry', { args: [(win.q1[1] - win.q1[0]) * DEG, (win.q2[1] - win.q2[0]) * DEG] }),
          h('meshStandardMaterial', { color: '#3d8fd1', transparent: true, opacity: 0.32, depthWrite: false, side: THREE.DoubleSide })))
        : h(JointSurface, { key: 'surf', blocked, n, fm, tint }),
      ...CURVES.filter((key) => shown[key]).map((key) => h(PolyTube, { key: `c${key}`, points: curvePts[key],
        radius: key === follow ? 0.03 : 0.02, color: CURVE_COLOR[key], joints: key === 'short' })),
      h(Ball, { key: 'start', pos: startPos, r: 0.07, color: pal.ink }),
      h(Ball, { key: 'goal', pos: goalPos, r: 0.09, color: pal.gold }),
      h('mesh', { key: 'q', position: qPos }, h('sphereGeometry', { args: [0.075, 20, 14] }),
        h('meshStandardMaterial', { color: qc < 0 ? TAB.red : '#ffffff', emissive: qc < 0 ? '#400000' : '#202020', roughness: 0.35 })),
      h(CamMove, { key: 'cam', ctlRef, move, reduced, tweenRef }),
    ];

    const name = `fig3d-smooth-${entry.uid}`;
    const curveName = { raw: L.raw, short: L.short, spline: L.spline, safe: L.safe };
    const rd = data.rounds[round];
    const controls = [
      radios(`${name}-mode`, '보기', mode, [['clear', '여유'], ['tip', '손끝과 det J']], setMode),
      h('fieldset', { key: 'shown', className: 'fig3d-radios' }, h('legend', null, '곡선'),
        CURVES.map((key) => h('label', { key, className: 'fig3d-check' },
          h('input', { type: 'checkbox', checked: shown[key], onChange: (e) => setShown({ ...shown, [key]: e.target.checked }) }),
          h('span', { style: { color: CURVE_COLOR[key] } }, '● '), curveName[key]))),
      h(Range, { key: 'round', label: '가운데 점 넣기', min: 0, max: last, step: 1, value: round,
        text: `${round}번(경유점 ${rd.n_waypoints}개)`, valueText: `${round}번, 경유점 ${rd.n_waypoints}개`,
        onChange: (v) => setRound(v) }),
      radios(`${name}-f`, '따라갈 곡선', follow, CURVES.map((key) => [key, curveName[key]]), (v) => { P.setPlaying(false); setFollow(v); }),
      radios(`${name}-s`, '면', surf, [['height', '여유 높이'], ['fold', '관절 공간 접기']], (v) => setSurf(v)),
      foldControls(F, L, height),
      h('button', { key: 'top', type: 'button', 'aria-pressed': top, onClick: toggleTop }, '평면 그림처럼 보기'),
      mode === 'tip' ? h('label', { key: 'bands', className: 'fig3d-check' },
        h('input', { type: 'checkbox', checked: bands, onChange: (e) => setBands(e.target.checked) }),
        `특이점 띠(팔꿈치 0°와 ±180° ± ${data.singular_band_deg}°)`) : null,
      h('button', { key: 'play', type: 'button', 'aria-pressed': P.playing, onClick: P.toggle }, P.playing ? '멈춤' : '곡선 따라가기'),
      h(Range, { key: 'pos', label: '곡선 위 자세', min: 0, max: 1, step: 0.001, value: P.s, text: `${Math.round(P.s * 100)}%`,
        valueText: `곡선의 ${Math.round(P.s * 100)}%`, onChange: (v) => { P.setPlaying(false); P.setS(v); } }),
    ];

    const lenRad = pathLength(fcurve.map(([a, b]) => [a * DEG, b * DEG]));
    const tipTotal = track.tipCum[track.tipCum.length - 1];
    const tip0 = track.tips[0];
    const tipN = track.tips[track.tips.length - 1];
    const tipStraight = Math.hypot(tipN[0] - tip0[0], tipN[1] - tip0[1]);
    const closest = Math.min(...track.tips.map((p) => Math.hypot(p[0], p[1])));
    const nine = useMemo(() => Array.from({ length: 9 }, (_, i) => {
      const p = track.pts[Math.round((i * (track.pts.length - 1)) / 8)];
      return armJointsRad(data.arm, p[0] * DEG, p[1] * DEG);
    }), [track]);
    const obstacleName = (i) => `(${minus(data.arm.obstacles[i][0])}, ${minus(data.arm.obstacles[i][1])})의 장애물`;
    const linkName = ['위팔', '아래팔'];
    let lines;
    if (mode === 'clear') {
      lines = [
        h('p', { key: 'a', 'aria-live': 'polite' }, `${curveName[follow]}${follow === 'spline' ? `(가운데 점 ${round}번, 경유점 ${rd.n_waypoints}개)` : ''}: `
          + `길이 ${fmtFix(lenRad, 3)}rad, 가장 좁은 여유 ${fmtFix(track.mm[track.min], 1)}mm(곡선의 ${Math.round(track.frac[track.min] * 100)}%).`),
        h('p', { key: 'b' }, `곡선 위 ${Math.round(P.s * 100)}%의 자세: 어깨 ${fmtFix(q[0], 1)}°, 팔꿈치 ${fmtFix(q[1], 1)}°, 여유 `,
          h('strong', { className: qc < 0 ? 'is-hit' : 'is-safe' }, `${fmtFix(qc * 1000, 1)}mm`),
          pen.length ? `. ${pen.map((p) => `${linkName[p.link]}이 ${obstacleName(p.obstacle)}에 ${fmtFix(p.depth * 1000, 1)}mm 들어갑니다(빨간 부분)`).join('. ')}.`
            : '. 팔이 장애물에 닿지 않습니다.'),
      ];
    } else {
      const sofar = track.tipCum[idx];
      lines = [
        h('p', { key: 'a', 'aria-live': 'polite' }, `따라가는 곡선: ${curveName[follow]}. 손끝이 지나간 길 ${fmtFix(sofar, 3)}m / 모두 ${fmtFix(tipTotal, 3)}m. `
          + `시작과 끝 손끝 사이 곧은 거리는 ${fmtFix(tipStraight, 3)}m(${fmtFix(tipTotal / tipStraight, 2)}배)이고, 손끝이 받침에서 가장 `
          + `가까울 때 ${fmtFix(closest, 3)}m입니다.`),
        h('p', { key: 'b' }, `det J = L₁L₂ sin q₂: 지금 ${fmtFix(track.dets[idx], 4)}, 가장 작을 때 ${fmtFix(Math.abs(track.dets[track.minDet]), 4)}`
          + `(팔꿈치 ${fmtFix(track.pts[track.minDet][1], 1)}°). 0에 가까울수록 손끝이 한 방향으로 움직이기 어려운 자세(특이점)입니다.`),
      ];
    }
    const work = h('div', { className: 'fig3d-work' },
      h('figure', null, h(ArmWork, { arm: data.arm, q, pal, label: `위에서 본 팔: 어깨 ${fmtDeg(Math.round(q[0]))}, 팔꿈치 ${fmtDeg(Math.round(q[1]))}`,
        trail: mode === 'tip' ? track.tips : null, done: mode === 'tip' ? track.tips.slice(0, idx + 1) : null,
        ghosts: mode === 'tip' ? nine : null }),
      h('figcaption', null, mode === 'tip' ? '작업 공간: 손끝 자취와 아홉 자세' : '작업 공간(위에서 본 팔)')),
      h('div', { className: 'fig3d-readout' }, lines));
    const detBand = data.arm.L1 * data.arm.L2 * Math.sin(data.singular_band_deg * DEG);
    const strip = mode === 'clear'
      ? h(Strip, { values: track.mm, lo: -40, hi: 200, at: idx, mark: track.min, label: '곡선을 따라 잰 여유', unit: 'mm', fmt: (v) => fmtFix(v, 0),
        onPick: (f) => { P.setPlaying(false); P.setS(f); } })
      : h(Strip, { values: track.dets, lo: -0.13, hi: 0.13, at: idx, mark: track.minDet, band: bands ? [-detBand, detBand] : null,
        label: '곡선을 따라 잰 det J', unit: 'm²', fmt: (v) => fmtFix(v, 2), onPick: (f) => { P.setPlaying(false); P.setS(f); } });
    const help = mode === 'clear'
      ? '"여유 높이" 면은 각 자세의 여유를 높이로 세운 것이고(12cm 위는 평평하게 자름), 파란 물 면이 여유 0입니다. 물 아래로 '
        + '들어간 곡선은 팔이 장애물에 들어간 자세입니다. "평면 그림처럼 보기"는 위에서 내려다보는 시점으로 돌리고, 한 번 더 누르면 '
        + '처음 시점으로 돌아갑니다.'
      : '손끝 자취는 작업 공간 그림에, det J는 아래 띠에 그립니다. "특이점 띠"는 관절 공간 면에서 팔꿈치가 0°나 ±180° 가까이인 곳을 칠합니다.';
    const shownData = isTip && data.fkpath ? { ...data, ...data.fkpath } : data;
    return h(Stage, { entry, data: shownData, theme, reduced, visible, camera: CAM.pos, target: CAM.target, dist: [1.2, 24],
      labels, controls, below: h('div', null, work, strip), ctlRef, help,
      onReset: () => { tweenRef.current = null; setTop(false); } }, scene);
  }

  const FkpathView = (props) => h(SmoothView, { ...props, initialMode: 'tip' });

  // ---------------------------------------------------------------- 18th session: a potential for the arm (not in the class code)

  const BASIN_COLORS = ['#2ca02c', '#d62728', '#1f77b4', '#ff7f0e', '#9467bd', '#8c564b', '#e377c2', '#17becf', '#bcbd22',
    '#7f7f7f', '#393b79'];

  function ArmpotView({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const C = data.constants;
    const n = data.grid.n;
    const blocked = useMemo(() => bitsOf(data.grid.bits, n * n), [data]);
    const CLASS = { k: C.k, eta: C.eta, d0: C.d0 };
    const [gains, setGains] = useState(CLASS);
    const [start, setStartState] = useState(data.start);
    const [basin, setBasin] = useState(false);
    const F = useFold(0, reduced);
    const P = usePlayer(visible, 6, 1);
    const isClass = gains.k === CLASS.k && gains.eta === CLASS.eta && gains.d0 === CLASS.d0;
    const runKey = gains.k === CLASS.k && gains.eta === CLASS.eta && [C.d0, C.small_d0].includes(gains.d0) ? String(gains.d0) : null;
    const M = useMemo(() => ({ ...data.arm, ...gains }), [data, gains]);
    const goalR = [data.goal[0] * DEG, data.goal[1] * DEG];
    // the height U every 3 degrees, cut at the cap; a blocked pose lies on the plateau of the cap (its hill is huge)
    const STEP = 3;
    const NG = 360 / STEP + 1;
    const H = useMemo(() => {
      const out = new Float32Array(NG * NG);
      for (let i = 0; i < NG; i++) {
        for (let j = 0; j < NG; j++) out[i * NG + j] = Math.min(armPotentialU(M, (-180 + i * STEP) * DEG, (-180 + j * STEP) * DEG, goalR), C.cap);
      }
      return out;
    }, [M]);
    const hs = 0.15 - 0.1 * Math.min(F.fold, 100) / 100;  // lower heights once the square rolls up, so the ring stays readable
    const uAt = (q1, q2) => Math.min(armPotentialU(M, q1 * DEG, q2 * DEG, goalR), C.cap);
    const place = (q1, q2, lift) => F.fm.at(q1, q2, uAt(q1, q2) * hs + lift);
    const geom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(NG, NG, (i, j, o) => {
        const p = F.fm.at(-180 + i * STEP, -180 + j * STEP, H[i * NG + j] * hs);
        o[0] = p[0]; o[1] = p[1]; o[2] = p[2];
      }, (i, j, c) => {
        if (blocked[i * STEP * n + j * STEP]) { setHex(c, pal.blocked); return; }
        setSrgb(c, viridis(H[i * NG + j] / C.cap, rgb));  // the scale of the plane picture: 0 to the cap
      });
    }, [H, F.fm, theme]);

    // the roll from the chosen start, and the rest point near na for these gains (the roll that starts at na)
    const roll = useMemo(() => armRoll(M, [start[0] * DEG, start[1] * DEG], goalR, C.steps, C.period, C.speed_limit), [M, start]);
    const restRoll = useMemo(() => armRoll(M, goalR, goalR, C.steps, C.period, C.speed_limit), [M]);
    const t = 60 * P.s;
    const nAt = Math.min(C.steps, Math.round(t / C.period));
    const qAt = (k) => [roll.q1[k] / DEG, roll.q2[k] / DEG];
    const qNow = qAt(nAt);
    const qEnd = qAt(C.steps);
    const rest = [restRoll.q1[C.steps] / DEG, restRoll.q2[C.steps] / DEG];
    const toGoal = Math.hypot((qEnd[0] - data.goal[0]) * DEG, (qEnd[1] - data.goal[1]) * DEG);
    const fEnd = armForce(M, qEnd[0] * DEG, qEnd[1] * DEG, goalR);
    const kind = toGoal < 0.01 ? 'goal' : Math.hypot((qEnd[0] - rest[0]) * DEG, (qEnd[1] - rest[1]) * DEG) < 0.01 ? 'rest'
      : Math.hypot(fEnd[0], fEnd[1]) < 1e-3 ? 'stuck' : 'moving';
    const pathPts = useMemo(() => {
      const out = [];
      for (let k = 0; k <= nAt; k += 10) out.push(place(roll.q1[k] / DEG, roll.q2[k] / DEG, 0.04));
      if (nAt % 10) out.push(place(qNow[0], qNow[1], 0.04));
      return out;
    }, [roll, nAt, F.fm, H]);
    const tips = useMemo(() => {
      const out = [];
      for (let k = 0; k <= C.steps; k += 10) out.push(armJointsRad(data.arm, roll.q1[k], roll.q2[k])[2]);
      return out;
    }, [roll]);
    const B = runKey && data.runs[runKey] ? data.runs[runKey].basin : null;
    const basinPts = useMemo(() => {
      if (!B) return null;
      const starts = cdegPairs(B.starts_cdeg_i16);
      const labels = bytesOf(B.labels_u8);
      const groups = new Map();
      starts.forEach((q, i) => { const g = labels[i] === 255 ? 10 : Math.min(labels[i], 9); if (!groups.has(g)) groups.set(g, []); groups.get(g).push(q); });
      return groups;
    }, [B]);

    const pick = (k) => {
      const i = Math.floor(k / NG);
      const j = k % NG;
      setStartState([-180 + i * STEP, -180 + j * STEP]);
    };
    const s1 = L.q1.split(' ').pop();
    const s2 = L.q2.split(' ').pop();
    const tick = (id, q1, q2, text) => ({ id, text, pos: place(q1, q2, 0.1), normal: F.fm.normal(q1, q2), cls: 'is-tick', anchor: 'center' });
    const isGa = start[0] === data.start[0] && start[1] === data.start[1];
    const isNa = start[0] === data.goal[0] && start[1] === data.goal[1];
    const startText = isGa ? L.start : isNa ? '나에서 출발' : `출발 (${fmtDeg(start[0])}, ${fmtDeg(start[1])})`;
    const labels = [
      ...[-90, 0, 90].map((v) => tick(`t1${v}`, v, -165, `${s1} ${fmtDeg(v)}`)),
      ...[-90, 0, 90].map((v) => tick(`t2${v}`, -165, v, `${s2} ${fmtDeg(v)}`)),
      ...(isNa ? [] : [{ id: 'start', text: startText, pos: place(start[0], start[1], 0.14), normal: F.fm.normal(start[0], start[1]), cls: 'is-strong' }]),
      { id: 'goal', text: L.goal, pos: place(data.goal[0], data.goal[1], 0.16), normal: F.fm.normal(data.goal[0], data.goal[1]), cls: 'is-strong', anchor: 'above' },
      ...(kind === 'stuck' || kind === 'moving' ? [{ id: 'stop', text: `${L.stop} (${fmtFix(qEnd[0], 1)}°, ${fmtFix(qEnd[1], 1)}°)`,
        pos: place(qEnd[0], qEnd[1], 0.14), normal: F.fm.normal(qEnd[0], qEnd[1]), cls: 'is-strong', anchor: 'below',
        color: theme !== 'light' ? undefined : TAB.red }] : []),
      ...(kind === 'rest' ? [{ id: 'rest', text: L.rest, pos: place(rest[0], rest[1], 0.14), normal: F.fm.normal(rest[0], rest[1]),
        cls: 'is-strong', anchor: 'below', color: theme !== 'light' ? undefined : TAB.green }] : []),
    ];
    const scene = [
      h('mesh', { key: 'surf', geometry: geom, onClick: (e) => { if (!(e.delta > 6) && e.face) pick(e.face.a); } },
        h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1,
          polygonOffsetUnits: 1 })),
      pathPts.length > 1 ? h(PolyTube, { key: 'path', points: pathPts, radius: 0.035, color: TAB.red }) : null,
      h(Ball, { key: 'start', pos: place(start[0], start[1], 0.06), r: 0.07, color: pal.ink }),
      h('mesh', { key: 'goal', position: place(data.goal[0], data.goal[1], 0.1) }, h('octahedronGeometry', { args: [0.11] }),
        h('meshStandardMaterial', { color: pal.gold, roughness: 0.35 })),
      h(Ball, { key: 'rest', pos: place(rest[0], rest[1], 0.06), r: 0.07, color: TAB.green }),
      kind === 'stuck' || kind === 'moving' ? h(Ball, { key: 'end', pos: place(qEnd[0], qEnd[1], 0.06), r: 0.08, color: TAB.red }) : null,
      h(Ball, { key: 'now', pos: place(qNow[0], qNow[1], 0.08), r: 0.09, color: '#ffffff' }),
      ...(basin && basinPts ? [...basinPts.entries()].map(([g, pts]) => h(SurfacePoints, { key: `b${g}`, pts,
        place: ([a, b]) => place(a, b, 0.05), color: BASIN_COLORS[g], size: 5 })) : []),
    ];
    useEffect(() => {
      entry.api = {
        setStart: (a, b) => setStartState([clamp(Math.round(Number(a)), -180, 180), clamp(Math.round(Number(b)), -180, 180)]),
        setGains: (k, eta, d0) => setGains({ k: Number(k), eta: Number(eta), d0: Number(d0) }),
        setTime: (v) => { P.setPlaying(false); P.setS(clamp(Number(v) / 60, 0, 1)); },
        setFold: (f) => F.setFold(f),
        setBasin: (b) => setBasin(Boolean(b)),
        state: () => ({ start: start.slice(), gains: { ...gains }, isClass, t, fold: F.fold, end: qEnd, toGoal, kind, rest,
          lowest: roll.lowest, basin: basin && Boolean(B) }),
      };
    });
    const num = (v) => minus(String(Number(Number(v).toFixed(3))));
    const controls = [
      buttonSet('starts', '출발 자세', [['ga', `${L.start} (${fmtDeg(data.start[0])}, ${fmtDeg(data.start[1])})`, isGa,
        () => setStartState(data.start.slice())], ['na', `나에서 출발 (${fmtDeg(data.goal[0])}, ${fmtDeg(data.goal[1])})`, isNa,
        () => setStartState(data.goal.slice())]]),
      h(Range, { key: 'a', label: `출발 ${L.q1}`, min: -180, max: 180, step: 1, value: start[0], text: fmtDeg(start[0]),
        onChange: (v) => setStartState([v, start[1]]) }),
      h(Range, { key: 'b', label: `출발 ${L.q2}`, min: -180, max: 180, step: 1, value: start[1], text: fmtDeg(start[1]),
        onChange: (v) => setStartState([start[0], v]) }),
      h('div', { key: 'time', style: { display: 'contents' } },
        h(Range, { label: '굴린 시간', min: 0, max: 60, step: 0.1, value: Math.round(t * 10) / 10, text: `${fmtFix(t, 1)}초`,
          onChange: (v) => { P.setPlaying(false); P.setS(v / 60); } }),
        h('button', { type: 'button', 'aria-pressed': P.playing, onClick: () => { if (reduced) { P.setS(1); return; } P.toggle(); } },
          P.playing ? '멈춤' : '굴리기')),
      h(Range, { key: 'k', label: '끌기 세기 k', min: 0.25, max: 2, step: 0.05, value: gains.k, text: num(gains.k),
        onChange: (v) => setGains({ ...gains, k: v }) }),
      h(Range, { key: 'eta', label: '밀기 세기 η', min: 0.005, max: 0.1, step: 0.005, value: gains.eta, text: num(gains.eta),
        onChange: (v) => setGains({ ...gains, eta: v }) }),
      h(Range, { key: 'd0', label: '밀기 범위 d₀', min: 0.1, max: 0.6, step: 0.05, value: gains.d0, text: `${num(gains.d0)}m`,
        onChange: (v) => setGains({ ...gains, d0: v }) }),
      h('button', { key: 'cls', type: 'button', disabled: isClass, onClick: () => setGains(CLASS) }, '수업 값으로'),
      h('label', { key: 'basin', className: 'fig3d-check' },
        h('input', { type: 'checkbox', checked: basin && Boolean(B), disabled: !B, onChange: (e) => setBasin(e.target.checked) }),
        `출발점이 서는 곳 (10도 간격${B ? `, ${B.count}곳` : ': k와 η가 수업 값이고 d₀가 0.4m나 0.1m일 때만'})`),
      foldControls(F, L),
    ];
    const kindText = kind === 'goal' ? '나에 닿습니다.'
      : kind === 'rest' ? `나 둘레의 쉼 자리 (${fmtFix(rest[0], 2)}°, ${fmtFix(rest[1], 2)}°)에 섭니다. 나는 장애물 언덕 안에 있어 쉼 자리가 나에서 `
        + `${fmtFix(Math.hypot((rest[0] - data.goal[0]) * DEG, (rest[1] - data.goal[1]) * DEG), 3)}rad 비켜 있습니다.`
        : kind === 'stuck' ? `(${fmtFix(qEnd[0], 2)}°, ${fmtFix(qEnd[1], 2)}°)의 국소 최소점에서 섭니다. 나까지 ${fmtFix(toGoal, 3)}rad 남습니다.`
          : '아직 움직입니다.';
    const below = h('div', null,
      h('div', { className: 'fig3d-work' },
        h('figure', null, h(ArmWork, { arm: data.arm, q: qNow, pal, trail: tips, done: tips.slice(0, Math.floor(nAt / 10) + 1),
          label: `${fmtFix(t, 1)}초의 팔 자세와 손끝 자취` }),
        h('figcaption', null, '작업 공간(위에서 본 팔과 손끝 자취)')),
        h('div', { className: 'fig3d-readout' },
          h('p', null, `${startText}, ${fmtFix(t, 1)}초: 자세 (${fmtFix(qNow[0], 1)}°, ${fmtFix(qNow[1], 1)}°), 높이 U `
            + `${fmtFix(armPotentialU(M, qNow[0] * DEG, qNow[1] * DEG, goalR), 3)}, 나까지 `
            + `${fmtFix(Math.hypot((qNow[0] - data.goal[0]) * DEG, (qNow[1] - data.goal[1]) * DEG), 3)}rad.`),
          h('p', null, `60초 뒤: ${kindText} 가는 동안 가장 좁은 여유(clearance)는 ${fmtFix(roll.lowest * 1000, 1)}mm입니다.`),
          h('p', null, `k ${num(gains.k)}, η ${num(gains.eta)}, d₀ ${num(gains.d0)}m${isClass ? '(수업 potential_field.py의 값)' : ''}. `
            + '수업 코드에 없는 예입니다. 제어점 넷(위팔 가운데, 팔꿈치, 아래팔 가운데, 손끝)과 장애물 셋 사이에 언덕을 더하고, '
            + `관절 속도를 ${C.speed_limit}rad/s에서 잘라 ${C.period}초씩 60초 굴립니다. 면을 누르면 그 자세에서 굴립니다.`),
          basin && B ? h('p', null, `10도 간격 출발점 ${B.count}곳 가운데 ${B.rest}곳(초록)이 나 둘레의 쉼 자리에 닿고, 나머지는 국소 최소점 `
            + `${B.clusters.length}곳에 섭니다. 가장 많은 곳은 (${fmtFix(B.clusters[0].end[0], 1)}°, ${fmtFix(B.clusters[0].end[1], 1)}°)의 `
            + `${B.clusters[0].count}곳(빨강)입니다.`) : null)));
    return h(Stage, { entry, data, theme, reduced, visible, camera: [0, 6.7, 7.4], target: [0, 0.3, 0.2], dist: [3, 30],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 20th session: the joint space of the three-joint arm (cspace3)

  // The box of the joint limits: shoulder q1 across, wrist q3 up, elbow q2 into the picture, 50 degrees to a unit.
  // The blob holds the grid poses where lab_scene.CollisionChecker.distance is below the planner's margin (30 mm)
  // or below 0 (touching); only its surface cells are drawn, and the cells of the chosen q3 are darker. The paths
  // are those of b18_scene.py (the straight line) and lab_planner.plan(seed=0) (RRT, then shortcut).
  const C3 = { scale: 50, fog: 0.22, line: TAB.purple, raw: TAB.blue, short: TAB.green, light: { slice: '#3d4a54' },
    dark: { slice: '#e8eef2' } };
  const C3_LINKS = ['위팔과', '아래팔과', '손목 마디와'];  // with the particle of the pair
  const C3_ALONG = { line: '곧은 선을', raw: 'RRT 경로를', short: '지름길 경로를' };

  function CellBoxes({ cells, size, colors, opacity = 1 }) {  // one box per cell, drawn as instances
    const ref = useRef();
    const { invalidate } = useThree();
    useLayoutEffect(() => {
      const m = ref.current;
      if (!m) return;
      const o = new THREE.Object3D();
      const c = new THREE.Color();
      for (let i = 0; i < cells.length; i++) {
        o.position.fromArray(cells[i]);
        o.updateMatrix();
        m.setMatrixAt(i, o.matrix);
        m.setColorAt(i, setHex(c, colors[i]));
      }
      m.instanceMatrix.needsUpdate = true;
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
      m.computeBoundingSphere();
      invalidate();
    }, [cells, colors]);
    if (!cells.length) return null;
    return h('instancedMesh', { ref, key: `c${cells.length}`, args: [null, null, cells.length], frustumCulled: false },
      h('boxGeometry', { args: [size, size, size] }),
      h('meshLambertMaterial', { transparent: opacity < 1, opacity, depthWrite: opacity >= 1 }));
  }

  function Arm3Top({ arm, pillars, q, margin, near, pal, label }) {  // the arm seen from above, as in deck page 128
    const p = arm3Points(arm.lengths, q);
    const colors = ['#3380e6', '#33b380', '#e69933'];
    return h('svg', { className: 'fig3d-sketch is-large', viewBox: '-0.8 -0.8 1.6 1.6', role: 'img', 'aria-label': label },
      h('g', { transform: 'scale(1,-1)' },
        h('circle', { cx: 0, cy: 0, r: arm.lengths[0] + arm.lengths[1] + arm.lengths[2], fill: 'none', stroke: pal.grid,
          strokeWidth: 0.006, strokeDasharray: '0.03 0.03' }),
        pillars.map((pl, i) => h('g', { key: `p${i}` },
          h('circle', { cx: pl.xy[0], cy: pl.xy[1], r: pl.r + margin, fill: 'none', stroke: pal.muted, strokeWidth: 0.005,
            strokeDasharray: '0.015 0.012' }),
          h('circle', { cx: pl.xy[0], cy: pl.xy[1], r: pl.r, fill: near.pillar === i && near.d < margin ? TAB.red : '#cc734d' }))),
        [0, 1, 2].map((s) => h('line', { key: `l${s}`, x1: p[s][0], y1: p[s][1], x2: p[s + 1][0], y2: p[s + 1][1],
          stroke: colors[s], strokeWidth: 2 * arm.radii[s], strokeLinecap: 'round' })),
        h('rect', { x: -0.035, y: -0.035, width: 0.07, height: 0.07, fill: pal.ink }),
        h('circle', { cx: p[3][0], cy: p[3][1], r: 0.012, fill: '#ff3333' })));
  }

  function Cspace3View({ data, entry, theme, reduced, visible }) {
    const pal = usePalette(theme);
    const L = data.labels;
    const G = data.grid;
    const A = data.arm;
    const [n1, n2, n3] = G.shape;
    const ax = G.axes_deg;
    const step = G.step_deg;
    const S = C3.scale;
    const [crit, setCrit] = useState('blocked');
    const [sliceQ3, setSliceQ3] = useState(A.start_deg[2]);
    const [cut, setCut] = useState(false);
    const [show, setShow] = useState({ line: true, raw: false, short: true });
    const [path, setPath] = useState('short');
    const [mode, setMode] = useState('path');
    const [probe, setProbe] = useState(A.start_deg.slice());
    const P = usePlayer(visible, 6, 0);
    const at = (q) => [q[0] / S, q[2] / S, -q[1] / S];
    const bits = useMemo(() => ({ blocked: bitsOf(G.blocked_bits, n1 * n2 * n3), touch: bitsOf(G.touch_bits, n1 * n2 * n3) }),
      [data]);
    const surface = useMemo(() => {  // blocked cells with a free neighbour, or on a face of the box
      const B = bits[crit];
      const id = (i, j, k) => (i * n2 + j) * n3 + k;
      const out = [];
      for (let i = 0; i < n1; i++) {
        for (let j = 0; j < n2; j++) {
          for (let k = 0; k < n3; k++) {
            if (!B[id(i, j, k)]) continue;
            if (i === 0 || j === 0 || k === 0 || i === n1 - 1 || j === n2 - 1 || k === n3 - 1 || !B[id(i - 1, j, k)]
              || !B[id(i + 1, j, k)] || !B[id(i, j - 1, k)] || !B[id(i, j + 1, k)] || !B[id(i, j, k - 1)]
              || !B[id(i, j, k + 1)]) out.push([i, j, k]);
          }
        }
      }
      return out;
    }, [bits, crit]);
    const sliceK = clamp(Math.round((sliceQ3 - ax[2][0]) / step), 0, n3 - 1);
    const cellsShown = useMemo(() => {
      const B = bits[crit];
      const qOf = (i, j, k) => [ax[0][0] + i * step, ax[1][0] + j * step, ax[2][0] + k * step];
      const pos = [];
      const col = [];
      const spos = [];
      const scol = [];
      const blob = pal.blocked;
      const dark = theme === 'light' ? C3.light.slice : C3.dark.slice;
      for (const [i, j, k] of surface) {
        if (cut && k >= sliceK) continue;
        if (k === sliceK) continue;
        pos.push(at(qOf(i, j, k)));
        col.push(blob);
      }
      for (let i = 0; i < n1; i++) {  // the slice: its surface ring, or every blocked cell of it when the top is cut
        for (let j = 0; j < n2; j++) {
          if (!B[(i * n2 + j) * n3 + sliceK]) continue;
          const id = (i * n2 + j) * n3 + sliceK;
          const inner = i > 0 && j > 0 && i < n1 - 1 && j < n2 - 1 && B[id - n2 * n3] && B[id + n2 * n3] && B[id - n3]
            && B[id + n3] && (sliceK === 0 || B[id - 1]) && (sliceK === n3 - 1 || B[id + 1]);
          if (!cut && inner) continue;
          spos.push(at(qOf(i, j, sliceK)));
          scol.push(dark);
        }
      }
      return { pos, col, spos, scol };
    }, [surface, sliceK, cut, theme]);
    const rad = (deg) => deg.map((v) => v * DEG);
    const paths = useMemo(() => {
      const make = (deg) => { const r = deg.map(rad); return { deg, rad: r, cum: polyline3(r) }; };
      return { line: make([A.start_deg, A.goal_deg]), raw: make(data.paths.raw_deg), short: make(data.paths.short_deg) };
    }, [data]);
    const track = useMemo(() => {  // the distance along the chosen path, every 0.5 % of its length
      const Pp = paths[path];
      const mm = [];
      for (let i = 0; i <= 200; i++) mm.push(arm3Distance(A, data.pillars, poseAlong(Pp.rad, Pp.cum, i / 200)).d * 1000);
      let min = 0;
      mm.forEach((v, i) => { if (v < mm[min]) min = i; });
      return { mm, min };
    }, [paths, path]);
    const qRad = mode === 'probe' ? rad(probe) : poseAlong(paths[path].rad, paths[path].cum, P.s);
    const qDeg = qRad.map((v) => v / DEG);
    const near = arm3Distance(A, data.pillars, qRad);
    const k3 = (v) => clamp(Math.round((v - ax[2][0]) / step), 0, n3 - 1);
    const cellOf = (q) => [0, 1, 2].map((j) => clamp(Math.round((q[j] - ax[j][0]) / step), 0, G.shape[j] - 1));
    const [ci, cj, ck] = cellOf(qDeg);
    const inBlob = bits[crit][(ci * n2 + cj) * n3 + ck] === 1;
    useEffect(() => {
      entry.api = {
        setCrit: (c) => { if (bits[c]) setCrit(c); },
        setSlice: (v) => setSliceQ3(ax[2][0] + k3(Number(v)) * step),
        setCut: (b) => setCut(Boolean(b)),
        setPath: (p) => { if (paths[p]) { setPath(p); setMode('path'); } },
        setShow: (key, b) => setShow((s) => ({ ...s, [key]: Boolean(b) })),
        setS: (v) => { setMode('path'); P.setPlaying(false); P.setS(clamp(Number(v), 0, 1)); },
        setProbe: (a, b, c) => { setMode('probe'); setProbe([Number(a), Number(b), Number(c)]); },
        state: () => ({ crit, slice: sliceQ3, cut, show: { ...show }, path, mode, s: P.s, q: qDeg, dist_mm: near.d * 1000,
          link: near.link, pillar: near.pillar, inBlob, surface: surface.length, cells: cellsShown.pos.length + cellsShown.spos.length,
          sliceCells: cellsShown.spos.length,
          blocked: G.blocked, touch: G.touch, trackMin: track.mm[track.min], trackMinAt: track.min / 200 }),
      };
    });
    const box = [(ax[0][1] - ax[0][0]) / S, (ax[2][1] - ax[2][0]) / S, (ax[1][1] - ax[1][0]) / S];
    const frame = useDisposable(() => new THREE.EdgesGeometry(new THREE.BoxGeometry(...box)), []);
    const tick = (id, q, text) => ({ id, text, pos: at(q), cls: 'is-tick', anchor: 'center' });
    const labels = [
      ...[ax[0][0], 0, ax[0][1]].map((v) => tick(`a${v}`, [v, ax[1][0] - 14, ax[2][0] - 16], `${L.q1.split(' ')[0]} ${fmtDeg(v)}`)),
      ...[ax[1][0], 0, ax[1][1]].map((v) => tick(`b${v}`, [ax[0][1] + 14, v, ax[2][0]], `${L.q2.split(' ')[0]} ${fmtDeg(v)}`)),
      ...[ax[2][0], 0, ax[2][1]].map((v) => tick(`c${v}`, [ax[0][0] - 38, ax[1][0], v], `${L.q3.split(' ')[0]} ${fmtDeg(v)}`)),
      { id: 'start', text: L.start, pos: at(A.start_deg), cls: 'is-strong', anchor: 'above' },
      { id: 'goal', text: L.goal, pos: at(A.goal_deg), cls: 'is-strong', anchor: 'above' },
    ];
    const pathColor = { line: C3.line, raw: C3.raw, short: C3.short };
    const scene = [
      h('lineSegments', { key: 'frame', geometry: frame }, h('lineBasicMaterial', { color: pal.grid })),
      h(CellBoxes, { key: `cells${crit}${cut}`, cells: cellsShown.pos, colors: cellsShown.col, size: (step / S) * 0.98,
        opacity: C3.fog }),
      h(CellBoxes, { key: `slice${crit}${cut}`, cells: cellsShown.spos, colors: cellsShown.scol, size: (step / S) * 0.98 }),
      h('mesh', { key: 'plane', position: [0, sliceQ3 / S, 0], rotation: [-Math.PI / 2, 0, 0] },
        h('planeGeometry', { args: [box[0], box[2]] }),
        h('meshBasicMaterial', { color: pal.plane, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false })),
      ...['line', 'raw', 'short'].filter((k) => show[k]).map((k) => h(PolyTube, { key: `path${k}`,
        points: paths[k].deg.map(at), radius: k === path ? 0.035 : 0.025, color: pathColor[k], joints: k !== 'line' })),
      h(Ball, { key: 'start', pos: at(A.start_deg), r: 0.07, color: TAB.blue }),
      h(Ball, { key: 'goal', pos: at(A.goal_deg), r: 0.07, color: TAB.red }),
      // the point stays in sight through the blob and the slice: drawn last, without the depth test
      h('mesh', { key: 'now', position: at(qDeg), renderOrder: 10 }, h('sphereGeometry', { args: [0.1, 20, 14] }),
        h('meshBasicMaterial', { color: near.d < 0.03 ? TAB.red : pal.ink, depthTest: false, transparent: true })),
      h('mesh', { key: 'nowRing', position: at(qDeg), renderOrder: 11 }, h('sphereGeometry', { args: [0.06, 16, 12] }),
        h('meshBasicMaterial', { color: '#ffffff', depthTest: false, transparent: true })),
    ];
    const name = `fig3d-c3-${entry.uid}`;
    const setDeg = (j, v) => { const nq = qDeg.slice(); nq[j] = v; setMode('probe'); P.setPlaying(false); setProbe(nq.map((x) => Math.round(x))); };
    const controls = [
      radios(`${name}-crit`, '덩어리 기준', crit, [['blocked', L.blocked], ['touch', L.touch]], setCrit),
      h(Range, { key: 'slice', label: `${L.slice} ${L.q3}`, min: ax[2][0], max: ax[2][1], step, value: sliceQ3,
        text: fmtDeg(sliceQ3), onChange: (v) => setSliceQ3(v) }),
      h('label', { key: 'cut', className: 'fig3d-check' },
        h('input', { type: 'checkbox', checked: cut, onChange: (e) => setCut(e.target.checked) }), '면 위쪽 덩어리 감추기'),
      h('fieldset', { key: 'show', className: 'fig3d-radios' }, h('legend', null, '보일 경로'),
        ['line', 'raw', 'short'].map((k) => h('label', { key: k, className: 'fig3d-check' },
          h('input', { type: 'checkbox', checked: show[k], onChange: (e) => setShow({ ...show, [k]: e.target.checked }) }),
          h('span', { style: { color: pathColor[k] } }, '● '),
          `${L[k]}${k === 'raw' ? ` (${data.plan.raw_n}점)` : k === 'short' ? ` (${data.plan.short_n}점)` : ''}`))),
      radios(`${name}-path`, '점이 따라갈 경로', path, [['line', L.line], ['raw', L.raw], ['short', L.short]],
        (v) => { setPath(v); setMode('path'); if (!show[v]) setShow({ ...show, [v]: true }); }),
      h('div', { key: 'along', style: { display: 'contents' } },
        h(Range, { label: '경로 위 위치', min: 0, max: 1, step: 0.005, value: mode === 'path' ? P.s : 0,
          text: mode === 'path' ? `${fmtFix(P.s * 100, 1)}%` : '탐침', onChange: (v) => { setMode('path'); P.setPlaying(false); P.setS(v); } }),
        h('button', { type: 'button', 'aria-pressed': P.playing, onClick: () => {
          setMode('path');
          if (reduced) { P.setS(1); return; }
          P.toggle();
        } }, P.playing ? '멈춤' : '따라가기')),
      ...[0, 1, 2].map((j) => h(Range, { key: `q${j}`, label: `탐침 ${[L.q1, L.q2, L.q3][j]}`, min: A.limits_deg[j][0],
        max: A.limits_deg[j][1], step: 1, value: Math.round(qDeg[j]), text: fmtDeg(Math.round(qDeg[j])), onChange: (v) => setDeg(j, v) })),
    ];
    // the checker also measures one pair of the arm itself, the upper arm and the wrist link (near.pillar is -1 then)
    const ownPair = near.pillar < 0;
    const mmNear = `${fmtFix(near.d * 1000, 1)}mm`;
    const nearText = ownPair ? `가장 가까운 짝은 팔 자신의 위팔과 손목 마디이고 둘 사이는 ${mmNear}입니다. `
      : `팔과 기둥 사이 ${mmNear}, 가장 가까운 짝은 ${C3_LINKS[near.link]} 기둥 (${data.pillars[near.pillar].xy.join(', ')})입니다. `;
    const perUs = G.per_check_us;
    const deck = data.deck_p47;
    const below = h('div', null,
      h('div', { className: 'fig3d-work' },
        h('figure', null, h(Arm3Top, { arm: A, pillars: data.pillars, q: qRad, margin: G.margin_m, near, pal,
          label: `위에서 본 팔: ${ownPair ? '위팔과 손목 마디' : '팔과 기둥'} 사이 ${mmNear}` }),
        h('figcaption', null, '위에서 본 팔(점선 고리는 기둥 둘레 30mm)')),
        h('div', { className: 'fig3d-readout' },
          h('p', null, `${mode === 'probe' ? '탐침 자세' : `${L[path]} ${fmtFix(P.s * 100, 1)}%`} (${qDeg.map((v) => fmtDeg(Math.round(v * 10) / 10)).join(', ')}): `
            + nearText
            + (near.d < 0 ? (ownPair ? '서로 겹쳤습니다.' : '파고들었습니다.') : near.d < G.margin_m ? '여유 30mm 안이라 계획에서는 부딪힌 것으로 칩니다.' : '여유 30mm 밖입니다.')),
          h('p', null, `${step}° 간격 ${n1} × ${n2} × ${n3} = ${fmtInt(G.count)}자세 가운데 여유 30mm보다 가까운 자세는 `
            + `${fmtInt(G.blocked)}곳(${fmtFix((G.blocked / G.count) * 100, 1)}%), 닿는 자세는 ${fmtInt(G.touch)}곳`
            + `(${fmtFix((G.touch / G.count) * 100, 1)}%)입니다. 이 가운데 ${fmtInt(G.own_pair_only.blocked)}곳과 `
            + `${fmtInt(G.own_pair_only.touch)}곳은 기둥과 상관없이 위팔과 손목 마디가 서로 가까운 자세이고, 처음 시점에서 앞쪽 아래와 `
            + `뒤쪽 위에 길게 뻗은 두 벽입니다. 학습자 PC에서 MuJoCo 거리로 자세 하나에 ${fmtFix(perUs, 1)}마이크로초, `
            + `모두 ${fmtFix(G.seconds, 1)}초 걸렸습니다. 4일차 교안 47쪽의 2도 칸 ${fmtInt(deck.cells)}개라면 같은 빠르기로 `
            + `약 ${fmtFix((deck.cells * perUs) / 1e6, 0)}초입니다(교안은 1마이크로초로 쳐서 ${deck.seconds}초).`),
          h('p', null, `${L.line}: ${data.line.points}곳 가운데 가장 깊이 ${fmtFix(data.line.min_dist_mm, 1)}mm`
            + `(진행 ${fmtFix(data.line.min_dist_t * 100, 1)}%). ${L.raw} ${data.plan.raw_n}점 ${fmtFix(data.plan.raw_rad, 3)}rad, `
            + `${L.short} ${data.plan.short_n}점 ${fmtFix(data.plan.path_rad, 3)}rad(RRT 반복 ${data.plan.iterations}, 나무 점 `
            + `${data.plan.tree_n}). 지금 경로에서 가장 좁은 곳은 ${fmtFix(track.mm[track.min], 1)}mm`
            + `(${fmtFix((track.min / 200) * 100, 1)}%)입니다.`))),
      h(Strip, { values: track.mm, lo: -80, hi: 200, at: mode === 'path' ? Math.round(P.s * 200) : null, mark: track.min,
        band: [0, 30], label: `${C3_ALONG[path]} 따라 잰 거리`, unit: 'mm', fmt: (v) => fmtFix(v, 0),
        onPick: (f) => { setMode('path'); P.setPlaying(false); P.setS(f); } }));
    return h(Stage, { entry, data, theme, reduced, visible, camera: [7.0, 4.7, 9.3], target: [-0.2, -0.4, 0], dist: [3, 30],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- root

  const VIEWS = { cspace: CspaceView, bfs: BfsView, potential: PotentialView, potcut: PotcutView, navfn: NavfnView,
    inflate: InflateView, arm3: Arm3View, sampling: SamplingView, smooth: SmoothView, fkpath: FkpathView,
    armpot: ArmpotView, cspace3: Cspace3View };

  function Root({ name, data, entry }) {
    const theme = useSyncExternalStore(themeStore.subscribe, themeStore.get);
    const reduced = useSyncExternalStore(motionStore.subscribe, motionStore.get);
    const [visible, setVisible] = useState(true);
    useEffect(() => {
      // One call can carry several entries, oldest first: the last one says how things stand now.
      const io = new IntersectionObserver((seen) => setVisible(seen[seen.length - 1].isIntersecting), { rootMargin: '120px 0px' });
      io.observe(entry.el);
      return () => io.disconnect();
    }, []);
    useEffect(() => { if (visible) entry.invalidate(); }, [visible]);
    return h(VIEWS[name], { data, entry, theme, reduced, visible });
  }

  return {
    has: (name) => Object.hasOwn(VIEWS, name),
    render(host, name, data, entry) { createRoot(host).render(h(Root, { name, data, entry })); },
  };
}

start();
