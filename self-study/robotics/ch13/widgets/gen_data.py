"""Export the data and the reference cases of the chapter-13 widgets from runs of the class code.

usage: <python with numpy, scipy and mujoco> -X utf8 gen_data.py --code <scratch copy of src/13-path-planning>
           --scratch <empty scratch folder> [--lab-zip <copy of the lab zip>] [--lab-html <copy of the lab page>]

--code is a copy of the course repository's src/13-path-planning at HEAD (git archive or git show into a scratch
folder; never the learner's working tree, never the course repository itself). The script copies it twice into
--scratch: 'class' as it is, and 'patched', where only the count line of the joint-space segment check
(arm_cspace.segment_in_collision) is changed so that the deck's numbers come out (en/13-path-planning/README.md).
Every run happens in a subprocess whose working folder is one of those copies, so whatever the class code writes
stays in scratch. The class modules keep their Korean names; this script names them only as string data
(CLASS_NAMES) and reads them through the English names of the English rewrite.

It writes next to itself, in data/:
  search_map.json   the map the search widget draws and searches (the passable array the class search() takes)
  timing.json       the RRT paths of lab19b_shortcut.py (both runs), the joint-space map for the timing widget
  ref_scene.json    the constants of the U-wall scene, the potential and the map, and float checks
  ref_rule.json     paths of the rule robot (b01_trapped.py and changed starts, gains and rules)
  ref_potential.json heights and forces of potential_field.py at many points and gains, the force table on y = 1,
                    the stop points; meant to be shared with the potential view of fig3d (one reference file)
  ref_search.json   expansions, paths and lengths of grid_search.search() for every setting the widget offers
  ref_trapezoid.json trapezoidal_profile() times and samples, and the b14_trapezoid.py numbers from np.gradient
  ref_timing.json   stop_and_go_trajectory() totals, start times and poses of the lab19b paths
  labcopy.json      what the widgets take from the class code lab copy (with sha256 of the files), when given
The widgets fetch only search_map.json and timing.json; the ref_*.json files are for test_widgets.js.
"""
import argparse
import base64
import hashlib
import importlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

# English module -> (class module, {English attribute: class attribute}). The Korean strings are the class code's
# own names (src/13-path-planning); the English names are those of self-study/robotics/en/13-path-planning.
CLASS_NAMES = {
    "u_wall_scene": ("디귿장면", {
        "START": "시작", "GOAL": "목표", "WALLS": "벽들", "SENSING_RANGE": "감지_범위", "PERIOD": "주기",
        "GAIN": "이득", "distance_to_wall": "벽까지", "decide": "판단", "run_rules": "규칙_달리기",
        "MAX_SPEED": "최대_속도", "limit_speed": "속도_제한", "move": "움직이기",
    }),
    "pointbot": ("점로봇", {"MAX_SPEED": "최대_속도", "limit_speed": "속도_제한", "move": "움직이기"}),
    "potential_field": ("퍼텐셜", {
        "potential": "퍼텐셜", "negative_gradient": "내리막", "GOAL": "목표", "ATTRACTIVE_GAIN": "당김",
        "REPULSIVE_GAIN": "밂", "REPULSIVE_RANGE": "밂_범위",
    }),
    "grid_search": ("격자탐색", {
        "search": "탐색", "octile": "옥타일", "manhattan": "맨해튼", "passable_neighbors": "갈_수_있는_이웃",
        "path_length": "경로_길이", "NEIGHBORS": "이웃들",
    }),
    "grid_tools": ("격자도구", {"RESOLUTION": "해상도", "MAP_ORIGIN": "지도_원점", "MAP_SIZE": "지도_크기"}),
    "map_prep": ("지도준비", {
        "ROBOT_RADIUS": "로봇_반지름", "blocked_cells": "막힌_칸", "inflate": "부풀리기", "point_to_cell": "칸",
        "cells_to_points": "점들",
    }),
    "time_parameterization": ("시간매기기", {
        "trapezoidal_profile": "사다리꼴", "stop_and_go_trajectory": "멈추며_가는_궤적",
    }),
    "arm_cspace": ("팔공간", {
        "Q_MIN": "하한", "Q_MAX": "상한", "segment_in_collision": "선분_충돌", "joint_space_map": "관절공간_지도",
        "clearance": "여유", "OBSTACLES": "장애물들", "LINK_RADIUS": "링크_반지름",
    }),
    "sampling_planners": ("표본계획", {"RRT": "RRT", "shortcut": "지름길", "path_length": "경로_길이"}),
    "two_link": ("두링크", {"UPPER_ARM": "위팔", "FOREARM": "아래팔"}),
}
# the method names search() takes, and the keyword names of two calls
METHOD = {"BFS": "BFS", "Dijkstra": "다익스트라", "A*": "A*"}
SHORTCUT_ATTEMPTS = "시도"
# the one line of arm_cspace.py that the patched copy changes (en/13-path-planning/README.md)
PATCH_FILE = "팔공간.py"
PATCH_OLD = "개수 = int(np.ceil(np.linalg.norm(q2 - q1) / 간격)) + 1"
PATCH_NEW = "개수 = int(np.ceil(np.linalg.norm(q2 - q1) / 간격 - 1e-9)) + 1"
# the same change in the names of the English rewrite, for the files that the page serves
PATCH_NOTE = ("arm_cspace.py: 'count = int(np.ceil(np.linalg.norm(q2 - q1) / resolution)) + 1' -> "
              "'count = int(np.ceil(np.linalg.norm(q2 - q1) / resolution - 1e-9)) + 1'")

