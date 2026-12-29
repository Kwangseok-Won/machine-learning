"""The numbers of the lesson lidar-perception computed again, and its statements tried out (NumPy only, a few seconds).

    python check/lidar-perception.py       last line OK, or the values that differ

The longer runs stand in lidar-perception_runs.txt (written by lidar-perception_run.py, which needs MuJoCo).
"""
import contextlib
import io
import itertools
import re
import runpy
import subprocess
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parent.parent
CODE = KIT / "code" / "lidar-perception"
CLASS = KIT.parent / "robotics" / "en" / "09-robot-vision"
failed: list[str] = []
text = (KIT / "lessons" / "lidar-perception.md").read_text(encoding="utf-8")
runs = (KIT / "check" / "lidar-perception_runs.txt").read_text(encoding="utf-8")


def near(what: str, value, want, tolerance: float) -> None:
    value, want = np.atleast_1d(np.asarray(value, float)), np.atleast_1d(np.asarray(want, float))
    good = value.shape == want.shape and bool(np.all(np.abs(value - want) <= tolerance))
    print(f"{'ok ' if good else 'BAD'} {what}: {np.round(value, 4)} (written {want})")
    if not good:
        failed.append(what)


def holds(what: str, truth: bool, shown: str = "") -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}{': ' + shown if shown else ''}")
    if not truth:
        failed.append(what)


print("[the program and the class's scene]")
done = subprocess.run([sys.executable, str(CODE / "table_objects.py")], capture_output=True, text=True, encoding="utf-8", check=False)
printed = (CODE / "table_objects.txt").read_text(encoding="utf-8")
holds("table_objects.py prints table_objects.txt", done.returncode == 0 and done.stdout == printed, done.stderr[-200:])
scene, noise = ((CLASS / f"{n}.py").read_text(encoding="utf-8") for n in ("vision_scene", "b11_depth_noise"))
for words in ('"red": ([0.45, 0.12, 0.80], 0.035, \'type="cylinder" size="0.035 0.05"', '"green": ([0.55, -0.10, 0.78], 0.03, \'type="box" size="0.03 0.03 0.03"',
              '"blue": ([0.38, -0.06, 0.785], 0.035', '"yellow": ([0.62, 0.10, 0.81], 0.025, \'type="cylinder" size="0.025 0.06"',
              'pos="0.55 0 0.375" size="0.35 0.5 0.375"', "R_ROBOT_HEAD = Ry(40)", "HEAD_POS_ROBOT = np.array([0.0, 0.0, 0.45])"):
    holds(f"the class's scene has {words[:40]}", words in scene)
holds("the noise is that of b11", "rng.normal(0, 0.01 * depth**2)" in noise and "< 0.05" in noise)
counted = (CLASS / "outputs" / "b09_pointcloud.txt").read_text(encoding="utf-8")
holds("as many pixels nearer than 3 m as b09", "238080" in counted and "nearer than 3 m: 238080" in runs)
with contextlib.redirect_stdout(io.StringIO()):
    run = runpy.run_path(str(CODE / "table_objects.py"))
cloud, small, close, objects, label = (run[k] for k in ("cloud", "small", "near", "objects", "label"))

print("[voxels]")
near("the mean of 35.2, 35.4, 35.9", np.mean([35.2, 35.4, 35.9]), 35.5, 1e-9)
near("points before, after, cropped, above the plane", [len(cloud), len(small), len(close), len(objects)], [226233, 46788, 14066, 798], 0)
_, count = np.unique(np.floor(cloud / 0.01).astype(int), axis=0, return_counts=True)
near("points of the table per voxel", count[np.abs(small[:, 2]) < 0.015].mean(), 13, 0.5)
near("points of the floor per voxel", count[small[:, 2] < -0.6].mean(), 1, 0.1)
three = (3, 7, 5)
holds("the largest of (3, 7, 5) in any order is 7", {max(p) for p in itertools.permutations(three)} == {7})

