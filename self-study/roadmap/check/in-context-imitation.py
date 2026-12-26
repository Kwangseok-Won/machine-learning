"""Every number of the lesson in-context-imitation computed again, and the disputed statements by a second way.

    python check/in-context-imitation.py        standard library only; last line OK, or the values that differ

The values named "written" are those of our text. The tables of the paper (arXiv 2411.12633v2 and 2310.12238v1) are typed
in here as printed, and the averages are computed from them. What else comes from papers, slides, code and the blog is
not computed here: check/in-context-imitation.md names the place of each.
"""
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path
from statistics import mean

CHECK = Path(__file__).resolve().parent
FIGURES = CHECK.parent / "figures" / "in-context-imitation"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {float(value):.6g} (written {want:g})")
    if not good:
        failed.append(what)


def same(what: str, value: object, want: object) -> None:
    good = value == want
    print(f"{'ok ' if good else 'BAD'} {what}: {value}" + ("" if good else f" (written {want})"))
    if not good:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def shapes(name: str, tag: str) -> list[ET.Element]:
    return list(ET.parse(FIGURES / f"{name}.svg").iter(SVG + tag))


def says(name: str, *texts: str) -> None:
    labels = ["".join(t.itertext()).strip() for t in shapes(name, "text")]
    for text in texts:
        same(f"{name}.svg says '{text}'", text in labels, True)


# ------------------------------------------------------------------ learning again for every task
section("과제마다 다시 하는 학습")
expect("demonstrations for ten tasks", 10 * 50, 500)
expect("hours for ten tasks", 10 * 5, 50)
expect("700,000 trajectories against 50", 700_000 / 50, 14_000)

# ------------------------------------------------------------------ one rule, two demonstrations
section("같은 규칙에 시연 두 개")


def go(demo: tuple[float, float], now: float) -> float:
    """The rule of the text: stop as far from the object as the gripper stopped in the demonstration."""
    thing, hand = demo
    return now + (hand - thing)


expect("demonstration A", go((10, 13), 25), 28)
expect("demonstration B", go((10, 8), 25), 23)
squares = [r for r in shapes("same-rule", "rect") if r.get("width") == "16"]
fingers = [p.get("d").split() for p in shapes("same-rule", "path") if p.get("d").startswith("M ") and " V " in p.get("d") and " M " in p.get("d")]
places = [((float(r.get("x")) + 8), float(r.get("y")) + 18) for r in squares]
hands = [float(d[1]) + 7 for d in fingers]
for (x, base), hand, panel, want in zip(places, hands, (40, 440, 40, 440), ((10, 13), (25, 28), (10, 8), (25, 23)), strict=True):
    expect(f"same-rule.svg, ruler at {base:g}: object", (x - panel) / 11.6 + 5, want[0], 0.02)
    expect(f"same-rule.svg, ruler at {base:g}: gripper", (hand - panel) / 11.6 + 5, want[1], 0.02)

# ------------------------------------------------------------------ the graph
section("그래프")
OBJECT, GRIPPER = 16, 6
LOCAL = OBJECT + GRIPPER


def nodes(demos: int, scenes: int = 10, actions: int = 8) -> int:
    return (demos * scenes + 1 + actions) * LOCAL


expect("nodes of one small graph", LOCAL, 22)
expect("scenes read at once", 2 * 10, 20)
expect("nodes of the demonstrations", 2 * 10 * LOCAL, 440)
expect("nodes of the actions", 8 * LOCAL, 176)
expect("all nodes", nodes(2), 638)
expect("gripper nodes of two demonstrations", 2 * 10 * GRIPPER, 120)
expect("gripper nodes of five", 5 * 10 * GRIPPER, 300)
expect("times", 300 / 120, 2.5)
expect("all joined, two demonstrations", nodes(2) * (nodes(2) - 1), 406_406)
expect("nodes with five demonstrations", nodes(5), 1298)
expect("all joined, five", nodes(5) * (nodes(5) - 1), 1_683_506)
expect("times", nodes(5) * (nodes(5) - 1) / (nodes(2) * (nodes(2) - 1)), 4.1, 0.05)
expect("question: nodes with three demonstrations", nodes(3), 858)
expect("question: of the demonstrations", 3 * 10 * LOCAL, 660)
expect("question: gripper nodes", 3 * 10 * GRIPPER, 180)
says("graph", "노드의 수 440 + 22 + 176 = 638", "물체 노드 16 · 집게 노드 6", "context: 시연 N = 2개, 시연마다 장면 L = 10개", "행동 T = 8개")

