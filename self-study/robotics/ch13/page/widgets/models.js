// The chapter 13 class code (src/13-path-planning) in plain JavaScript, for the exercises of the chapter page.
// Every function keeps the operation order of the class function it names, so its numbers are the class
// run's numbers: test_widgets.js compares them with data/ref_*.json, which gen_data.py wrote from the class
// code. No DOM here: the exercise modules and the Node tests both import this file.

// u_wall_scene.py and pointbot.py
export const START = [0.0, 1.0];
export const GOAL = [3.0, 1.0];
// walls are rectangles (x_min, x_max, y_min, y_max); the U opens towards the start (left)
export const WALLS = [
  [1.9, 2.0, 0.3, 1.7], // inner wall (blocks the goal)
  [1.0, 2.0, 1.6, 1.7], // upper arm
  [1.0, 2.0, 0.3, 0.4], // lower arm
];
export const SENSING_RANGE = 0.4; // m
export const PERIOD = 0.1; // s
export const GAIN = 1.5;
export const MAX_SPEED = 0.5; // m/s

// potential_field.py
export const ATTRACTIVE_GAIN = 1.0;
export const REPULSIVE_GAIN = 0.02;
export const REPULSIVE_RANGE = 0.4; // m

// grid_tools.py and map_prep.py
export const RESOLUTION = 0.05; // m, side of one cell
export const MAP_ORIGIN = [-0.5, -0.5]; // m, room coordinates of the grid's lower-left corner
export const MAP_SIZE = [220, 180]; // cells in x and in y
export const ROBOT_RADIUS = 0.2; // m

// b14_trapezoid.py and lab19b_shortcut.py: joint limits in rad/s and rad/s^2
export const V_MAX = 1.0;
export const A_MAX = 2.0;

export function clip(x, lo, hi) {
  return Math.min(Math.max(x, lo), hi);
}

// ---------------------------------------------------------------- the U-wall scene and the rule robot

/** u_wall_scene.distance_to_wall: distance to the nearest wall surface and the unit vector from it to the robot. */
export function distanceToWall(p, walls = WALLS) {
  let best = 0;
  let bx = 0;
  let by = 0;
  for (let k = 0; k < walls.length; k++) {
    const w = walls[k];
    const dx = p[0] - clip(p[0], w[0], w[1]);
    const dy = p[1] - clip(p[1], w[2], w[3]);
    const d = Math.sqrt(dx * dx + dy * dy);
    if (k === 0 || d < best) {
      // np.argmin keeps the first of equal distances
      best = d;
      bx = dx;
      by = dy;
    }
  }
  const s = Math.max(best, 1e-9);
  return { d: best, n: [bx / s, by / s] };
}

/** pointbot.limit_speed: keep the direction, shrink the size to max_speed. */
export function limitSpeed(v, maxSpeed = MAX_SPEED) {
  const size = Math.sqrt(v[0] * v[0] + v[1] * v[1]);
  if (size > maxSpeed) {
    const f = maxSpeed / size;
    return [v[0] * f, v[1] * f];
  }
  return v;
}

/** pointbot.move without slip: follow the limited command for one period. */
export function move(p, command, period) {
  const v = limitSpeed(command);
  return [p[0] + v[0] * period, p[1] + v[1] * period];
}

/**
 * The three rules of u_wall_scene.decide, taken apart for drawing: rule 1 (towards the goal), and within the
 * sensing range rule 2 (pushed away from the wall) and rule 3 (along the wall, on the goal's side).
 */
export function ruleParts(p, { gain = GAIN, range = SENSING_RANGE } = {}) {
  const v1 = limitSpeed([gain * (GOAL[0] - p[0]), gain * (GOAL[1] - p[1])]);
  const { d, n } = distanceToWall(p);
  if (d > range) return { v1, d, n, t: [0, 0], strength: 0, near: false };
  const strength = MAX_SPEED * 2 * (1 - d / range);
  let t = [-n[1], n[0]];
  if (t[0] * (GOAL[0] - p[0]) + t[1] * (GOAL[1] - p[1]) < 0) t = [-t[0], -t[1]];
  return { v1, d, n, t, strength, near: true };
}

