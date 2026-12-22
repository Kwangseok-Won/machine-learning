// Tests of the chapter 13 exercises: models.js against the class code's numbers (data/ref_*.json, written by
// gen_data.py from runs of the class code), the outputs of the English rewrite, the numbers the decks print,
// the lab copy's saved runs, and static checks of the exercise modules and places.json.
// usage: node test_widgets.js   (last line ALL CHECKS PASSED)
import { readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as M from './models.js';
import { renderPlace } from './check/places_html.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = join(HERE, '..', '..', 'en', '13-path-planning', 'outputs');
const json = (name) => JSON.parse(readFileSync(join(HERE, 'data', name), 'utf8'));
const text = (path) => readFileSync(path, 'utf8').replace(/\r\n/g, '\n');

let failures = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    failures++;
    console.log(`FAIL ${what}`);
  }
}
const groups = [];
function group(name) {
  groups.push([name, checks]);
}
const same = (a, b, what) => ok(a === b, `${what}: ${a} !== ${b}`);
const near = (a, b, tol, what) => ok(Math.abs(a - b) <= tol * Math.max(1, Math.abs(b)), `${what}: ${a} vs ${b}`);
const fx = M.pyFixed;

function fnv1a(values) {
  let h = 0x811c9dc5;
  for (const v of values) {
    for (let k = 0; k < 4; k++) {
      h ^= (v >>> (8 * k)) & 0xff;
      h = Math.imul(h, 0x01000193) >>> 0;
    }
  }
  return h >>> 0;
}
// Python's round() goes half to even (Math.round goes half up), then & 0xFFFFFFFF
function roundHalfEven(x) {
  const r = Math.round(x);
  return Math.abs(x % 1) === 0.5 && r % 2 !== 0 ? r - 1 : r;
}
const u32 = (x) => Number(BigInt.asUintN(32, BigInt(roundHalfEven(x))));

// ---------------------------------------------------------------- constants
group('constants');
{
  const ref = json('ref_scene.json');
  const u = ref.u_wall_scene;
  same(JSON.stringify(M.START), JSON.stringify(u.START), 'START');
  same(JSON.stringify(M.GOAL), JSON.stringify(u.GOAL), 'GOAL');
  same(JSON.stringify(M.WALLS), JSON.stringify(u.WALLS), 'WALLS');
  same(M.SENSING_RANGE, u.SENSING_RANGE, 'SENSING_RANGE');
  same(M.PERIOD, u.PERIOD, 'PERIOD');
  same(M.GAIN, u.GAIN, 'GAIN');
  same(M.MAX_SPEED, ref.pointbot.MAX_SPEED, 'MAX_SPEED');
  same(M.ATTRACTIVE_GAIN, ref.potential_field.ATTRACTIVE_GAIN, 'ATTRACTIVE_GAIN');
  same(M.REPULSIVE_GAIN, ref.potential_field.REPULSIVE_GAIN, 'REPULSIVE_GAIN');
  same(M.REPULSIVE_RANGE, ref.potential_field.REPULSIVE_RANGE, 'REPULSIVE_RANGE');
  same(M.RESOLUTION, ref.grid_tools.RESOLUTION, 'RESOLUTION');
  same(JSON.stringify(M.MAP_ORIGIN), JSON.stringify(ref.grid_tools.MAP_ORIGIN), 'MAP_ORIGIN');
  same(JSON.stringify(M.MAP_SIZE), JSON.stringify(ref.grid_tools.MAP_SIZE), 'MAP_SIZE');
  same(M.ROBOT_RADIUS, ref.map_prep.ROBOT_RADIUS, 'ROBOT_RADIUS');
  same(M.SQRT2, ref.float_checks.sqrt2, 'SQRT2 = 2**0.5');
  same(M.SQRT2 - 1, ref.float_checks.sqrt2_minus_1, 'SQRT2 - 1');
  same(ref.float_checks.norm_of_2_vector_vs_sqrt_of_x2_plus_y2, 0, 'numpy norm of a 2-vector = sqrt(x*x + y*y)');
  ok(ref.float_checks.linspace_0_T_2001_is_i_times_T_over_2000_with_last_T, 'numpy linspace = i * step');
}

