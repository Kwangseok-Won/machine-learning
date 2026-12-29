"""The numbers of the lesson camera-geometry computed again, and its formulas by a second way (NumPy only, a few seconds).

    python check/camera-geometry.py       last line OK, or the values that differ

What OpenCV 5.1.0 answers stands in camera-geometry_runs.txt (written by camera-geometry_run.py) and is compared here.
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "code" / "camera-geometry"
OUTPUTS = HERE.parent.parent / "robotics" / "en" / "09-robot-vision" / "outputs"
FIGURES = HERE.parent / "figures" / "camera-geometry"
failed: list[str] = []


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


def pixel(M: np.ndarray, p) -> np.ndarray:
    a = M @ np.asarray(p, float)
    return a[:2] / a[2]


runs = (HERE / "camera-geometry_runs.txt").read_text(encoding="utf-8")
K = np.array([[500.0, 0, 320], [0, 500, 240], [0, 0, 1]])

print("[homography]")
r1, r2, t = np.array([0.8, 0, -0.6]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
H = K @ np.c_[r1, r2, t]
near("H", H.ravel(), [208, 0, 320, -144, 500, 240, -0.6, 0, 1], 1e-9)
near("turned by", np.degrees(np.arctan2(0.6, 0.8)), 37, 0.2)
near("H times (0.1, 0.1, 1)", H @ [0.1, 0.1, 1], [340.8, 275.6, 0.94], 1e-9)
corners = {"A": (-0.1, -0.1), "B": (0.1, -0.1), "C": (0.1, 0.1), "D": (-0.1, 0.1)}
R = np.c_[r1, r2, np.cross(r1, r2)]
picture = (FIGURES / "homography.svg").read_text(encoding="utf-8")
for name, (x, y) in corners.items():
    uv = pixel(H, (x, y, 1))
    near(f"{name} by H and by the full projection", uv, pixel(K, R @ [x, y, 0] + t), 1e-9)
    holds(f"{name} in the figure", f"{name} ({uv[0]:.1f}, {uv[1]:.1f})" in picture, f"{uv.round(1)}")
near("near and far edge", [pixel(H, (0.1, 0.1, 1))[1] - pixel(H, (0.1, -0.1, 1))[1], pixel(H, (-0.1, 0.1, 1))[1] - pixel(H, (-0.1, -0.1, 1))[1]], [106, 94], 0.5)

print("[code]")
for name in ("table_from_pixels", "zhang_tilt"):
    run = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8", check=False)
    holds(f"{name}.py prints {name}.txt", run.returncode == 0 and run.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"), run.stderr[-200:])
beads = re.findall(r"in the image \(\s*([\d.]+),\s*([\d.]+)\)", (OUTPUTS / "b03_K_check.txt").read_text(encoding="utf-8"))
source = (CODE / "table_from_pixels.py").read_text(encoding="utf-8")
holds("the pixels are those of b03", all(f"{u}, {v}" in source for u, v in beads), f"{beads}")
holds("the cup's pixel is that of b13", "(u= 235.9, v= 250.0)" in (OUTPUTS / "b13_contours.txt").read_text(encoding="utf-8") and "(235.9, 250.0)" in source)
printed = (CODE / "table_from_pixels.txt").read_text(encoding="utf-8")
bead = [float(v) for v in re.search(r"bead 1 .*?\[\s*([\d.-]+)\s+([\d.-]+)\]", printed).groups()]
cup = [float(v) for v in re.search(r"red cup .*?\[\s*([\d.-]+)\s+([\d.-]+)\]", printed).groups()]
near("bead 1 is off by (mm)", 1000 * np.hypot(bead[0] - 0.5, bead[1]), 0.45, 0.05)
near("the cup is off by (cm)", 100 * np.hypot(cup[0] - 0.45, cup[1] - 0.12), 5.0, 0.1)
holds("the wrong place lies on the camera's side ray, behind the cup", abs(cup[1] / cup[0] - 0.12 / 0.45) < 0.002 and cup[0] > 0.45)
found = [float(v) for v in re.search(r"findHomography: (.+)", runs).group(1).split()]
near("cv2.findHomography", found, [float(v) for v in re.findall(r"-?\d+\.?\d*", printed.split("H =")[1].split("bead")[0])], 0.02)
# the same H from the class camera: K, and the camera's pose over the robot
f, c, s = 240 / np.tan(np.pi / 6), np.cos(np.radians(40)), np.sin(np.radians(40))
Kc = np.array([[f, 0, 319.5], [0, f, 239.5], [0, 0, 1]])
R_rc = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]])
plane = np.c_[R_rc.T[:, 0], R_rc.T[:, 1], R_rc.T @ (np.array([0, 0, 0.01]) - [0, 0, 0.45])]
H2 = Kc @ plane
near("bead 1 by K and the camera's pose", pixel(np.linalg.inv(H2), (319.5, 249.1, 1)), [0.5, 0], 0.001)
near("the cup by K and the camera's pose", pixel(np.linalg.inv(H2), (235.9, 250.0, 1)), cup, 0.002)

print("[zhang]")
figure = (FIGURES / "zhang-lengths.svg").read_text(encoding="utf-8")
for guess, first, a, second, b in ((400, (1, 0, -0.6), 1.166, (0, 1.25, 0), 1.25), (500, (0.8, 0, -0.6), 1, (0, 1, 0), 1), (600, (0.667, 0, -0.6), 0.897, (0, 0.833, 0), 0.833)):
    back = np.linalg.inv(np.array([[guess, 0, 320], [0, guess, 240], [0, 0, 1]])) @ H
    near(f"f = {guess}: first column", back[:, 0], first, 5e-4)
    near(f"f = {guess}: second column", back[:, 1], second, 5e-4)
    near(f"f = {guess}: lengths", np.linalg.norm(back[:, :2], axis=0), (a, b), 5e-4)
    near(f"f = {guess}: right angle for every f", back[:, 0] @ back[:, 1], 0, 1e-12)
    bars = [float(w) / 200 for w in re.findall(r'<rect x="110" y="\d+" width="([\d.]+)" height="18"', figure)]
    near(f"f = {guess}: bars of the figure", bars[2 * (guess // 100 - 4):][:2], (a, b), 0.001)
near("f from equal lengths", np.sqrt((500**2 - 400**2) / 0.36), 500, 1e-9)

table = (CODE / "zhang_tilt.txt").read_text(encoding="utf-8")
holds("2 degrees: 110.5 px and 9 without an answer; 30 degrees: 1.0 px", "2  |    110.5 px       |   9 of 200" in table and "30  |      1.0 px" in table)


def conditions(rotations) -> int:
    """Rank of Zhang's conditions on (B11, B22, B13, B23, B33) without skew."""
    rows = []
    for Q in rotations:
        a, b = (K / 500 @ Q)[:, 0], (K / 500 @ Q)[:, 1]
        pair = lambda p, q: np.array([p[0] * q[0], p[1] * q[1], p[0] * q[2] + p[2] * q[0], p[1] * q[2] + p[2] * q[1], p[2] * q[2]])
        rows += [pair(a, b), pair(a, a) - pair(b, b)]
    return int(np.linalg.matrix_rank(np.array(rows), tol=1e-9))


