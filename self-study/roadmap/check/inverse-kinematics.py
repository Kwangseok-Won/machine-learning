"""Every number of the lesson inverse-kinematics computed again, and the general sentences tried on more cases (needs numpy).

    python check/inverse-kinematics.py      prints what was computed; last line OK, or the values that differ
"""
import runpy
import subprocess
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT.parent / "robotics" / "en" / "03-kinematics"))
from two_link import forward_kinematics2, inverse_kinematics2, jacobian2  # noqa: E402

failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 0.0051) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


print("[the programs of the page]")
programs = {}
for name in ("transpose", "weights", "limits", "unreachable"):
    script = KIT / "code" / "inverse-kinematics" / f"{name}.py"
    out = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(script)], capture_output=True, text=True, encoding="utf-8").stdout
    holds(f"{name}.py prints what the page shows", out == script.with_suffix(".txt").read_text(encoding="utf-8") != "")
    programs[name] = script

print("\n[transpose]")
target, start = np.array([0.5, 0.3]), np.deg2rad([0.0, 30.0])
e, J = target - forward_kinematics2(start), jacobian2(start)
expect("J^T e, shoulder", (J.T @ e)[0], 0.123, 0.0006)
expect("J^T e, elbow", (J.T @ e)[1], 0.063, 0.0006)
slope = [-(np.sum((target - forward_kinematics2(start + s))**2) - np.sum((target - forward_kinematics2(start - s))**2)) / 4e-6 for s in 1e-6 * np.eye(2)]
holds("J^T e is minus the slope of half the squared distance", np.allclose(slope, J.T @ e, atol=1e-6))
newton = np.rad2deg(np.linalg.solve(J, e))
expect("pseudo-inverse, shoulder (deg)", newton[0], -18, 0.5)
expect("pseudo-inverse, elbow (deg)", newton[1], 79, 0.5)
tr = runpy.run_path(str(programs["transpose"]))
for solution in inverse_kinematics2(target):
    squares = np.linalg.svd(jacobian2(solution))[1]**2
    expect("largest singular value squared at the target", squares[0], 0.40, 0.006)
    expect("smallest singular value squared at the target", squares[1], 0.031, 0.0006)
    expect("largest gain at the target", 2 / squares[0], 5.0, 0.06)
    expect("gain 3, share left per step", 1 - 3 * squares[1], 0.91, 0.006)
grid = [np.linalg.svd(jacobian2([0, a]))[1][0]**2 for a in np.linspace(-np.pi, np.pi, 721)]
expect("largest singular value squared, stretched arm", max(grid), 0.58, 0.0006)
expect("gain that is safe everywhere", 2 / max(grid), 3.4, 0.06)
holds("gain 4.9 still arrives, gain 5.2 does not", tr["solve"](tr["fixed_gain"](4.9), 5000)[-1] < 1 <= tr["solve"](tr["fixed_gain"](5.2), 5000)[-1])
d = tr["solve"](tr["fixed_gain"](8), 60)
holds("gain 8 swings between 30 and 900 mm in the first 60 steps", 30 < min(d) < 35 and 850 < max(d) < 900)
half = tr["solve"](tr["fixed_gain"](0.5), 61)[-1]
expect("gain 0.5 after 60 steps (mm)", half, 54, 3)
big = 3.0
near = J.T @ np.linalg.solve(J @ J.T + big**2 * np.eye(2), e)
holds("a very large lambda gives the transpose with gain 1/lambda^2", np.linalg.norm(near - J.T @ e / big**2) < 0.06 * np.linalg.norm(near))
small = 0.5 * jacobian2(start)
holds("question: half the lengths, four times the gain", np.isclose(12 * np.linalg.norm(small)**2, 3 * np.linalg.norm(J)**2))

print("\n[pose]")


def rz(degrees):
    a = np.deg2rad(degrees)
    return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])


holds("yaw 170 to -170 is 20 degrees about z", np.allclose(rz(-170) @ rz(170).T, rz(20)))
expect("0.01 rad (deg)", np.rad2deg(0.01), 0.57)
expect("10 degrees with weight 0.1 (mm)", 1000 * 0.1 * np.deg2rad(10), 17, 0.5)
wt = runpy.run_path(str(programs["weights"]))
q = np.random.default_rng(2).uniform(-1.5, 1.5, 6)
p, R, Jw = wt["forward"](wt["SIX"], q)
fd = np.array([np.r_[(wt["forward"](wt["SIX"], q + s)[0] - wt["forward"](wt["SIX"], q - s)[0]) / 2e-6,
                     wt["rotation_vector"](wt["forward"](wt["SIX"], q + s)[1] @ wt["forward"](wt["SIX"], q - s)[1].T) / 2e-6] for s in 1e-6 * np.eye(6)]).T
holds("the program's Jacobian agrees with finite differences", np.allclose(Jw, fd, atol=1e-6))
for weight, want in ((1, 17.2), (0.3, 7.2), (0.1, 1.2), (0.01, 0.0)):
    waist = 20 * weight**2 / (weight**2 + 0.16)
    position, angle, turned = wt["solve"](wt["FIVE"], [0, 30, 60, 30, 0], weight)
    expect(f"weight {weight}: waist by hand (deg)", waist, want, 0.06)
    holds(f"weight {weight}: hand and program agree within 0.3 degrees", abs(waist - turned) < 0.3)
expect("question: 0.2 m, weight 0.3 (deg)", 20 * 0.09 / 0.13, 13.8, 0.06)
wt["solve"].__globals__["GOAL"] = np.array([0.2, 0.0, 0.3])
expect("question: the same by the program (deg)", wt["solve"](wt["FIVE"], [0, 30, 90, 0, 0], 0.3)[2], 13.8, 0.4)