// ---------------------------------------------------------------- the rule robot (u_wall_scene, b01_trapped.py)
group('the rule robot (u_wall_scene, b01_trapped.py)');
{
  const ref = json('ref_rule.json');
  let exactRuns = 0;
  for (const run of ref.runs) {
    const st = run.settings;
    const path = M.runRules({
      start: st.start ?? M.START,
      gain: st.gain ?? M.GAIN,
      range: st.sensing_range ?? M.SENSING_RANGE,
      rule2: st.rule2 ?? true,
      rule3: st.rule3 ?? true,
    });
    same(path.length, run.path.length, `${run.name}: points`);
    let worst = 0;
    let exact = true;
    for (let i = 0; i < path.length; i++) {
      for (let k = 0; k < 2; k++) {
        if (path[i][k] !== run.path[i][k]) exact = false;
        worst = Math.max(worst, Math.abs(path[i][k] - run.path[i][k]));
      }
    }
    if (exact) exactRuns++;
    ok(worst <= 1e-12, `${run.name}: path differs by ${worst}`);
    const sum = M.ruleSummary(path);
    near(sum.toGoal, run.to_goal, 1e-12, `${run.name}: to the goal`);
    near(sum.closest, run.closest, 1e-12, `${run.name}: closest`);
    near(sum.rangeLast10s[0], run.range_last_10s[0], 1e-12, `${run.name}: last 10 s x`);
    near(sum.rangeLast10s[1], run.range_last_10s[1], 1e-12, `${run.name}: last 10 s y`);
    same(sum.insideWallSteps, run.inside_wall_steps, `${run.name}: steps inside a wall`);
  }
  same(exactRuns, ref.runs.length, 'rule runs equal to the class runs bit for bit');
  for (const [x, y, vx, vy] of ref.decide_probes) {
    const v = M.decide([x, y]);
    ok(v[0] === vx && v[1] === vy, `decide(${x}, ${y}) = ${v} vs ${vx}, ${vy}`);
  }
  // b01_trapped.py as the English rewrite printed it, and the deck (path page 9)
  const b01 = M.ruleSummary(M.runRules());
  const printed = text(join(OUT, 'b01_trapped.txt'));
  ok(printed.includes(`to the goal ${fx(b01.toGoal, 3)} m`), 'b01: to the goal 1.300 m');
  ok(printed.includes(`Closest to the wall ${fx(b01.closest, 3)} m`), 'b01: closest 0.200 m');
  ok(printed.includes(`x ${fx(b01.rangeLast10s[0], 3)} m, y ${fx(b01.rangeLast10s[1], 3)} m`), 'b01: last 10 s');
  same(fx(b01.end[0], 3), '1.700', 'deck path 9: x 1.7');
  same(fx(b01.end[1], 3), '1.027', 'deck path 9: y 1.027');
  same(fx(b01.toGoal, 3), '1.300', 'deck path 9: 1.300 m');
  same(fx(b01.closest, 3), '0.200', 'deck path 9: 0.200 m');
  same(fx(b01.rangeLast10s[1], 3), '0.050', 'deck path 9: y 0.050 m');
  const trap = M.ruleParts([1.7, 1.0]);
  same(fx(M.GAIN * (M.GOAL[0] - 1.7), 2), '1.95', 'deck path 9: rule 1 1.5 x 1.3 = 1.95');
  same(fx(Math.hypot(...trap.v1), 3), '0.500', 'deck path 9: rule 1 cut to 0.5');
  same(fx(trap.strength, 3), '0.500', 'deck path 9: rule 2 0.5 x 2 x (1 - 0.2 / 0.4) = 0.5');
  same(fx(M.MAX_SPEED * M.PERIOD, 2), '0.05', 'deck path 9: rule 3 0.05 m a step');
}

