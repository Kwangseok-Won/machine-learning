"""Every number of the lesson ros2-control computed again, its two programs run again (standard library only).

    python check/ros2-control.py            prints what was computed; last line OK, or the values that differ

Default values and what a program does come from the source code and the documentation of ros2_control and others:
check/ros2-control.md names the place of each.
"""
import json
import math
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
CODE = KIT / "code" / "ros2-control"
FIGURES = KIT / "figures" / "ros2-control"
LESSON = (KIT / "lessons" / "ros2-control.md").read_text(encoding="utf-8")
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.8g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


# ------------------------------------------------------------------ the loop
expect("points of a 4 s trajectory, one every 0.1 s", len([k for k in range(1000) if k * .1 <= 4 + 1e-9]), 41)
expect("commands in 4 s at 100 Hz", 4 * 100, 400)


def achievable(manager: int, wanted: int) -> tuple[int, int]:
    """controller_interface_base.cpp: std::round (halves away from zero), then a division of whole numbers."""
    cycles = math.floor(manager / wanted + .5)
    return cycles, wanted if manager % wanted == 0 else manager // cycles


holds("50 Hz of 100: every 2nd cycle", achievable(100, 50) == (2, 50))
holds("200 Hz of 500: every 3rd cycle, 166 Hz", achievable(500, 200) == (3, 166))
holds("question, 40 Hz of 100: every 3rd cycle, 33 Hz", achievable(100, 40) == (3, 33))
holds("120 and 200 are multiples of 40", 120 % 40 == 0 == 200 % 40)


def next_start(start: float, end: float, period: float) -> float:
    """sleeping_policies.cpp: the next iteration time moves on by as many whole periods as were missed."""
    planned = start + period
    return planned + math.ceil((end - planned) / period) * period if planned < end else planned


expect("overrun: a cycle of 25 ms at 100 Hz, next start in ms", next_start(0, 25, 10), 30)

# ------------------------------------------------------------------ the driver's ticks and the bus
angle = math.radians(30)
expect("30 degrees in rad", angle, .5236, 5e-5)
expect("in ticks", angle * 4096 / (2 * math.pi), 341.3, .05)
expect("what the driver sends", int(angle * 4096 / (2 * math.pi)) + 2048, 2389)
expect("what the code of chapter 7 sends", round(2047 + angle * 4096 / (2 * math.pi)), 2388)
expect("one tick in degrees", 360 / 4096, .088, 5e-4)
request, answers, write = 7 + 6 + 1, 6 * (2 + 1 + 1 + 1 + 4 + 1), 7 + 6 * (1 + 7) + 1
holds("bytes of one cycle: 14 + 60 + 56 = 130", (request, answers, write, request + answers + write) == (14, 60, 56, 130))
expect("ms on the wire at 1,000,000 bps", 130 * 10 / 1e6 * 1e3, 1.3)
expect("ms left at 500 Hz", 1000 / 500 - 1.3, .7)

# ------------------------------------------------------------------ interpolation: the closed form against a linear system
expect("100 Hz: line at 1 s, rad/s^2", (.1 - .5) / .01, -40)
expect("500 Hz", (.1 - .5) / .002, -200)


def solve(rows: list[list[float]]) -> list[float]:
    n = len(rows)
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(rows[r][i]))
        rows[i], rows[pivot] = rows[pivot], rows[i]
        rows[i] = [x / rows[i][i] for x in rows[i]]
        for r in range(n):
            if r != i:
                rows[r] = [a - rows[r][i] * b for a, b in zip(rows[r], rows[i], strict=True)]
    return [row[-1] for row in rows]


def cubic(p0: float, v0: float, p1: float, v1: float) -> list[float]:
    """The cubic over one second from its four conditions."""
    return solve([[1, 0, 0, 0, p0], [0, 1, 0, 0, v0], [1, 1, 1, 1, p1], [0, 1, 2, 3, v1]])


first, second = cubic(0, 0, .5, .3), cubic(.5, .3, .6, 0)
expect("acceleration before 1 s", 2 * first[2] + 6 * first[3], -1.8)
expect("and after", 2 * second[2], -.6)
expect("speed before 1 s", first[1] + 2 * first[2] + 3 * first[3], .3)
top = -first[2] / (3 * first[3])
expect("largest speed in the figure", 2 * first[2] * top + 3 * first[3] * top**2, .686, 5e-4)

