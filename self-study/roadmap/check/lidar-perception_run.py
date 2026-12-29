"""The longer runs behind the lesson lidar-perception, written to check/lidar-perception_runs.txt.

    <python with mujoco and numpy> check/lidar-perception_run.py       about a minute

It holds the rays of code/lidar-perception/table_objects.py against MuJoCo's own rays in the class's scene, counts how
often RANSAC finds the table with and without cropping, compares it with least squares, and repeats the program's steps
with other noise. NumPy alone does everything but the first part.
"""
import contextlib
import io
import runpy
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT.parent / "robotics" / "en" / "09-robot-vision"))
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    run = runpy.run_path(str(KIT / "code" / "lidar-perception" / "table_objects.py"))
np.seterr(all="ignore")
lines: list[str] = []


def say(line: str) -> None:
    print(line, flush=True)
    lines.append(line)


def plane_of_three(points: np.ndarray, distance: float, draws: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """RANSAC without the last least squares: (a point, the normal, which points are near)."""
    best = (None, None, np.zeros(len(points), bool))
    for _ in range(draws):
        a, b, c = points[rng.choice(len(points), 3, replace=False)]
        n = np.cross(b - a, c - a)
        n /= np.linalg.norm(n)
        near = np.abs((points - a) @ n) < distance
        if near.sum() > best[2].sum():
            best = (a, n, near)
    return best


def fit(points: np.ndarray) -> np.ndarray:
    return np.linalg.svd(points - points.mean(axis=0), full_matrices=False)[2][-1]


def tilt(normal: np.ndarray) -> float:
    return float(np.rad2deg(np.arccos(min(1.0, abs(normal[2])))))


# 1. the rays
import mujoco  # noqa: E402
from vision_scene import HEAD_FOVY, T_world_camera, make_K, scene_xml  # noqa: E402

model = mujoco.MjModel.from_xml_string(scene_xml())
data = mujoco.MjData(model)
mujoco.mj_forward(model, data)
T, K = T_world_camera(data, "head"), make_K(HEAD_FOVY)
depth = run["ray_depth"](run["rays"]).reshape(480, 640)
say(f"pixels nearer than 3 m: {np.sum(depth < 3)}; depth at (320, 240), (40, 420), (560, 330): {depth[240, 320]:.4f} {depth[420, 40]:.4f} {depth[330, 560]:.4f}")
geom, gaps = np.zeros(1, np.int32), []
for v in range(0, 480, 6):
    for u in range(0, 640, 6):
        d = T[:3, :3] @ np.array([(u - K[0, 2]) / K[0, 0], (v - K[1, 2]) / K[1, 1], 1.0])
        t = mujoco.mj_ray(model, data, T[:3, 3], d / np.linalg.norm(d), None, 1, -1, geom) / np.linalg.norm(d)
        if 0 < t < 3:
            gaps.append(abs(t - depth[v, u]))
say(f"mj_ray of MuJoCo {mujoco.__version__}: {len(gaps)} rays, largest difference {max(gaps):.6f} m")

# 2. finding the table
small, near = run["small"], run["near"]
for name, points, draws, tries in (("cropped", near, 1, 200), ("cropped", near, 5, 200), ("cropped", near, 20, 200), ("not cropped", small, 20, 200), ("not cropped", small, 208, 100)):
    w = np.mean(np.abs(points[:, 2]) < 0.015)
    found = floor = 0
    for seed in range(tries):
        a, n, _ = plane_of_three(points, 0.015, draws, np.random.default_rng(seed))
        good = tilt(n) < 8 and abs(a[2]) < 0.03
        found += good
        floor += not good and a[2] < -0.6 and tilt(n) < 8
    say(f"{name}: w = {w:.3f}, {draws} draws: table found {found} of {tries} (formula {1 - (1 - w**3)**draws:.0%}), the floor {floor}")
raw, refit = [], []
for seed in range(200):
    _, n, close = plane_of_three(near, 0.015, 20, np.random.default_rng(seed))
    raw.append(tilt(n))
    refit.append(tilt(fit(near[close])))
say(f"tilt of the plane, 200 runs of 20 draws: best three points median {np.median(raw):.2f}, largest {max(raw):.2f} deg; least squares with its near points median {np.median(refit):.2f}, largest {max(refit):.2f} deg")
say(f"least squares with all {len(near)} points: {tilt(fit(near)):.2f} deg")

everything = np.bincount(run["cluster"](near, 0.03))
say(f"clusters of the {len(near)} points with the table still there, steps up to 3 cm: {len(everything)}")
coarse = run["voxel_downsample"](run["cloud"], 0.05)
coarse = coarse[(np.hypot(coarse[:, 0], coarse[:, 1]) < 0.9) & (coarse[:, 2] > 0.015)]
say(f"5 cm voxels: {len(coarse)} points above the plane, largest cluster with steps up to 3 cm {np.bincount(run['cluster'](coarse, 0.03)).max()}, up to 8 cm {np.bincount(run['cluster'](coarse, 0.08)).max()}")

# 3. the same steps with other noise
source = (KIT / "code" / "lidar-perception" / "table_objects.py").read_text(encoding="utf-8")
four, worst = 0, []
for seed in range(200):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(source.replace("default_rng(0)", f"default_rng({seed})"), "table_objects.py", "exec"), {"__name__": "x"})  # noqa: S102
    rows = [r.split() for r in out.getvalue().split("true center\n")[1].splitlines()]
    four += sorted(r[-1] for r in rows) == ["blue", "green", "red", "yellow"]
    worst.append(max(np.hypot(float(r[3]) - float(r[5]), float(r[4]) - float(r[6])) for r in rows))
say(f"200 noises: the four objects as four clusters {four} times; largest error of a box's middle: median {np.median(worst):.1f}, largest {max(worst):.1f} cm; above 1 cm {np.sum(np.array(worst) > 1.0)} times")
thin = source.replace("distance=0.015", "distance=0.005").replace("@ normal > 0.015", "@ normal > 0.005")
left, largest, joined = [], [], []
for seed in range(100):
    with contextlib.redirect_stdout(io.StringIO()):
        names: dict = {"__name__": "x"}
        exec(compile(thin.replace("default_rng(0)", f"default_rng({seed})"), "thin.py", "exec"), names)  # noqa: S102
    rest = names["objects"]
    left.append(int(np.sum(rest[:, 2] < 0.015)))
    label = names["cluster"](rest, 0.03)
    largest.append(int(np.bincount(label).max()))
    big = rest[label == np.bincount(label).argmax()]
    joined.append([k for k, (x, y) in names["CENTERS"].items() if np.any((np.hypot(big[:, 0] - x, big[:, 1] - y) < 0.03) & (big[:, 2] > 0.03))])
say(f"100 noises with a slab of 0.5 cm: points lower than 1.5 cm left: median {np.median(left):.0f}, from {min(left)} to {max(left)}; largest cluster: median {np.median(largest):.0f}, up to {max(largest)}; more than 1000 low points {np.sum(np.array(left) > 1000)} times; an object joined with table points or another object: {sorted((k, int(n)) for k, n in zip(joined, largest, strict=True) if n > 320)}")
target = KIT / "check" / "lidar-perception_runs.txt"
target.write_text("\n".join(lines) + "\n", encoding="utf-8")
