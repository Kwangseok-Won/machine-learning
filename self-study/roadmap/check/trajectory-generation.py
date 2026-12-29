"""The numbers of the part trajectory-generation computed again, and its three programs run again (NumPy).

    python check/trajectory-generation.py            prints what was computed; last line OK, or the values that differ

What comes from the code of MoveIt 2, the three papers and libfranka is read by eye (check/trajectory-generation.md, section 4);
the values that follow from it are computed here. The figures' numbers are read from the finished SVG files.
"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
CODE, FIGURES = HERE / "code" / "trajectory-generation", HERE / "figures" / "trajectory-generation"
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True
import arrive_together as at  # noqa: E402
import jerk_limit as jl  # noqa: E402
import round_corners as rc  # noqa: E402

failed: list[str] = []


def holds(what: str, truth: bool) -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}")
    if not truth:
        failed.append(what)


def near(what: str, value: float, want: float, tolerance: float) -> None:
    holds(f"{what}: {value:.4g}", abs(value - want) <= tolerance)


# ---- the programs print what the page shows
for name in ("jerk_limit", "arrive_together", "round_corners"):
    done = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8", check=True)
    holds(f"{name}.py prints {name}.txt", done.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"))


# ---- S-curve. A second way: integrate the acceleration and see whether the move ends at rest at its goal within the limits
def s_curve(distance: float, j: float) -> tuple[float, float, float, float]:
    ramp, hold, cruise = jl.phases(distance, 1.0, 2.0, j)
    peak = 2.0 if j == math.inf else j * ramp
    total = 2 * (2 * ramp + hold) + cruise
    steps = 200_000
    t = (np.arange(steps) + 0.5) * total / steps
    a = np.array([jl.acceleration(x, ramp, hold, cruise, peak) for x in t[::20]]).repeat(20)
    v = np.cumsum(a) * total / steps
    return total, float(v.max()), float(v[-1]), float(v.sum() * total / steps)


for distance, j, want in ((2.0, math.inf, 2.5), (2.0, 20, 2.6), (2.0, 10, 2.7), (2.0, 5, 2.9), (3.0, 20, 3.6), (0.3, math.inf, 0.775), (0.3, 10, 1.0)):
    total, fastest, last, way = s_curve(distance, j)
    near(f"{distance} rad, jerk {j}: time (s)", total, want, 0.0005)
    holds("   it ends at rest at the goal and keeps the speed limit", abs(last) < 2e-3 and abs(way - distance) < 2e-3 and fastest < 1.002)
near("2 rad by hand (s)", 0.7 + (2 - 2 * 0.7 * 0.5) + 0.7, 2.7, 1e-9)
near("FR3: time to full acceleration (s)", 10 / 5000, 0.002, 1e-12)


# ---- the swing: half the time step gives the same; a slow arm gains little; the jerk limit never made it worse in 1 to 10 Hz
def swing(j: float, distance: float = 2.0) -> float:
    ramp, hold, cruise = jl.phases(distance, 1.0, 2.0, j)
    return jl.swing_after_stop(ramp, hold, cruise, 2.0 if j == math.inf else j * ramp)


near("swing, trapezoid (mm)", swing(math.inf), 3.81, 0.005)
near("swing, jerk 10 (mm)", swing(10), 1.81, 0.005)
jl.DT /= 4
near("swing with a finer time step (mm)", swing(10), 1.81, 0.02)
jl.DT *= 4
order = []
for frequency in (1, 1.5, 2, 2.5, 3, 4, 5, 7, 10):
    jl.FREQUENCY = frequency
    row = [swing(j) for j in (math.inf, 20, 10, 5)]
    order.append(all(a >= b - 0.006 for a, b in zip(row, row[1:], strict=False)))
    if frequency == 1:
        near("1 Hz: trapezoid (mm)", row[0], 15.3, 0.05)
        near("1 Hz: jerk 10 (mm)", row[2], 13.4, 0.05)
holds("the lower the jerk limit, the smaller the swing, at nine frequencies", all(order))
jl.FREQUENCY = 3.0

# ---- polynomials
u = np.linspace(0, 1, 100_001)
cubic, quintic = 3 * u**2 - 2 * u**3, 10 * u**3 - 15 * u**4 + 6 * u**5
for name, curve, factor in (("cubic", cubic, 1.5), ("quintic", quintic, 1.875)):
    near(f"{name}: top speed over mean speed", float(np.gradient(curve, u).max()), factor, 1e-4)
    top = float(np.abs(np.gradient(np.gradient(curve, u), u)[2:-2]).max())
    total = max(factor * 2, math.sqrt(top * 2 / 2))
    near(f"{name}: shortest time for 2 rad (s)", total, factor * 2, 1e-9)
near("quintic over trapezoid", 3.75 / 2.5, 1.5, 1e-9)
near("trapezoid: top over mean", 1 / (2 / 2.5), 1.25, 1e-9)
near("S-curve: top over mean", 1 / (2 / 2.7), 1.35, 1e-9)

# ---- cubic spline through 0, 1, 0.5 rad at 0, 1, 2 s: solve for the middle speed, then look for the top
m = 3 * (0.5 - 0.0) / 4
near("spline: speed at the middle point (rad/s)", m, 0.375, 1e-12)
second = 1 * (2 * u**3 - 3 * u**2 + 1) + m * (u**3 - 2 * u**2 + u) + 0.5 * (-2 * u**3 + 3 * u**2)
near("spline: highest angle (rad)", float(second.max()), 1.02, 0.005)
bend_before = 6 * (0 - 1) + 2 * 0 + 4 * m
bend_after = 6 * (0.5 - 1) - 4 * m - 2 * 0
near("spline: the acceleration does not jump at the middle", bend_before - bend_after, 0, 1e-12)

# ---- the first leg of the lab arm
for i, want in enumerate((1.31, 2.14, 0.28)):
    near(f"joint {i + 1} alone (s)", float(at.trapezoid(abs((at.TO - at.FROM)[i]), 1, 2)[0]), want, 0.005)
near("the pose at 1.11 s, together (mm)", at.clearance(at.together(1.11)) * 1000, 126, 0.5)
near("the arrow of the first leg (s)", float(at.trapezoid(np.linalg.norm(at.TO - at.FROM), 1, 2)[0]), 2.32, 0.005)
line = (at.TO - at.FROM) / np.linalg.norm(at.TO - at.FROM)
bow = max(np.linalg.norm((q := at.together(t) - at.FROM) - (q @ line) * line) for t in np.linspace(0, 2.13, 50))
near("together: distance from the straight line (rad)", bow, 0, 1e-9)
near("question: joint 1 (s)", rc.trapezoid_time(1.0, 1.0, 2.0), 1.5, 1e-9)
near("question: joint 2 (s)", rc.trapezoid_time(0.6, 0.5, 1.0), 1.7, 1e-9)

# ---- the right-angled corner. A second way: closed forms. In the arc joint 2 is at its limit, so x / r = 4 / (1 + cos angle)
corner = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0]])
s, position, direction, curvature = rc.sample(rc.round_path(corner, 0.1))
x, _ = rc.fastest(s, direction, curvature)
r = 0.1 * math.cos(math.pi / 4) / (1 - math.cos(math.pi / 4))
near("radius of the arc (rad)", r, 0.2414, 5e-5)
near("distance of the path from B (rad)", float(np.linalg.norm(position - corner[1], axis=1).min()), 0.1, 1e-6)
enter = math.sqrt(2 * r)
near("speed at the start of the arc (rad/s)", enter, 0.695, 5e-4)
near("rad before the arc where slowing down starts", (1 - enter**2) / 4, 0.13, 0.005)
straight = 0.5 + (1 - r - 0.25 - (1 - enter**2) / 4) + (1 - enter) / 2
near("rounded corner, closed form (s)", 2 * (straight + math.sqrt(2 * r) * math.sin(math.pi / 8)), 2.60, 0.005)
near("rounded corner, the program (s)", rc.travel_time(s, x), 2 * (straight + math.sqrt(2 * r) * math.sin(math.pi / 8)), 5e-4)
middle = int(np.argmin(np.abs(s - s[-1] / 2)))
near("speed in the middle of the arc, closed form", math.sqrt(r * 4 / (1 + math.cos(math.pi / 4))), 0.752, 5e-4)
near("speed in the middle of the arc, the program", math.sqrt(x[middle]), 0.752, 2e-3)
near("limit in the middle of the arc", math.sqrt(2 * r * math.sqrt(2)), 0.826, 5e-4)

# ---- the path of period 20: the limits are kept, the times, and the distance from the pillars (planar, equal to MuJoCo's)
gap = min(at.clearance(a + f * (b - a)) for a, b in zip(rc.WAYPOINTS, rc.WAYPOINTS[1:], strict=False) for f in np.linspace(0, 1, 600))
near("plan with corners: smallest distance (mm)", gap * 1000, 33.5, 0.05)
for tolerance, seconds, millimetres in ((0.01, 8.35, None), (0.03, 8.04, None), (0.1, 7.28, 31.7), (0.2, None, 27.7)):
    s, position, direction, curvature = rc.sample(rc.round_path(rc.WAYPOINTS, tolerance))
    if seconds:
        x, _ = rc.fastest(s, direction, curvature)
        near(f"tolerance {tolerance}: time (s)", rc.travel_time(s, x), seconds, 0.005)
        speed = np.abs(direction) * np.sqrt(x)[:, None]
        step = np.diff(s) > 0
        u_path = np.diff(x)[step] / (2 * np.diff(s)[step])
        acceleration = np.abs(direction[:-1][step] * u_path[:, None] + curvature[:-1][step] * x[:-1][step][:, None])
        holds(f"   no joint above 1 rad/s ({speed.max():.4f}) and 2 rad/s^2 ({acceleration.max():.4f})", speed.max() < 1.0001 and acceleration.max() < 2.01)
    if millimetres:
        near(f"tolerance {tolerance}: smallest distance (mm)", min(at.clearance(q) for q in position) * 1000, millimetres, 0.06)
legs = np.diff(rc.WAYPOINTS, axis=0)
stop = sum(rc.trapezoid_time(np.abs(d).max(), 1, 2) for d in legs)
near("stopping at every corner, limits on every joint (s)", stop, 8.69, 0.005)
near("time saved with 0.1 rad (percent)", 100 * (1 - 7.28 / stop), 16, 0.5)
near("time saved with 0.01 rad (percent)", 100 * (1 - 8.35 / stop), 4, 0.5)
turns = [math.degrees(math.acos(a @ b / np.linalg.norm(a) / np.linalg.norm(b))) for a, b in zip(legs, legs[1:], strict=False)]
holds(f"only the last corner turns by more than a right angle: {[round(t) for t in turns]}", [t > 90 for t in turns] == [False, False, True])

# ---- the scaling factors
for v, a, long, short in ((1, 1, 2.5, 0.775), (0.5, 0.5, 4.5, 1.1), (0.1, 1, 20.05, 3.05), (1, 0.1, 6.3, 2.4), (0.1, 0.1, 20.5, 3.5)):
    near(f"scaling {v} / {a}: 2 rad (s)", rc.trapezoid_time(2.0, v, 2 * a), long, 0.026)
    near(f"scaling {v} / {a}: 0.3 rad (s)", rc.trapezoid_time(0.3, v, 2 * a), short, 0.05)
near("0.5 / 0.5: 2 rad, times as long", 4.5 / 2.5, 1.8, 1e-9)
near("0.5 / 0.5: 0.3 rad, times as long", rc.trapezoid_time(0.3, 0.5, 1) / rc.trapezoid_time(0.3, 1, 2), 1.42, 0.005)
near("question: 1 rad at 0.5 / 0.5 (s)", rc.trapezoid_time(1.0, 0.5, 1.0), 2.5, 1e-9)
near("   times as long", 2.5 / rc.trapezoid_time(1.0, 1.0, 2.0), 1.67, 0.005)
near("0.1 rad in degrees", math.degrees(0.1), 6, 0.3)
near("tip between two points of 0.1 s (m)", 0.7 * 1.0 * 0.1, 0.07, 1e-9)

# ---- the figures say what the text says
for name, words in (("jerk", ("사다리꼴 2.5초", "S-curve 2.7초")), ("polynomials", ("3차 곡선 3.0초", "5차 곡선 3.75초")),
                    ("together", ("16.7mm 파고듦", "126mm 떨어짐")), ("phase-plane", ("둥근 길 2.60초", "반지름 0.24rad"))):
    text = (FIGURES / f"{name}.svg").read_text(encoding="utf-8")
    holds(f"figure {name}: {', '.join(words)}", all(w in text for w in words))

print(f"{len(failed)} values differ: {failed}" if failed else "OK")
sys.exit(bool(failed))