# lab copy entries the widgets take (path inside the zip -> what for)
LAB_PARAMS = {
    "b14_trapezoid.py.json": "trapezoid: default sliders v_max 1.0, a_max 2.0 and the two distances 2.0 and 0.3",
    "퍼텐셜.py.json": "forces: default sliders k 1.0, eta 0.02, d0 0.4",
    "디귿장면.py.json": "rule: start, goal, walls, sensing range 0.4, period 0.1, gain 1.5",
    "b01_trapped.py.json": "rule: 600 steps (60 s)",
    "b05_grid_search.py.json": "search: start (6.0, 1.7), goal (3.7, 6.7), weight 2.0",
    "b07_heuristic.py.json": "search: start (9.0, 7.2), goal (1.5, 0.4), weight 2.0",
}
LAB_RUNS = ["b01_trapped.py.json", "b05_grid_search.py.json", "b07_heuristic.py.json", "b08_potential.py.json",
            "b14_trapezoid.py.json"]
LAB_ROOT = "강의코드실험실/"


class ModuleView:
    """Read and set a class module's attributes by their English names."""

    def __init__(self, module, names):
        object.__setattr__(self, "module", module)
        object.__setattr__(self, "names", names)

    def __getattr__(self, name):
        return getattr(self.module, self.names.get(name, name))

    def __setattr__(self, name, value):
        setattr(self.module, self.names.get(name, name), value)


def load_class_code(folder: Path):
    sys.path.insert(0, str(folder))
    views = {}
    for english, (korean, names) in CLASS_NAMES.items():
        views[english] = ModuleView(importlib.import_module(korean), names)
    return views


# ---------------------------------------------------------------------------------------------- helpers
def pack_bits(array) -> str:
    """Row-major bits of a boolean array, least significant bit first, as base64."""
    import numpy as np
    flat = np.asarray(array, dtype=bool).ravel(order="C")
    return base64.b64encode(np.packbits(flat, bitorder="little").tobytes()).decode("ascii")


def fnv1a(values) -> int:
    """32-bit FNV-1a over the little-endian bytes of unsigned 32-bit integers (test_widgets.js computes the same)."""
    h = 0x811C9DC5
    for v in values:
        for k in range(4):
            h ^= (int(v) >> (8 * k)) & 0xFF
            h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def floats(values):
    return [float(v) for v in values]