/** u_wall_scene.decide, with rules 2 and 3 switchable (both on: the class function, bit for bit). */
export function decide(p, { gain = GAIN, range = SENSING_RANGE, rule2 = true, rule3 = true } = {}) {
  const r = ruleParts(p, { gain, range });
  if (!r.near) return r.v1;
  let v = r.v1;
  if (rule2) v = [v[0] + r.strength * r.n[0], v[1] + r.strength * r.n[1]];
  if (rule3) v = [v[0] + r.strength * r.t[0], v[1] + r.strength * r.t[1]];
  return v;
}

/** u_wall_scene.run_rules: the path of the rule robot over n_steps periods of 0.1 s (601 points by default). */
export function runRules({ steps = 600, start = START, ...options } = {}) {
  let p = [start[0], start[1]];
  const path = [p];
  for (let i = 0; i < steps; i++) {
    p = move(p, decide(p, options), PERIOD);
    path.push(p);
  }
  return path;
}

/** The numbers b01_trapped.py prints, for any path. */
export function ruleSummary(path) {
  const end = path[path.length - 1];
  let closest = Infinity;
  let inside = 0;
  for (const p of path) {
    const { d } = distanceToWall(p);
    if (d < closest) closest = d;
    if (d === 0) inside++;
  }
  const last = path.slice(-100);
  const ptp = (k) => Math.max(...last.map((p) => p[k])) - Math.min(...last.map((p) => p[k]));
  const gx = GOAL[0] - end[0];
  const gy = GOAL[1] - end[1];
  return {
    end,
    toGoal: Math.sqrt(gx * gx + gy * gy),
    closest,
    rangeLast10s: [ptp(0), ptp(1)],
    insideWallSteps: inside,
  };
}

// ---------------------------------------------------------------- the potential field

const GAINS = { k: ATTRACTIVE_GAIN, eta: REPULSIVE_GAIN, d0: REPULSIVE_RANGE };

/** potential_field.potential: bowl (distance to the goal) plus hill (near a wall). */
export function potential(p, { k = GAINS.k, eta = GAINS.eta, d0 = GAINS.d0 } = {}) {
  const dx = p[0] - GOAL[0];
  const dy = p[1] - GOAL[1];
  let u = 0.5 * k * (dx * dx + dy * dy);
  const { d } = distanceToWall(p);
  if (d < d0) {
    const c = 1 / Math.max(d, 1e-3) - 1 / d0;
    u += 0.5 * eta * (c * c);
  }
  return u;
}

/** potential_field.negative_gradient taken apart: pull k(x_goal - x), push eta(1/d - 1/d0)/d^2 n, and their sum. */
export function forces(p, { k = GAINS.k, eta = GAINS.eta, d0 = GAINS.d0 } = {}) {
  const pull = [k * (GOAL[0] - p[0]), k * (GOAL[1] - p[1])];
  const { d, n } = distanceToWall(p);
  if (!(d < d0)) return { pull, push: [0, 0], pushSize: 0, sum: pull, d, n };
  const dd = Math.max(d, 1e-3);
  const s = eta * (1 / dd - 1 / d0) / (dd * dd);
  const push = [s * n[0], s * n[1]];
  return { pull, push, pushSize: s, sum: [pull[0] + push[0], pull[1] + push[1]], d, n };
}

/** potential_field.negative_gradient. */
export function negativeGradient(p, gains = {}) {
  return forces(p, gains).sum;
}

/**
 * Where f goes from positive (at lo) to zero or negative (at hi), halved until lo and hi are neighbouring
 * floats. gen_data.py's bisect_down takes the same steps.
 */