// ---------------------------------------------------------------- the potential field (potential_field, b08_potential.py)
group('the potential field (potential_field, b08_potential.py)');
{
  const ref = json('ref_potential.json');
  let rows = 0;
  let exactRows = 0;
  for (const c of ref.cases) {
    const gains = c.gains;
    for (const [x, y, U, Fx, Fy, d, nx, ny] of c.rows) {
      const p = [x, y];
      const f = M.forces(p, gains);
      const u = M.potential(p, gains);
      rows++;
      if (u === U && f.sum[0] === Fx && f.sum[1] === Fy) exactRows++;
      near(u, U, 1e-13, `U(${x}, ${y}) ${JSON.stringify(gains)}`);
      near(f.sum[0], Fx, 1e-13, `Fx(${x}, ${y}) ${JSON.stringify(gains)}`);
      near(f.sum[1], Fy, 1e-13, `Fy(${x}, ${y}) ${JSON.stringify(gains)}`);
      ok(f.d === d && f.n[0] === nx && f.n[1] === ny, `distance_to_wall(${x}, ${y})`);
    }
    for (const [line, roots] of Object.entries(c.stops_on_line)) {
      const mine = M.stopsOnLine(Number(line), gains);
      same(mine.length, roots.length, `stops on y = ${line} ${JSON.stringify(gains)}`);
      roots.forEach((r, i) => near(mine[i], r, 1e-12, `stop ${i} on y = ${line}`));
    }
  }
  ok(exactRows >= rows * 0.95, `potential rows equal bit for bit: ${exactRows} of ${rows}`);
  for (const row of ref.table_y1) {
    const f = M.forces([row.x, 1.0]);
    near(f.pull[0], row.attract, 1e-13, `table x ${row.x}: pull`);
    near(f.sum[0] - f.pull[0], row.push, 1e-12, `table x ${row.x}: push`);
    near(f.sum[0], row.sum, 1e-13, `table x ${row.x}: sum`);
  }
  const [xs] = M.stopsOnLine(1.0);
  near(xs, ref.stop.x, 1e-12, 'stop x');
  same(fx(xs, 3), '1.702', 'deck path 44: stop at x 1.702');
  same(fx(M.GOAL[0] - xs, 3), '1.298', 'deck path 44: pull 1.298');
  near(M.potential([xs, 1.0]), ref.stop.U, 1e-13, 'stop U');
  same(fx(M.potential([xs, 1.0]), 5), '0.90745', 'deck path 41: U 0.90745');
  const pushAt = (d) => 0.02 * (1 / d - 1 / 0.4) / (d * d);
  same(fx(pushAt(0.198), 2), '1.30', 'deck path 42: d 0.198 push about 1.30');
  same(fx(pushAt(0.05), 6), '140.000000', 'deck path 42: d 0.05 push 140');
  near(pushAt(0.198), ref.deck.d_0_198, 1e-13, 'deck value d 0.198');
  // b08_potential.py: roll 6000 steps of 0.01 s from the start
  const roll = M.rollDownhill(M.START);
  const end = roll[roll.length - 1];
  const b08 = text(join(OUT, 'b08_potential.txt'));
  same(fx(end[0], 3), '1.702', 'b08: x 1.702');
  same(fx(end[1], 3), '1.000', 'b08: y 1.0');
  ok(b08.includes(`to the goal ${fx(Math.hypot(M.GOAL[0] - end[0], M.GOAL[1] - end[1]), 3)} m`), 'b08: to the goal');
  ok(b08.includes(`to the wall ${fx(M.distanceToWall(end).d, 3)} m`), 'b08: to the wall');
  ok(b08.includes(`at that spot ${fx(Math.hypot(...M.negativeGradient(end)), 6)}`), 'b08: downhill strength');
  const ring = Array.from({ length: 8 }, (_, k) => {
    const a = (2 * Math.PI * k) / 8;
    return M.potential([end[0] + 0.01 * Math.cos(a), end[1] + 0.01 * Math.sin(a)]);
  });
  ok(b08.includes(`at the spot ${fx(M.potential(end), 5)}, lowest on the 1 cm ring ${fx(Math.min(...ring), 5)}`), 'b08: heights');
  ok(ring.every((v) => v > M.potential(end)), 'b08: all eight ring points higher');
}

