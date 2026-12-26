"""Every number of the lesson path-tracking computed again, and every formula by a second way (standard library only).

    python check/path-tracking.py            prints what was computed; last line OK, or the values that differ (some seconds)

The values are those of our page. Where the roadmap's lesson at 5dc3c08 says something else, the line says so. What the class
measured is looked up in the text of the decks and in the outputs of the class code. Numbers from papers, manuals and the
code of others are not computed here: check/path-tracking.md names the place of each. Signs are those of the page: left of
the path, turned to the left and turning to the left are +, the steering angle too.
"""
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections.abc import Callable
from itertools import pairwise, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "figures" / "path-tracking"
DECKS = HERE.parent.parent / "decks" / "data"
RUNS = HERE.parent.parent / "robotics" / "en" / "14-navigation" / "outputs"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []
Pose = tuple[float, float, float]
Track = list[tuple[float, float, float]]                      # (time, cross-track error, heading error)
Law = Callable[[float, float], float]                         # (cross-track error, heading error) -> angular velocity


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def near(what: str, value, want, tolerance: float = 1e-9) -> None:
    good = len(value) == len(want) and all(abs(v - w) <= tolerance for v, w in zip(value, want, strict=True))
    print(f"{'ok ' if good else 'BAD'} {what}: {', '.join(f'{v:.5g}' for v in value)} (written {', '.join(f'{w:g}' for w in want)})")
    if not good:
        failed.append(what)


def holds(what: str, truth: bool, shown: str = "") -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}{': ' + shown if shown else ''}")
    if not truth:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def deck(name: str, page: int, *words: str) -> None:
    text = re.sub(r"\s+", " ", json.loads((DECKS / f"{name}.json").read_text(encoding="utf-8"))["pages"][page - 1]["text"])
    missing = [w for w in words if w not in text]
    holds(f"{name} page {page}: {', '.join(words)[:120]}", not missing, f"lacks {missing}" if missing else "")


def output(name: str, *words: str) -> None:
    text = (RUNS / f"{name}.txt").read_text(encoding="utf-8")
    missing = [w for w in words if w not in text]
    holds(f"output of the class file {name}.py: {', '.join(words)[:120]}", not missing, f"lacks {missing}" if missing else "")


def move(x: float, y: float, a: float, v: float, w: float, t: float) -> Pose:
    """The pose after t seconds at constant speeds, exactly along the arc."""
    if abs(w) < 1e-12:
        return x + v * t * math.cos(a), y + v * t * math.sin(a), a
    return x + v / w * (math.sin(a + w * t) - math.sin(a)), y - v / w * (math.cos(a + w * t) - math.cos(a)), a + w * t


def root_of(f: Callable[[float], float], lo: float, hi: float) -> float:
    sign = f(lo) > 0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (f(mid) > 0) == sign else (lo, mid)
    return (lo + hi) / 2


# ------------------------------------------------------------------ differential drive
section("differential drive")
GAP = 0.16


def wheels(v: float, w: float, gap: float = GAP) -> tuple[float, float]:
    return v + w * gap / 2, v - w * gap / 2


def carried(right: float, left: float, gap: float, seconds: float, steps: int = 40000) -> Pose:
    """Second way: carry the two points where the wheels touch the floor, each at a right angle to the axle."""
    rx, ry, lx, ly, turned = 0.0, -gap / 2, 0.0, gap / 2, 0.0
    dt = seconds / steps
    for _ in range(steps):
        ax, ay = lx - rx, ly - ry
        length = math.hypot(ax, ay)
        fx, fy = ay / length, -ax / length
        rx, ry, lx, ly = rx + right * fx * dt, ry + right * fy * dt, lx + left * fx * dt, ly + left * fy * dt
        turned += math.asin((ax * (ly - ry) - ay * (lx - rx)) / length / math.hypot(lx - rx, ly - ry))
    return (rx + lx) / 2, (ry + ly) / 2, turned


v, w = (0.19 + 0.11) / 2, (0.19 - 0.11) / GAP
near("0.19 and 0.11 m/s: v, omega, radius", (v, w, v / w), (0.15, 0.5, 0.3), 1e-12)
near("the same by carrying both wheels for 2 s", carried(0.19, 0.11, GAP, 2), move(0, 0, 0, v, w, 2), 2e-4)
near("the difference of the wheels and its half", (0.5 * GAP, 0.5 * GAP / 2), (0.08, 0.04), 1e-12)
for command, want in (((0.15, 0), (0.15, 0.15)), ((0.15, 0.5), (0.19, 0.11)), ((0, 1.0), (0.08, -0.08)), ((0.22, 0.5), (0.26, 0.18))):
    near(f"wheels for {command}", wheels(*command), want, 1e-12)