export function bisectDown(f, lo, hi) {
  for (let k = 0; k < 200; k++) {
    const mid = (lo + hi) / 2;
    if (mid === lo || mid === hi) break;
    if (f(mid) > 0) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}

/** Places on the line y = c where the x component of -grad U changes from + to 0 or - (scan step 1 mm). */
export function stopsOnLine(c, gains = {}) {
  const fx = (x) => forces([x, c], gains).sum[0];
  const xs = Array.from({ length: 3600 }, (_, i) => -0.3 + i * 0.001);
  const vals = xs.map(fx);
  const roots = [];
  for (let i = 0; i < xs.length - 1; i++) {
    if (vals[i] > 0 && vals[i + 1] <= 0) roots.push(bisectDown(fx, xs[i], xs[i + 1]));
  }
  return roots;
}

/** b08_potential.py: roll down the slope, limit_speed(-grad U) for 0.01 s, 6000 times (60 s). */
export function rollDownhill(start, { steps = 6000, period = 0.01, ...gains } = {}) {
  let p = [start[0], start[1]];
  const path = [p];
  for (let i = 0; i < steps; i++) {
    const v = limitSpeed(negativeGradient(p, gains));
    p = [p[0] + v[0] * period, p[1] + v[1] * period];
    path.push(p);
  }
  return path;
}

// ---------------------------------------------------------------- grid search (grid_search.py, map_prep.py)

export const SQRT2 = Math.SQRT2; // the class writes 2**0.5
// eight neighbours: (step in i, step in j, cost). A diagonal is sqrt(2) cell sides
export const NEIGHBORS = [
  [1, 0, 1.0], [-1, 0, 1.0], [0, 1, 1.0], [0, -1, 1.0],
  [1, 1, SQRT2], [1, -1, SQRT2], [-1, 1, SQRT2], [-1, -1, SQRT2],
];

/** grid_search.octile: as many diagonal steps as fit, the rest straight. */
export function octile(a, b) {
  const di = Math.abs(a[0] - b[0]);
  const dj = Math.abs(a[1] - b[1]);
  return Math.max(di, dj) + (SQRT2 - 1) * Math.min(di, dj);
}

/** grid_search.manhattan: only along the axes; overestimates on a map with diagonals. */
export function manhattan(a, b) {
  return Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]);
}

export const HEURISTICS = { octile, manhattan };

/** map_prep.point_to_cell: room coordinates (m) to the cell (i, j). */
export function pointToCell(xy) {
  return [Math.floor((xy[0] - MAP_ORIGIN[0]) / RESOLUTION), Math.floor((xy[1] - MAP_ORIGIN[1]) / RESOLUTION)];
}

/** map_prep.cells_to_points for one cell: the cell's centre in room coordinates (m). */
export function cellToPoint(cell) {
  return [(cell[0] + 0.5) * RESOLUTION + MAP_ORIGIN[0], (cell[1] + 0.5) * RESOLUTION + MAP_ORIGIN[1]];
}

/** Bits packed by gen_data.py (np.packbits, little bit order, row-major) back to one byte per cell. */
export function unpackBits(b64, count) {
  const bin = atob(b64);
  const out = new Uint8Array(count);
  for (let k = 0; k < count; k++) out[k] = (bin.charCodeAt(k >> 3) >> (k & 7)) & 1;
  return out;
}

/**
 * grid_search.passable_neighbors for drawing: every one of the eight moves with its verdict. A diagonal needs
 * both side cells free (no corner cutting).
 */
export function neighborMoves(passable, shape, cell) {
  const [w, h] = shape;
  const [i, j] = cell;
  const free = (a, b) => a >= 0 && a < w && b >= 0 && b < h && passable[a * h + b] === 1;
  return NEIGHBORS.map(([di, dj, cost]) => {
    const a = i + di;
    const b = j + dj;
    let verdict = 'ok';
    if (!free(a, b)) verdict = 'blocked';
    else if (!free(i + di, j) || !free(i, j + dj)) verdict = 'corner';
    return { cell: [a, b], cost, verdict };
  });
}

/** A binary heap ordered like Python's heapq on (priority, (i, j)): the cell index i * h + j breaks ties. */
class MinHeap {
  constructor() {
    this.p = [];
    this.c = [];
  }

  get size() {
    return this.p.length;
  }