# ------------------------------------------------------------------ the two programs
for name in ("interpolation", "tolerances"):
    run = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8", check=False)
    holds(f"{name}.py prints {name}.txt", run.returncode == 0 and run.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"))
printed = (CODE / "tolerances.txt").read_text(encoding="utf-8")
holds("no error with mock", re.search(r"^mock.*SUCCESSFUL.* 0\.000$", printed, re.MULTILINE) is not None)
holds("the servo is up to 0.030 rad late", re.search(r"^servo, .*SUCCESSFUL.* 0\.030$", printed, re.MULTILINE) is not None)
holds("at the wall with the defaults: SUCCESSFUL, 0.200 rad away", re.search(r"defaults +SUCCESSFUL +2\.00s +0\.200rad", printed) is not None)
holds("at the wall with tolerances: stopped at 0.88 s", re.search(r"wall, tolerances set PATH_TOLERANCE_VIOLATED +0\.88s", printed) is not None)
expect("0.2 rad in degrees", math.degrees(.2), 11, .5)

# ------------------------------------------------------------------ the figures
curves = [[tuple(map(float, p.split(","))) for p in points.split()] for points in re.findall(r'polyline points="([^"]+)"', (FIGURES / "rc-jtc-interp.svg").read_text(encoding="utf-8"))]


def at(coefficients: list[float], t: float) -> tuple[float, float]:
    return sum(c * t**k for k, c in enumerate(coefficients)), sum(k * c * t**(k - 1) for k, c in enumerate(coefficients) if k)


worst = [0.0, 0.0]
for k, (curve, left, unit) in enumerate(((curves[1], 70, 171.4 / .5), (curves[3], 470, 90 / .3))):
    for x, y in curve:
        t = (x - left) / 150
        worst[k] = max(worst[k], abs((310 - y) / unit - (at(first, t) if t <= 1 else at(second, t - 1))[k]))
expect("cubic positions in the figure, largest difference", worst[0], 0, .001)
expect("cubic speeds in the figure", worst[1], 0, .003)
tolerance = (FIGURES / "rc-tolerance.svg").read_text(encoding="utf-8")
dots = [(float(x), float(y)) for x, y in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)"', tolerance)]
for (x, y), t, error in zip(dots, (4.2, 2.6), (.02, .05), strict=True):
    expect(f"dot at {t} s", (x - 80) / 128, t, .001)
    expect(f"its error, by the line of 0.05 at y {dots[1][1]}", (310 - y) / (310 - dots[1][1]) * .05, error, .0001)

# ------------------------------------------------------------------ MoveIt, forwarding, the kernels
expect("MoveIt waits for a 4 s trajectory, s", 4 * 1.1 + .5, 4.9)
expect("cycles per command at 20 Hz", 100 / 20, 5)
expect("cycles of 1 kHz within 13,197 us", 13197 // 1000, 13)
expect("110 us of 1 ms, percent", 110 / 1000 * 100, 11)
expect("5 degrees in rad", math.radians(5), .09, .005)

# ------------------------------------------------------------------ the class's pages
for deck, page, words in (("field4", 6, ("sim_driver", "이것만")), ("field4", 8, ("0.05rad 넘게", "궤적을 멈춤")), ("field4", 10, ("/arm_controller/follow_joint_trajectory", "stalled", "reached_goal")),
                          ("field4", 49, ("드라이버 하나", "관절 궤적 액션")), ("makeup", 30, ("ros2_control", "6일차 서보 코드"))):
    text = re.sub(r"\s+", " ", json.loads((KIT.parent / "decks" / "data" / f"{deck}.json").read_text(encoding="utf-8"))["pages"][page - 1]["text"])
    holds(f"{deck} page {page}: {', '.join(words)}", all(w in text for w in words))
holds("the lesson has no dashes", not re.search("[–—]", LESSON))

print(f"\n{'OK' if not failed else 'DIFFERENT: ' + ', '.join(failed)}")
sys.exit(bool(failed))