// ---------------------------------------------------------------- grid search (grid_search, b05, b07)
group('grid search (grid_search, b05, b07)');
{
  const map = json('search_map.json');
  const ref = json('ref_search.json');
  const [w, h] = map.shape;
  const passable = M.unpackBits(map.passable, w * h);
  const blocked = M.unpackBits(map.blocked, w * h);
  same(passable.reduce((a, b) => a + b, 0), map.stats.passable_cells, 'passable cells 22186');
  same(blocked.reduce((a, b) => a + b, 0), map.stats.blocked_cells, 'blocked cells');
  same(w * h - map.stats.blocked_cells, map.stats.free_cells, 'free cells 26928');
  for (const [key, sc] of Object.entries(map.scenes)) {
    same(JSON.stringify(M.pointToCell(sc.start_xy)), JSON.stringify(sc.start), `${key}: start cell`);
    same(JSON.stringify(M.pointToCell(sc.goal_xy)), JSON.stringify(sc.goal), `${key}: goal cell`);
  }
  for (const run of ref.runs) {
    const sc = map.scenes[run.scene];
    const name = `${run.scene} ${run.method} ${run.heuristic ?? ''} ${run.weight}`;
    const g = new M.GridSearch(passable, map.shape, sc.start, sc.goal, {
      method: run.method,
      heuristic: run.heuristic ?? 'octile',
      weight: run.weight,
    }).run();
    same(g.order.length, run.expanded, `${name}: expanded`);
    same(g.pops, run.pops, `${name}: pops`);
    same(g.path.length - 1, run.steps, `${name}: steps`);
    same(JSON.stringify(g.path), JSON.stringify(run.path), `${name}: path`);
    same(M.pathLength(g.path), run.length_m, `${name}: length`);
    same(JSON.stringify(g.order.slice(0, 60)), JSON.stringify(run.first), `${name}: first 60 expanded`);
    same(JSON.stringify(g.order.slice(-10)), JSON.stringify(run.last), `${name}: last 10 expanded`);
    same(fnv1a(g.order), run.order_fnv1a, `${name}: expansion order`);
  }
  for (const [key, sc] of Object.entries(ref.scenes)) {
    const r = sc.remaining;
    const g = new M.GridSearch(passable, map.shape, sc.goal, null, { method: 'Dijkstra' }).run();
    const reach = [];
    for (let c = 0; c < w * h; c++) if (Number.isFinite(g.cost[c])) reach.push(c);
    same(reach.length, r.reachable, `${key}: reachable`);
    same(g.order.length, r.expanded, `${key}: expanded to the end`);
    same(fnv1a(g.order), r.order_fnv1a, `${key}: order to the end`);
    same(g.cost[sc.start[0] * h + sc.start[1]], r.start_value, `${key}: remaining at the start`);
    same(Math.max(...reach.map((c) => g.cost[c])), r.max_value, `${key}: largest remaining`);
    same(fnv1a(reach.map((c) => u32(g.cost[c] * 1e6))), r.sum_fnv1a, `${key}: every remaining value`);
    for (const [hname, over] of Object.entries(r.overestimate)) {
      const heur = M.HEURISTICS[hname];
      const flagged = [];
      let largest = -Infinity;
      for (const c of reach) {
        const cell = [Math.floor(c / h), c % h];
        const est = heur(cell, sc.goal);
        if (est > g.cost[c] + 1e-9) flagged.push(c);
        largest = Math.max(largest, est - g.cost[c]);
      }
      same(flagged.length, over.count, `${key}: ${hname} overestimates`);
      near(largest * M.RESOLUTION, over.largest_m, 1e-12, `${key}: ${hname} largest overestimate`);
      same(fnv1a(flagged), over.cells_fnv1a, `${key}: ${hname} overestimated cells`);
    }
  }
  // the English rewrite's printed tables, and the decks (path pages 31, 33, 34)
  const find = (scene, method, heuristic, weight) =>
    ref.runs.find((r) => r.scene === scene && r.method === method && (r.heuristic ?? null) === heuristic && r.weight === weight);
  const b05 = text(join(OUT, 'b05_grid_search.txt'));
  for (const [m, hh, wt, label] of [
    ['BFS', null, 1, 'BFS'],
    ['Dijkstra', null, 1, 'Dijkstra'],
    ['A*', 'octile', 1, 'A* (octile'],
    ['A*', 'manhattan', 1, 'A* (Manhattan'],
    ['A*', 'octile', 2, 'Weighted A*'],
  ]) {
    const r = find('b05', m, hh, wt);
    const line = b05.split('\n').find((l) => l.includes(label));
    ok(line && line.includes(`${fx(r.length_m, 3)} m`) && line.includes(` ${r.steps} `) && line.includes(` ${r.expanded} `), `b05 printed: ${label}`);
  }
  const b07 = text(join(OUT, 'b07_heuristic.txt'));
  const r07 = ref.scenes.b07.remaining;
  ok(b07.includes(`of ${r07.reachable} reachable cells, ${r07.overestimate.manhattan.count} are estimated`), 'b07 printed: Manhattan 21243 of 22176');
  ok(b07.includes(`(largest overestimate ${fx(r07.overestimate.manhattan.largest_m, 3)} m)`), 'b07 printed: 2.900 m');
  ok(b07.includes(`Shortest path length: ${r07.shortest_m} m`), 'b07 printed: 11.81 m');
  same(fx(r07.overestimate.manhattan.largest_m, 3), '2.900', 'deck path 33: largest 2.900 m');
  same(r07.overestimate.octile.count, 0, 'deck path 33: octile never overestimates');
  for (const [hh, wt, len, exp] of [['octile', 1, '11.810', 8347], ['manhattan', 1, '12.338', 231], ['octile', 2, '12.379', 440]]) {
    const r = find('b07', 'A*', hh, wt);
    same(fx(r.length_m, 3), len, `deck path 34: b07 A* ${hh} x ${wt} length`);
    same(r.expanded, exp, `deck path 34: b07 A* ${hh} x ${wt} expanded`);
  }
  // the deck's b05 table (path page 31) ran on a map with one more free cell: the A* rows agree, BFS and Dijkstra by one
  same(find('b05', 'A*', 'octile', 1).expanded, 3786, 'deck path 31: A* octile 3786');
  same(find('b05', 'A*', 'manhattan', 1).expanded, 2649, 'deck path 31: A* Manhattan 2649');
  same(find('b05', 'A*', 'octile', 2).expanded, 1446, 'deck path 31: weighted A* 1446');
  same(find('b05', 'BFS', null, 1).expanded + 1, 20998, 'deck path 31: BFS 20998 (one free cell more)');
  same(find('b05', 'Dijkstra', null, 1).expanded + 1, 20994, 'deck path 31: Dijkstra 20994 (one free cell more)');
  // the deck's map has one free and one passable cell more (path pages 14, 31, 33)
  same(map.stats.free_cells + 1, 26929, 'deck path 14: 26929 free cells');
  same(map.stats.passable_cells + 1, 22187, 'deck path 14 and 31: 22187 passable cells');
  same(r07.reachable + 1, 22177, 'deck path 33: 22177 reachable cells');
  same(r07.overestimate.manhattan.count + 1, 21244, 'deck path 33: Manhattan overestimates 21244');
}

