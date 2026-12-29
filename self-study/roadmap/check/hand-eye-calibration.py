"""The numbers of the lesson hand-eye-calibration computed again, and its statements tried out (NumPy only, a few seconds).

    python check/hand-eye-calibration.py       last line OK, or the values that differ

What OpenCV 5.1.0 answers stands in hand-eye-calibration_runs.txt (written by hand-eye-calibration_run.py). Every transform is
written as on the page: T_a_b is b seen from a, X = T_hand_camera, A = T_world_hand,j^-1 T_world_hand,i, B = T_camera_marker,j T_camera_marker,i^-1.
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "code" / "hand-eye-calibration"
CLASS = HERE.parent.parent / "robotics" / "en" / "09-robot-vision"
sys.path.insert(0, str(CODE))
import pose_sets as p  # noqa: E402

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


inv = np.linalg.inv
runs = (HERE / "hand-eye-calibration_runs.txt").read_text(encoding="utf-8")

print("[printed text]")
for name in ("pose_sets", "check_result"):
    run = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8", check=False)
    holds(f"{name}.py prints {name}.txt", run.returncode == 0 and run.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"), run.stderr[-200:])
source = (CLASS / "b17_hand_eye.py").read_text(encoding="utf-8")
holds("the mounting is that of b17", "transform(Rz(90) @ Rx(-15), [0.05, 0.0, -0.02])" in source and "yaw_deg=10" in source and "[0.7, -0.3, 0.751]" in source)
sets, checks = ((CODE / f"{n}.txt").read_text(encoding="utf-8") for n in ("pose_sets", "check_result"))
rows = [float(v) for v in re.findall(r"([\d.]+) mm", sets)]
near("5, 10, 20, 30, 45 degrees; 3, 5, 10, 20 poses (mm)", rows[:9], [10.7, 4.8, 2.4, 1.5, 1.2, 4.3, 2.6, 1.6, 1.1], 1e-9)
holds("twice the range halves the error, twice the poses do less", rows[1] / rows[2] > 1.9 and rows[7] / rows[8] < 1.5, f"{rows[1] / rows[2]:.2f} and {rows[7] / rows[8]:.2f}")
holds("the bad sets are metres and tens of metres off", 1000 < rows[9] < 10000 < rows[10] < 100000, f"{rows[9:]}")
gaps = [float(v) for v in re.search(r"gap: +(.+) deg", checks).group(1).split()]
holds("only pose 4 sticks out", max(g for i, g in enumerate(gaps) if i != 4) == 0.5 and gaps[4] == 2.3, f"{gaps}")

print("[exact measurements]")
rng = np.random.default_rng(3)


def exact(count: int, tilt: float, place=None) -> tuple[np.ndarray, np.ndarray]:
    hands, markers = [], []
    for _ in range(count):
        a, b, c = rng.uniform(-tilt, tilt, 3)
        turn = p.rotation([1, 0, 0], a) @ p.rotation([0, 1, 0], b) @ p.rotation([0, 0, 1], c)
        T = p.transform(turn, [0, 0, 0]) @ p.transform(p.DOWN, place or [*rng.uniform(-0.04, 0.04, 2), rng.uniform(0.25, 0.4)])
        hands.append(p.T_world_marker @ T @ inv(p.X_TRUE))
        markers.append(inv(T))
    return np.array(hands), np.array(markers)


hands, markers = exact(6, 30)
near("hand camera: the solver finds X", p.hand_eye(hands, markers), p.X_TRUE, 1e-9)
A, B = inv(hands[1]) @ hands[0], markers[1] @ inv(markers[0])
near("A X = X B", A @ p.X_TRUE, p.X_TRUE @ B, 1e-12)
near("both turn by the same angle", np.trace(A[:3, :3]), np.trace(B[:3, :3]), 1e-12)
T_robot_camera, T_hand_marker = p.transform(p.rotation([0, 1, 0], 150), [0.6, 0.2, 0.8]), p.transform(p.rotation([1, 0, 0], 20), [0.01, 0.02, 0.05])
robot_hands = np.array([T_robot_camera @ M @ inv(T_hand_marker) for M in markers])
near("fixed camera: T_hand_robot X T_camera_marker stays the same", inv(robot_hands[0]) @ T_robot_camera @ markers[0], inv(robot_hands[4]) @ T_robot_camera @ markers[4], 1e-12)
near("fixed camera: the inverse goes in, T_robot_camera comes out", p.hand_eye(inv(robot_hands), markers), T_robot_camera, 1e-9)
holds("with the hand's pose as it is, the answer is more than 1 m off", np.linalg.norm(p.hand_eye(robot_hands, markers)[:3, 3] - T_robot_camera[:3, 3]) > 1)
R = p.rotation([0, 0, 1], 90) - np.eye(3)
near("(R_A - I) t for a turn of 90 degrees about z", R @ [2.0, 3.0, 5.0], [-2 - 3, 2 - 3, 0], 1e-12)
M = np.vstack([p.rotation(axis, 40) - np.eye(3) for axis in ([0, 0, 1], [1, 0, 0])])
near("rank of the translation equations: one axis, two axes, no turn", [np.linalg.matrix_rank(M[:3]), np.linalg.matrix_rank(M), np.linalg.matrix_rank(np.zeros((3, 3)))], [2, 3, 0], 0)

print("[ANDREFF and the distance]")


def linear(hands: np.ndarray, markers: np.ndarray) -> int:
    """Rank of the 12 columns (9 of R, 3 of t) of the one linear system."""
    rows = []
    for i in range(len(hands)):
        for j in range(i + 1, len(hands)):
            A, B = inv(hands[j]) @ hands[i], markers[j] @ inv(markers[i])
            rows.append(np.block([[np.eye(9) - np.kron(A[:3, :3], B[:3, :3]), np.zeros((9, 3))], [np.kron(np.eye(3), B[:3, 3][None]), np.eye(3) - A[:3, :3]]]))
    return int(np.linalg.matrix_rank(np.vstack(rows), tol=1e-7))


orbit = exact(6, 30, [0, 0, 0.35])
near("independent equations: marker always at one place in the picture, and with changing distance", [linear(*orbit), linear(hands, markers)], [11, 12], 0)
A = inv(orbit[0][1]) @ orbit[0][0]
marker_in_hand = (p.X_TRUE @ orbit[1][0])[:3, 3]
near("R = 0 and t = the marker's place in the hand fit too", (np.eye(3) - A[:3, :3]) @ marker_in_hand, A[:3, 3], 1e-12)
near("that answer is off by the distance (m)", np.linalg.norm(marker_in_hand - p.X_TRUE[:3, 3]), 0.35, 1e-12)

print("[OpenCV]")
table = {line.split("|")[0].strip(): [c.strip() for c in line.split("|")[1:]] for line in runs.split("\n") if " deg " in line or "poses" in line or "axis" in line or "shift only" in line}
near("30 degrees: TSAI, PARK, HORAUD, DANIILIDIS (mm)", [float(table["30 deg"][k].split()[1]) for k in (0, 1, 2, 4)], [1.7] * 4, 1e-9)
near("PARK at 5 and 45 degrees; ANDREFF at 30", [float(table["5 deg"][1].split()[1]), float(table["45 deg"][1].split()[1]), float(table["30 deg"][3].split()[1])], [10.5, 1.0, 4.0], 1e-9)
holds("TSAI gives the identity for all 100 sets of 5 degrees", table["5 deg"][5] == "100 of 100")
holds("ANDREFF always at the middle", "ANDREFF 347.8 mm, 56 of 100 cv2.error" in runs)
holds("PARK gives a mirror image for turns about one axis, and only for the two bad kinds", {k: v[-1] for k, v in table.items() if v[-1] != "0 mirrored" and "mirrored" in v[-1]} == {"one axis": "52 mirrored", "shift only": "57 mirrored"})
shifts = np.random.default_rng(3).normal(size=(4, 3))    # t_B of motions without a turn; t_A = R_X t_B
U, _, Vt = np.linalg.svd(shifts.T @ (shifts @ p.X_TRUE[:3, :3].T))
near("shifts alone give R_X", Vt.T @ np.diag([1, 1, np.linalg.det(Vt.T @ U.T)]) @ U.T, p.X_TRUE[:3, :3], 1e-9)
holds("the default is TSAI", "that of TSAI: True" in runs)
near("limits of TSAI: |P| = 2 sin(angle/2) of 0.3 and 1.7", 2 * np.degrees(np.arcsin([0.15, 0.85])), [17, 116], 0.5)
near("pairs of 20 poses", 20 * 19 / 2, 190, 0)

print("[camera_link]")
T_link_optical = p.transform(np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]]), [0, 0.015, 0])
near("hand to link to optical gives X again", p.X_TRUE @ inv(T_link_optical) @ T_link_optical, p.X_TRUE, 1e-12)

print("\n" + ("DIFFERENT: " + "; ".join(failed) if failed else "OK"))
sys.exit(bool(failed))