  less(a, b) {
    return this.p[a] < this.p[b] || (this.p[a] === this.p[b] && this.c[a] < this.c[b]);
  }

  swap(a, b) {
    [this.p[a], this.p[b]] = [this.p[b], this.p[a]];
    [this.c[a], this.c[b]] = [this.c[b], this.c[a]];
  }

  push(priority, cell) {
    this.p.push(priority);
    this.c.push(cell);
    let k = this.p.length - 1;
    while (k > 0) {
      const up = (k - 1) >> 1;
      if (!this.less(k, up)) break;
      this.swap(k, up);
      k = up;
    }
  }

  pop() {
    const top = this.c[0];
    const lastP = this.p.pop();
    const lastC = this.c.pop();
    if (this.p.length) {
      this.p[0] = lastP;
      this.c[0] = lastC;
      let k = 0;
      for (;;) {
        const l = 2 * k + 1;
        const r = l + 1;
        let m = k;
        if (l < this.p.length && this.less(l, m)) m = l;
        if (r < this.p.length && this.less(r, m)) m = r;
        if (m === k) break;
        this.swap(k, m);
        k = m;
      }
    }
    return top;
  }
}

/**
 * grid_search.search, one expansion at a time. method is 'BFS', 'Dijkstra' or 'A*'; heuristic 'octile' or
 * 'manhattan'. goal null searches to the end (the true remaining distance from every cell, as b07 does).
 * Cells are numbered i * h + j, where (w, h) is the map shape (220, 180).
 */
export class GridSearch {
  constructor(passable, shape, start, goal, { method = 'A*', heuristic = 'octile', weight = 1.0 } = {}) {
    const [w, h] = shape;
    this.passable = passable;
    this.shape = shape;
    this.method = method;
    this.heuristic = HEURISTICS[heuristic];
    this.weight = weight;
    this.start = start;
    this.goal = goal;
    this.goalIndex = goal ? goal[0] * h + goal[1] : -1;
    this.cost = new Float64Array(w * h).fill(Infinity); // g: the cheapest cost from the start found so far
    this.expanded = new Uint8Array(w * h);
    this.parent = new Int32Array(w * h).fill(-1);
    this.order = []; // cells in the order they were expanded
    this.pops = 0;
    this.done = false;
    this.path = []; // cell indices from the start to the goal, once found
    const s = start[0] * h + start[1];
    this.cost[s] = 0.0;
    this.heap = new MinHeap();
    this.heap.push(0.0, s);
  }

  /** h of one cell (0 unless A*), as the class adds it: weight * heuristic(cell, goal). */
  estimate(cell) {
    return this.method === 'A*' && this.goal ? this.heuristic(cell, this.goal) : 0.0;
  }

  /** Pop until one cell is expanded; returns its index, or -1 when the search has ended. */
  step() {
    const [w, h] = this.shape;
    const { passable, cost, expanded, parent } = this;
    while (this.heap.size) {
      const cell = this.heap.pop();
      this.pops++;
      if (expanded[cell]) continue; // already expanded through a cheaper way
      expanded[cell] = 1;
      this.order.push(cell);
      if (cell === this.goalIndex) {
        const path = [cell];
        while (parent[path[path.length - 1]] !== -1) path.push(parent[path[path.length - 1]]);
        this.path = path.reverse();
        this.done = true;
        return cell;
      }
      const i = Math.floor(cell / h);
      const j = cell - i * h;
      for (const [di, dj, stepCost] of NEIGHBORS) {
        const a = i + di;
        const b = j + dj;
        if (a < 0 || a >= w || b < 0 || b >= h) continue;
        const next = a * h + b;
        if (!passable[next] || !passable[(i + di) * h + j] || !passable[i * h + j + dj]) continue;
        const newCost = cost[cell] + (this.method === 'BFS' ? 1.0 : stepCost);
        if (newCost < cost[next]) {
          cost[next] = newCost;
          parent[next] = cell;
          const est = this.method === 'A*' ? this.heuristic([a, b], this.goal) : 0.0;
          this.heap.push(newCost + this.weight * est, next);
        }
      }
      return cell;
    }
    this.done = true;
    return -1;
  }