class Saved:
    """Set module attributes for one run and put them back afterwards."""

    def __init__(self, view, **values):
        self.view, self.values, self.old = view, values, {}

    def __enter__(self):
        for k, v in self.values.items():
            self.old[k] = getattr(self.view, k)
            setattr(self.view, k, v)

    def __exit__(self, *exc):
        for k, v in self.old.items():
            setattr(self.view, k, v)


# ---------------------------------------------------------------------------------------------- worker parts
def scene_part(views):
    import numpy as np
    u, pf, pb, gt, mp = views["u_wall_scene"], views["potential_field"], views["pointbot"], views["grid_tools"], views["map_prep"]
    rng = np.random.default_rng(7)
    vs = rng.uniform(-3, 3, size=(20000, 2))
    norm_vs_plain = int(sum(np.linalg.norm(v) != np.sqrt(v[0] * v[0] + v[1] * v[1]) for v in vs))
    xs = rng.uniform(0, 3, size=20000)
    pow_vs_square = int(sum(float(x) ** 2 != float(x) * float(x) for x in xs))
    np_pow_vs_square = int(sum(np.float64(x) ** 2 != np.float64(x) * np.float64(x) for x in xs))
    t = np.linspace(0, 2.5, 2001)
    linspace_plain = bool(np.all(t[:-1] == np.arange(2000) * (2.5 / 2000)) and t[-1] == 2.5)
    return {
        "u_wall_scene": {"START": floats(u.START), "GOAL": floats(u.GOAL), "WALLS": u.WALLS.tolist(),
                         "SENSING_RANGE": u.SENSING_RANGE, "PERIOD": u.PERIOD, "GAIN": u.GAIN},
        "pointbot": {"MAX_SPEED": pb.MAX_SPEED},
        "potential_field": {"ATTRACTIVE_GAIN": pf.ATTRACTIVE_GAIN, "REPULSIVE_GAIN": pf.REPULSIVE_GAIN,
                            "REPULSIVE_RANGE": pf.REPULSIVE_RANGE},
        "grid_tools": {"RESOLUTION": gt.RESOLUTION, "MAP_ORIGIN": floats(gt.MAP_ORIGIN), "MAP_SIZE": list(gt.MAP_SIZE)},
        "map_prep": {"ROBOT_RADIUS": mp.ROBOT_RADIUS},
        "float_checks": {
            "about": "How this numpy rounds compared with plain IEEE operations (JavaScript): mismatches out of 20000",
            "norm_of_2_vector_vs_sqrt_of_x2_plus_y2": norm_vs_plain,
            "python_float_pow2_vs_x_times_x": pow_vs_square,
            "numpy_float64_pow2_vs_x_times_x": np_pow_vs_square,
            "linspace_0_T_2001_is_i_times_T_over_2000_with_last_T": linspace_plain,
            "sqrt2_minus_1": 2**0.5 - 1, "sqrt2": 2**0.5,
        },
    }


def rule_summary(u, path):
    import numpy as np
    distances = [u.distance_to_wall(p)[0] for p in path]
    last = path[-100:]
    goal = np.asarray(u.GOAL)
    return {
        "end": floats(path[-1]), "to_goal": float(np.linalg.norm(goal - path[-1])),
        "closest": float(min(distances)), "range_last_10s": [float(np.ptp(last[:, 0])), float(np.ptp(last[:, 1]))],
        "inside_wall_steps": int(sum(d == 0.0 for d in distances)),
        "printed": [f"Position after 60 s {np.round(path[-1], 3)}, to the goal {np.linalg.norm(goal - path[-1]):.3f} m",
                    f"Closest to the wall {min(distances):.3f} m",
                    f"Range covered in the last 10 s: x {np.ptp(last[:, 0]):.3f} m, y {np.ptp(last[:, 1]):.3f} m"],
    }


def decide_with_switches(u, position, rule2=True, rule3=True):
    """u_wall_scene.decide with rules 2 and 3 switchable; with both on it must equal the class function bit for bit."""
    import numpy as np
    velocity = u.limit_speed(u.GAIN * (u.GOAL - position))
    distance, outward = u.distance_to_wall(position)
    if distance > u.SENSING_RANGE:
        return velocity
    strength = u.MAX_SPEED * 2 * (1 - distance / u.SENSING_RANGE)
    tangent = np.array([-outward[1], outward[0]])
    if np.dot(tangent, u.GOAL - position) < 0:
        tangent = -tangent
    result = velocity
    if rule2:
        result = result + strength * outward
    if rule3:
        result = result + strength * tangent
    return result