// ---------------------------------------------------------------- trapezoid (time_parameterization, b14, lab19a)
group('trapezoid (time_parameterization, b14, lab19a)');
{
  const ref = json('ref_trapezoid.json');
  for (const fig of [...ref.figure, ...ref.extra_gradient]) {
    const p = M.sampledProfile(fig.d, fig.v, fig.a);
    same(p.total, fig.total, `trapezoid ${fig.d} ${fig.v} ${fig.a}: total`);
    for (const [i, sv] of fig.s_samples) near(p.s[i], sv, 1e-14, `trapezoid ${fig.d}: s[${i}]`);
    for (const [i, vv] of fig.v_samples) near(p.v[i], vv, 1e-10, `trapezoid ${fig.d}: v[${i}]`);
    near(p.vTop, fig.v_max_num, 1e-10, `trapezoid ${fig.d}: top speed (np.gradient)`);
    near(p.aTop, fig.a_absmax_num, 1e-6, `trapezoid ${fig.d}: largest acceleration (np.gradient twice)`);
    same(fnv1a(Array.from(p.s, (x) => u32(x * 1e9))), fig.s_fnv1a, `trapezoid ${fig.d}: all 2001 distances`);
  }
  const b14 = text(join(OUT, 'b14_trapezoid.txt'));
  for (const fig of ref.figure) {
    const p = M.sampledProfile(fig.d, 1.0, 2.0);
    ok(
      b14.includes(`Distance ${fig.d.toFixed(1)} rad: ${fx(p.total, 3)} s, top speed ${fx(p.vTop, 3)} rad/s, largest acceleration ${fx(p.aTop, 2)} rad/s²`),
      `b14 printed: distance ${fig.d}`,
    );
  }
  same(ref.printed_b14.length, 2, 'b14 lines');
  for (const g of ref.grid) {
    const p = M.trapezoidalProfile(g.d, g.v, g.a);
    near(p.total, g.total, 1e-15, `grid ${g.d} ${g.v} ${g.a}: total`);
    const ts = M.linspace(-0.1, g.total + 0.1, 9);
    g.samples.forEach(([t, x], i) => {
      same(ts[i], t, `grid ${g.d} ${g.v} ${g.a}: t[${i}]`);
      near(p.distanceAt(t), x, 1e-14, `grid ${g.d} ${g.v} ${g.a}: s(${t})`);
    });
  }
  const lab = text(join(OUT, 'lab19a_trapezoid.txt')).trim().split('\n');
  ref.lab19a.forEach((r, i) => {
    const p = M.trapezoidalProfile(2.0, r.v, r.a);
    same(p.total, r.total, `lab19a (${r.v}, ${r.a}): total`);
    const accel = (r.v * r.v) / r.a;
    ok(lab[i].includes(`${fx(p.total, 3)} s (${accel <= 2.0 ? 'trapezoid' : 'triangle'}, ${fx(Math.min(accel, 2.0), 2)} rad`), `lab19a printed line ${i + 1}`);
  });
  // the deck's formulas and table (path pages 63, 64)
  const formula = (d, v, a) => (d >= (v * v) / a ? d / v + v / a : 2 * Math.sqrt(d / a));
  for (const g of ref.grid) near(formula(g.d, g.v, g.a), g.total, 1e-12, `deck path 63: formula ${g.d} ${g.v} ${g.a}`);
  same(fx(formula(2.0, 1, 2), 3), '2.500', 'deck path 63: 2.0 rad 2.5 s');
  same(fx(formula(0.3, 1, 2), 3), '0.775', 'deck path 63: 0.3 rad 0.775 s');
  same(fx(Math.sqrt(2 * 0.3), 3), '0.775', 'deck path 63: top speed sqrt(0.6)');
  same(fx(M.sampledProfile(0.3, 1, 2).vTop, 3), '0.774', 'deck path 64: the code measures 0.774');
}