print("[RANSAC]")
w = np.array([0.85, 0.5, 0.28, 0.2, 0.8])
near("w^3", w**3, [0.61, 0.125, 0.022, 0.008, 0.512], 0.005)
near("draws for 99%", np.ceil(np.log(0.01) / np.log(1 - w**3)), [5, 35, 208, 574, 7], 0)
rng = np.random.default_rng(1)
table = rng.random((100000, 35, 3)) < 0.5
near("35 draws at w = 0.5 hit three of the table (simulated)", table.all(axis=2).any(axis=1).mean(), 0.99, 0.002)
near("the paper's example: w = 0.5, four points, 90%", np.log(0.1) / np.log(15 / 16), 35.7, 0.05)
found = {(m[1], int(m[2])): (int(m[3]), int(m[4]), int(m[5]), int(m[6])) for m in re.finditer(r"(\w[\w ]*): w = [\d.]+, (\d+) draws: table found (\d+) of (\d+) \(formula (\d+)%\), the floor (\d+)", runs)}
near("not cropped, 20 draws: found, tries, formula", found["not cropped", 20][:3], [56, 200, 36], 0)
near("not cropped, 208 draws: found, tries, formula", found["not cropped", 208][:3], [95, 100, 99], 0)
near("cropped, 20 draws: found, tries", found["cropped", 20][:2], [200, 200], 0)
holds("what is missed is nearly always the floor", found["not cropped", 20][3] >= 0.97 * 144 and found["not cropped", 208][3] == 5)
tilts = [float(v) for v in re.search(r"best three points median ([\d.]+), .*? near points median ([\d.]+)", runs).groups()]
near("tilt of three points, then of least squares", tilts, [0.5, 0.1], 0.05)
normal = np.linalg.svd(close - close.mean(axis=0), full_matrices=False)[2][-1]
tilt = np.rad2deg(np.arccos(abs(normal[2])))
near("least squares with all points: degrees, and cm over 70 cm", [tilt, 70 * np.tan(np.deg2rad(tilt))], [2.3, 3], 0.2)
thin = [int(v) for v in re.search(r"slab of 0.5 cm: .*? left: median (\d+), from \d+ to (\d+); largest cluster: median \d+, up to (\d+)", runs).groups()]
near("a slab of 0.5 cm: low points left, median", thin[0], 265, 0)
holds("at worst more than 1,500 of them, in one cluster", thin[1] > 1500 and thin[2] > 1500)
holds("a plate of 1 cm lies inside the slab", 0.01 < 0.015)

print("[clusters]")
near("no table removed: one cluster", float(re.search(r"table still there, steps up to 3 cm: (\d+)", runs)[1]), 1, 0)
coarse = [int(v) for v in re.search(r"5 cm voxels: (\d+) points above the plane, largest cluster with steps up to 3 cm (\d+), up to 8 cm (\d+)", runs).groups()]
near("5 cm voxels: points, largest cluster at 3 and 8 cm", coarse, [37, 6, 13], 0)
rows = np.array([[float(v) for v in r.split()[:7]] for r in printed.split("true center\n")[1].splitlines()])
off = rows[:, 5:7] - rows[:, 1:3]
near("the means lie nearer the robot by (cm)", [off[:, 0].min(), off[:, 0].max()], [1.0, 1.5], 0.15)
near("largest error of a box's middle (cm)", np.linalg.norm(rows[:, 3:5] - rows[:, 5:7], axis=1).max(), 0.5, 0.05)
holds("200 noises", "four clusters 200 times" in runs and "largest 1.0 cm" in runs)
thin = next(line for line in runs.splitlines() if "slab of 0.5 cm" in line)
holds("a slab of 0.5 cm", "median 265" in thin and "low points 13 times" in thin and len(re.findall(r"\(\['", thin)) == 18)
cup = objects[label == np.flatnonzero(np.bincount(label) == 253)[0]].mean(axis=0)
near("the cup's mean", cup, [0.435, 0.116, 0.072], 0.0006)
p = run["R_ROBOT_CAMERA"].T @ (cup - run["CAMERA"])
near("in the camera's optical frame", p, [-0.116, 0.010, 0.576], 0.0006)
pixel = 415.7 * p[:2] / p[2] + [319.5, 239.5]
near("its pixel", pixel, [236, 246], 0.6)
b18 = (CLASS / "outputs" / "b18_detector.txt").read_text(encoding="utf-8")
print("    b18:", " / ".join(line.strip() for line in b18.splitlines() if "cup" in line))
holds("inside the box of b18's cup", 208 < pixel[0] < 264 and 209 < pixel[1] < 294)

print("[lidar]")
near("VLP-16: points per second and per turn", [384 * 753.5, 384 * 753.5 / 10], [290000, 29000], 700)
step = 360 * 10 * 55.296e-6
near("degrees between shots at 10 turns a second", step, 0.2, 0.001)
beams = np.arange(-15, 16, 2)
for distance, gap, hit, across, total in ((10, 0.35, 5, 14, 70), (30, 1.05, 2, 5, 10), (50, 1.75, 1, 3, 3)):
    low, high = np.rad2deg(np.arctan([-0.8 / distance, 0.9 / distance]))
    n = np.sum((beams >= low) & (beams <= high))
    per = 0.5 / (distance * np.tan(np.deg2rad(step)))
    near(f"{distance} m: gap, lasers, points of one, points", [distance * np.tan(np.deg2rad(2)), n, np.floor(per + 0.5), n * per / total], [gap, hit, across, 1], 0.05)
