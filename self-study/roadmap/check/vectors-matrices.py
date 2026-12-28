"""Every number of the lesson vectors-matrices computed again, and what can be computed in a second way (standard library only).

    python check/vectors-matrices.py            prints what was computed; last line OK, or the values that differ

The values are those of our page. The program shown on the page (code/vectors-matrices/two_markers.py) uses NumPy; here
its printed text is compared with exact fractions instead.
"""
import math
import re
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FIGURES = HERE / "figures" / "vectors-matrices"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {float(value):.6g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, truth: bool) -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}")
    if not truth:
        failed.append(what)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def times(A, x):
    return tuple(dot(row, x) for row in A)


def product(A, B):
    return [[dot(row, column) for column in zip(*B, strict=True)] for row in A]


def turn(degrees: float):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return [[c, -s], [s, c]]


def solve(positions, pixels):
    """s and c of s x + c = pixel by subtraction, exact."""
    s = (pixels[1] - pixels[0]) / (positions[1] - positions[0])
    return s, pixels[0] - s * positions[0]


print("[goal]")
hand, goal = (F(3, 10), F(2, 10)), (F(6, 10), F(6, 10))
arrow = tuple(g - h for g, h in zip(goal, hand, strict=True))
length = math.hypot(*map(float, arrow))
expect("distance to the goal", length, 0.5)
unit = tuple(float(a) / length for a in arrow)
expect("unit x", unit[0], 0.6)
expect("unit y", unit[1], 0.8)
later = tuple(float(h) + 2 * 0.1 * u for h, u in zip(hand, unit, strict=True))
expect("after 2 s, x", later[0], 0.42)
expect("after 2 s, y", later[1], 0.36)
expect("distance left", math.hypot(float(goal[0]) - later[0], float(goal[1]) - later[1]), 0.3)
expect("distance left, second way: 0.5 m less 2 s at 0.1 m/s", length - 0.2, 0.3)
expect("question: distance", math.hypot(0.5, 1.2), 1.3)
expect("question: unit x", 0.5 / 1.3, 0.385, 5e-4)
expect("question: unit y", 1.2 / 1.3, 0.923, 5e-4)

print("\n[dot]")
expect("(3, 4) . (2, 1)", dot((3, 4), (2, 1)), 10)
g, u, n = (0, -98.1), (math.cos(math.radians(30)), 0.5), (-0.5, math.cos(math.radians(30)))
expect("weight of 10 kg", 10 * 9.81, 98.1)
expect("along the slope", dot(g, u), -49.05, 1e-6)
expect("along the slope, second way: m g sin 30", -98.1 * math.sin(math.radians(30)), -49.05, 1e-6)
expect("into the slope", dot(g, n), -84.96, 5e-3)
expect("both parts give the weight back", math.hypot(dot(g, u), dot(g, n)), 98.1)
expect("slope and level", dot(u, (1, 0)), 0.866, 5e-4)
expect("slope and its normal", dot(u, n), 0)
expect("goal behind the robot", dot((1, 0), (-0.6, 0.8)), -0.6)
expect("length of (-0.6, 0.8)", math.hypot(0.6, 0.8), 1)

print("\n[product]")
R30 = turn(30)
seen = times(R30, (2, 1))
expect("lidar x", seen[0], 1.232, 5e-4)
expect("lidar y", seen[1], 1.866, 5e-4)
expect("by columns, x", 2 * R30[0][0] + R30[0][1], 1.232, 5e-4)
expect("by angles: the lidar's bearing plus 30 degrees, x", math.sqrt(5) * math.cos(math.atan2(1, 2) + math.radians(30)), 1.232, 5e-4)
expect("by angles, y", math.sqrt(5) * math.sin(math.atan2(1, 2) + math.radians(30)), 1.866, 5e-4)
expect("distance", math.hypot(*seen), 2.236, 5e-4)