def rule_part(views):
    import numpy as np
    u = views["u_wall_scene"]
    runs = []

    def record(name, path, settings):
        runs.append({"name": name, "settings": settings, "path": [floats(p) for p in path], **rule_summary(u, path)})

    default = u.run_rules(600)
    record("b01_trapped", default, {})
    for name, start in [("start (0, 2.3)", [0.0, 2.3]), ("start (2.5, 0)", [2.5, 0.0]), ("start (0.5, 1.4)", [0.5, 1.4]),
                        ("start (1.5, 1.0)", [1.5, 1.0])]:
        with Saved(u, START=np.array(start)):
            record(name, u.run_rules(600), {"start": start})
    for name, values in [("gain 1.0", {"GAIN": 1.0}), ("gain 3.0", {"GAIN": 3.0}),
                         ("sensing range 0.6", {"SENSING_RANGE": 0.6}), ("sensing range 0.2", {"SENSING_RANGE": 0.2})]:
        with Saved(u, **values):
            record(name, u.run_rules(600), {k.lower(): v for k, v in values.items()})
    # the switch version agrees with the class decide() bit for bit on the default run and on a grid of points
    grid = [np.array([x, y]) for x in np.linspace(-0.3, 3.3, 37) for y in np.linspace(-0.2, 2.2, 25)]
    pts = list(default) + grid
    same = all(np.array_equal(u.decide(p), decide_with_switches(u, p)) for p in pts)
    if not same:
        raise SystemExit("gen_data.py: decide_with_switches differs from the class decide()")
    for name, r2, r3 in [("rule 3 off", True, False), ("rule 2 off", False, True), ("rules 2 and 3 off", False, False)]:
        position, path = u.START.copy(), [u.START.copy()]
        for _ in range(600):
            position = u.move(position, decide_with_switches(u, position, r2, r3), u.PERIOD)
            path.append(position)
        record(name, np.array(path), {"rule2": r2, "rule3": r3})
    # decide() at grid points, for a direct check of the JavaScript port
    probes = [[*floats(p), *floats(u.decide(p))] for p in grid[::7]]
    return {"runs": runs, "decide_probes": probes, "switch_port_checked_points": len(pts)}