expect("v that is left at 0.5 rad/s when a wheel stops at 0.22 m/s", 0.22 - 0.5 * GAP / 2, 0.18, 1e-12)
near("0.6 and 0.4 m/s, 0.4 m apart: v, omega, radius", (0.5, 0.2 / 0.4, 0.5 / 0.5), (0.5, 0.5, 1), 1e-12)
near("the class robot at 4 and 8 rad/s: ground speeds, v, omega", (4 * 0.05, 8 * 0.05, (4 + 8) * 0.05 / 2, (8 - 4) * 0.05 / 0.26), (0.2, 0.4, 0.3, 0.769), 5e-4)
expect("one radian in degrees", math.degrees(1), 57, 0.5)
deck("navi3", 10, "v = r · (ω_왼 + ω_오른) / 2", "ω = r · (ω_오른 − ω_왼) / L")  # noqa: RUF001
deck("navi3", 11, "바퀴_반지름 = 0.05", "바퀴_간격 = 0.26")
deck("navi3", 18, "옆 속도 최대 0.0099m/s")
deck("navi3", 20, "두 방법 모두 6초")
output("b01_wheel_speeds", "0.769")

# ------------------------------------------------------------------ the bicycle model
section("the bicycle model")
BASE = 2.7


def rolled(steer: float, base: float) -> float:
    """Second way: roll the bicycle and take the circle through three points of its rear axle."""
    points, x, y, a, ds = [], 0.0, 0.0, 0.0, 0.001
    for i in range(4001):
        if i % 2000 == 0:
            points.append((x, y))
        turn = ds * math.tan(steer) / base
        x, y, a = x + ds * math.cos(a + turn / 2), y + ds * math.sin(a + turn / 2), a + turn
    (x1, y1), (x2, y2), (x3, y3) = points
    area = abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2
    return math.dist(points[0], points[1]) * math.dist(points[1], points[2]) * math.dist(points[0], points[2]) / (4 * area)


near("tan 35 degrees and the smallest radius", (math.tan(math.radians(35)), BASE / math.tan(math.radians(35))), (0.700, 3.86), 5e-3)
expect("the same by rolling the model", rolled(math.radians(35), BASE), 3.856, 1e-3)
expect("the largest curvature of that car", 1 / 3.856, 0.26, 5e-3)
expect("curvature 0.1 as a steering angle (degrees)", math.degrees(math.atan(BASE * 0.1)), 15.1, 0.05)
expect("and the radius it rolls", rolled(math.atan(BASE * 0.1), BASE), 10, 1e-2)
near("curvature of circles of 10 m and 2 m", (1 / 10, 1 / 2), (0.1, 0.5))
expect("3 m and 45 degrees", 3 / math.tan(math.radians(45)), 3, 1e-9)

# ------------------------------------------------------------------ PID on the cross-track error
section("P and heading on the cross-track error")


def straight(law: Law, start: float, seconds: float, v: float = 0.5, period: float = 0.05, late: int = 0, fine: int = 5) -> Track:
    """The x axis as path; a command is held for a period and works `late` periods after it was made."""
    out, x, y, a, waiting = [(0.0, start, 0.0)], 0.0, start, 0.0, [0.0] * late
    for n in range(round(seconds / period)):
        waiting.append(law(y, a))
        w = waiting.pop(0)
        out += [((n + i / fine) * period, *move(x, y, a, v, w, period * i / fine)[1:]) for i in range(1, fine + 1)]
        x, y, a = move(x, y, a, v, w, period)
    return out


def ring(law: Law, seconds: float, radius: float = 2.0, v: float = 0.5, period: float = 0.05) -> Track:
    """A circle to the left; the robot starts on it."""
    out, x, y, a = [(0.0, 0.0, 0.0)], 0.0, -radius, 0.0
    for n in range(round(seconds / period)):
        w = law(radius - math.hypot(x, y), math.remainder(a - math.atan2(y, x) - math.pi / 2, 2 * math.pi))
        x, y, a = move(x, y, a, v, w, period)
        out.append(((n + 1) * period, radius - math.hypot(x, y), math.remainder(a - math.atan2(y, x) - math.pi / 2, 2 * math.pi)))
    return out


def turns(track: Track) -> list[tuple[float, float]]:
    """Where e stops growing or falling: (time, e)."""
    return [(b[0], b[1]) for a, b, c in zip(track, track[1:], track[2:], strict=False) if (b[1] - a[1]) * (c[1] - b[1]) < 0]


def inside(track: Track, band: float) -> float:
    """From when on e stays inside the band."""
    last = max((i for i, (_, e, _) in enumerate(track) if abs(e) > band), default=-1)
    return track[min(last + 1, len(track) - 1)][0]


def alone(e: float, _a: float) -> float:
    return -2 * e


def both(e: float, a: float) -> float:
    return -2 * e - 2 * a