print("\n[limits]")
answers = sorted(np.rad2deg(s).round(1).tolist() for s in inverse_kinematics2([0.1, 0.5]))
holds("the two answers", answers == [[42.7, 87.6], [114.7, -87.6]])
lm = runpy.run_path(str(programs["limits"]))
stuck, left, _ = lm["solve"](np.array([0.1, 0.5]), np.deg2rad([60.0, -60.0]), *lm["two"])
expect("left when stuck (mm)", 1000 * left, 255, 0.5)
again = lm["solve"](np.array([0.1, 0.5]), stuck, *lm["two"], steps=5)[0]
holds("the stuck arm does not move any more", np.abs(again - stuck).max() < 1e-6)
counts = []
for seed in (11, 12, 13):
    rng = np.random.default_rng(seed)
    for arm in (lm["two"], lm["three"]):
        links, low, high = arm
        first = np.deg2rad(np.full(len(links), 20.0))
        targets = [lm["tip_and_jacobian"](rng.uniform(low, high), links)[0] for _ in range(300)]
        counts.append([sum(lm["solve"](t, first, *arm, leave_out=o)[1] < 1e-4 for t in targets) for o in (False, True)])
print("    other targets, (clip, leave out) for two and three joints:", counts)
holds("two joints: leaving out changes little (at most 8 of 300)", all(0 <= b - a <= 8 for a, b in counts[::2]))
holds("three joints: leaving out helps each time (12 or more)", all(b >= a + 12 for a, b in counts[1::2]))
elbow = np.array([np.linalg.norm(forward_kinematics2([np.pi / 2, a]) - [0.1, 0.5]) for a in np.deg2rad(np.arange(-150, 150, 0.1))])
expect("shoulder at 90 degrees: the nearest the elbow alone can get (mm)", 1000 * elbow.min(), 159, 0.5)

print("\n[out of reach]")
expect("distance of the target (m)", np.hypot(0.9, 0.2), 0.922, 0.0006)


def walk(damping, longest, steps=400):
    goal, q, out = np.array([0.9, 0.2]), np.deg2rad([0.0, 30.0]), []
    for _ in range(steps):
        e = goal - forward_kinematics2(q)
        out.append((1000 * np.linalg.norm(e), np.rad2deg(q[1])))
        e = e * min(1, longest / np.linalg.norm(e))
        J = jacobian2(q)
        q = q + J.T @ np.linalg.solve(J @ J.T + damping**2 * np.eye(2), e)
    return np.array(out)


# Compare early iterates with the class solver, not a chaotic endpoint.
solver = runpy.run_path(str(programs["unreachable"]))["solve"]
minimum = 1000 * (np.hypot(0.9, 0.2) - 0.7)
for damping in (0.01, 0.05, 0.1, 0.2):
    for cap in (np.inf, 0.05):
        reference = walk(damping, cap, 6)[:, 0]
        reason, best_pose, best, last, biggest = solver(damping, cap, budget=5)
        expect("step 5 (mm)", 1000 * last, reference[5], 0.001)
        holds("five updates stop at the budget", reason == "out of steps")
        if damping == 0.01 and cap == np.inf:
            expect("largest of the first five turns (deg)", biggest, 442.35, 0.01)
        reason, best_pose, best, last, _ = solver(damping, cap)
        holds(
            "stalled above the geometric bound",
            reason == "no progress" and 1000 * best >= minimum - 1e-9,
        )
        remaining = np.linalg.norm([0.9, 0.2] - forward_kinematics2(best_pose))
        expect("distance at the saved pose (m)", remaining, best, 1e-10)
early = walk(0.05, np.inf, 6)[:, 0]
expect("lambda 0.05, step 2 (mm)", early[2], 231.6, 0.05)
expect("lambda 0.05, step 3 (mm)", early[3], 418.3, 0.05)
tail = walk(0.05, np.inf)[-200:, 0]
holds(
    "lambda 0.05 still oscillates above the geometric bound",
    tail.min() >= minimum - 1e-9 and np.ptp(tail) > 100,
)
expect("distance at the start (mm)", walk(0.1, np.inf)[0, 0], 245, 0.5)
tail = walk(0.1, np.inf)[-10:]
holds("lambda 0.1: the distance stands at 251 mm while the elbow flips", np.ptp(tail[:, 0]) < 0.01 and abs(tail[0, 0] - 251) < 0.5 and np.all(tail[:-1, 1] * tail[1:, 1] < 0))
L1, L2 = 0.4, 0.3
turn = np.array([-L2 / (L1 + L2), 1.0])                    # the turn of both joints that J does not see at the stretched arm
factor = L1 * L2 / (L1 + L2) / (turn @ turn) / 2
expect("factor of the damping rule (m)", factor, 0.072, 0.0006)
expect("lambda needed for 0.222 m", np.sqrt(factor * 0.222), 0.127, 0.0006)
expect("lambda needed for 0.05 m", np.sqrt(factor * 0.05), 0.060, 0.0006)
for damping, longest, settles in ((0.12, np.inf, False), (0.135, np.inf, True), (0.055, 0.05, False), (0.065, 0.05, True)):
    end = walk(damping, longest)[-5:]
    holds(f"lambda {damping}, e at most {longest}: {'settles at 222 mm' if settles else 'keeps flipping'}", (np.abs(end[:, 0] - 221.95).max() < 0.05 and np.abs(end[:, 1]).max() < 0.5) == settles)

print("\nOK" if not failed else f"\nBAD: {failed}")
sys.exit(bool(failed))