  /** Run until the goal is expanded (or, without a goal, until the heap is empty). */
  run() {
    while (!this.done) this.step();
    return this;
  }
}

/** numpy's pairwise summation (np.add.reduce on float64): the class's path_length sums this way. */
export function pairwiseSum(values, lo = 0, n = values.length - lo) {
  if (n < 8) {
    let res = 0.0;
    for (let i = 0; i < n; i++) res += values[lo + i];
    return res;
  }
  if (n <= 128) {
    const r = [];
    for (let k = 0; k < 8; k++) r.push(values[lo + k]);
    let i = 8;
    for (; i < n - (n % 8); i += 8) for (let k = 0; k < 8; k++) r[k] += values[lo + i + k];
    let res = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]));
    for (; i < n; i++) res += values[lo + i];
    return res;
  }
  let n2 = Math.floor(n / 2);
  n2 -= n2 % 8;
  return pairwiseSum(values, lo, n2) + pairwiseSum(values, lo + n2, n - n2);
}

/** grid_search.path_length: the length (m) of a path of cell indices. */
export function pathLength(path, shape = MAP_SIZE, resolution = RESOLUTION) {
  const h = shape[1];
  const steps = [];
  for (let k = 1; k < path.length; k++) {
    const di = Math.floor(path[k] / h) - Math.floor(path[k - 1] / h);
    const dj = (path[k] % h) - (path[k - 1] % h);
    steps.push(Math.sqrt(di * di + dj * dj));
  }
  return 0.0 + pairwiseSum(steps) * resolution;
}

// ---------------------------------------------------------------- time parameterization (time_parameterization.py)

/**
 * time_parameterization.trapezoidal_profile: accelerate, cruise, brake. Returns the total time, the distance
 * function of the class (distanceAt) and, for drawing, its slope (speedAt) and the phase lengths.
 */
export function trapezoidalProfile(distance, vMax, aMax) {
  let accelTime = vMax / aMax;
  let peak = vMax;
  if (distance < vMax * accelTime) {
    // acceleration and braking use up the distance (a triangle)
    accelTime = Math.sqrt(distance / aMax);
    peak = aMax * accelTime;
  }
  const cruiseTime = (distance - peak * accelTime) / peak;
  const total = 2 * accelTime + cruiseTime;
  const half = 0.5 * aMax;
  const distanceAt = (time) => {
    const t = clip(time, 0, total);
    const left = total - t;
    if (t < accelTime) return half * (t * t);
    if (left < accelTime) return distance - half * (left * left);
    return half * (accelTime * accelTime) + peak * (t - accelTime);
  };
  const speedAt = (time) => {
    if (time <= 0 || time >= total) return 0;
    if (time < accelTime) return aMax * time;
    if (total - time < accelTime) return aMax * (total - time);
    return peak;
  };
  return { total, distanceAt, speedAt, accelTime, cruiseTime, peak, triangle: distance < vMax * (vMax / aMax) };
}

/** np.linspace(start, stop, num) as numpy computes it: i * step + start, and the last value is stop. */
export function linspace(start, stop, num) {
  const step = (stop - start) / (num - 1);
  const out = new Float64Array(num);
  for (let i = 0; i < num; i++) out[i] = i * step + start;
  out[num - 1] = stop;
  return out;
}

/** np.gradient(f, x) with edge_order 1, in numpy's operation order (uniform and non-uniform spacing). */
export function gradient(f, x) {
  const n = f.length;
  const dx = new Float64Array(n - 1);
  for (let i = 0; i < n - 1; i++) dx[i] = x[i + 1] - x[i];
  const uniform = dx.every((v) => v === dx[0]);
  const out = new Float64Array(n);
  if (uniform) {
    for (let i = 1; i < n - 1; i++) out[i] = (f[i + 1] - f[i - 1]) / (2.0 * dx[0]);
  } else {
    for (let i = 1; i < n - 1; i++) {
      const dx1 = dx[i - 1];
      const dx2 = dx[i];
      const a = -dx2 / (dx1 * (dx1 + dx2));
      const b = (dx2 - dx1) / (dx1 * dx2);
      const c = dx1 / (dx2 * (dx1 + dx2));
      out[i] = a * f[i - 1] + b * f[i] + c * f[i + 1];
    }
  }
  out[0] = (f[1] - f[0]) / dx[0];
  out[n - 1] = (f[n - 1] - f[n - 2]) / dx[n - 2];
  return out;
}