swing = straight(alone, 0.5, 20)
expect("the first command (rad/s)", alone(0.5, 0), -1)
near("P alone: times of the first three turns (s)", [t for t, _ in turns(swing)[:3]], (3.4, 6.8, 10.2), 0.05)
near("P alone: cross-track error there (m)", [e for _, e in turns(swing)[:3]], (-0.52, 0.54, -0.56), 5e-3)
near("without holding the command the swing keeps its size (m)", [e for _, e in turns(straight(alone, 0.5, 11, period=0.0005, fine=1))[:3]], (-0.5, 0.5, -0.5), 2e-3)
calm = straight(both, 0.5, 20)
expect("with the heading error: inside 5 cm after (s)", inside(calm, 0.05), 3.9, 0.05)
holds("and never on the other side", min(e for _, e, _ in calm) > -1e-3)
expect("second way, 0.5 (1 + t) exp(-t) = 0.05", root_of(lambda t: (1 + t) * math.exp(-t) - 0.1, 1, 10), 3.9, 0.05)
near("0.2 rad: in degrees, its sine", (math.degrees(0.2), math.sin(0.2)), (11.46, 0.199), 5e-3)
expect("critical K_theta = 2 sqrt(v K_p)", 2 * math.sqrt(0.5 * 2), 2, 1e-12)
offset = ring(both, 30)[-1][1]
expect("on the circle of 2 m it stays at (m)", offset, -0.118, 5e-4)
expect("second way, the root of e^2 - 2e - 0.25 = 0", 1 - math.sqrt(1.25), -0.118, 5e-4)
near("the reason: no heading error is left, and its circle of 2.118 m needs less turn (rad, rad/s)", (ring(both, 60)[-1][2], 0.5 / (2 - offset)), (0, 0.236), 1e-3)
near("the turn the circle needs, and the offset without the heading", (0.5 * 0.5, -0.25 / 2), (0.25, -0.125))
expect("with v kappa added it stays on the circle (m)", max(abs(e) for _, e, _ in ring(lambda e, a: 0.25 + both(e, a), 30)), 0, 1e-9)
faster = ring(both, 40, v=0.8)[-1][1]
holds("question 1: at 0.8 m/s the offset is larger", faster < offset, f"{faster:.3f} m")
deck("navi3", 46, "k_거리=1.0", "k_방향=2.0")

# ------------------------------------------------------------------ pure pursuit
section("pure pursuit")


def through(d: float, y: float) -> float:
    """Second way: curvature of the circle that starts along the x axis and meets the point, its centre found by bisection."""
    x = math.sqrt(d * d - y * y)
    return 1 / root_of(lambda r: math.hypot(x, r - y) - r, d * d / (8 * y), 1e4)


for d, y, want in ((1.0, 0.25, 0.5), (0.8, 0.16, 0.5), (2.0, 0.5, 0.25)):
    near(f"point {d} m away, {y} m to the side: 2y/d^2, the circle, 2 sin(alpha)/d", (2 * y / d ** 2, through(d, y), 2 * math.sin(math.asin(y / d)) / d), (want,) * 3)
near("radius, omega and way in 0.05 s (cm)", (1 / 0.5, 0.5 * 0.5, 0.5 * 5), (2, 0.25, 2.5))
near("0.4 m/s on curvature 0.5; question 2: radius", (0.4 * 0.5, 1 / 0.25), (0.2, 4), 1e-12)
expect("the deck's example: 2 sin 35 / 0.6", 2 * math.sin(math.radians(35)) / 0.6, 1.912, 5e-4)
deck("navi3", 67, "1.912")
deck("navi3", 49, "2 sin α / d")  # noqa: RUF001


def pursue(d: float, v: float = 0.5) -> Law:
    """Pure pursuit of the x axis, d measured from the robot."""
    return lambda e, a: v * 2 * -(e * math.cos(a) + math.sqrt(max(d * d - e * e, 0.0)) * math.sin(a)) / d ** 2


def pursue_ring(d: float, radius: float, seconds: float, v: float = 0.5, period: float = 0.05) -> float:
    """The largest distance from a circle on which the robot starts."""
    x, y, a, worst = 0.0, -radius, 0.0, 0.0
    for _ in range(round(seconds / period)):
        far = math.hypot(x, y)
        at = math.atan2(y, x) + math.acos((far * far + radius * radius - d * d) / (2 * far * radius))
        px, py = radius * math.cos(at) - x, radius * math.sin(at) - y
        x, y, a = move(x, y, a, v, v * 2 * (-px * math.sin(a) + py * math.cos(a)) / d ** 2, period)
        worst = max(worst, abs(math.hypot(x, y) - radius))
    return worst


expect("without slip it holds a circle without feedforward (m)", pursue_ring(1, 2, 60), 0, 1e-9)

# ------------------------------------------------------------------ the lookahead distance
section("the lookahead distance and the delay")
near("gain 2/d^2 for 0.3, 0.6, 1.5 m", [2 / d ** 2 for d in (0.3, 0.6, 1.5)], (22.2, 5.6, 0.89), 0.05)
expect("ratio of the first to the last", (2 / 0.09) / (2 / 2.25), 25, 1e-9)
LATE = {d: straight(pursue(d), 0.25, 25, late=6) for d in (0.3, 0.6, 1.5)}
FINE = {d: straight(pursue(d), 0.25, 8, late=6, fine=50) for d in (0.6, 1.5)}
near("0.3 s of delay: inside 5 cm after, 0.6 m and 1.5 m (s)", (inside(FINE[0.6], 0.05), inside(FINE[1.5], 0.05)), (1.6, 4.5), 0.05)
holds("0.3 m does not settle in 25 s", inside(LATE[0.3], 0.05) > 24)
long_run = straight(pursue(0.3), 0.25, 300, late=6, fine=1)
expect("and swings for good by (m)", max(abs(e) for t, e, _ in long_run if t > 280), 0.076, 1e-3)
small = straight(pursue(0.3), 0.005, 300, late=6, fine=1)
expect("a start 5 mm beside the path grows to the same", max(abs(e) for t, e, _ in small if t > 280), 0.076, 1e-3)