// ---------------------------------------------------------------- timing (stop_and_go_trajectory, lab19b)
group('timing (stop_and_go_trajectory, lab19b)');
{
  const ref = json('ref_timing.json');
  const rt = json('timing.json');
  same(JSON.stringify(rt.runs), JSON.stringify({ patched: ref.patched, class: ref.class }), 'timing.json carries ref_timing runs');
  const deck = { 0: [35, '6.623', '21.086'], 10: [10, '5.105', '8.959'], 50: [4, '4.953', '6.453'], 200: [4, '4.953', '6.453'] };
  for (const [runName, file] of [['patched', 'lab19b_shortcut.patched.txt'], ['class', 'lab19b_shortcut.txt']]) {
    const printed = text(join(OUT, file));
    for (const [n, a] of Object.entries(ref[runName].attempts)) {
      const traj = M.stopAndGoTrajectory(a.waypoints, M.V_MAX, M.A_MAX, a.segment_lengths);
      same(traj.total, a.total, `${runName} ${n}: total`);
      a.segment_times.forEach((t, k) => same(traj.segments[k].total, t, `${runName} ${n}: segment ${k} time`));
      a.starts.forEach((t, k) => same(traj.starts[k], t, `${runName} ${n}: start ${k}`));
      const own = M.stopAndGoTrajectory(a.waypoints, M.V_MAX, M.A_MAX);
      own.segments.forEach((sg, k) => near(sg.length, a.segment_lengths[k], 1e-15, `${runName} ${n}: segment ${k} length`));
      near(M.pairwiseSum(own.segments.map((sg) => sg.length)), a.length, 1e-14, `${runName} ${n}: path length`);
      for (const [t, q1, q2] of a.poses) {
        const q = traj.pose(t);
        near(q[0], q1, 1e-12, `${runName} ${n}: pose(${t}) q1`);
        near(q[1], q2, 1e-12, `${runName} ${n}: pose(${t}) q2`);
      }
      const line = `${String(n).padStart(3)} shortcut attempts: ${String(a.vertices).padStart(2)} vertices, length ${fx(a.length, 3)} rad, time taken ${fx(traj.total, 3)} s`;
      same(line, a.printed, `${runName} ${n}: printed line`);
      ok(printed.includes(line), `${runName} ${n}: English rewrite output`);
      if (runName === 'patched') {
        same(a.vertices, deck[n][0], `deck path2 101 / book: ${n} attempts vertices`);
        same(fx(a.length, 3), deck[n][1], `deck: ${n} attempts length`);
        same(fx(traj.total, 3), deck[n][2], `deck: ${n} attempts time`);
      }
    }
  }
  const bits = M.unpackBits(rt.cspace.bits, rt.cspace.size[0] * rt.cspace.size[1]);
  same(bits.reduce((x, y) => x + y, 0), rt.cspace.colliding, 'joint-space map: colliding poses');
  // path2 page 109: bend speed limits with a_max 2
  same(fx(M.bendSpeedLimit(1), 2), '1.41', 'deck path2 109: r 1 -> 1.41');
  same(fx(M.bendSpeedLimit(0.5), 2), '1.00', 'deck path2 109: r 0.5 -> 1.00');
  same(fx(M.bendSpeedLimit(0.1), 2), '0.45', 'deck path2 109: r 0.1 -> 0.45');
  // path2 page 95: start times [0, 2, 3, 6], t = 2.5 lies in the second segment
  same(M.searchsortedRight([0, 2, 3, 6], 2.5) - 1, 1, 'deck path2 95: t 2.5 in segment 1');
}

// ---------------------------------------------------------------- the lab copy (what came from it)
group('the lab copy (what came from it)');
{
  const lab = json('labcopy.json');
  same(lab.zip.sha256, 'd44c769eb2ae0c8d77c04286a1345a19765cd6c8fa076a7bb2c73127060845a2', 'lab zip sha256 (plan.json)');
  same(lab.html.sha256, '5e746ccdf57f221044d6bce710b6ffc79294dc95925777f82bd7b48487998f82', 'lab html sha256 (plan.json)');
  const value = (entry, name) => Number(lab.taken.find((t) => t.entry.endsWith(entry)).numbers.find((n) => n.name === name).value);
  same(value('b14_trapezoid.py.json', 'v최대'), M.V_MAX, 'lab copy b14: v_max default');
  same(value('b14_trapezoid.py.json', 'a최대'), M.A_MAX, 'lab copy b14: a_max default');
  const run = (key) => lab.runs[key].stdout.replace(/\r\n/g, '\n');
  const b01 = M.ruleSummary(M.runRules());
  ok(run('b01_trapped').includes(`${fx(b01.toGoal, 3)}m`) && run('b01_trapped').includes(`${fx(b01.closest, 3)}m`), 'lab copy b01 run');
  const roll = M.rollDownhill(M.START);
  ok(run('b08_potential').includes(`[${fx(roll[roll.length - 1][0], 3)} 1.   ]`), 'lab copy b08 run');
  ok(run('b14_trapezoid').includes(`${fx(M.sampledProfile(0.3, 1, 2).vTop, 3)}rad/s`), 'lab copy b14 run');
  ok(run('b05_grid_search').includes(' 3786 ') && run('b05_grid_search').includes(' 20997 '), 'lab copy b05 run');
  ok(run('b07_heuristic').includes('21243') && run('b07_heuristic').includes('2.900m'), 'lab copy b07 run');
  // the other defaults the exercises share with the lab copy's parameter lists (the class names are data here)
  const values = (entry, name) =>
    lab.taken
      .find((t) => t.entry.endsWith(entry))
      .numbers.filter((n) => n.name === name)
      .map((n) => n.value.split(',').map(Number));
  same(JSON.stringify(values('디귿장면.py.json', '시작,목표')), JSON.stringify([M.START, M.GOAL]), 'lab copy scene: start and goal');
  same(JSON.stringify([...values('디귿장면.py.json', '벽들'), ...values('디귿장면.py.json', '9줄'), ...values('디귿장면.py.json', '10줄')]), JSON.stringify(M.WALLS), 'lab copy scene: walls');
  same(values('디귿장면.py.json', '감지_범위')[0][0], M.SENSING_RANGE, 'lab copy scene: sensing range');
  same(values('디귿장면.py.json', '주기')[0][0], M.PERIOD, 'lab copy scene: period');
  same(values('디귿장면.py.json', '이득')[0][0], M.GAIN, 'lab copy scene: gain');
  same(values('b01_trapped.py.json', '규칙_달리기(걸음_수=)')[0][0], M.runRules().length - 1, 'lab copy b01: 600 steps');
  same(values('퍼텐셜.py.json', '당김')[0][0], M.ATTRACTIVE_GAIN, 'lab copy potential: k');
  same(values('퍼텐셜.py.json', '밂')[0][0], M.REPULSIVE_GAIN, 'lab copy potential: eta');
  same(values('퍼텐셜.py.json', '밂_범위')[0][0], M.REPULSIVE_RANGE, 'lab copy potential: d0');
  same(JSON.stringify(values('b14_trapezoid.py.json', 'for 거리, 색 in')), JSON.stringify([[2.0], [0.3]]), 'lab copy b14: distances 2.0 and 0.3');
  same(values('b14_trapezoid.py.json', 't')[1][0], M.sampledProfile(2.0, 1, 2).t.length, 'lab copy b14: 2001 samples');
  const map = json('search_map.json');
  for (const [entry, scene] of [['b05_grid_search.py.json', 'b05'], ['b07_heuristic.py.json', 'b07']]) {
    const [start, goal] = values(entry, '시작,목표');
    same(JSON.stringify([start, goal]), JSON.stringify([map.scenes[scene].start_xy, map.scenes[scene].goal_xy]), `lab copy ${scene}: start and goal`);
  }
}