# relative positions: the cup and the gripper moved together leave the edge as it was
cup, hand = (0.10, 0.20, 0.05), (0.10, 0.20, 0.08)
edge = [b - a for a, b in zip(cup, hand, strict=True)]
moved = [[v + d for v, d in zip(p, (0.31, -0.12, 0.02), strict=True)] for p in (cup, hand)]
expect("edge after moving both, largest change", max(abs(b - a - e) for a, b, e in zip(*moved, edge, strict=True)), 0, 1e-12)

# ------------------------------------------------------------------ attention
section("어텐션")
scores = (2.0, 0.5, 0.0)
powers = [math.exp(s) for s in scores]
for score, power, want in zip(scores, powers, (7.389, 1.649, 1.000), strict=True):
    expect(f"e to the {score}", power, want, 0.0005)
expect("their sum", sum(powers), 10.038, 0.0005)
for score, power, want in zip(scores, powers, (0.74, 0.16, 0.10), strict=True):
    expect(f"share of the score {score}", power / sum(powers), want, 0.005)
expect("numbers per head", 1024 / 16, 64)


def wave(delta: float, k: int) -> tuple[float, float]:
    return math.sin(2 ** k * math.pi * delta), math.cos(2 ** k * math.pi * delta)


WAVES = {0: ((0.707, 0.707), (0.729, 0.685), 0.031), 1: ((1.000, 0.000), (0.998, -0.063), 0.063), 2: ((0.000, -1.000), (-0.125, -0.992), 0.126)}
for k, (first, second, apart) in WAVES.items():
    for delta, want in ((0.25, first), (0.26, second)):
        for name, value, w in zip(("sin", "cos"), wave(delta, k), want, strict=True):
            expect(f"scale 2^{k}, {name} at {delta}", value, w, 0.0005)
    expect(f"scale 2^{k}, distance", math.dist(wave(0.25, k), wave(0.26, k)), apart, 0.0005)
distance = [math.dist(wave(0.25, k), wave(0.26, k)) for k in range(10)]
growth = [b / a for a, b in pairwise(distance)]
same("up to the scale 2^5 the distance nearly doubles", all(1.9 < g < 2.01 for g in growth[:5]), True)
same("from there on it does not", all(g < 1.8 for g in growth[5:]), True)
print("    growth from scale to scale:", " ".join(f"{g:.2f}" for g in growth))
expect("the largest distance stays under 2", max(distance), 2, 0.05)
expect("sin alone at the scale 2^1", abs(wave(0.26, 1)[0] - wave(0.25, 1)[0]), 0.002, 0.0005)
expect("the scale 2^9 repeats itself after 2 / 2^9", math.dist(wave(0.25, 9), wave(0.25 + 2 / 2 ** 9, 9)), 0, 1e-9)

# ------------------------------------------------------------------ noise on the action keeps the gripper's shape
section("잡음을 섞는 곳")
rng = random.Random(0)
KEYPOINTS = [(0.0, 0.0, 0.0), (0.0, 0.0, -0.06), (0.0, 0.04, 0.0), (0.0, 0.04, 0.04), (0.0, -0.04, 0.0), (0.0, -0.04, 0.04)]


def turn(points: list, axis: tuple, angle: float, shift: tuple) -> list:
    """Rodrigues' formula for every point, then a shift."""
    n = math.hypot(*axis)
    x, y, z = (a / n for a in axis)
    c, s = math.cos(angle), math.sin(angle)
    out = []
    for p in points:
        dot = p[0] * x + p[1] * y + p[2] * z
        cross = (y * p[2] - z * p[1], z * p[0] - x * p[2], x * p[1] - y * p[0])
        out.append(tuple(p[i] * c + cross[i] * s + (x, y, z)[i] * dot * (1 - c) + shift[i] for i in range(3)))
    return out