/** What b14_trapezoid.py prints for one distance: 2001 times, np.gradient twice, the largest values. */
export function sampledProfile(distance, vMax, aMax, count = 2001) {
  const prof = trapezoidalProfile(distance, vMax, aMax);
  const t = linspace(0, prof.total, count);
  const s = t.map(prof.distanceAt);
  const v = gradient(s, t);
  const a = gradient(v, t);
  let vTop = -Infinity;
  let aTop = -Infinity;
  for (let i = 0; i < count; i++) {
    if (v[i] > vTop) vTop = v[i];
    if (Math.abs(a[i]) > aTop) aTop = Math.abs(a[i]);
  }
  return { total: prof.total, t, s, v, vTop, aTop };
}

/** np.searchsorted(sorted, t, side="right"): how many values are <= t. */
export function searchsortedRight(sorted, t) {
  let lo = 0;
  let hi = sorted.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (sorted[mid] <= t) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

/**
 * time_parameterization.stop_and_go_trajectory: one trapezoid per segment, a stop at every vertex. lengths can
 * carry the segment lengths the class computed (np.linalg.norm); without them they are computed here.
 */
export function stopAndGoTrajectory(waypoints, vMax, aMax, lengths = null) {
  const segments = [];
  for (let k = 0; k + 1 < waypoints.length; k++) {
    const a = waypoints[k];
    const b = waypoints[k + 1];
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const length = lengths ? lengths[k] : Math.sqrt(dx * dx + dy * dy);
    segments.push({ a, b, length, ...trapezoidalProfile(length, vMax, aMax) });
  }
  const starts = [0];
  let acc = 0;
  for (const s of segments) {
    acc += s.total;
    starts.push(acc);
  }
  const segmentAt = (t) => Math.max(Math.min(searchsortedRight(starts, t) - 1, segments.length - 1), 0);
  const pose = (t) => {
    const k = segmentAt(t);
    const s = segments[k];
    const ratio = s.distanceAt(t - starts[k]) / Math.max(s.length, 1e-12);
    return [s.a[0] + ratio * (s.b[0] - s.a[0]), s.a[1] + ratio * (s.b[1] - s.a[1])];
  };
  return { total: starts[starts.length - 1], pose, segmentAt, segments, starts };
}

/** Speed limit on a bend of radius r (curvature 1/r): a = v^2 * kappa, so v <= sqrt(a_max / kappa). */
export function bendSpeedLimit(radius, aMax = A_MAX) {
  return Math.sqrt(aMax / (1 / radius));
}

// ---------------------------------------------------------------- number formatting

/**
 * Python's f"{x:.{digits}f}": like toFixed, but an exact tie goes to the even digit (Python rounds the exact
 * binary value half to even; toFixed rounds such a tie up) and -0.0 keeps its sign.
 */
export function pyFixed(x, digits) {
  if (!Number.isFinite(x)) return String(x);
  const neg = x < 0 || Object.is(x, -0);
  const ax = Math.abs(x);
  const long = ax.toFixed(Math.min(100, digits + 30));
  const dot = long.indexOf('.');
  const tail = long.slice(dot + 1 + digits);
  let body = ax.toFixed(digits);
  if (/^50*$/.test(tail)) {
    const kept = digits ? long.slice(0, dot + 1 + digits) : long.slice(0, dot);
    if (Number(kept[kept.length - 1]) % 2 === 0) body = kept;
  }
  return (neg ? '-' : '') + body;
}
