"""The numbers of the part motion-planning computed again, and its three programs run again (NumPy for the first program).

    python check/motion-planning.py            prints what was computed; last line OK, or the values that differ

What comes from the code of MoveIt 2, OMPL and the Panda example is read by eye (check/motion-planning.md, section 4); the
values that follow from it are computed here. The figures' numbers are read from the finished SVG files.
"""
import math
import random
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
CODE, FIGURES = HERE / "code" / "motion-planning", HERE / "figures" / "motion-planning"
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True
import allowed_collisions as acm  # noqa: E402
import narrow_gap  # noqa: E402
import rrt_connect as rc  # noqa: E402

failed: list[str] = []


def holds(what: str, truth: bool) -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}")
    if not truth:
        failed.append(what)


def near(what: str, value: float, want: float, tolerance: float) -> None:
    holds(f"{what}: {value:.4g}", abs(value - want) <= tolerance)


# ---- the programs print what the page shows
for name in ("rrt_connect", "narrow_gap", "allowed_collisions"):
    done = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8", check=True)
    holds(f"{name}.py prints {name}.txt", done.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"))

# A full extension is split strictly below 0.02 rad, even away from the origin.
for x in (0.0, 0.1, 0.4):
    rc.poses_checked = 0
    rc.grow([np.array([x, 0.0])], [None], np.array([x + 1.0, 0.0]))
    near(f"full step from {x}: include both endpoints", rc.poses_checked, 12, 0)
for distance, expected in ((0.011, 2), (0.199, 11), (0.2, 12), (0.201, 12)):
    rc.poses_checked = 0
    rc.free(np.zeros(2), np.array([distance, 0.0]))
    near(f"edge of length {distance}", rc.poses_checked, expected, 0)

# Seed 0: ten intervals missed the collision on this edge.
a = np.array([1.0867526017107194, 2.0246562906886494])
b = np.array([0.984746932984518, 1.8526247716355395])
for intervals, collision in ((10, False), (11, True), (1000, True)):
    poses = a + np.linspace(0, 1, intervals + 1)[:, None] * (b - a)
    holds(f"counterexample at {intervals} intervals", rc.hits(poses) == collision)
holds("reject the edge in the planner", not rc.free(a, b, length=rc.STEP))

# Check path geometry and the reference path lengths and sample counts.
for seed in range(20):
    samples, trees, path = rc.rrt_connect(np.random.default_rng(seed))
    steps = np.linalg.norm(np.diff(path, axis=0), axis=1)
    ends = [tuple(np.degrees(path[0]).round(6)), tuple(np.degrees(path[-1]).round(6))]
    good = ends == [(-20.0, 40.0), (85.0, 30.0)] and steps.max() <= rc.STEP + 1e-9 and all(rc.free(a, b) for a, b in zip(path, path[1:], strict=False))
    if not good or seed == 0:
        holds(f"seed {seed}: from one pose to the other, steps of at most 0.2 rad, no collision", good)
    if seed == 0:
        near("seed 0: samples", samples, 82, 0)
        near("seed 0: length (rad)", steps.sum(), 4.53, 0.005)
        holds("seed 0: trees of 35 and 29 points", sorted(map(len, trees)) == [29, 35])
lengths, drawn = zip(*[(np.linalg.norm(np.diff(p, axis=0), axis=1).sum(), n) for n, _, p in (rc.rrt(np.random.default_rng(s)) for s in range(20))], strict=True)
near("RRT, 20 seeds: mean samples as on the page of period 18", float(np.mean(drawn)), 430, 0.5)
near("RRT, 20 seeds: mean length", float(np.mean(lengths)), 5.77, 0.005)
near("RRT, 20 seeds: shortest and longest", min(lengths) + max(lengths), 3.95 + 8.17, 0.01)

# ---- more seeds: the order of the two planners does not hang on the twenty
runs = [[plan(np.random.default_rng(100 + s)) for plan in (rc.rrt, rc.rrt_connect)] for s in range(200)]
many = [[n for n, _, _ in pair] for pair in runs]
holds("200 other seeds: RRT-Connect draws less than 60 percent of the samples of RRT", np.mean(many, axis=0)[1] < 0.6 * np.mean(many, axis=0)[0])
longer = np.mean([[np.linalg.norm(np.diff(p, axis=0), axis=1).sum() for _, _, p in pair] for pair in runs], axis=0)
near("200 other seeds: mean length of RRT (rad)", longer[0], 5.94, 0.005)
near("200 other seeds: mean length of RRT-Connect (rad)", longer[1], 5.39, 0.005)

# ---- the narrow passage: a gap that nobody can pass, and one that is passed
holds("a wall without a gap is never passed", not narrow_gap.free((4.0, 7.0), (6.0, 7.0), 0.0) and narrow_gap.free((4.0, 7.0), (6.0, 7.0), 0.1))
radius = math.sqrt((math.log(4000) / 4000) / (math.log(1000) / 1000))
near("RRT*: radius at 4,000 points over radius at 1,000 points, two joints", radius, 0.55, 0.005)

# ---- the interval of the edge check (joint ranges of panda.urdf)
panda = [5.9342, 3.6652, 5.9342, 3.2289, 5.9342, 3.9096, 5.9342]
near("Panda: sum of the joint ranges (rad)", sum(panda), 34.5, 0.05)
near("one percent of it (rad)", sum(panda) / 100, 0.345, 0.0005)
near("the same in degrees", math.degrees(sum(panda) / 100), 20, 0.25)
near("0.8 m from the joint (m)", 0.8 * 0.345, 0.28, 0.005)
lab = [340, 300, 300]
near("lab arm: one percent (degrees)", sum(lab) / 100, 9.4, 1e-9)
near("lab arm: one percent (rad)", math.radians(9.4), 0.16, 0.005)
holds("more than five times the 0.03 rad of the class", math.radians(9.4) / 0.03 > 5)

# ---- pairs
near("pairs of 11 links", 11 * 10 / 2, 55, 0)
near("pairs of 4 links", 4 * 3 / 2, 6, 0)
near("55 pairs less 10, 23 and 1", 55 - 10 - 23 - 1, 21, 0)
near("triangles: visual over collision", 134924 / 2364, 57, 0.1)
text = (FIGURES / "pairs.svg").read_text(encoding="utf-8")
letters = re.findall(r">([AND])</text>", text)
holds("figure pairs: 10 A, 23 N, 1 D and one of each in the key", [letters.count(k) for k in "AND"] == [11, 24, 2])
holds("figure rrt-connect: the numbers of seed 0", "표본 82개, 나무의 점 35개와 29개, 길 4.53rad" in (FIGURES / "rrt-connect.svg").read_text(encoding="utf-8"))

# ---- the lab arm: the forearm cannot reach the base, the wrist link can. A second way: a fine sweep of the elbow and the wrist
elbow_limit = math.radians(150)
end = math.hypot(0.30 + 0.25 * math.cos(elbow_limit), 0.25 * math.sin(elbow_limit))
near("forearm to the base at 150 degrees, surface to surface (m)", end - 0.04 - 0.018, 0.09, 0.005)
fore, wrist = [], []
for i in range(-150, 151, 2):
    for j in range(-150, 151, 2):
        p = acm.points([0.0, math.radians(i), math.radians(j)])
        fore.append(acm.to_segment(p[0], p[1], p[2]))
        wrist.append(acm.to_segment(p[0], p[2], p[3]))
near("the smallest distance of the forearm in the sweep (m)", min(fore) - 0.058, end - 0.058, 1e-6)
holds("the wrist link reaches the base in the sweep", min(wrist) < 0.056)
share = sum(w < 0.056 for w in wrist) / len(wrist)
near("share of the sweep where it does (the program: 0.77 percent)", 100 * share, 0.77, 0.25)

rng, both, only = random.Random(0), 0, 0
for _ in range(10_000):
    q = [rng.uniform(-limit, limit) for limit in acm.LIMITS]
    pairs, p = acm.touching(q), acm.points(q)
    if ("base", "wrist") in pairs:
        both += 1
        at_pillar = any(acm.to_segment(c, p[k], p[k + 1]) < 0.045 + r for c in ((0.40, 0.12), (0.12, 0.40), (0.42, -0.24)) for k, r in enumerate((0.02, 0.018, 0.016)))
        only += not at_pillar and ("upper", "wrist") not in pairs
near("10,000 poses: wrist link and base touch", both, 77, 0)
near("and nothing that the class's checker asks about touches", only, 22, 0)

print(f"{len(failed)} values differ: {failed}" if failed else "OK")
sys.exit(bool(failed))