def bend(points: list, moved: list) -> float:
    """The largest change of a distance between two points."""
    n = len(points)
    return max(abs(math.dist(points[i], points[j]) - math.dist(moved[i], moved[j])) for i in range(n) for j in range(i))


action = turn(KEYPOINTS, tuple(rng.gauss(0, 1) for _ in range(3)), rng.gauss(0, 0.5), tuple(rng.gauss(0, 0.01) for _ in range(3)))
node = [tuple(v + rng.gauss(0, 0.01) for v in p) for p in KEYPOINTS]
expect("noise in the action (6 numbers): the shape changes by", bend(KEYPOINTS, action), 0, 1e-12)
same("noise in the nodes (18 numbers) bends the gripper", bend(KEYPOINTS, node) > 0.005, True)

# ------------------------------------------------------------------ one rigid motion for all nodes
section("집게의 모양 지키기")


def fit(before: list, after: list) -> tuple[float, tuple[float, float], tuple[float, float], tuple[float, float]]:
    """The rotation (degrees) and shift that lay the plane points `before` best on `after`, and the two centres."""
    p0, q0 = tuple(map(mean, zip(*before, strict=True))), tuple(map(mean, zip(*after, strict=True)))
    a = sum((p[0] - p0[0]) * (q[0] - q0[0]) + (p[1] - p0[1]) * (q[1] - q0[1]) for p, q in zip(before, after, strict=True))
    b = sum((p[0] - p0[0]) * (q[1] - q0[1]) - (p[1] - p0[1]) * (q[0] - q0[0]) for p, q in zip(before, after, strict=True))
    angle = math.atan2(b, a)
    turned = (p0[0] * math.cos(angle) - p0[1] * math.sin(angle), p0[0] * math.sin(angle) + p0[1] * math.cos(angle))
    return math.degrees(angle), (q0[0] - turned[0], q0[1] - turned[1]), p0, q0


def miss(before: list, after: list, degrees: float, shift: tuple[float, float]) -> float:
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return sum((p[0] * c - p[1] * s + shift[0] - q[0]) ** 2 + (p[0] * s + p[1] * c + shift[1] - q[1]) ** 2 for p, q in zip(before, after, strict=True))


BEFORE, AFTER = [(0, 0), (2, 0), (0, 1)], [(0.6, 0), (2.4, 0), (0.5, 1)]
angle, shift, centre, target = fit(BEFORE, AFTER)
for name, value, want in (("centre before, x", centre[0], 0.67), ("centre before, y", centre[1], 0.33), ("centre after, x", target[0], 1.17), ("centre after, y", target[1], 0.33)):
    expect(name, value, want, 0.005)
expect("rotation", angle, 0, 1e-9)
expect("shift to the right", shift[0], 0.5)
expect("shift upwards", shift[1], 0, 1e-12)
grid = min((miss(BEFORE, AFTER, d / 10, (x / 100, y / 100)), d / 10, x / 100, y / 100) for d in range(-50, 51, 5) for x in range(40, 61) for y in range(-10, 11))
same("the same by trying rotations and shifts", grid[1:], (0.0, 0.5, 0.0))
expect("A to B as answered", math.dist(AFTER[0], AFTER[1]), 1.8)
expect("A to B before and after the fit", math.dist(BEFORE[0], BEFORE[1]), 2)
expect("mean of 0.6, 0.4 and 0.5", mean((0.6, 0.4, 0.5)), 0.5)
angle, shift, *_ = fit(BEFORE, [(0.7, 0), (2.5, 0), (0.6, 1)])
expect("question: rotation", angle, 0, 1e-9)
expect("question: shift", shift[0], 0.6)
filled = [(float(c.get("cx")), float(c.get("cy"))) for c in shapes("node-align", "circle") if c.get("fill") != "none"]
for (x, y), (panel, want) in zip(filled, [(70, w) for w in AFTER] + [(430, w) for w in ((0.5, 0), (2.5, 0), (0.5, 1))], strict=True):
    expect(f"node-align.svg, panel {panel}: x", (x - panel) / 90, want[0], 1e-9)
    expect(f"node-align.svg, panel {panel}: y", (230 - y) / 110, want[1], 1e-9)