def corner(d: float, v: float = 0.5, before: float = 1.7, after: float = 1.9, period: float = 0.05) -> list[tuple[float, float]]:
    """Along x to the corner at the origin, then up."""
    x, y, a, out = -before, 0.0, 0.0, [(-before, 0.0)]
    while y < after:
        px, py = (0.0, y + math.sqrt(d * d - x * x)) if abs(x) <= d and y + math.sqrt(d * d - x * x) >= 0 else (x + math.sqrt(d * d - y * y), 0.0)
        w = v * 2 * (-(px - x) * math.sin(a) + (py - y) * math.cos(a)) / d ** 2
        out += [move(x, y, a, v, w, period * i / 5)[:2] for i in range(1, 6)]
        x, y, a = move(x, y, a, v, w, period)
    return out


CORNER = {d: corner(d) for d in (0.3, 0.6, 1.5)}
near("square corner without delay: nearest to the corner (m)", [min(math.hypot(*p) for p in CORNER[d]) for d in CORNER], (0.11, 0.23, 0.57), 6e-3)
near("2 cm of error in the position moves the command by, 0.3 m and 1.5 m (rad/s)", [0.5 * 2 / d ** 2 * 0.02 for d in (0.3, 1.5)], (0.22, 0.009), 3e-3)
over = [100 * -min(e for _, e, _ in straight(pursue(d), 0.01, 30 * d, period=0.0005, fine=1)) / 0.01 for d in (0.3, 0.6, 1.5)]
near("without delay it goes over by, in % of the start", over, (4.3,) * 3, 0.1)
far = [100 * -min(e for _, e, _ in straight(pursue(d), 0.25, 30 * d, period=0.0005, fine=1)) / 0.25 for d in (0.3, 0.6, 1.5)]
near("from 0.25 m, a start that is not small for 0.3 m, it is a little more (%)", far, (4.7, 4.4, 4.3), 0.05)
expect("damping ratio 1/sqrt 2 gives 100 exp(-pi)", 100 * math.exp(-math.pi), 4.3, 0.05)
near("damping ratio from the two gains, for 0.3 and 1.5 m", [(2 * 0.5 / d) / (2 * math.sqrt(0.5 * 2 * 0.5 / d ** 2)) for d in (0.3, 1.5)], (0.707,) * 2, 5e-4)
CROSS = math.sqrt(2 + 2 * math.sqrt(2))
LIMIT = math.atan(CROSS) / CROSS
expect("the way during the delay may be this part of d", LIMIT, 0.520, 1e-3)
near("in seconds at 0.5 m/s, 0.3 m and 0.6 m", [LIMIT * d / 0.5 for d in (0.3, 0.6)], (0.31, 0.62), 6e-3)


