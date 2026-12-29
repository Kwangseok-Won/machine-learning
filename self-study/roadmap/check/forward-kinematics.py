"""Every number of the lesson forward-kinematics computed again, and the methods by a second way (needs numpy).

    python check/forward-kinematics.py      prints what was computed; last line OK, or the values that differ

The class's own arm comes from ../robotics/en/03-kinematics (arm_tools.py, two_link.py, jacobian_tools.py). The SO-101's dimensions are
copied below from so101_new_calib.urdf (TheRobotStudio/SO-ARM100, commit 141aea7).
"""
import runpy
import subprocess
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT.parent / "robotics" / "en" / "03-kinematics"))
from arm_tools import axis_rotation, forward_kinematics, translation  # noqa: E402
from jacobian_tools import jacobian  # noqa: E402
from two_link import forward_kinematics2  # noqa: E402

failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 0.0006) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


def spin(p, centre, degrees):
    a = np.deg2rad(degrees)
    return np.array(centre) + np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ (np.array(p) - centre)


print("[the programs of the page]")
for name in ("fixed_axes", "calibrate"):
    script = KIT / "code" / "forward-kinematics" / f"{name}.py"
    out = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(script)], capture_output=True, text=True, encoding="utf-8").stdout
    holds(f"{name}.py prints what the page shows", out == script.with_suffix(".txt").read_text(encoding="utf-8") != "")

print("\n[two-link arm, axes noted once]")
one = spin((0.7, 0), (0.4, 0), 45)
two = spin(one, (0, 0), 30)
for what, value, want in (("after the elbow, x", one[0], 0.612), ("after the elbow, y", one[1], 0.212), ("tip x", two[0], 0.424), ("tip y", two[1], 0.490)):
    expect(what, value, want)
holds("the same as section 3.2", np.allclose(two, forward_kinematics2(np.deg2rad([30, 45]))))
moved, wrong = spin((0.4, 0), (0, 0), 30), spin(spin((0.7, 0), (0, 0), 30), (0.4, 0), 45)
for what, value, want in (("elbow axis moved, x", moved[0], 0.346), ("elbow axis moved, y", moved[1], 0.2), ("wrong order, x", wrong[0], 0.298), ("wrong order, y", wrong[1], 0.393)):
    expect(what, value, want)
holds("question: (90, 0) gives (0, 0.7)", np.allclose(spin(spin((0.7, 0), (0.4, 0), 0), (0, 0), 90), (0, 0.7)))
holds("quiz 1: (90, -90) gives (0.3, 0.4)", np.allclose(spin(spin((0.7, 0), (0.4, 0), -90), (0, 0), 90), (0.3, 0.4)) and np.allclose(forward_kinematics2(np.deg2rad([90, -90])), (0.3, 0.4)))

print("\n[six joints: 200 random postures against the class's product of joint transforms, and against the matrix exponential]")
fixed = runpy.run_path(str(KIT / "code" / "forward-kinematics" / "fixed_axes.py"))
rng = np.random.default_rng(1)
worst = max(np.abs(fixed["forward_kinematics"](q) - forward_kinematics(q)[-1]).max() for q in rng.uniform(-np.pi, np.pi, (200, 6)))
expect("largest difference", worst, 0, 1e-14)


def exponential(matrix):
    total, term = np.eye(4), np.eye(4)
    for k in range(1, 40):
        term = term @ matrix / k
        total = total + term
    return total