print("\n[order]")
R, D = [[0, -1], [1, 0]], [[2, 0], [0, 1]]
holds("DR", product(D, R) == [[0, -2], [1, 0]])
holds("RD", product(R, D) == [[0, -1], [2, 0]])
holds("DR (2, 1) = (-2, 2), one step after the other too", times(product(D, R), (2, 1)) == (-2, 2) == times(D, times(R, (2, 1))))
holds("RD (2, 1) = (-1, 4), one step after the other too", times(product(R, D), (2, 1)) == (-1, 4) == times(R, times(D, (2, 1))))
holds("(DR)R = D(RR)", product(product(D, R), R) == product(D, product(R, R)))
shape = product(R, [[1, 2, 3, 4], [5, 6, 7, 8]])
holds("(2x2)(2x4) is 2x4", (len(shape), len(shape[0])) == (2, 4))

print("\n[inverse]")
back = product([list(row) for row in zip(*R30, strict=True)], R30)
holds("R^T R = I for 30 degrees", all(abs(back[i][j] - (i == j)) < 1e-12 for i in range(2) for j in range(2)))
skewed = product([list(row) for row in zip(*D, strict=True)], D)
holds("the transpose is no inverse of D", skewed != [[1, 0], [0, 1]])
expect("s", solve((F(1, 10), F(3, 10)), (150, 250))[0], 500)
expect("c", solve((F(1, 10), F(3, 10)), (150, 250))[1], 100)
printed = (HERE / "code" / "vectors-matrices" / "two_markers.txt").read_text(encoding="utf-8").splitlines()
for line, second, want in zip(printed, (F(3, 10), F(101, 1000)), ((505, 99.5), (1500, 0)), strict=False):
    s, c = solve((F(1, 10), second), (150, 500 * second + 101))
    expect(f"s with one pixel off, markers 0.1 and {float(second)}", s, want[0])
    expect(f"c with one pixel off, markers 0.1 and {float(second)}", c, want[1])
    holds("the program printed the same", [float(v) for v in re.findall(r"= (-?[\d.]+)", line)] == [500, 100, *map(float, want)])
holds("two markers at one place: no solution", len(printed) == 3 and printed[2].endswith("Singular matrix"))
expect("determinant for one place", 0.1 * 1 - 1 * 0.1, 0)
expect("one pixel over 0.5 m", 1 / 0.5, 2)
expect("one pixel over 0.01 m", 1 / 0.01, 100, 1e-6)

print("\n[check]")
holds("question 1: (3, 1) turned left by 90 degrees", times(R, (3, 1)) == (-1, 3))
holds("question 1, answer b is the way back", times([[0, 1], [-1, 0]], (3, 1)) == (1, -3))

print("\n[figures]")
text = {name: re.sub(r"<[^>]+>", " ", (FIGURES / f"{name}.svg").read_text(encoding="utf-8")) for name in ("vector-add", "dot-slope", "matrix-columns", "calib-lines")}
for name, words in (("vector-add", "(0.42, 0.36)"), ("dot-slope", "49.05N"), ("dot-slope", "84.96N"), ("matrix-columns", "(1.232, 1.866)"), ("calib-lines", "(505, 99.5)"), ("calib-lines", "(1500, 0)")):
    holds(f"{name}.svg says {words}", words in text[name])


def lines(name: str):
    svg = (FIGURES / f"{name}.svg").read_text(encoding="utf-8")
    return [tuple(float(v) for v in m) for m in re.findall(r'<line x1="([\d.-]+)" y1="([\d.-]+)" x2="([\d.-]+)" y2="([\d.-]+)"', svg)]


ends = [(a, b, c, d) for a, b, c, d in lines("dot-slope") if abs(a - 265.2) < 0.2 and abs(b - 192.7) < 0.2]
drawn = sorted(round(math.hypot(c - a, d - b), 1) for a, b, c, d in ends)
holds(f"dot-slope.svg: the three arrows are as long as 49.05, 84.96 and 98.1 ({drawn})", len(drawn) == 3 and all(abs(drawn[i] / drawn[2] - want / 98.1) < 0.01 for i, want in enumerate((49.05, 84.96))))

print("\n" + (f"{len(failed)} values differ: " + "; ".join(failed) if failed else "OK"))
sys.exit(bool(failed))