def bisect_down(f, lo, hi):
    """The place where f goes from positive (at lo) to zero or negative (at hi), halved until lo and hi are
    neighbouring floats. models.js stopsOnLine() does the same steps, so both give the same float."""
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid in (lo, hi):
            break
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def potential_part(views):
    import numpy as np
    u, pf = views["u_wall_scene"], views["potential_field"]
    special = [[x, 1.0] for x in np.round(np.arange(1.50, 1.851, 0.05), 2)]
    special += [[1.702, 1.0], [1.85, 1.0], [1.95, 1.0], [1.9, 1.0], [1.85, 1.55], [1.85, 0.45], [0.95, 1.6],
                [2.05, 1.75], [0.0, 1.0], [3.0, 1.0], [1.0, 0.35], [1.5, 0.35], [2.2, 1.0], [1.95, 1.65]]
    grid = [[float(x), float(y)] for x in np.linspace(-0.2, 3.2, 18) for y in np.linspace(-0.2, 2.2, 13)]
    gain_sets = [(1.0, 0.02, 0.4), (2.0, 0.05, 0.6), (0.5, 0.01, 0.25), (1.0, 0.1, 0.8)]
    cases = []
    for k, eta, d0 in gain_sets:
        with Saved(pf, ATTRACTIVE_GAIN=k, REPULSIVE_GAIN=eta, REPULSIVE_RANGE=d0):
            rows = []
            for p in special + grid:
                q = np.array(p, dtype=float)
                d, n = u.distance_to_wall(q)
                f = pf.negative_gradient(q)
                rows.append([float(q[0]), float(q[1]), float(pf.potential(q)), float(f[0]), float(f[1]), float(d),
                             float(n[0]), float(n[1])])
            stops = {}
            for c in (1.0, 0.8, 0.6):
                fx = lambda x, c=c: float(pf.negative_gradient(np.array([x, c]))[0])  # noqa: E731
                xs = [-0.3 + i * 0.001 for i in range(3600)]
                vals = [fx(x) for x in xs]
                stops[str(c)] = [bisect_down(fx, xs[i], xs[i + 1]) for i in range(len(xs) - 1)
                                 if vals[i] > 0 and vals[i + 1] <= 0]
        cases.append({"gains": {"k": k, "eta": eta, "d0": d0}, "columns": ["x", "y", "U", "Fx", "Fy", "d", "nx", "ny"],
                      "rows": rows, "stops_on_line": stops})
    table = []
    for x in np.round(np.arange(1.50, 1.851, 0.05), 2):
        q = np.array([x, 1.0])
        f = pf.negative_gradient(q)
        attract = pf.ATTRACTIVE_GAIN * (pf.GOAL - q)
        table.append({"x": float(x), "d": float(u.distance_to_wall(q)[0]), "attract": float(attract[0]),
                      "push": float(f[0] - attract[0]), "sum": float(f[0])})
    xs = cases[0]["stops_on_line"]["1.0"][0]
    q = np.array([xs, 1.0])
    d = u.distance_to_wall(q)[0]
    bowl = 0.5 * pf.ATTRACTIVE_GAIN * float(np.sum((q - pf.GOAL) ** 2))
    return {
        "source": "potential_field.potential and negative_gradient, u_wall_scene.distance_to_wall (class code)",
        "cases": cases, "table_y1": table,
        "stop": {"x": xs, "y": 1.0, "d": float(d), "pull": float(pf.ATTRACTIVE_GAIN * (3.0 - xs)),
                 "U": float(pf.potential(q)), "bowl": bowl, "hill": float(pf.potential(q)) - bowl},
        "deck": {"d_0_198": 0.02 * (1 / 0.198 - 1 / 0.4) / 0.198**2, "d_0_05": 0.02 * (1 / 0.05 - 1 / 0.4) / 0.05**2},
    }