def turn(axis, degrees: float) -> np.ndarray:
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    S, a = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]), np.radians(degrees)
    return np.eye(3) + np.sin(a) * S + (1 - np.cos(a)) * S @ S


A, B = turn((1, 0.3, 0), 30), turn((-0.2, 1, 0), 35)
near("conditions: one picture 2, the same tilt again 2, turned in its plane 2, another tilt 4 (four numbers)",
     [conditions([A]), conditions([A, A]), conditions([A, A @ turn((0, 0, 1), 50)]), conditions([A, B])], [2, 2, 2, 4], 0)

print("[extrinsics]")
R_rc, place = np.diag([1.0, -1, -1]), np.array([0.3, 0, 0.5])
near("marker in the robot's frame", R_rc @ [0.05, -0.025, 0.5] + place, [0.35, 0.025, 0], 1e-12)
R_cr, t_cr = R_rc.T, -R_rc.T @ place
near("t of the other direction", t_cr, [-0.3, 0, 0.5], 1e-12)
near("the camera's place from it", -R_cr.T @ t_cr, place, 1e-12)
near("the marker's pixel", pixel(K, R_cr @ [0.35, 0.025, 0] + t_cr), [370, 215], 1e-9)
holds("cv2.projectPoints wants the same direction", "(0.35, 0.025, 0): 370.0 215.0" in runs)
holds("cv2.solvePnP gives the marker seen from the camera", "0.050 -0.025 0.500" in runs)
near("the question: the camera is above the marker", -np.diag([1, -1, -1]).T @ [0.1, 0, 0.4], [-0.1, 0, 0.4], 1e-12)

print("[camera_info]")
f0, k1, k2 = 514.7, -0.28, 0.08


def straight(xd: np.ndarray) -> np.ndarray:
    """Undo the distortion: the ideal point that is seen at xd."""
    x = xd.copy()
    for _ in range(200):
        r2 = (x**2).sum(axis=1, keepdims=True)
        x = xd / (1 + k1 * r2 + k2 * r2**2)
    return x


side = np.linspace(0, 1, 9)
edge = lambda px, py: straight((np.stack(np.broadcast_arrays(px, py), axis=1) - [319.5, 239.5]) / f0)
left, right = edge(0.0, side * 479)[:, 0].max(), edge(639.0, side * 479)[:, 0].min()
top, bottom = edge(side * 639, 0.0)[:, 1].max(), edge(side * 639, 479.0)[:, 1].min()
fx, fy = 639 / (right - left), 479 / (bottom - top)
near("p: fx, fy from the largest rectangle without empty corners", [fx, fy], [453.3, 481.6], 0.1)
holds("cv2.getOptimalNewCameraMatrix", "fx 453.29 fy 481.58 cx 319.50 cy 239.50" in runs)
near("0.3 m at 1 m in the rectified picture", 453.29 * 0.3 + 319.5, 455.5, 0.05)
near("read with k", (453.29 * 0.3) / f0, 0.264, 5e-4)
near("the error (cm)", 100 * (0.3 - 453.29 * 0.3 / f0), 3.6, 0.05)
near("f and cx of the picture twice as large", [2 * f, (319.5 + 0.5) * 2 - 0.5], [831.4, (1280 - 1) / 2], 0.05)
near("a frame axis forward becomes up", np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]]) @ [0, 0, 1], [1, 0, 0], 1e-12)
near("back-projection in the figure", [(370 - 320) / 500, (215 - 240) / 500], [0.1, -0.05], 1e-12)

print("\n" + ("DIFFERENT: " + "; ".join(failed) if failed else "OK"))
sys.exit(bool(failed))