a = np.deg2rad(30)
near("the car's box turned by 30 degrees", [4.5 * np.cos(a) + 1.8 * np.sin(a), 4.5 * np.sin(a) + 1.8 * np.cos(a)], [4.8, 3.8], 0.05)
near("its area and the car's", [(4.5 * np.cos(a) + 1.8 * np.sin(a)) * (4.5 * np.sin(a) + 1.8 * np.cos(a)), 4.5 * 1.8], [18.3, 8.1], 0.05)
near("0.1 s: 15 m/s, 1 rad/s in degrees and at 5 m", [1.5, np.rad2deg(0.1), 5 * np.tan(0.1)], [1.5, 5.7, 0.5], 0.03)
near("the slope at 30 m", (30 - 10) * 0.1, 2, 1e-9)

print("[PointPillars, IoU, AP]")
near("cells", [70.4 / 0.16, 80 / 0.16, 70.4 / 0.16 * 80 / 0.16], [440, 500, 220000], 1e-6)


def iou(length: float, width: float, shift: float) -> float:
    both = (length - shift) * width
    return both / (2 * length * width - both)


near("IoU: car 0.5 and 1.0 m, person 0.3 m", [iou(4, 2, 0.5), iou(4, 2, 1.0), iou(0.6, 0.6, 0.3)], [0.78, 0.60, 0.33], 0.005)
hits, truths = np.array([1, 1, 0, 1, 0]), 4
precision, recall = np.cumsum(hits) / np.arange(1, 6), np.cumsum(hits) / truths
near("precision", precision, [1, 1, 0.67, 0.75, 0.60], 0.005)
near("recall", recall, [0.25, 0.5, 0.5, 0.75, 0.75], 1e-9)
best = np.maximum.accumulate(precision[::-1])[::-1]
near("AP as an area", np.sum(np.diff(np.r_[0, recall]) * best), 0.6875, 1e-9)
grid = np.linspace(0, 1, 101)
near("AP on COCO's 101 places", np.mean([max((q for q, r in zip(precision, recall, strict=True) if r >= g - 1e-12), default=0) for g in grid]), 0.69, 0.005)
near("COCO's thresholds", len(np.arange(0.5, 0.96, 0.05)), 10, 0)
holds("b18's weights say 32.8 in the class's page", "mAP 32.8" in (KIT.parent / "robotics" / "ch9" / "page" / "vision.html").read_text(encoding="utf-8"))

print("[tracking and fusion]")
guess, seen = np.array([9.0 + 10 * 0.1, 11.5 + 5 * 0.1]), np.array([11.2, 13.5])
cost = np.abs(guess[:, None] - seen)
near("the distances", cost.ravel(), [1.2, 3.5, 0.8, 1.5], 1e-9)
sums = {order: sum(cost[i, j] for i, j in enumerate(order)) for order in itertools.permutations(range(2))}
near("the two sums", [sums[0, 1], sums[1, 0]], [2.7, 4.3], 1e-9)
axes = np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0]])
q = axes @ [10, 1, 0.5]
near("(10, 1, 0.5) in the camera's frame", q, [-1, -0.5, 10], 1e-12)
near("the axes make a rotation", [np.linalg.det(axes), np.abs(axes @ axes.T - np.eye(3)).max()], [1, 0], 1e-12)
near("its pixel", 700 * q[:2] / q[2] + [640, 360], [570, 325], 1e-9)
near("1 degree, a person at 30 m, 50 ms at 20 m/s", [700 * np.tan(np.deg2rad(1)), 700 * 0.5 / 30, 20 * 0.05], [12, 12, 1], 0.35)

print("[figures]")
figure = (KIT / "figures" / "lidar-perception" / "lp-voxel.svg").read_text(encoding="utf-8")
dots = re.findall(r'<circle cx="([\d.]+)"', figure)
near("dots on the left and right of the voxel figure", [sum(float(x) < 340 for x in dots), sum(float(x) > 360 for x in dots)], [52, 13], 0)
figure = (KIT / "figures" / "lidar-perception" / "lp-ransac.svg").read_text(encoding="utf-8")
points = np.array([[float(v) for v in m] for m in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="3"', figure)])
lines = [np.array([float(v) for v in m]) for m in re.findall(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)"', figure)]
for (x1, y1, x2, y2), want in zip(lines, (6, 33), strict=True):
    d = np.abs((x2 - x1) * (points[:, 1] - y1) - (y2 - y1) * (points[:, 0] - x1)) / np.hypot(x2 - x1, y2 - y1)
    near("dots within 6 units of a candidate", np.sum(d <= 6), want, 0)
used = set(re.findall(r"figures/lidar-perception/([\w-]+\.svg)", text))
holds("every figure of the folder is used", used == {p.name for p in (KIT / "figures" / "lidar-perception").glob("*.svg")})

print("OK" if not failed else f"{len(failed)} differ: {failed}")
sys.exit(bool(failed))