def search_part(views):
    import numpy as np
    gs, mp, gt = views["grid_search"], views["map_prep"], views["grid_tools"]
    blocked = mp.blocked_cells()
    passable = mp.inflate(blocked, mp.ROBOT_RADIUS)
    scenes = {
        "b05": {"start_xy": [6.0, 1.7], "goal_xy": [3.7, 6.7]},
        "b07": {"start_xy": [9.0, 7.2], "goal_xy": [1.5, 0.4]},
    }
    for s in scenes.values():
        s["start"], s["goal"] = list(mp.point_to_cell(tuple(s["start_xy"]))), list(mp.point_to_cell(tuple(s["goal_xy"])))
    module = gs.module
    real = module.heapq

    def run(start, goal, method, heuristic, weight):
        pops = []

        class Recorder:
            heappush = staticmethod(real.heappush)

            @staticmethod
            def heappop(heap):
                item = real.heappop(heap)
                pops.append(item[1])
                return item

        module.heapq = Recorder
        try:
            result = gs.search(passable, tuple(start), tuple(goal) if goal is not None else None, METHOD[method],
                               heuristic, weight)
        finally:
            module.heapq = real
        seen, order = set(), []
        for cell in pops:
            if cell not in seen:
                seen.add(cell)
                order.append(cell)
        return result, order, len(pops)

    width = int(passable.shape[1])
    index = lambda cell: int(cell[0]) * width + int(cell[1])  # noqa: E731
    runs = []
    settings = [("BFS", "octile", 1.0), ("Dijkstra", "octile", 1.0)]
    settings += [("A*", h, w) for h in ("octile", "manhattan") for w in (1.0, 1.5, 2.0, 3.0, 5.0)]
    for key, s in scenes.items():
        for method, hname, weight in settings:
            heuristic = gs.octile if hname == "octile" else gs.manhattan
            (path, expanded), order, pops = run(s["start"], s["goal"], method, heuristic, weight)
            if len(order) != int(expanded.sum()):
                raise SystemExit("gen_data.py: expansion order and expanded cells disagree")
            runs.append({
                "scene": key, "method": method, "heuristic": hname if method == "A*" else None, "weight": weight,
                "expanded": int(expanded.sum()), "pops": pops, "steps": len(path) - 1,
                "length_m": gs.path_length(path, gt.RESOLUTION), "path": [index(c) for c in path],
                "first": [index(c) for c in order[:60]], "last": [index(c) for c in order[-10:]],
                "order_fnv1a": fnv1a(index(c) for c in order),
            })
        # the true remaining distance from every cell (search to the end from the goal), as b07_heuristic.py does
        (remaining, expanded), order, pops = run(s["goal"], None, "Dijkstra", gs.octile, 1.0)
        reachable = np.isfinite(remaining)
        cells = np.argwhere(reachable)
        over = {}
        for hname in ("octile", "manhattan"):
            heuristic = gs.octile if hname == "octile" else gs.manhattan
            h = np.array([heuristic(tuple(c), tuple(s["goal"])) for c in cells])
            flags = h > remaining[reachable] + 1e-9
            over[hname] = {"count": int(flags.sum()), "largest_m": float((h - remaining[reachable]).max() * gt.RESOLUTION),
                           "cells_fnv1a": fnv1a(index(c) for c, f in zip(cells, flags, strict=True) if f)}
        s["remaining"] = {"reachable": int(reachable.sum()), "expanded": int(expanded.sum()),
                          "order_fnv1a": fnv1a(index(c) for c in order),
                          "start_value": float(remaining[tuple(s["start"])]),
                          "shortest_m": round(float(remaining[tuple(s["start"])] * gt.RESOLUTION), 3),
                          "max_value": float(remaining[reachable].max()), "overestimate": over,
                          "sum_fnv1a": fnv1a(round(float(v) * 1e6) & 0xFFFFFFFF for v in remaining[reachable])}
    stats = {"free_cells": int((~blocked).sum()), "passable_cells": int(passable.sum()),
             "blocked_cells": int(blocked.sum()), "shape": list(passable.shape)}
    return {
        "map": {"shape": list(passable.shape), "resolution": gt.RESOLUTION, "origin": floats(gt.MAP_ORIGIN),
                "robot_radius": views["map_prep"].ROBOT_RADIUS, "blocked": pack_bits(blocked),
                "passable": pack_bits(passable), "stats": stats},
        "scenes": scenes, "runs": runs,
        "neighbors": [[int(a), int(b), float(c)] for a, b, c in gs.NEIGHBORS],
    }


def np_gradient_metrics(tp, distance, v_max, a_max):
    import numpy as np
    total, distance_at = tp.trapezoidal_profile(distance, v_max, a_max)
    t = np.linspace(0, total, 2001)
    s = distance_at(t)
    v = np.gradient(s, t)
    a = np.gradient(v, t)
    idx = list(range(0, 2001, 100))
    return {"d": distance, "v": v_max, "a": a_max, "total": float(total), "s_samples": [[i, float(s[i])] for i in idx],
            "v_samples": [[i, float(v[i])] for i in idx], "v_max_num": float(v.max()),
            "a_absmax_num": float(np.abs(a).max()), "s_fnv1a": fnv1a(round(float(x) * 1e9) & 0xFFFFFFFF for x in s)}