// ---------------------------------------------------------------- python-style number format
group('python-style number format');
same(fx(0.125, 2), '0.12', 'pyFixed tie to even');
same(fx(0.375, 2), '0.38', 'pyFixed tie to even (up)');
same(fx(2.5, 0), '2', 'pyFixed 2.5 -> 2');
same(fx(-0.0, 3), '-0.000', 'pyFixed -0.0');
same(fx(1.0005, 3), '1.000', 'pyFixed 1.0005 (below the tie in binary)');

// ---------------------------------------------------------------- numbers in the steps (places.json)
group('numbers in the steps (places.json)');
{
  const steps = Object.fromEntries(JSON.parse(readFileSync(join(HERE, 'places.json'), 'utf8')).widgets.map((p) => [p.key, p.steps.join('\n')]));
  const says = (key, str) => ok(steps[key].includes(str), `${key} steps say ${str}`);
  // rule: other starts reach the goal; the stop moves with the sensing range, not with the gain; rule 2 off goes through
  const rule = (o) => M.ruleSummary(M.runRules(o));
  for (const start of [[0, 2.3], [2.5, 0]]) {
    const r = rule({ start });
    ok(r.toGoal < 0.05 && r.insideWallSteps === 0, `rule from (${start}): reaches the goal outside the walls`);
  }
  for (const [range, x, d] of [[0.6, '1.600', '0.300'], [0.2, '1.800', '0.100']]) {
    const r = rule({ range });
    ok(fx(r.end[0], 3) === x && fx(r.closest, 3) === d, `rule sensing ${range}: stops at x ${x}, ${d} m from the wall`);
  }
  for (const gain of [1.0, 3.0]) {
    const r = rule({ gain });
    ok(fx(r.end[0], 3) === '1.700' && fx(r.closest, 3) === '0.200', `rule gain ${gain}: the same stop`);
  }
  const off = rule({ rule2: false });
  ok(off.toGoal < 0.05 && off.insideWallSteps > 0, 'rule 2 off: through the wall to the goal');
  says('rule', '0.3m, 0.1m');
  // forces: the stop on other lines and gains, the push at d 0.05, the rolls
  const first = (c, g) => M.stopsOnLine(c, g).filter((x) => Math.abs(x - M.GOAL[0]) > 1e-9)[0];
  for (const c of [0.8, 1.2]) same(fx(first(c), 3), '1.702', `forces: stop on y = ${c}`);
  const g0 = { k: M.ATTRACTIVE_GAIN, eta: M.REPULSIVE_GAIN, d0: M.REPULSIVE_RANGE };
  same(fx(first(1.0, { ...g0, k: 2 }), 3), '1.734', 'forces: k 2 moves the stop to 1.734');
  same(fx(first(1.0, { ...g0, eta: 0.05 }), 3), '1.656', 'forces: eta 0.05 moves the stop to 1.656');
  says('forces', '1.734');
  says('forces', '1.656');
  let kept = 0;
  for (const k of [0.2, 1.0, 3]) for (const eta of [0.005, 0.02, 0.1]) for (const d0 of [0.1, 0.4, 0.8]) if (first(1.0, { k, eta, d0 }) < 1.9) kept++;
  same(kept, 27, 'forces: a stop in front of the wall at both ends of every slider');
  same(fx(M.forces([1.85, 1.0]).pushSize, 0), '140', 'forces: push 140 at x 1.85');
  for (const start of [[0, 2.3], [0.5, 0]]) {
    const e = M.rollDownhill(start).at(-1);
    ok(Math.hypot(M.GOAL[0] - e[0], M.GOAL[1] - e[1]) < 0.01, `forces: the roll from (${start}) reaches the goal`);
  }
  // search: weighted A* stays within w times the shortest path (b07)
  const s = json('ref_search.json');
  for (const r of s.runs.filter((x) => x.scene === 'b07' && x.method === 'A*' && x.weight > 1)) {
    ok(r.length_m / 11.81 <= r.weight, `search b07 ${r.heuristic} w ${r.weight}: length within w times 11.81 m`);
  }
  // trapezoid: v 1 and a 2 turn the trapezoid into a triangle below 0.5 rad
  ok(M.trapezoidalProfile(0.45, 1, 2).triangle && !M.trapezoidalProfile(0.5, 1, 2).triangle, 'trapezoid: the shape changes at 0.5 rad');
  same(fx(Math.sqrt(0.6), 4), '0.7746', 'trapezoid: sqrt(0.6)');
  // timing: the shrink from 0 to 200 attempts, and the class run's vertex counts
  const t = json('ref_timing.json');
  const [a0, a200] = [t.patched.attempts['0'], t.patched.attempts['200']];
  const total = (a) => M.stopAndGoTrajectory(a.waypoints, M.V_MAX, M.A_MAX, a.segment_lengths).total;
  same(fx((1 - a200.length / a0.length) * 100, 1), '25.2', 'timing: length 25.2% shorter');
  same(fx((1 - total(a200) / total(a0)) * 100, 1), '69.4', 'timing: time 69.4% shorter');
  says('timing', '25.2%');
  says('timing', '69.4%');
  same(`${t.class.attempts['0'].vertices} ${t.class.attempts['200'].vertices}`, '40 5', 'timing: the class run goes from 40 to 5 vertices');
  says('timing', '40개에서 5개로');
}

