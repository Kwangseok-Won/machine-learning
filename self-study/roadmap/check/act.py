"""Every number of the lesson act computed again, and the disputed statements by a second way.

    python check/act.py        standard library only; last line OK, or the values that differ

The values named "written" are those of our text. Numbers taken from papers, slides, model cards and LeRobot's code are
not computed here: check/act.md names the place of each. The small runs on the class's fork are not repeated here: they
are read from check/fork_runs.txt, the output of check/fork_runs.py (that script needs torch).
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path
from statistics import mean, median

CHECK = Path(__file__).resolve().parent
FIGURES = CHECK.parent / "figures" / "act"
SVG = "{http://www.w3.org/2000/svg}"
TIMES = "\N{MULTIPLICATION SIGN}"                                            # as the figures write it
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


def points(line: ET.Element) -> list[tuple[float, float]]:
    return [(float(x), float(y)) for x, y in (p.split(",") for p in line.get("points").split())]


def number(shape: ET.Element, key: str) -> float:
    return float(shape.get(key))


def says(name: str, *texts: str) -> None:
    labels = ["".join(t.itertext()).strip() for t in shapes(name, "text")]
    for text in texts:
        same(f"{name}.svg says '{text}'", text in labels, True)


def bars(name: str, skip: int = 1) -> list[ET.Element]:
    """The rectangles of a figure without its ground."""
    return shapes(name, "rect")[skip:]


def apart(a: list[float], b: list[float]) -> float:
    return max(abs(x - y) for x, y in zip(a, b, strict=True))


# ------------------------------------------------------------------ the robot and the chunk
section("로봇과 덩어리")
STEP = 1 / 50
expect("joints of two arms", 7 + 7, 14)
expect("one step in milliseconds", 1000 * STEP, 20)
expect("400 steps in seconds", 400 * STEP, 8, 1e-12)
expect("a chunk in milliseconds", 100 * 1000 * STEP, 2000)
expect("cells of a chunk", 100 * 14, 1400)
expect("Slot Battery, 24 of 25", 24 / 25, 0.96)
for rate in (0.96, 0.92, 0.88, 0.84, 0.64, 0.20):
    expect(f"25 trials can give {rate:.0%}", rate * 25 % 1, 0, 1e-9)
lines = shapes("chunking", "line")
upper = [x for x in lines if number(x, "y1") == 56]
expect("chunking.svg: marks of k = 1 stand for 4 decisions each", 400 / len(upper), 4, 0.01)


# ------------------------------------------------------------------ decisions and compounding error
section("결정 횟수와 오차 누적")


def first_mistake(epsilon: float, decisions: int) -> float:
    """Wrong decisions on average when the first mistake comes with this chance and everything after it is wrong too:
    the chance of each place of the first mistake times the decisions from there on."""
    return sum((1 - epsilon) ** place * epsilon * (decisions - place) for place in range(decisions))


def by_sum(epsilon: float, decisions: int) -> float:
    """The same as the text says it: the chance of at least one mistake up to each decision, added up."""
    return sum(1 - (1 - epsilon) ** t for t in range(1, decisions + 1))


EPSILON = 1 / 400
expect("epsilon", EPSILON, 0.0025)
for k, decisions, average, bound, steps in ((1, 400, 1, 400, 400), (10, 40, 0.1, 4, 40), (100, 4, 0.01, 0.04, 4)):
    expect(f"k = {k}: decisions", 400 / k, decisions)
    expect(f"k = {k}: wrong on average", decisions * EPSILON, average, 1e-12)
    expect(f"k = {k}: the bound", decisions ** 2 * EPSILON, bound, 1e-9)
    expect(f"k = {k}: the bound in steps", decisions ** 2 * EPSILON * k, steps, 1e-9)
expect("epsilon 0.01: the bound", 400 ** 2 * 0.01, 1600)
expect("epsilon 0.01: mistakes on average", 400 * 0.01, 4)
for epsilon, want in ((0.01, 303), (0.0025, 148)):
    expect(f"epsilon {epsilon}: wrong decisions when all after the first are wrong", first_mistake(epsilon, 400), want, 0.5)
    expect(f"epsilon {epsilon}: the same as the text adds it up", by_sum(epsilon, 400) - first_mistake(epsilon, 400), 0, 1e-9)
expect("question, k = 1", 200 ** 2 * 0.005, 200)
expect("question, k = 20: decisions", 200 / 20, 10)
expect("question, k = 20: the bound", 10 ** 2 * 0.005, 0.5)
expect("question: how much smaller", 200 / 0.5, 400)
towers = [number(b, "height") for b in bars("horizon", 2)[:6]]
expect("horizon.svg: six towers on a scale of tenfold steps", apart(towers, [48 * (math.log10(v) + 2) for v in (400, 400, 40, 4, 4, 0.04)]), 0, 0.06)


# ------------------------------------------------------------------ the time of one inference
section("추론 시간")
expect("k = 1: commands in a second", 1000 / 100, 10)
expect("k = 1: waiting for each command", 100 - 20, 80)
expect("time for one inference, k = 100 against 1", 2000 / 20, 100)
expect("pi-zero: 25 steps in seconds", 25 * STEP, 0.5)
expect("question: the smallest k", next(k for k in range(1, 100) if k * 20 >= 300), 15)


def gripper(k: int) -> tuple[list[float], int, int]:
    """Places of the gripper step by step, the step it reaches the cube, the step it first sees the pushed cube."""
    x, goal, places, seen = 0.0, 10.0, [], -1
    for step in range(200):
        cube = 14.0 if step >= 30 else 10.0
        if step % k == 0:                                                   # a new chunk: the plan leads to the cube as it is seen now
            if cube != goal:
                seen = step
            goal = cube
        places.append(x)
        if cube == 14.0 and abs(x - cube) < 1e-9:
            return places, step, seen
        x = min(x + 0.2, goal)
        x = round(x, 9)
    raise AssertionError("never there")


for k, arrives, sees, place in ((20, 70, 40, 8), (100, 120, 100, 10)):
    places, step, seen = gripper(k)
    expect(f"k = {k}: the gripper is at the cube at step", step, arrives)
    expect(f"k = {k}: the pushed cube is seen at step", seen, sees)
    expect(f"k = {k}: the gripper's place then", places[seen], place, 1e-6)
    expect(f"k = {k}: steps until the change is known", seen - 30, {20: 10, 100: 70}[k])
expect("the gripper when the cube is pushed", gripper(20)[0][30], 6, 1e-6)
expect("the gripper at step 50 with k = 100", gripper(100)[0][50], 10, 1e-6)
expect("70 steps in seconds", 70 * STEP, 1.4)
drawn = {("green" if "green" in p.get("stroke") else "blue" if "blue" in p.get("stroke") else "amber"): points(p) for p in shapes("open-loop", "polyline")}


def on_chart(places: list[float], lift: float) -> list[tuple[float, float]]:
    return [(80 + step * 500 / 120, 290 - 15 * x + lift) for step, x in enumerate(places)]


def on_line(corners: list[tuple[float, float]], x: float) -> float:
    a, b = next((a, b) for a, b in pairwise(corners) if a[0] - 0.1 <= x <= b[0] + 0.1)
    return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])


for k, color, lift in ((20, "green", 0), (100, "blue", 3)):                 # the blue line is drawn 3 px lower, so that both are seen
    way = on_chart(gripper(k)[0], lift)
    expect(f"open-loop.svg: the line of k = {k}", max(abs(on_line(drawn[color], x) - y) for x, y in way), 0, 0.35)


# ------------------------------------------------------------------ temporal ensembling
section("시간 앙상블")
expect("0.4 degrees a step, step 99", 0.4 * 100, 40)
expect("the jump against a usual step", 4.0 / 0.4, 10)


def weights(m: float, count: int) -> list[float]:
    return [math.exp(-m * i) for i in range(count)]


def merged(values: list[float], m: float) -> float:
    w = weights(m, len(values))
    return sum(a * b for a, b in zip(w, values, strict=True)) / sum(w)


HALF = 0.693
expect("exp(-0.693)", math.exp(-HALF), 0.5, 1e-4)
for x, want in ((0, 1), (0.01, 0.990), (0.02, 0.980), (0.693, 0.500), (0.99, 0.372), (1.386, 0.250)):
    expect(f"exp(-{x})", math.exp(-x), want, 0.0005)
expect("30, 32, 35 with 1, 0.5, 0.25: numerator", 30 + 0.5 * 32 + 0.25 * 35, 54.75)
for values, m, want in (([30, 32, 35], HALF, 31.29), ([30, 32, 35], 0.01, 32.32), ([30, 32, 35], 0, 32.33), ([20, 20, 26], HALF, 20.86), ([40, 44, 44], HALF, 41.71)):
    expect(f"{values} with m = {m}", merged(values, m), want, 0.005)
expect("with m = 0.01: numerator", 30 + 31.68 + 34.31, sum(a * b for a, b in zip(weights(0.01, 3), (30, 32, 35), strict=True)), 0.005)
expect("with m = 0.01: sum of the weights", sum(weights(0.01, 3)), 2.970, 0.0005)
expect("20, 20, 26: numerator", 20 + 10 + 6.5, 36.5)
expect("40, 44, 44: numerator", 40 + 22 + 11, 73)
expect("weights 2 and 1 on 30 and 36", (2 * 30 + 36) / 3, 32)
many = weights(0.01, 100)
expect("100 predictions: weight of the newest", many[-1], 0.37, 0.005)
expect("100 predictions: oldest against newest", many[0] / many[-1], 2.7, 0.02)
expect("100 predictions: share of the older half", sum(many[:50]) / sum(many), 0.62, 0.005)


def largest_change(m: float, k: int = 100) -> tuple[float, int]:
    """From some step on every new chunk says 4.0 degrees more. The largest change of the result in one step, and at which one."""
    results = [merged([0.0] * (k - new) + [4.0] * new, m) for new in range(k + 1)]
    changes = [b - a for a, b in pairwise(results)]
    return max(changes), changes.index(max(changes))


for m, want in ((0.0, 0.040), (0.01, 0.063), (HALF, 2.00), (5.0, 3.97)):
    expect(f"m = {m}: largest change in one step", largest_change(m)[0], want, 0.005 if want > 1 else 0.0005)
same("m = 5: steps until the jump comes back", largest_change(5.0)[1], 99)
expect("average success of Table I (the paper's 86, 32, 50, 20)", mean((86, 32, 50, 20)), 47, 1e-9)
first, second = (points(p) for p in shapes("chunk-jump", "polyline"))
scale = (first[0][1] - first[-1][1]) / (9 * 0.4)                             # px per degree, from the ten points of the first chunk
expect("chunk-jump.svg: the jump", (first[-1][1] - second[0][1]) / scale, 4.0, 0.02)
for name, m, x in (("m = 0.693", HALF, 0), ("m = 0.01", 0.01, 3)):
    heights = [number(b, "height") / 150 for b in bars("ensemble-weights")[x:x + 3]]
    expect(f"ensemble-weights.svg: bars of {name}", apart(heights, weights(m, 3)), 0, 0.001)
says("ensemble-weights", "m = 0.693", "m = 0.01")
says("temporal-ensembling", "가중치 (m = 0.693)", "= 54.75 ÷ 1.75 ≈ 31.29°")


# ------------------------------------------------------------------ the style of the demonstrations
section("시연의 style")
START, FALL = 12, 6
demos = {wait: [max(START - FALL * max(step - wait, 0), 0) for step in range(1, 5)] for wait in (0, 1, 2)}
same("the three demonstrations", demos, {0: [6, 0, 0, 0], 1: [12, 6, 0, 0], 2: [12, 12, 6, 0]})
average = [mean(column) for column in zip(*demos.values(), strict=True)]
same("their mean", average, [10, 6, 2, 0])
same("their median", [median(column) for column in zip(*demos.values(), strict=True)], [12, 6, 0, 0])
same("what the mean falls each step", [a - b for a, b in pairwise([START, *average])], [2, 4, 4, 2])


def square(a: list[float], b: list[float]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b, strict=True))


def absolute(a: list[float], b: list[float]) -> float:
    return sum(abs(x - y) for x, y in zip(a, b, strict=True))


for name, chunk, want in (("mean", average, (56, 8, 56, 40)), ("one step", demos[1], (72, 0, 72, 48)), ("at once", demos[0], (0, 72, 216, 96))):
    each = [square(chunk, demos[i]) for i in range(3)]
    same(f"squared errors of the chunk '{name}'", (*each, mean(each)), want)
for name, chunk, want in (("mean", average, (12, 4, 12)), ("one step", demos[1], (12, 0, 12))):
    same(f"absolute errors of the chunk '{name}'", tuple(absolute(chunk, demos[i]) for i in range(3)), want)
expect("mean chunk, average", 28 / 3, 9.33, 0.005)
for chunk, want in (([6, 0, 0, 0], (0, 24)), ([12, 12, 6, 0], (24, 0)), ([9, 6, 3, 0], (12, 12)), ([12, 0, 0, 0], (6, 18))):
    pair = absolute(chunk, demos[0]), absolute(chunk, demos[2])
    same(f"two demonstrations, chunk {chunk}", (*pair, mean(pair)), (*want, 12))
same("check question (2, 6)", [mean(c) for c in zip((4, 4), (0, 8), strict=True)], [2, 6])
even, uneven = [-20] * 5 + [20] * 5, [-20] * 6 + [20] * 4
for angle in range(-20, 21, 5):
    expect(f"5 and 5, sum of absolute errors at {angle}", sum(abs(angle - d) for d in even), 200)
for angle, want in ((-20, 160), (0, 200), (20, 240)):
    expect(f"6 and 4, sum of absolute errors at {angle}", sum(abs(angle - d) for d in uneven), want)
expect("6 and 4: the lowest place", min(range(-30, 31), key=lambda a: sum(abs(a - d) for d in uneven)), -20)
expect("5 and 5, squares at 0", mean((0 - d) ** 2 for d in even), 400)
expect("5 and 5: the lowest place of the squares", min(range(-30, 31), key=lambda a: mean((a - d) ** 2 for d in even)), 0)
curve, flat, tilted = (points(p) for p in shapes("l1-flat", "polyline"))
expect("l1-flat.svg: the squares", max(abs((280 - y) * 1300 / 192 - mean(((x - 180) / 4 - d) ** 2 for d in even)) for x, y in curve), 0, 0.5)
for name, line, given in (("5 and 5", flat, even), ("6 and 4", tilted, uneven)):
    expect(f"l1-flat.svg: absolute errors, {name}", max(abs(100 + (280 - y) * 100 / 76.8 - sum(abs((x - 510) / 4 - d) for d in given)) for x, y in line), 0, 0.5)
lines = [points(p) for p in shapes("style-chunks", "polyline")]
for name, line, want, lift in (("at once", lines[0], demos[0], 3), ("one step", lines[1], demos[1], 0), ("two steps", lines[2], demos[2], -3), ("mean", lines[3], average, 0)):
    heights = [(290 - y - lift) * 12 / 221.5 for _, y in line]
    expect(f"style-chunks.svg: {name}", apart(heights, [START, *want]), 0, 0.35)


# ------------------------------------------------------------------ KL and z
section("KL과 z")


def kl(mu: float, sigma: float = 1.0) -> float:
    return 0.5 * (mu ** 2 + sigma ** 2 - math.log(sigma ** 2) - 1)


def kl_by_sum(mu: float, sigma: float = 1.0, width: float = 0.001) -> float:
    """The definition: the mean of log q - log p under q, added up in small steps."""
    total, x = 0.0, mu - 10 * sigma
    while x < mu + 10 * sigma:
        q = math.exp(-((x - mu) / sigma) ** 2 / 2) / (sigma * math.sqrt(2 * math.pi))
        total += q * (-((x - mu) / sigma) ** 2 / 2 - math.log(sigma) + x ** 2 / 2) * width
        x += width
    return total


for mu, want in ((0, 0), (1, 0.5), (3, 4.5), (2, 2)):
    expect(f"KL at mu = {mu}", kl(mu), want)
    expect(f"KL at mu = {mu}, by its definition", kl_by_sum(mu), want, 1e-4)
    expect(f"ten times KL at mu = {mu}", 10 * kl(mu), {0: 0, 1: 5, 3: 45, 2: 20}[mu])
expect("sum instead of mean of the absolute errors", 100 * 14, 1400)
expect("mean length of 32 standard normal numbers", math.sqrt(2) * math.exp(math.lgamma(16.5) - math.lgamma(16)), 5.6, 0.05)
shorter = 1 - sum(math.exp(-4.5) * 4.5 ** i / math.factorial(i) for i in range(16))    # chi-square with 32 degrees below 9
print(f"    chance of a length under 3: {shorter:.1e}")
same("such a z is rare", shorter < 1e-4, True)
expect("question: 6 and 12 with equal weights", merged([6, 12], 0), 9)


# ------------------------------------------------------------------ the runs on the class's fork (recorded)
section("갈림길 실험의 기록")
runs = (CHECK / "fork_runs.txt").read_text(encoding="utf-8")


def rates(pattern: str) -> list[int]:
    return [int(m) for m in re.findall(pattern + r".*?success +(\d+)%", runs)]


same("MSE, one action", rates(r"mse chunk 1 demos 5:5"), [0])
same("MSE, chunks of 8", rates(r"mse chunk 8 demos 5:5"), [0])
same("MSE, both: every run hits the pillar", re.findall(r"^mse .*pillar +(\d+)%$", runs, re.MULTILINE), ["100", "100"])
same("L1, 5:5, one action, three seeds", rates(r"l1 chunk 1 demos 5:5"), [100, 100, 0])
same("... all three went where the text says", re.findall(r"l1 chunk 1 demos 5:5.*?left +(\d+)%", runs)[:2], ["0", "0"])
same("... the third hits the pillar every time", re.findall(r"l1 chunk 1 demos 5:5.*pillar +(\d+)%", runs), ["0", "0", "100"])
same("L1, 6:4, one action, three seeds", rates(r"l1 chunk 1 demos 6:4"), [100, 100, 100])
same("... all to the left", re.findall(r"l1 chunk 1 demos 6:4.*?left +(\d+)%", runs), ["100"] * 3)
same("L1 with chunks of 8, for the record", (rates(r"l1 chunk 8 demos 5:5"), rates(r"l1 chunk 8 demos 6:4")), ([0, 0, 100], [100, 100, 100]))
rows = re.findall(r"cvae beta ([\d.]+) seed (\d): mean z left +(-?[\d.]+) right +(-?[\d.]+) +KL at the start ([\d.]+), in all the data ([\d.]+) .*?z = 0: success +(\d+)%.*?pillar +(\d+)% +z of a side: (\d+)% / (\d+)% pillar (\d+)% / (\d+)%", runs)
same("style runs", len(rows), 15)
for beta, low, high, at_zero, at_side in (("0.01", 1.05, 1.4, 0, 1), ("0.1", 0.8, 1.3, 0, 5), ("1.0", 0, 0.01, 1, 1)):
    mine = [r for r in rows if r[0] == beta]
    means = [abs(float(v)) for r in mine for v in r[2:4]]
    same(f"beta {beta}: the means of z lie between {low} and {high}", low <= min(means) and max(means) <= high, True)
    if beta != "1.0":
        same(f"beta {beta}: the two sides lie on two sides of 0", all(float(r[2]) * float(r[3]) < 0 for r in mine), True)
    same(f"beta {beta}: seeds that succeed with z = 0", sum(r[6] == "100" for r in mine), at_zero)
    same(f"beta {beta}: seeds that succeed with the z of each side", sum(r[8] == r[9] == "100" for r in mine), at_side)
    same(f"beta {beta}: every result is all or nothing", {v for r in mine for v in (r[6], *r[8:10])} <= {"0", "100"}, True)
    same(f"beta {beta}: with z = 0 who fails hits the pillar", {(r[6], r[7]) for r in mine} <= {("0", "100"), ("100", "0")}, True)
    if beta != "1.0":
        same(f"beta {beta}: with the z of a side nobody hits the pillar", {v for r in mine for v in r[10:12]}, {"0"})
start = {b: mean(float(r[4]) for r in rows if r[0] == b) for b in ("0.01", "0.1", "1.0")}
whole = {b: mean(float(r[5]) for r in rows if r[0] == b) for b in ("0.01", "0.1", "1.0")}
for beta, near, everywhere in (("0.01", 1.65, 1.06), ("0.1", 0.89, 0.06), ("1.0", 0, 0)):
    expect(f"beta {beta}: KL at the start, mean of the seeds", start[beta], near, 0.0051)
    expect(f"beta {beta}: KL in all the data, mean of the seeds", whole[beta], everywhere, 0.0051)
seed0 = next(r for r in rows if r[0] == "0.1" and r[1] == "0")
same("beta 0.1, seed 0: means of z", (seed0[2], seed0[3]), (f"{-1.11:.2f}", "0.84"))


# ------------------------------------------------------------------ tokens and parameters
section("토큰과 파라미터")
rows_, columns = 480 // 32, 640 // 32
same("feature map", (rows_, columns, rows_ * columns), (15, 20, 300))
expect("tokens with one camera", 300 + 2, 302)
expect("tokens with four cameras", 4 * 300 + 2, 1202)
expect("tokens with two cameras", 2 * 300 + 2, 602)
expect("row 2, column 5", 20 * 2 + 5, 45)
for (r, c), want in (((0, 0), (0, 1, 0, 1)), ((2, 5), (0.909, -0.416, -0.959, 0.284)), ((5, 2), (-0.959, 0.284, 0.909, -0.416))):
    expect(f"position vector of row {r}, column {c}", apart([math.sin(r), math.cos(r), math.sin(c), math.cos(c)], list(want)), 0, 0.0005)
WIDTH, HIDDEN = 512, 3200
expect("layer 14 to 512", WIDTH * (14 + 1), 7680)
expect("layer 32 to 512", WIDTH * (32 + 1), 16896)
expect("scores of 302 tokens", 302 ** 2, 91204)
expect("scores of 1202 tokens", 1202 ** 2, 1444804)
expect("their ratio", 1202 ** 2 / 302 ** 2, 16, 0.2)
expect("numbers of a picture", 3 * 480 * 640, 921600)
expect("numbers of its tokens", 300 * 512, 153600)
says("feature-tokens", f"토큰 45 = 20 {TIMES} 2 + 5", f"사진의 숫자 921,600개 → 토큰 300개 {TIMES} 512 = 153,600개")


section("디코더")
scores = [2, 0, 1]
powers = [math.exp(s) for s in scores]
expect("powers", apart(powers, [7.389, 1.000, 2.718]), 0, 0.0005)
expect("their sum", sum(powers), 11.107, 0.0005)
share = [p / sum(powers) for p in powers]
expect("weights", apart(share, [0.665, 0.090, 0.245]), 0, 0.0005)
rounded = [0.665, 0.090, 0.245]
values = [(4, 2), (0, 0), (2, 6)]
for w, name in ((share, "exact"), (rounded, "as written")):
    out = [sum(a * v[i] for a, v in zip(w, values, strict=True)) for i in (0, 1)]
    expect(f"output of the attention, {name}", apart(out, [3.15, 2.80]), 0, 0.005)
    expect(f"joint value, {name}", 2 * out[0] - out[1] + 0.5, 4.0, 0.01)
expect("action head", 14 * (WIDTH + 1), 7182)
attention = 4 * WIDTH * WIDTH + 4 * WIDTH
wide = WIDTH * HIDDEN + HIDDEN + HIDDEN * WIDTH + WIDTH
expect("one attention", attention, 1050624)
expect("the two wide layers", wide, 3280512)
expect("one decoder layer with three layer norms", 2 * attention + wide + 3 * 2 * WIDTH, 5384832)
unused = 6 * 5384832
expect("six unused layers, in 10,000", unused / 1e4, 3231, 0.5)
expect("80 million without them, in 10,000", (80e6 - unused) / 1e4, 4770, 5)
expect("LeRobot's published model, in 10,000", 51685006 / 1e4, 5169, 0.5)
boxes = ["".join(t.itertext()).strip() for t in shapes("decoder-layers", "text")]
same("decoder-layers.svg: seven outputs", sum(bool(re.fullmatch(r"h[1-7]", b)) for b in boxes) >= 7, True)
says("decoder-head", "0.665", "0.090", "0.245")


section("학습")
expect("tokens of the CVAE encoder", 1 + 1 + 100, 102)
expect("mean and log variance", 32 + 32, 64)
expect("t = 350: demonstrated and filled", 400 - 350, 50)
expect("t = 320: demonstrated", 400 - 320, 80)
expect("t = 320: filled", 100 - 80, 20)

print("\n" + ("OK" if not failed else f"{len(failed)} differ: " + "; ".join(failed)))
sys.exit(bool(failed))