for _, point, axis in fixed["AXES"]:
    k, q = np.array(axis, float), 1.234
    S = np.zeros((4, 4))
    S[:3, :3] = [[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]
    S[:3, 3] = -np.cross(k, point)
    holds("turn_about is the exponential of the screw axis", np.allclose(exponential(S * q), fixed["turn_about"](point, axis, q), atol=1e-12))

print("\n[DH of a real UR arm: ur_calibration/doc/algorithm.rst, branch lyrical, 31b3681]")
d, alpha2 = (439.140974079901, -446.027059806332, 7.0603368964236), 0.0013941666682559
expect("the two axes meet at (m), upper arm 0.6127 m", 0.6127 / np.tan(alpha2), 440, 1)
expect("against d2 of the table (m)", 0.6127 / np.tan(alpha2), d[0], 0.5)
expect("tilt (deg)", np.rad2deg(alpha2), 0.08, 0.001)
expect("d2 + d3 + d4 (m)", sum(d), 0.17, 0.005)

print("\n[one degree wrong]")
posture = np.deg2rad([30, 45, 60, 0, 45, 0])
tip = forward_kinematics(posture)[-1][:3, 3]
expect("distance from the waist axis (m)", np.hypot(tip[0], tip[1]), 0.552)
columns = 1000 * np.deg2rad(1) * np.linalg.norm(jacobian(posture)[:3], axis=0)
for i, want in enumerate((9.6, 9.7, 6.6, 1.2, 1.7, 0.0)):
    expect(f"joint {i + 1} by the Jacobian (mm)", columns[i], want, 0.051)
    turned = posture + np.deg2rad(1) * np.eye(6)[i]
    expect(f"joint {i + 1} by turning it (mm)", 1000 * np.linalg.norm(forward_kinematics(turned)[-1][:3, 3] - tip), want, 0.051)
urdf = KIT / "check" / "forward-kinematics_so101.txt"
joints = [([float(v) for v in line.split()[1:4]], [float(v) for v in line.split()[4:7]]) for line in urdf.read_text(encoding="utf-8").splitlines() if line and line[0] != "#"]


def so101(q):
    T = np.eye(4)
    for (xyz, rpy), angle in zip(joints, [*q, 0.0]):
        T = T @ translation(xyz) @ axis_rotation([0, 0, 1], rpy[2]) @ axis_rotation([0, 1, 0], rpy[1]) @ axis_rotation([1, 0, 0], rpy[0]) @ axis_rotation([0, 0, 1], angle)
    return T[:3, 3]


zero = so101(np.zeros(5))
expect("SO-101 tip at zero, forward (m)", zero[0], 0.391)
expect("SO-101 tip at zero, up (m)", zero[2], 0.226)
for i, want in enumerate((6.2, 5.9, 5.1, 2.8, 0.1)):
    expect(f"SO-101 joint {i + 1} (mm)", 1000 * np.linalg.norm(so101(np.deg2rad(1) * np.eye(5)[i]) - zero), want, 0.051)

print("\n[calibration]")
cal = runpy.run_path(str(KIT / "code" / "forward-kinematics" / "calibrate.py"))
expect("0.5 mm in two directions (mm)", 0.5 * np.sqrt(2), 0.7, 0.01)
expect("shoulder sag with 0.5 kg at 0.7 m (deg)", np.rad2deg(9.81 * 0.5 * 0.7 / 400), 0.5, 0.02)


def rank(poses):
    p = cal["NOMINAL"]
    J = np.stack([(cal["tip"](poses, p + s) - cal["tip"](poses, p - s)).ravel() / 2e-6 for s in 1e-6 * np.eye(4)], axis=1)
    return np.linalg.matrix_rank(J, tol=1e-6)


some = np.deg2rad(rng.uniform((0, -130), (90, -30), (12, 2)))
stiff = some.copy()
stiff[:, 1] = np.deg2rad(-60)
holds("four numbers can be found from 12 mixed postures", rank(some) == 4)
holds("only two with the elbow held at one angle", rank(stiff) == 2)
offset = cal["NOMINAL"] + [np.deg2rad(1.5), 0, 0, 0]
turned = (np.array([[np.cos(a := np.deg2rad(1.5)), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ cal["tip"](some, cal["NOMINAL"]).T).T
holds("a wrong shoulder zero looks like a turned base", np.allclose(cal["tip"](some, offset), turned))
runs = {}
for seed in range(20):
    cal["measure"].__globals__["rng"] = np.random.default_rng(100 + seed)
    few, many = cal["random_poses"](12), cal["random_poses"](500)
    for what, options in (("empty", {}), ("load", {"load": 0.5}), ("either", {"play": 0.3}), ("one", {"play": 0.3, "one_side": True})):
        found = cal["calibrate"](few, cal["measure"](few, **({} if what == "load" else options)))
        runs.setdefault(what, []).append(cal["typical_error"](many, cal["measure"](many, **options), found))
    # calibrated while holding the load
    found = cal["calibrate"](few, cal["measure"](few, load=0.5))
    runs.setdefault("load, calibrated with it", []).append(cal["typical_error"](many, cal["measure"](many, load=0.5), found))
means = {k: float(np.mean(v)) for k, v in runs.items()}
print("    means of 20 other runs (mm):", {k: round(v, 2) for k, v in means.items()})
holds("the order of the page's five rows holds in 20 other runs", means["empty"] < 1.1 and means["one"] < 1.1 and means["load"] > 3 and means["either"] > 2.5)
holds("calibrating with the load in the hand is better than without", means["load, calibrated with it"] < 0.6 * means["load"])

print("\nOK" if not failed else f"\nBAD: {failed}")
sys.exit(bool(failed))