def grows(d: float, late: int = 0, period: float = 0.01, lag: float = 0.0, v: float = 0.5) -> bool:
    """Does a tiny swing grow? `lag`: the turn follows the command as a first-order lag."""
    x, y, a, turn, seen, law, waiting = 0.0, 0.001, 0.0, 0.0, [], pursue(d, v), [0.0] * late
    for _ in range(round(40 * d / v / period)):
        waiting.append(law(y, a))
        w = waiting.pop(0)
        turn = turn + (w - turn) * (1 - math.exp(-period / lag)) if lag else w
        x, y, a = move(x, y, a, v, turn, period)
        seen.append(abs(y))
    n = len(seen)
    return max(seen[n * 3 // 4:]) > max(seen[n // 4:n // 2])


holds("second way: at 0.6 m a delay of 0.59 s dies out and one of 0.65 s grows", not grows(0.6, 59) and grows(0.6, 65))
holds("0.3 m and 0.3 s: dies out at 100 commands a second, grows at 20", not grows(0.3, 30) and grows(0.3, 6, 0.05))
holds("a first-order lag instead: the limit is 100 % (0.6 m: 1.1 s dies out, 1.3 s grows)", not grows(0.6, period=0.002, lag=1.1) and grows(0.6, period=0.002, lag=1.3))
expect("the class: way during the lag of 0.15 s at 0.4 m/s (m)", 0.4 * 0.15, 0.06, 1e-12)
near("question 3: way during 0.4 s at 0.6 m/s, its part of 0.4 m and of 0.6 m", (0.6 * 0.4, 0.24 / 0.4, 0.24 / 0.6), (0.24, 0.6, 0.4), 1e-12)
near("Nav2, 1.5 s ahead between 0.3 and 0.9 m, at 0.5 and 1 m/s", [min(max(v * 1.5, 0.3), 0.9) for v in (0.5, 1.0)], (0.75, 0.9))
deck("navi3", 51, "0.15초")
deck("navi3", 68, "0.15m: 걸린 시간 25.7초", "최대 0.081m", "최대 0.061m", "최대 0.155m", "최대 0.500m")
output("b05_pure_pursuit", "max 0.081", "max 0.061", "max 0.155", "max 0.500", "max 0.199")
output("lab22b_fast_pursuit", "0.196", "0.119")
deck("navi3", 59, "v=0.8")

# ------------------------------------------------------------------ Stanley
section("the Stanley method")
near("second term at 1 and 10 m/s, both terms at 1 m/s (degrees)", (math.degrees(math.atan(0.5)), math.degrees(math.atan(0.05)), 20 + math.degrees(math.atan(0.5))), (26.6, 2.9, 46.6), 0.05)
near("exp(-1); 0.5 m after 1 and 3 s", (math.exp(-1), 0.5 * math.exp(-1), 0.5 * math.exp(-3)), (0.37, 0.18, 0.025), 5e-3)


def stanley_roll(k: float, v: float, e: float, seconds: float, dt: float = 0.0005) -> float:
    """The bicycle with its front axle e beside the path; v is the speed of the front wheel."""
    a = 0.0
    for _ in range(round(seconds / dt)):
        steer = -a - math.atan(k * e / v)
        e, a = e + v * math.sin(a + steer) * dt, a + v * math.sin(steer) / BASE * dt
    return e


def stanley_exact(k: float, v: float, e: float, t: float) -> float:
    """Second way: de/dt = -k e / sqrt(1 + (k e / v)^2), integrated by hand."""
    def f(u: float) -> float:
        r = math.sqrt(1 + u * u)
        return r + math.log(u / (1 + r))
    goal = f(k * e / v) - k * t
    return root_of(lambda u: f(u) - goal, 1e-12, k * e / v) * v / k


for speed, want in ((1.0, (0.19, 0.026)), (10.0, (0.18, 0.025))):
    near(f"0.5 m at {speed:g} m/s after 1 and 3 s, rolled", [stanley_roll(1, speed, 0.5, t) for t in (1, 3)], want, 5e-3)
    near("   and by hand", [stanley_exact(1, speed, 0.5, t) for t in (1, 3)], [stanley_roll(1, speed, 0.5, t) for t in (1, 3)], 2e-4)
expect("far away the error falls by v in a second (50 m, 1 m/s)", (stanley_exact(1, 1, 50, 0) - stanley_exact(1, 1, 50, 10)) / 10, 1, 1e-3)


def servo(gain: float, order: float = 10.0, period: float = 0.05, speed: float = 8.0, damping: float = 0.2) -> float:
    """By how many % a steering servo with inertia goes over; gain times (angle one period before - angle now) is added."""
    angle = rate = before = top = 0.0
    for _ in range(round(6 / period)):
        command, before = order + gain * (before - angle), angle
        for _ in range(200):
            rate += (speed * speed * (command - angle) - 2 * damping * speed * rate) * period / 200
            angle += rate * period / 200
            top = max(top, angle)
    return 100 * (top / order - 1)


holds("the term for the steering servo is subtracted: the change taken off damps, added it makes the swing larger", servo(1.0) < servo(0.0) < servo(-0.5),
      f"goes over by {servo(1.0):.0f} %, {servo(0.0):.0f} % without the term, {servo(-0.5):.0f} %")
near("the heading in a steady curve is a matter of slip: stiffer tires, smaller angle (degrees)", [math.degrees(1500 * 10 * 0.5 / (c * 2)) for c in (5e4, 5e5, 5e8)], (4.3, 0.43, 0), 5e-3)
near("the class's formula (path heading - robot heading) + atan(-k e / v) has our signs", [(0.0 - a) + math.atan2(-2 * e, 0.4) for e, a in ((0.1, 0.2), (-0.3, -0.1))],
     [-a - math.atan(2 * e / 0.4) for e, a in ((0.1, 0.2), (-0.3, -0.1))], 1e-12)
deck("navi3", 55, "경로 방향 − 내가 보는 방향", "atan(−k·e / v)")  # noqa: RUF001
deck("navi3", 57, "0.199m", "0.061m", "차선을 따라 달리는 자동차")

# ------------------------------------------------------------------ MPC and MPPI
section("the small MPC and the weights of MPPI")
CANDIDATES = {"A": ((0, 0, 0), (0.300, 0.300, 0.300), (0, 0, 0), 2.70), "B": ((-1, -1, -1), (0.239, 0.070, -0.165), (-0.5, -1.0, -1.5), 4.69),
              "C": ((-1, 0, 1), (0.239, 0.119, 0.058), (-0.5, -0.5, 0), 1.45), "D": ((-0.5, 0, 0.5), (0.269, 0.207, 0.176), (-0.25, -0.25, 0), 1.64)}


def steps(orders, x: float = 0.0, y: float = 0.3, a: float = 0.0) -> list[Pose]:
    out = []
    for w in orders:
        x, y, a = move(x, y, a, 0.5, w, 0.5)
        out.append((x, y, a))
    return out


def cost(orders) -> float:
    return sum(10 * y * y + a * a + 0.1 * w * w for (_, y, a), w in zip(steps(orders), orders, strict=True))


for name, (orders, es, headings, j) in CANDIDATES.items():
    near(f"{name}: e of the steps", [p[1] for p in steps(orders)], es, 5e-4)
    near(f"{name}: heading of the steps", [p[2] for p in steps(orders)], headings, 1e-9)
    expect(f"{name}: cost", cost(orders), j, 5.1e-3)
parts = [10 * e * e + a * a + 0.1 * w * w for e, a, w in ((0.269, -0.25, -0.5), (0.207, -0.25, 0), (0.176, 0, 0.5))]
near("D by hand from the table: three steps and their sum", (*parts, sum(parts)), (0.811, 0.491, 0.335, 1.64), 5e-3)
grid = [i / 10 for i in range(-10, 11)]
best = min(product(grid, repeat=3), key=cost)
near("grid of 0.1 rad/s: how many, the best, its cost", (len(grid) ** 3, *best, cost(best)), (9261, -1, 0.3, 0.4, 1.33), 5e-3)


def first_gains() -> tuple[float, float]:
    """Without bounds and for small angles the first command is -(k1 e + k2 heading): least squares over the three commands."""
    v, step, rows = 0.5, 0.5, []
    for start in ((1.0, 0.0), (0.0, 1.0)):
        columns: list[list[float]] = [[], [], [], []]
        for col in range(-1, 3):
            e, a = start if col < 0 else (0.0, 0.0)
            for n in range(3):
                w = 1.0 if n == col else 0.0
                e, a = e + v * step * a + v * step * step / 2 * w, a + step * w
                columns[col + 1] += [math.sqrt(10) * e, a, math.sqrt(0.1) * w]
        base, cols = columns[0], columns[1:]
        m = [[sum(p * q for p, q in zip(c, k, strict=True)) for k in cols] + [-sum(p * q for p, q in zip(c, base, strict=True))] for c in cols]
        for i in range(3):
            m[i] = [q / m[i][i] for q in m[i]]
            m = [row if k == i else [q - row[i] * p for q, p in zip(row, m[i], strict=True)] for k, row in enumerate(m)]
        rows.append(-m[0][3])
    return rows[0], rows[1]


k1, k2 = first_gains()
stays = straight(lambda e, a: min(max(-(k1 * e + k2 * a), -1), 1) + 0.1, 0.3, 60, fine=1)[-1][1]
near("a robot that turns 0.1 rad/s more than told stays at, and 0.1/k1 (m)", (stays, 0.1 / k1), (0.029, 0.029), 1e-3)
costs = {name: cost(row[0]) for name, row in CANDIDATES.items()}
raw = {name: math.exp(-(j - min(costs.values())) / 0.3) for name, j in costs.items()}
weight = {name: r / sum(raw.values()) for name, r in raw.items()}
near("MPPI weights of A, B, C, D at temperature 0.3", list(weight.values()), (0.01, 0.00, 0.65, 0.34), 5e-3)
near("the first command, exactly and from the rounded weights", (sum(weight[n] * CANDIDATES[n][0][0] for n in weight), -0.65 - 0.17), (-0.82, -0.82), 5e-3)
deck("learn2b", 46, "후퇴 구간: 풀고 첫 입력만 쓰기", "1 재기", "2 풀기", "3 첫 입력만", "4 다시")
deck("learn2b", 62, "벽 앞에 서려면 몇 초에 감속할까")
deck("learn2b", 87, "비선형 MPC", "기둥")
deck("learn2b", 89, "경로 계획이 큰 길을 정하고, MPC는 그 길을 따라가며")
deck("learn2b", 104, "후보 셋의 가중 평균", "1.71")
deck("learn2b", 107, "MPPI 온도", "후보 1000개")

# ------------------------------------------------------------------ Nav2
section("the controllers of Nav2")
near("window of the DWB settings: 2.5 and 3.2 times 1.7 s", (2.5 * 1.7, 3.2 * 1.7), (4.25, 5.4), 0.05)
near("window of the DWA paper, 0.25 s (cm/s, degrees/s)", (50 * 0.25, 60 * 0.25), (12.5, 15))
near("window of the class, 0.1 s (m/s, rad/s) and its candidates", (1.0 * 0.1, 3.0 * 0.1, 7 * 15), (0.1, 0.3, 105), 1e-12)


def samples(low: float, high: float, n: int) -> list[float]:
    """A port of OneDVelocityIterator (nav2 humble c8962f0): evenly spaced, and a 0 where the sign changes."""
    step, out, now, zero = (high - low) / (n - 1), [], low, False
    while now <= high + 1e-5:
        out.append(now)
        if not zero and now < 0 < now + step:
            out.append(0.0)
            zero = True
        now += step
    return out


forward, turning = samples(0.0, 0.26, 20), samples(-1.0, 1.0, 20)
near("samples of v and omega, all pairs, without standing still", (len(forward), len(turning), len(forward) * len(turning), sum(1 for p, q in product(forward, turning) if abs(p) + abs(q) > 1e-9)), (20, 21, 420, 419))
lost = 1.7 * 1.0 - (0.5 * (1 / 3.2) * 1.0 + (1.7 - 1 / 3.2) * 1.0)
expect("0 to 1 rad/s at 3.2 rad/s^2 instead of 1 rad/s all along: too much by (degrees)", math.degrees(lost), 9, 0.1)


def regulated(radius: float) -> float:
    return max(0.25, 0.5 * min(1.0, radius / 0.9))


SMALLEST = 0.6 / (2 * math.sin(0.785))
expect("smallest arc when the robot turns on the spot from 0.785 rad on, 0.6 m ahead", SMALLEST, 0.424, 5e-4)
expect("0.785 rad in degrees", math.degrees(0.785), 45, 0.05)
for radius, want in ((1.2, (0.5, 0.42)), (0.6, (0.33, 0.56)), (0.424, (0.25, 0.59))):
    near(f"RPP on an arc of {radius} m: v, omega", (regulated(radius), regulated(radius) / radius), want, 5e-3)
expect("before the lower bound on 0.424 m", 0.5 * 0.424 / 0.9, 0.24, 5e-3)
near("MPPI: horizon, way at 0.5 m/s, places in a period and, in 10,000, in a second", (56 * 0.05, 56 * 0.05 * 0.5, 2000 * 56, 2000 * 56 * 20 / 1e4), (2.8, 1.4, 112000, 224), 1e-9)
near("class costmap 0.1, 0.2, 0.3 m outside the body: 252 exp(-10 x)", [int(252 * math.exp(-10 * x)) for x in (0.1, 0.2, 0.3)], (92, 34, 12))
expect("factor for each 0.1 m", math.exp(-1), 0.37, 5e-3)
deck("navi3", 78, "0.3m 92", "0.4m 34", "0.5m 12", "0.6m 0")
deck("navi3", 77, "부풀림_반지름=0.55", "비용[거리 > 부풀림_반지름] = 0")
holds("without that cut the cost at 0.6 m would be 4", int(252 * math.exp(-10 * 0.4)) == 4)
deck("navi3", 82, "닿거나, 장애물을 v²/2a보다 가까이 스치는 후보는 버린다")
deck("navi3", 111, "기본 DWB(동적 창 방식)", "속도에 따라 앞 거리를 바꾸는 순수 추종")
deck("navi3", 107, "10초 안에 0.5m")
deck("navi3", 109, "10.1초")

# ------------------------------------------------------------------ the control period
section("the control period")
MPH = 1609.344 / 3600
near("way of one command: 0.5 m/s at 20 and 5 Hz, 0.4 m/s at 10 Hz (cm)", (50 / 20, 50 / 5, 40 / 10), (2.5, 10, 4), 1e-12)
near("Stanley at 31.4 mph (m/s, cm)", (31.4 * MPH, 100 * 31.4 * MPH / 20), (14.0, 70), 0.3)
near("part of 0.6 m (%)", (100 * 0.025 / 0.6, 100 * 0.1 / 0.6), (4, 17), 0.5)


def hold_factor(s: float) -> float:
    """Pure pursuit with nothing but the hold, s = v T / d: the size of the larger eigenvalue of one period."""
    trace, det = 2 - 2 * s - s * s, (1 - s) ** 2
    root = (trace * trace / 4 - det) ** 0.5
    return max(abs(trace / 2 + root), abs(trace / 2 - root))


holds("the hold alone: the limit is 100 % of d", hold_factor(0.999) < 1 < hold_factor(1.001), f"{hold_factor(0.999):.4f} and {hold_factor(1.001):.4f}")
near("Stanley: k times the period; 1 m/s: way of a command (cm), horizon (m), width of the map (m)", (1 * 0.05, 100 * 0.05, 2.8, 2 * 2.8), (0.05, 5, 2.8, 5.6), 1e-12)

# ------------------------------------------------------------------ the figures
section("the figures")


def figure(name: str) -> ET.Element:
    return ET.parse(FIGURES / f"{name}.svg").getroot()


def curves(name: str) -> list[list[tuple[float, float]]]:
    return [[(float(x), float(y)) for x, y in (q.split(",") for q in p.get("points", "").split())] for p in figure(name).iter(SVG + "polyline")]


def straight_lines(name: str, colour: str) -> list[tuple[float, float, float, float]]:
    return [tuple(float(e.get(k)) for k in ("x1", "y1", "x2", "y2")) for e in figure(name).iter(SVG + "line") if f"--lf-{colour}," in e.get("stroke", "")]


def off(points: list[tuple[float, float]], want: list[tuple[float, float]]) -> float:
    """The largest distance (px) of drawn points from a computed line."""
    worst = 0.0
    for px, py in points:
        nearest = 1e9
        for (x1, y1), (x2, y2) in pairwise(want):
            length = (x2 - x1) ** 2 + (y2 - y1) ** 2
            t = 0.0 if length == 0 else min(1.0, max(0.0, ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / length))
            nearest = min(nearest, math.hypot(px - x1 - t * (x2 - x1), py - y1 - t * (y2 - y1)))
        worst = max(worst, nearest)
    return worst


x1, y1, x2, y2 = straight_lines("pt-errors", "blue")[0]
expect("pt-errors: the robot looks to the left of the path by (degrees)", math.degrees(math.atan2(y1 - y2, x2 - x1)), 15, 0.1)
expect("pt-errors: 0.25 m at 300 px a metre", (straight_lines("pt-errors", "green")[0][1] - y1) / 300, 0.25, 1e-9)
near("pt-kinematics: arrow tips above the axle, left and right wheel, at 520 px for 1 m/s", [(y1 - y2 + 16) / 520 for x1, y1, x2, y2 in (straight_lines("pt-kinematics", c)[0] for c in ("amber", "blue"))], (0.11, 0.19), 1e-3)
left_wheel, right_wheel = straight_lines("pt-kinematics", "amber")[0][0], straight_lines("pt-kinematics", "blue")[0][0]
holds("pt-kinematics: the slow wheel is the left one of a robot that looks up", left_wheel < right_wheel)
centre = [(float(c.get("cx")), float(c.get("cy"))) for c in figure("pt-kinematics").iter(SVG + "circle")]
near("pt-kinematics: wheel gap, way from the centre of rotation, 520 px a metre", ((right_wheel - left_wheel) / 520, ((left_wheel + right_wheel) / 2 - centre[0][0]) / 520), (0.16, 0.3), 1e-3)
rear = straight_lines("pt-kinematics", "text")[0]
near("pt-kinematics: wheelbase and radius of the car, 44 px a metre", ((rear[1] - rear[3]) / 44, (rear[0] - centre[1][0]) / 44), (2.7, 3.856), 3e-3)
steered = straight_lines("pt-kinematics", "blue")[1]
expect("pt-kinematics: front wheel to the left (degrees)", math.degrees(math.atan2(steered[0] - steered[2], steered[1] - steered[3])), 35, 0.1)
lines = curves("pt-pid-cte")
for name, line, track, at in (("P alone", lines[0], swing, lambda t, e: (58 + 14 * t, 164 - 140 * e)), ("with the heading", lines[1], calm, lambda t, e: (58 + 14 * t, 164 - 140 * e)),
                              ("on the circle", lines[2], ring(both, 20), lambda t, e: (420 + 14 * t, 262 - 980 * (e + 0.16)))):
    expect(f"pt-pid-cte, {name}: largest distance from the computed curve (px)", off(line, [at(t, e) for t, e, _ in track]), 0, 0.3)
holds("pt-pid-cte: with feedforward it stays at 0", max(y for _, y in lines[3]) - min(y for _, y in lines[3]) < 0.05)
x1, y1, x2, y2 = straight_lines("pt-pure-pursuit", "amber")[0]
near("pt-pure-pursuit: d, y to the left, radius (150 px a metre)", (math.hypot(x2 - x1, y2 - y1) / 150, (x1 - x2) / 150, (x1 - next(float(c.get("cx")) for c in figure("pt-pure-pursuit").iter(SVG + "circle"))) / 150), (1, 0.25, 2), 2e-3)
bend = curves("pt-pure-pursuit")[0]
near("pt-pure-pursuit: the arc has that radius and ends in the point", (math.dist(bend[15], (x1 - 300, y1)) / 150, math.dist(bend[-1], (x2, y2))), (2, 0), 0.1)
lines = curves("pt-lookahead")
for d, line in zip(LATE, lines[:3], strict=True):
    expect(f"pt-lookahead, delay, {d} m: largest distance (px)", off(line, [(58 + 35 * t, 262 - 196 / 0.45 * (e + 0.16)) for t, e, _ in LATE[d] if t < 8.2]), 0, 0.3)
for d, line in zip(CORNER, lines[3:6], strict=True):
    expect(f"pt-lookahead, corner, {d} m: largest distance (px)", off(line, [(632 + 112 * x, 268 - 112 * y) for x, y in CORNER[d]]), 0, 0.3)
heading, along, wheel = (next(s for s in straight_lines("pt-stanley", c) if test(s)) for c, test in (("text2", lambda s: s[3] < s[1] - 1), ("text2", lambda s: abs(s[1] - s[3]) < 0.1), ("blue", lambda s: True)))
near("pt-stanley: the car looks up from the path, the front wheel down to it (degrees)", (math.degrees(math.atan2(heading[1] - heading[3], heading[2] - heading[0])), math.degrees(math.atan2(wheel[3] - wheel[1], wheel[2] - wheel[0]))), (20, 26.57), 0.1)
lines = curves("pt-mpc")
dots = [(float(c.get("cx")), float(c.get("cy"))) for c in figure("pt-mpc").iter(SVG + "circle")]
for n, name in enumerate("ADCB"):
    want = [(62 + 440 * x, 210 - 440 * y) for x, y, _ in steps(CANDIDATES[name][0])]
    expect(f"pt-mpc, {name}: the three dots (px)", max(math.dist(p, q) for p, q in zip(dots[3 * n:3 * n + 3], want, strict=True)), 0, 0.1)
    expect("   and the drawn curve goes through them (px)", max(min(math.dist(p, q) for q in lines[n]) for p in want), 0, 0.1)
labels = " ".join("".join(t.itertext()) for t in figure("pt-mpc").iter(SVG + "text"))
holds("pt-mpc: the costs beside the curves", all(f"{name}: J = {row[3]:.2f}" in labels for name, row in CANDIDATES.items()))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