// ---------------------------------------------------------------- places.json and the modules
group('places.json and the modules');
{
  const places = JSON.parse(readFileSync(join(HERE, 'places.json'), 'utf8'));
  const keys = ['forces', 'search', 'trapezoid', 'timing', 'rule'];
  same(JSON.stringify(places.widgets.map((p) => p.key).sort()), JSON.stringify([...keys].sort()), 'places: one per exercise');
  const style = (str, what) => {
    ok(!/[–—]/.test(str), `${what}: no en or em dash`);
    ok(!/!/.test(str), `${what}: no exclamation mark`);
    ok(!/아니라/.test(str), `${what}: no "아니라"`);
    ok(!/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(str), `${what}: no emoji`);
  };
  for (const p of places.widgets) {
    ok(p.steps.length >= 3, `${p.key}: at least three steps`);
    same(p.html, renderPlace(p), `${p.key}: html is the rendering of its fields`);
    ok(p.html.includes(`data-widget="${p.key}"`) && p.html.includes('class="widget ch13w"'), `${p.key}: place markup`);
    style([p.title, p.sub, p.fallback, ...p.steps].join('\n'), `${p.key} text`);
  }
  for (const f of readdirSync(HERE).filter((n) => n.endsWith('.js') && n !== 'test_widgets.js')) {
    const src = readFileSync(join(HERE, f), 'utf8');
    ok(!/\beval\s*\(|new\s+Function\s*\(/.test(src), `${f}: no eval or new Function`);
    for (const m of src.matchAll(/^import .* from '([^']+)'/gm)) ok(m[1].startsWith('./'), `${f}: imports only its neighbours (${m[1]})`);
    const korean = [...src.matchAll(/'[^'\n]*[가-힣][^'\n]*'|`[^`]*[가-힣][^`]*`/g)].map((m) => m[0]).join('\n');
    style(korean.replace(/!==?|!\w|!\(/g, ''), `${f} Korean strings`);
    if (keys.includes(f.replace('.js', ''))) ok(/export (async )?function mount\(/.test(src), `${f}: exports mount()`);
  }
}

groups.forEach(([name, start], i) => console.log(`${String((groups[i + 1]?.[1] ?? checks) - start).padStart(5)}  ${name}`));
console.log(`${checks} checks, ${failures} failed`);
if (failures) {
  console.log('SOME CHECKS FAILED');
  process.exit(1);
}
console.log('ALL CHECKS PASSED');