expect("numbers of a pose", 3 + 3, 6)
expect("numbers of six nodes", 6 * 3, 18)

section("움직임을 둘로")
around = 2 * 2 * math.sin(math.radians(3) / 2)
expect("a node 2 cm from the centre, turned by 3 degrees, moves", around, 0.10, 0.005)
expect("0.05 cm of 1 cm", 0.05 / 1, 0.05)
expect("0.05 cm of that", 0.05 / around, 0.5, 0.03)
expect("numbers per node", 3 + 3 + 1, 7)
expect("eight actions, cm", 8 * 1, 8)
expect("eight actions, degrees", 8 * 3, 24)

# ------------------------------------------------------------------ pseudo-demonstrations
section("pseudo-demonstration")
expect("M = 4: context", 4 - 1, 3)
expect("M = 4: choices of the answer", len([[d for d in range(4) if d != answer] for answer in range(4)]), 4)
boxes = [(float(r.get("x")) + float(r.get("width")) / 2, r.get("width")) for r in shapes("pseudo-demo", "rect") if r.get("width") in ("44", "30")]
paths = [[tuple(map(float, xy.split(","))) for xy in re.findall(r"[\d.]+,[\d.]+", p.get("d"))] for p in shapes("pseudo-demo", "path")]
first, second = [x for x, w in boxes if w == "44"], [x for x, w in boxes if w == "30"]
offsets = [[round(points[1][0] - a, 1), round(points[2][0] - a, 1), round(points[3][0] - b, 1), points[1][1], points[2][1], points[3][1]] for points, a, b in zip(paths, first, second, strict=True)]
same("pseudo-demo.svg: the points stand alike beside the objects in all three", offsets[0] == offsets[1] == offsets[2], True)

# table 1 of the paper: success with pseudo-demonstrations only / with 20 demonstrations of each of the twelve tasks on the left
TABLE1 = """
Open box|0.94 0.99|0.22 0.98|0.30 0.97|0.25 0.95
Close jar|0.58 0.93|0.00 0.06|0.00 0.11|0.00 0.22
Toilet seat down|0.85 0.93|0.40 0.88|0.54 0.85|0.38 0.83
Close microwave|1.00 1.00|0.55 0.60|0.72 0.87|0.76 1.00
Phone on base|0.98 1.00|0.51 0.50|0.48 0.51|0.28 0.55
Lift lid|1.00 1.00|0.82 0.82|0.90 0.91|0.88 0.94
Take umbrella out|0.88 0.91|0.42 0.64|0.90 0.90|0.75 0.89
Slide block|0.75 1.00|0.10 0.14|0.12 0.16|0.08 0.16
Push button|0.60 1.00|0.75 0.81|0.85 0.88|0.80 0.91
Basketball in hoop|0.66 0.97|0.02 0.09|0.00 0.06|0.03 0.07
Meat on grill|0.78 1.00|0.64 0.88|0.51 0.77|0.53 0.81
Flip switch|0.40 0.94|0.15 0.63|0.05 0.16|0.11 0.42
Slide buzzer|0.35 0.94|0.04 0.26|0.05 0.19|0.00 0.00
Plate out|0.81 0.97|0.26 0.55|0.11 0.52|0.31 0.40
Close laptop|0.91 0.95|0.64 0.65|0.45 0.57|0.53 0.72
Close box|0.77 0.99|0.81 1.00|0.89 0.88|0.42 0.41
Open jar|0.52 0.78|0.12 0.28|0.15 0.30|0.22 0.51
Toilet seat up|0.94 1.00|0.62 0.63|0.58 0.64|0.31 0.34
Meat off grill|0.77 0.9|0.75 0.64|0.76 0.33|0.80 0.30
Open microwave|0.23 0.56|0.00 0.13|0.00 0.02|0.00 0.00
Paper roll off|0.70 0.95|0.32 0.53|0.29 0.55|0.26 0.48
Put rubbish in bin|0.97 0.99|0.11 0.11|0.12 0.14|0.18 0.17
Put umbrella|0.31 0.37|0.35 0.34|0.41 0.28|0.28 0.39
Lamp on|0.42 0.41|0.00 0.00|0.00 0.00|0.00 0.00
"""
rows = {name: [tuple(map(float, cell.split())) for cell in cells] for name, *cells in (line.split("|") for line in TABLE1.strip().split("\n"))}
tasks = list(rows)
METHODS = ("Instant Policy", "BC-Z", "Vid2Robot", "GPT2")
same("tasks of the table", len(tasks), 24)
for what, names, k, wants in (("24 tasks, pseudo-demonstrations only", tasks, 0, (71, 36, 38, 34)), ("twelve with demonstrations added", tasks[:12], 1, (97, 59, 60, 65)),
                              ("the other twelve", tasks[12:], 1, (82, 43, 37, 31))):
    for m, want in enumerate(wants):
        expect(f"{what}: {METHODS[m]}", 100 * mean(rows[t][m][k] for t in names), want, 0.51)