def trapezoid_part(views):
    import numpy as np
    tp = views["time_parameterization"]
    figure = [np_gradient_metrics(tp, d, 1.0, 2.0) for d in (2.0, 0.3)]
    printed = [f"Distance {m['d']} rad: {m['total']:.3f} s, top speed {m['v_max_num']:.3f} rad/s, "
               f"largest acceleration {m['a_absmax_num']:.2f} rad/s²" for m in figure]
    lab19a = []
    for v, a in [(1, 2), (2, 2), (1, 8), (0.5, 2)]:
        total, _ = tp.trapezoidal_profile(2.0, v, a)
        accel = v * v / a
        lab19a.append({"v": v, "a": a, "total": float(total), "shape": "trapezoid" if accel <= 2.0 else "triangle",
                       "accel_distance": min(accel, 2.0)})
    grid = []
    for d in (0.1, 0.125, 0.25, 0.3, 0.5, 1.0, 2.0, 3.0):
        for v in (0.5, 1.0, 1.5, 2.0):
            for a in (1.0, 2.0, 4.0, 8.0):
                total, distance_at = tp.trapezoidal_profile(d, v, a)
                ts = np.linspace(-0.1, float(total) + 0.1, 9)
                grid.append({"d": d, "v": v, "a": a, "total": float(total),
                             "samples": [[float(t), float(x)] for t, x in zip(ts, distance_at(ts), strict=True)]})
    extra = [np_gradient_metrics(tp, d, v, a) for d, v, a in [(1.0, 1.5, 4.0), (0.125, 1.0, 8.0), (3.0, 0.5, 1.0)]]
    return {"figure": figure, "printed_b14": printed, "lab19a": lab19a, "grid": grid, "extra_gradient": extra}


def timing_part(views):
    import numpy as np
    sp, ac, tp = views["sampling_planners"], views["arm_cspace"], views["time_parameterization"]
    start, goal = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])
    raw = sp.RRT(start, goal, ac.segment_in_collision, ac.Q_MIN, ac.Q_MAX, np.random.default_rng(0))[0]
    attempts = {}
    for n in (0, 10, 50, 200):
        short = sp.shortcut(raw, ac.segment_in_collision, np.random.default_rng(1), **{SHORTCUT_ATTEMPTS: n})
        total, pose = tp.stop_and_go_trajectory(short, 1.0, 2.0)
        seg = [float(np.linalg.norm(b - a)) for a, b in pairwise(short)]
        times = [float(tp.trapezoidal_profile(np.linalg.norm(b - a), 1.0, 2.0)[0]) for a, b in pairwise(short)]
        starts = np.concatenate([[0], np.cumsum(times)])
        probe_t = list(np.linspace(-0.5, total + 0.5, 15)) + [float(x) for x in starts[:6]]
        attempts[str(n)] = {
            "waypoints": [floats(p) for p in short], "vertices": len(short), "length": sp.path_length(short),
            "total": float(total), "segment_lengths": seg, "segment_times": times, "starts": floats(starts),
            "poses": [[float(t), *floats(pose(t))] for t in probe_t],
            "printed": f"{n:3d} shortcut attempts: {len(short):2d} vertices, length {sp.path_length(short):.3f} rad, "
                       f"time taken {total:.3f} s",
        }
    return {"start": floats(start), "goal": floats(goal), "raw_vertices": len(raw), "attempts": attempts}


def cspace_part(views):
    ac = views["arm_cspace"]
    grid = ac.joint_space_map(2)
    return {"step_deg": 2, "size": list(grid.shape), "bits": pack_bits(grid), "colliding": int(grid.sum()),
            "q_min": floats(ac.Q_MIN), "q_max": floats(ac.Q_MAX)}


def worker(kind: str, folder: Path, out: Path) -> None:
    views = load_class_code(folder)
    if kind == "class":
        data = {"scene": scene_part(views), "rule": rule_part(views), "potential": potential_part(views), "search": search_part(views),
                "trapezoid": trapezoid_part(views), "timing": timing_part(views), "cspace": cspace_part(views)}
    else:
        data = {"timing": timing_part(views)}
    out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------------------------------------- main
