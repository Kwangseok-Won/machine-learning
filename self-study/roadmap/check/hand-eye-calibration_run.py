"""What OpenCV 5.1.0 answers for the poses of code/hand-eye-calibration/pose_sets.py (needs opencv-contrib-python 5.1.0).

    python check/hand-eye-calibration_run.py > check/hand-eye-calibration_runs.txt
"""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code" / "hand-eye-calibration"))
import pose_sets as p

METHODS = {"TSAI": cv2.CALIB_HAND_EYE_TSAI, "PARK": cv2.CALIB_HAND_EYE_PARK, "HORAUD": cv2.CALIB_HAND_EYE_HORAUD,
           "ANDREFF": cv2.CALIB_HAND_EYE_ANDREFF, "DANIILIDIS": cv2.CALIB_HAND_EYE_DANIILIDIS}


def error(R, t) -> tuple[float, float]:
    turn = np.degrees(np.arccos(np.clip((np.trace(R.T @ p.X_TRUE[:3, :3]) - 1) / 2, -1, 1)))
    return turn, 1000 * np.linalg.norm(np.ravel(t) - p.X_TRUE[:3, 3])


def solve(hands, markers, **method):
    return cv2.calibrateHandEye([h[:3, :3] for h in hands], [h[:3, 3] for h in hands], [m[:3, :3] for m in markers], [m[:3, 3] for m in markers], **method)


print("opencv", cv2.__version__)
p.rng = np.random.default_rng(5)
hands, markers = p.poses(10, 30)
X = p.hand_eye(hands, markers)
R, t = solve(hands, markers, method=METHODS["PARK"])
print(f"PARK and hand_eye() differ by {np.abs(R - X[:3, :3]).max():.1e}, {1000 * np.abs(t.ravel() - X[:3, 3]).max():.1e} mm")
R1, t1 = solve(hands, markers)
R2, t2 = solve(hands, markers, method=METHODS["TSAI"])
print("without a method the answer is that of TSAI:", bool(np.array_equal(R1, R2) and np.array_equal(t1, t2)))
print("setting | median error in deg and mm of", ", ".join(METHODS), "| answers of TSAI that are the identity | answers of PARK with determinant -1")
for name, setting in (("5 deg", (10, 5)), ("10 deg", (10, 10)), ("20 deg", (10, 20)), ("30 deg", (10, 30)), ("45 deg", (10, 45)), ("3 poses", (3, 30)), ("20 poses", (20, 30)),
                      ("one axis", (10, 45, "one axis")), ("shift only", (10, 0, "shift only"))):
    errors, empty, stopped, mirror = {m: [] for m in METHODS}, 0, 0, 0
    for _ in range(100):
        hands, markers = p.poses(*setting)
        for m, code in METHODS.items():
            try:
                R, t = solve(hands, markers, method=code)
            except cv2.error:
                stopped += 1
                continue
            if m == "TSAI" and np.array_equal(R, np.eye(3)) and not t.any():
                empty += 1
                continue
            mirror += m == "PARK" and np.linalg.det(R) < 0
            if np.isfinite(R).all() and np.isfinite(t).all():
                errors[m].append(error(R, t))
    print(f"{name:10s} |", " | ".join(f"{np.median([e[0] for e in v]):.2f} {np.median([e[1] for e in v]):.1f}" if v else "none" for v in errors.values()), f"| {empty} of 100 | {stopped} cv2.error | {mirror} mirrored")

# the camera always looks at the middle of the marker from the same distance: a solution without rotation fits as well, and ANDREFF finds it
orbit = {"answers": [], "stopped": 0}
for _ in range(100):
    hands, markers = [], []
    for _ in range(10):
        a, b, c = p.rng.uniform(-30, 30, 3)
        turn = p.rotation([1, 0, 0], a) @ p.rotation([0, 1, 0], b) @ p.rotation([0, 0, 1], c)
        T = p.transform(turn, [0, 0, 0]) @ p.transform(p.DOWN, [0, 0, 0.35])
        hands.append(p.disturb(p.T_world_marker @ T @ np.linalg.inv(p.X_TRUE), 0.05, 0.0002))
        markers.append(p.disturb(np.linalg.inv(T), 0.2, 0.001))
    try:
        orbit["answers"].append(error(*solve(hands, markers, method=METHODS["ANDREFF"]))[1])
    except cv2.error:
        orbit["stopped"] += 1
print(f"always at the middle from 0.35 m: ANDREFF {np.median(orbit['answers']):.1f} mm, {orbit['stopped']} of 100 cv2.error")