expect("the other twelve before", 100 * mean(rows[t][0][0] for t in tasks[12:]), 64, 0.5)
expect("the first twelve before", 100 * mean(rows[t][0][0] for t in tasks[:12]), 79, 0.51)
same("the lamp stands on the right, without added demonstrations", tasks.index("Lamp on") >= 12, True)
expect("lamp before", 100 * rows["Lamp on"][0][0], 42, 1e-9)
expect("lamp after", 100 * rows["Lamp on"][0][1], 41, 1e-9)
expect("average less 71 points", 100 * mean(rows[t][0][0] for t in tasks) - 71, 0, 0.5)

# ------------------------------------------------------------------ demonstrations and new objects
section("시연의 수와 새 물체")
TABLE4 = {1: (2, 7, 7, 0), 2: (5, 8, 8, 0), 3: (10, 10, 9, 5), 4: (10, 10, 9, 7)}
averages = {n: 100 * sum(row) / 40 for n, row in TABLE4.items()}
for n, want in ((1, 40), (2, 52.5), (3, 85), (4, 90)):
    expect(f"{n} demonstrations", averages[n], want)
expect("question: successes", sum(TABLE4[3]), 34)
expect("question: points above one demonstration", averages[3] - averages[1], 45)
bars = [float(r.get("height")) for r in shapes("context-demos", "rect") if r.get("width") == "46"]
for height, want in zip(bars, averages.values(), strict=True):
    expect("context-demos.svg, a bar on the left", height / 2, want)
sides = [float(r.get("width")) for r in shapes("context-demos", "rect") if r.get("height") == "30"]
for width, want in zip(sides, (71, 26, 1), strict=True):
    expect("context-demos.svg, a bar on the right", width / 2.4, want, 1e-6)

section("먼저 나온 방법 (2310.12238, 표 2)")
for name, row, want in (("IGA", (14, 15, 8, 12, 11, 12), 80), ("ICP", (9, 14, 8, 0, 7, 2), 44), ("R-NDF", (7, 14, 4, 0, 4, 3), 36)):
    expect(name, 100 * sum(row) / 90, want, 0.5)

# ------------------------------------------------------------------ real robot
section("실물")
TABLE3 = {"Instant Policy": (9, 9, 7, 10, 8, 10, 10, 7, 8, 10, 10, 9, 5, 10, 10, 10), "BC-Z": (1, 5, 0, 2, 5, 1, 1, 0, 8, 2, 3, 0, 2, 10, 7, 8),
          "Vid2Robot": (3, 6, 0, 1, 7, 3, 4, 1, 9, 4, 3, 0, 1, 10, 7, 6), "GPT2": (1, 6, 0, 4, 5, 5, 5, 1, 0, 5, 5, 0, 0, 10, 5, 7)}
for name, want in (("Instant Policy", 88.75), ("BC-Z", 34.38), ("Vid2Robot", 40.63), ("GPT2", 36.88)):
    same(f"{name}: sixteen tasks", len(TABLE3[name]), 16)
    expect(name, 100 * sum(TABLE3[name]) / 160, want, 0.0051)
expect("successes", sum(TABLE3["Instant Policy"]), 142)
expect("the lowest task", min(TABLE3["Instant Policy"]), 5)

print("\n" + ("OK" if not failed else f"{len(failed)} differ: " + "; ".join(failed)))
sys.exit(bool(failed))