def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lab_extract(zip_path: Path, html_path: Path | None) -> dict:
    z = zipfile.ZipFile(zip_path)
    taken = []
    for name, what in LAB_PARAMS.items():
        entry = LAB_ROOT + "api/params/13-path-planning/" + name
        params = json.loads(z.read(entry).decode("utf-8"))
        taken.append({"entry": entry, "what": what, "sha256": hashlib.sha256(z.read(entry)).hexdigest(),
                      "numbers": [{"name": n["이름"], "line": n["줄"], "value": n["값"], "context": n["문맥"].strip()}
                                  for n in params["숫자"]]})
    runs = {}
    for name in LAB_RUNS:
        entry = LAB_ROOT + "api/run/13-path-planning/" + name
        run = json.loads(z.read(entry).decode("utf-8"))
        runs[name.split(".")[0]] = {"entry": entry, "stdout": run["출력"], "exit_code": run["종료코드"],
                                    "where": run["방식"]}
    out = {"zip": {"file": zip_path.name, "bytes": zip_path.stat().st_size, "sha256": sha256(zip_path),
                   "entries": len(z.namelist())},
           "taken": taken, "runs": runs}
    if html_path:
        out["html"] = {"file": html_path.name, "bytes": html_path.stat().st_size, "sha256": sha256(html_path)}
    return out


def write(name: str, data) -> None:
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (DATA / name).write_text(text + "\n", encoding="utf-8", newline="\n")
    print(f"wrote data/{name}: {len(text.encode('utf-8')):,} bytes")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code")
    ap.add_argument("--scratch")
    ap.add_argument("--lab-zip")
    ap.add_argument("--lab-html")
    ap.add_argument("--worker")
    ap.add_argument("--folder")
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.worker:
        worker(args.worker, Path(args.folder), Path(args.out))
        return
    code, scratch = Path(args.code).resolve(), Path(args.scratch).resolve()
    if not (code / "격자탐색.py").is_file():
        sys.exit(f"gen_data.py: no chapter-13 class code in {code}")
    if "sesac/robotics" in code.as_posix().lower():
        sys.exit("gen_data.py: --code must be a scratch copy, not the course repository")
    scratch.mkdir(parents=True, exist_ok=True)
    copies = {}
    for kind in ("class", "patched"):
        dst = scratch / kind
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(code, dst)
        copies[kind] = dst
    target = copies["patched"] / PATCH_FILE
    text = target.read_text(encoding="utf-8")
    if text.count(PATCH_OLD) != 1:
        sys.exit("gen_data.py: the line to patch is not in the class code exactly once")
    target.write_text(text.replace(PATCH_OLD, PATCH_NEW), encoding="utf-8")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", MPLBACKEND="Agg")
    results = {}
    for kind, folder in copies.items():
        out = scratch / f"{kind}.json"
        subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--worker", kind,
                        "--folder", str(folder), "--out", str(out)], cwd=folder, env=env, check=True)
        results[kind] = json.loads(out.read_text(encoding="utf-8"))
    run_class, run_patched = results["class"], results["patched"]
    DATA.mkdir(exist_ok=True)
    made = {"code": "src/13-path-planning of the course repository at HEAD (scratch copy)",
            "patched": PATCH_NOTE, "by": "gen_data.py"}
    search = run_class["search"]
    write("search_map.json", {"made": made, **search["map"], "scenes": {k: {kk: vv for kk, vv in v.items() if kk != "remaining"}
                                                                   for k, v in search["scenes"].items()},
                              "neighbors": search["neighbors"]})
    write("timing.json", {"made": made, "v_max": 1.0, "a_max": 2.0,
                          "runs": {"patched": run_patched["timing"], "class": run_class["timing"]}, "cspace": run_class["cspace"]})
    write("ref_scene.json", {"made": made, **run_class["scene"]})
    write("ref_rule.json", {"made": made, **run_class["rule"]})
    write("ref_potential.json", {"made": made, **run_class["potential"]})
    write("ref_search.json", {"made": made, "scenes": search["scenes"], "runs": search["runs"], "stats": search["map"]["stats"]})
    write("ref_trapezoid.json", {"made": made, **run_class["trapezoid"]})
    write("ref_timing.json", {"made": made, "patched": run_patched["timing"], "class": run_class["timing"]})
    if args.lab_zip:
        write("labcopy.json", {"made": made, **lab_extract(Path(args.lab_zip), Path(args.lab_html) if args.lab_html else None)})
    print("OK")


if __name__ == "__main__":
    main()
