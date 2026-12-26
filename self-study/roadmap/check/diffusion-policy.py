"""Every number of the lesson diffusion-policy computed again, and the disputed statements by a second way.

    python check/diffusion-policy.py        standard library only; last line OK, or the values that differ

The values named "written" are those of our text. The denoising example is exact: the demonstrations are two points (or
one), so the best answer of the noise prediction network has a formula. Nothing is rounded on the way, only what is
written down. Numbers taken from papers, slides, model cards and code are not computed here: check/diffusion-policy.md
names the place of each. The small runs on the class's fork are read from check/fork_runs.txt.
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path
from statistics import mean

CHECK = Path(__file__).resolve().parent
FIGURES = CHECK.parent / "figures" / "diffusion-policy"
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


def points(line: ET.Element) -> list[tuple[float, float]]:
    return [(float(x), float(y)) for x, y in (p.split(",") for p in line.get("points").split())]


def says(name: str, *texts: str) -> None:
    labels = ["".join(t.itertext()).strip() for t in shapes(name, "text")]
    for text in texts:
        same(f"{name}.svg says '{text}'", text in labels, True)


def apart(a: list[float], b: list[float]) -> float:
    return max(abs(x - y) for x, y in zip(a, b, strict=True))


# ------------------------------------------------------------------ three heads
section("세 가지 head")
box = [-20] * 5 + [20] * 5
expect("mean of the box scene", mean(box), 0)
expect("the best single answer by trying", min((sum((a - d) ** 2 for d in box), a) for a in range(-30, 31))[1], 0)
for angle, want in ((-20, -19.5), (20, 20.5)):
    cell = math.floor(angle + 128)
    expect(f"middle of the cell of {angle}", cell - 128 + 0.5, want)
expect("cells of one degree", 256 / 256, 1)
expect("7 and 3", (7 * -20 + 3 * 20) / 10, -8)
expect("19 of 20", 19 / 20, 0.95)


# ------------------------------------------------------------------ the schedule and the scale of the actions
section("잡음 일정과 정규화")
BETA = [0.1, 0.2, 0.3, 0.4, 0.5]
KEPT = [math.prod(1 - b for b in BETA[:k]) for k in range(6)]                  # alpha bar, KEPT[0] = 1
SIGNAL, NOISE = [math.sqrt(a) for a in KEPT], [math.sqrt(1 - a) for a in KEPT]
expect("alpha bar 3", KEPT[3], 0.504)
for k, signal, noise in ((3, 0.71, 0.70), (5, 0.39, 0.92)):
    expect(f"k = {k}: share of the action", SIGNAL[k], signal, 0.005)
    expect(f"k = {k}: share of the noise", NOISE[k], noise, 0.005)
expect("400 after all five steps", 0.39 * 400, 156)


def cosine_schedule(steps: int = 100, most: float = 0.999) -> list[float]:
    """alpha bar of squaredcos_cap_v2: the squared cosine, with no single beta above 0.999."""
    def curve(t: float) -> float:
        return math.cos((t + 0.008) / 1.008 * math.pi / 2) ** 2
    kept = [1.0]
    for i in range(steps):
        kept.append(kept[-1] * (1 - min(1 - curve((i + 1) / steps) / curve(i / steps), most)))
    return kept


COSINE = cosine_schedule()
expect("100 steps, cosine: last share", math.sqrt(COSINE[100]), 0.0005, 0.00005)
expect("what is left of 400", 400 * math.sqrt(COSINE[100]), 0.2, 0.005)
expect("k = 99: share of the action", math.sqrt(COSINE[99]), 0.0156, 0.00005)
expect("k = 99: what is left of 400", 400 * math.sqrt(COSINE[99]), 6.2, 0.05)
for k, signal, noise in ((1, 1.000, 0.025), (25, 0.920, 0.391), (50, 0.703, 0.711), (75, 0.380, 0.925), (100, 0.0005, 1.000)):
    expect(f"cosine, k = {k}: action", math.sqrt(COSINE[k]), signal, 0.0005 if k < 100 else 0.00005)
    expect(f"cosine, k = {k}: noise", math.sqrt(1 - COSINE[k]), noise, 0.0005)


def scaled(a: float, low: float, high: float) -> float:
    return (a - low) / (high - low) * 2 - 1


def back(s: float, low: float = -20, high: float = 20) -> float:
    return (s + 1) / 2 * (high - low) + low


for angle, want in ((-20, -1), (-10, -0.5), (0, 0), (10, 0.5), (20, 1)):
    expect(f"{angle} degrees scaled", scaled(angle, -20, 20), want)
ticks = sorted({float(x.get("x1")) for x in shapes("normalize", "line") if x.get("x1") == x.get("x2")})
expect("normalize.svg: the ticks", apart([(x - 300) / 230 for x in ticks], [scaled(a, -20, 20) for a in (-20, -10, 0, 10, 20)]), 0, 1e-6)
expect("0.5 back", back(0.5), 10)
expect("question: 384 of 512", scaled(384, 0, 512), 0.5)
expect("question: -0.5 back", back(-0.5, 0, 512), 128)


# ------------------------------------------------------------------ the noise prediction of a perfect network
section("상자 장면의 잡음 추정")


def bell(x: float, middle: float, width: float) -> float:
    return math.exp(-((x - middle) / width) ** 2 / 2) / (width * math.sqrt(2 * math.pi))


def answer(a: float, k: int, demos: tuple[float, ...] = (-1, 1)) -> float:
    """The noise that the mean squared error asks for: the mean of the noises of all demonstrations, each as likely as a says."""
    heights = [bell(a, SIGNAL[k] * d, NOISE[k]) for d in demos]
    return sum(h * (a - SIGNAL[k] * d) / NOISE[k] for h, d in zip(heights, demos, strict=True)) / sum(heights)


def clean(a: float, k: int, demos: tuple[float, ...] = (-1, 1)) -> float:
    """The estimate of the action without noise that belongs to this answer."""
    return (a - NOISE[k] * answer(a, k, demos)) / SIGNAL[k]


def plus(a: float, k: int) -> float:
    """How likely +1 is where a has come from."""
    up, down = bell(a, SIGNAL[k], NOISE[k]), bell(a, -SIGNAL[k], NOISE[k])
    return up / (up + down)


expect("0.60 at k = 5: height of the bell of +1", bell(0.60, SIGNAL[5], NOISE[5]), 0.422, 0.0005)
expect("0.60 at k = 5: height of the bell of -1", bell(0.60, -SIGNAL[5], NOISE[5]), 0.243, 0.0005)
expect("0.60 at k = 5: chance of +1", plus(0.60, 5), 0.634, 0.0005)
expect("0.60 at k = 5: chance of -1", 1 - plus(0.60, 5), 0.366, 0.0005)
expect("0.60 at k = 5: estimate of the action", clean(0.60, 5), 0.268, 0.0005)
expect("the same from the two chances", 2 * plus(0.60, 5) - 1, clean(0.60, 5), 1e-12)
expect("0.60 at k = 5: answer in the box scene", answer(0.60, 5), 0.54, 0.005)
expect("the same from the rounded values", (0.60 - 0.39 * 0.268) / 0.92, 0.54, 0.005)
expect("0.60 at k = 5: answer on the straight road", answer(0.60, 5, (0,)), 0.65, 0.005)
expect("0.65 at k = 4: heights", apart([bell(0.65, s * SIGNAL[4], NOISE[4]) for s in (1, -1)], [0.474, 0.170]), 0, 0.0005)
expect("0.65 at k = 4: chance of +1", plus(0.65, 4), 0.736, 0.0005)
expect("0.65 at k = 4: written quotient", 0.474 / 0.644, 0.736, 0.0005)
expect("0.65 at k = 4: estimate", 2 * plus(0.65, 4) - 1, 0.472, 0.001)
expect("0.65 at k = 4: answer", answer(0.65, 4), 0.47, 0.005)


# ------------------------------------------------------------------ five steps back
section("다섯 단계")
for name, values, want in (("share to take away", [BETA[k - 1] / NOISE[k] for k in range(1, 6)], (0.32, 0.38, 0.43, 0.48, 0.54)),
                           ("back to size", [1 / math.sqrt(1 - b) for b in BETA], (1.05, 1.12, 1.20, 1.29, 1.41)),
                           ("size of the new noise", [math.sqrt(b) for b in BETA], (0.32, 0.45, 0.55, 0.63, 0.71))):
    expect(f"coefficients, {name}", apart(values, list(want)), 0, 0.005)


def chain(a: float, fresh: tuple[float, ...], demos: tuple[float, ...] = (-1, 1)) -> tuple[list[tuple[float, ...]], list[float]]:
    """The rows of the table (A, answer, share, rest, back to size, new noise, next A) and the places from k = 5 to k = 0."""
    rows, places = [], [a]
    for k, z in zip((5, 4, 3, 2, 1), (*fresh, 0.0), strict=True):
        said = answer(a, k, demos)
        share = BETA[k - 1] / NOISE[k] * said
        middle = (a - share) / math.sqrt(1 - BETA[k - 1])
        added = math.sqrt(BETA[k - 1]) * z
        rows.append((a, said, share, a - share, middle, added, middle + added))
        # the same step with the estimate of the clean action: the mean of the two bells that meet at step k - 1
        other = SIGNAL[k - 1] * BETA[k - 1] / (1 - KEPT[k]) * clean(a, k, demos) + math.sqrt(1 - BETA[k - 1]) * (1 - KEPT[k - 1]) / (1 - KEPT[k]) * a
        assert abs(other - middle) < 1e-12, "the two forms of the step differ"
        a = middle + added
        places.append(a)
    return rows, places


up = ((0.60, 0.54, 0.29, 0.31, 0.44, 0.21, 0.65), (0.65, 0.47, 0.22, 0.42, 0.55, -0.13, 0.42), (0.42, 0.05, 0.02, 0.40, 0.48, 0.11, 0.59),
      (0.59, -0.41, -0.15, 0.74, 0.83, 0.09, 0.92), (0.92, -0.10, -0.03, 0.95, 1.00, 0, 1.00))
down = ((-0.40, -0.36, -0.19, -0.21, -0.29, -0.28, -0.57), (-0.57, -0.41, -0.20, -0.38, -0.49, 0.19, -0.30), (-0.30, -0.02, -0.01, -0.29, -0.35, 0.11, -0.24),
        (-0.24, 0.54, 0.20, -0.44, -0.50, -0.04, -0.54), (-0.54, 1.29, 0.41, -0.95, -1.00, 0, -1.00))
Z_UP, Z_DOWN = (0.3, -0.2, 0.2, 0.2), (-0.4, 0.3, 0.2, -0.1)
rows_up, way_up = chain(0.60, Z_UP)
rows_down, way_down = chain(-0.40, Z_DOWN)
_, way_road = chain(0.60, Z_UP, (0,))
for name, rows, table in (("from 0.60", rows_up, up), ("from -0.40", rows_down, down)):
    for k, row, want in zip((5, 4, 3, 2, 1), rows, table, strict=True):
        expect(f"{name}, k = {k}: the seven numbers of the row", apart(list(row), list(want)), 0, 0.00501)
expect("first row, step by step with rounded values", 0.60 - 0.54 * 0.54, 0.31, 0.005)
expect("... back to size", 0.31 * 1.41, 0.44, 0.005)
expect("... with the new noise", 0.44 + 0.71 * 0.3, 0.65, 0.005)
expect("the straight road", apart(way_road, [0.60, 0.56, 0.18, 0.20, 0.15, 0]), 0, 0.005)
expect("the end of the first chain in degrees", back(way_up[-1]), 20, 0.001)
expect("the end of the second chain in degrees", back(way_down[-1]), -20, 0.005)
drawn = [points(p) for p in shapes("denoise-paths", "polyline")]
for name, line, way in zip(("box, run A", "box, run B", "straight road"), drawn, (way_up, way_down, way_road), strict=True):
    expect(f"denoise-paths.svg: {name}", apart([(155 - y) / 88.5 for _, y in line], way), 0, 0.001)
says("reverse-flow", "0.60 \N{MINUS SIGN} 0.54 \N{MULTIPLICATION SIGN} 0.54", "= 0.31", "= 0.44", "= 0.65")
expect("question: A3", 0.71 * 0 + 0.70 * -1, -0.70)
expect("question: loss", (-1 - -0.8) ** 2, 0.04)


# ------------------------------------------------------------------ chunks
section("덩어리")
expect("eight steps on one side", 2 * 0.5 ** 8, 0.008, 0.0005)
expect("2 of 256", 2 / 256, 2 * 0.5 ** 8)
expect("numbers of a PushT chunk", 16 * 2, 32)
expect("question: numbers of a chunk", 16 * 7, 112)
table = (((0.60, 0.54, 0.3), (0.29, 0.31, 0.44, 0.21, 0.65)), ((0.20, 0.10, 0), (0.05, 0.15, 0.21, 0, 0.21)), ((-0.30, -0.20, -0.1), (-0.11, -0.19, -0.27, -0.07, -0.34)))
for (a, said, z), want in table:
    share = BETA[4] / NOISE[5] * said
    middle = (a - share) / math.sqrt(0.5)
    added = math.sqrt(0.5) * z
    expect(f"three actions, {a}", apart([share, a - share, middle, added, middle + added], list(want)), 0, 0.0075)
walk = [0]
for sign in "+--++-+-":
    walk.append(walk[-1] + (1 if sign == "+" else -1))
expect("mode-switch.svg: the way of + - - + + - + -", apart([(x - 154) / 22 for x, _ in points(shapes("mode-switch", "polyline")[0])], walk), 0, 1e-6)
panels = shapes("chunk-denoise", "polyline")
same("chunk-denoise.svg: 16 actions in every line", {len(points(p)) for p in panels}, {16})
last, demo = points(panels[-1]), [points(p) for p in panels[-3:-1]]
expect("chunk-denoise.svg: the last chunk lies on a demonstration", min(max(abs(a[1] - b[1]) for a, b in zip(last, d, strict=True)) for d in demo), 0, 3)


# ------------------------------------------------------------------ the receding horizon
section("일부만 실행하기")
expect("8 steps at 10 a second", 8 / 10, 0.8)
expect("change at step 2, 15 steps", (15 - 2) / 10, 1.3)
expect("change at step 2, 8 steps", (8 - 2) / 10, 0.6)
expect("32 steps", 32 / 10, 3.2)
expect("steps ahead of now with 2 observations and horizon 16", 16 - 2 + 1, 15)
expect("the end of that chunk", -1 + 16 - 1, 14)
expect("LeRobot's defaults: most steps to run", 64 - 2 + 1, 63)
expect("question: thrown away behind the 4 steps", 14 - 3, 11)
expect("question: interval", 4 / 10, 0.4)
expect("question: thrown away", 16 - 4, 12)
expect("question: delay", (4 - 3) / 10, 0.1)
w = [math.exp(-0.01 * i) for i in range(3)]
expect("ACT's mean of +20, -20, +20", sum(a * b for a, b in zip(w, (20, -20, 20), strict=True)) / sum(w), 6.67, 0.005)
expect("... numerator", 20 - 20 * w[1] + 20 * w[2], 19.8, 0.005)
expect("... weights", sum(w), 2.970, 0.0005)
cells = [r for r in shapes("receding-horizon", "rect") if r.get("width") == "18"]                      # a cell of step s starts at 87 + 20 s
for now, top in ((0, 74), (8, 160)):
    row = sorted((round((float(r.get("x")) - 87) / 20), "none" if r.get("fill") == "none" else "run" if "blue-f" in r.get("fill") else "left") for r in cells if float(r.get("y")) == top + 24)
    same(f"receding-horizon.svg: the chunk made at step {now}", row, [(now - 1, "none")] + [(now + k, "run") for k in range(8)] + [(now + k, "left") for k in range(8, 15)])
    same(f"receding-horizon.svg: the observations at step {now}", sorted(round((float(r.get("x")) - 87) / 20) for r in cells if float(r.get("y")) == top), [now - 1, now])
says("act-vs-dp", "실행: 19.8 ÷ 2.970 = 6.67°")
cells = [r for r in shapes("act-vs-dp", "rect") if r.get("width") == "14" and r.get("y") == "229"]        # the cell of step t + s starts at 323 + 16 s
row = sorted((round((float(r.get("x")) - 323) / 16), "none" if r.get("fill") == "none" else "run") for r in cells)
same("act-vs-dp.svg: the chunk made at step t - 2 skips its first action and runs eight", row, [(-3, "none")] + [(s, "run") for s in range(-2, 6)])
same("act-vs-dp.svg: 16 steps from t - 3 on", [((float(r.get("x")) - 322) / 16, float(r.get("width")) / 16) for r in shapes("act-vs-dp", "rect") if r.get("width") == "256"], [(-3, 16)])


# ------------------------------------------------------------------ the runs on the class's fork (recorded)
section("갈림길 실험의 기록")
runs = (CHECK / "fork_runs.txt").read_text(encoding="utf-8")


def rates(pattern: str) -> list[int]:
    return [int(m) for m in re.findall(pattern + r".*?success +(\d+)%", runs)]


def hits(pattern: str) -> list[int]:
    return [int(m) for m in re.findall(pattern + r".*?pillar +(\d+)%", runs)]


same("the class's own run, one action at a time (deck: 92, 47, 2.8)", re.findall(r"diffusion chunk 1 seed 0 DDPM 50 .*?success +(\d+)% +left +(\d+)% +changes +([\d.]+)", runs), [("92", "47", "2.7")])
for how, want, average in (("DDPM 50", [94, 96, 97], 96), ("DDIM 50", [91, 83, 88], 87), ("DDIM 10", [83, 82, 84], 83), ("DDIM 5", [75, 79, 79], 78), ("DDIM 2", [65, 51, 56], 57), ("DDIM 1", [0, 0, 1], 0),
                           ("temporal ensembling", [62, 78, 74], 71), ("first action of a new chunk each step", [76, 93, 85], 85)):
    found = rates(rf"diffusion chunk 8 seed \d {how}\b")
    same(f"chunks of 8, {how}", found, want)
    expect(f"chunks of 8, {how}: mean", mean(found), average, 0.5)
same("temporal ensembling: who fails hits the pillar", [a + b for a, b in zip(rates(r"chunk 8 seed \d temporal"), hits(r"chunk 8 seed \d temporal"), strict=True)], [100, 100, 100])
more = [mean(hits(rf"diffusion chunk 8 seed \d {how}\b")) for how in ("DDPM 50", "DDIM 50", "DDIM 10", "DDIM 5", "DDIM 2")]
same(f"fewer steps, more hits of the pillar: {[round(m, 1) for m in more]}", more == sorted(more), True)
one = rates(r"diffusion chunk 8 seed \d DDIM 1\b"), hits(r"diffusion chunk 8 seed \d DDIM 1\b")
same(f"one step: most runs neither hit the pillar nor arrive (hits {one[1]})", all(s + h < 50 for s, h in zip(*one, strict=True)), True)
same("one action at a time, one step", rates(r"diffusion chunk 1 seed \d DDIM 1\b"), [0, 80, 97])
sides = re.findall(r"side of its start noise: DDIM 50 (\d+)%, DDPM 50 (\d+)%", runs)
same("the side of the start noise, DDPM", (min(int(s[1]) for s in sides), max(int(s[1]) for s in sides)), (52, 53))
same("the side of the start noise, DDIM", (min(int(s[0]) for s in sides), max(int(s[0]) for s in sides)), (91, 98))
linear = [1e-4 + (0.2 - 1e-4) * i / 49 for i in range(50)]
last_share = math.sqrt(math.prod(1 - b for b in linear))
expect("last share of the class's schedule", last_share, 0.068, 0.0005)
expect("errors grow by", 1 / last_share, 15, 0.5)


# ------------------------------------------------------------------ the image encoder and the network
section("인코더와 잡음 예측기")


def corner(cells: list[list[float]]) -> tuple[float, float, float, float]:
    """Spatial softmax of a 3 by 3 map: the largest and the smallest chance, and the expected place."""
    total = sum(math.exp(v) for row in cells for v in row)
    chance = [[math.exp(v) / total for v in row] for row in cells]
    x = sum(chance[r][c] * (c - 1) for r in range(3) for c in range(3))
    y = sum(chance[r][c] * (r - 1) for r in range(3) for c in range(3))
    return max(map(max, chance)), min(map(min, chance)), x, y


high, low, x, y = corner([[0, 0, 2], [0, 0, 0], [0, 0, 0]])
expect("sum of the powers", math.exp(2) + 8, 15.389, 0.0005)
expect("chance of the high cell", high, 0.480, 0.0005)
expect("chance of the others", low, 0.065, 0.0005)
expect("x", x, 0.415, 0.0005)
expect("y", y, -0.415, 0.0005)
expect("x from the rounded chances", 0.610 - 0.195, 0.415)
expect("question: the middle cell", max(abs(v) for v in corner([[0, 0, 0], [0, 2, 0], [0, 0, 0]])[2:]), 0, 1e-12)
dot = next(c for c in shapes("spatial-softmax", "circle") if c.get("r") == "7")
expect("spatial-softmax.svg: the dot", apart([(float(dot.get("cx")) - 484) / 60, (float(dot.get("cy")) - 119) / 60], [x, y]), 0, 0.001)
expect("numbers of one picture and the fingertip", 32 * 2 + 2, 66)
expect("two observations", 66 * 2, 132)
expect("with the step number", 132 + 128, 260)


def smooth(values: list[float], kernel: tuple[float, ...] = (0.25, 0.5, 0.25)) -> list[float]:
    padded = [0, *values, 0]
    return [sum(k * padded[i + j] for j, k in enumerate(kernel)) for i in range(len(values))]


same("the kernel on 0 0 4 0 0 0", smooth([0, 0, 4, 0, 0, 0]), [0, 1, 2, 1, 0, 0])
same("question: the middle of 2 2 2 2", smooth([2, 2, 2, 2])[1:3], [2, 2])


# ------------------------------------------------------------------ DDIM
section("DDIM")


def jump(a: float, stops: tuple[int, ...]) -> list[tuple[int, float, float, float]]:
    """(k, A, answer, estimate) at every stop; the last estimate is the result."""
    rows = []
    for k, after in pairwise(stops):
        said, guess = answer(a, k), clean(a, k)
        rows.append((k, a, said, guess))
        a = SIGNAL[after] * guess + NOISE[after] * said if after else guess
    return rows


three, two, once = jump(0.60, (5, 3, 1, 0)), jump(0.60, (5, 2, 0)), jump(0.60, (5, 0))
for name, rows, want in (("5 3 1 0", three, ((0.60, 0.54, 0.27), (0.57, 0.13, 0.67), (0.68, -0.85, 1.00))), ("5 2 0", two, ((0.60, 0.54, 0.27), (0.51, -0.50, 0.91)))):
    for row, numbers in zip(rows, want, strict=True):
        expect(f"{name}, k = {row[0]}", apart(list(row[1:]), list(numbers)), 0, 0.005)
expect("three steps in degrees", back(three[-1][3]), 20, 0.05)
expect("two steps in degrees", back(two[-1][3]), 18.3, 0.05)
expect("... from the written estimate", 1.914 / 2 * 40 - 20, 18.3, 0.05)
expect("one step in degrees", back(once[-1][3]), 5.4, 0.05)
expect("... from the written estimate", 1.268 / 2 * 40 - 20, 5.4, 0.05)
expect("0.51 at k = 2: chance of +1", plus(two[1][1], 2), 0.957, 0.0005)
expect("0.51 at k = 2: estimate", two[1][3], 0.914, 0.0005)
levels = {"tick": way_up, "red": [0.60, once[-1][3]], "amber": [0.60, two[1][1], two[-1][3]], "blue": [0.60, three[1][1], three[2][1], three[-1][3]]}
for line in shapes("ddim-jump", "polyline"):
    color = line.get("stroke").removeprefix("var(--lf-").split(",")[0]
    expect(f"ddim-jump.svg: the {color} line", apart([1 - (y - 56) / 225 for _, y in points(line)], levels.pop(color)), 0, 0.002)
same("ddim-jump.svg: all four lines were there", levels, {})
expect("100 steps of 0.01 s", 100 * 0.01, 1)
expect("question: 100 steps of 0.02 s", 100 * 0.02, 2)
expect("question: 10 steps of 0.02 s", 10 * 0.02, 0.2, 1e-12)


# ------------------------------------------------------------------ PushT
section("PushT")
expect("question: score", 0.76 / 0.95, 0.80)
expect("covered 0.91, score", 0.91 / 0.95, 0.96, 0.005)
expect("a score of 0.95 needs", 0.95 * 0.95, 0.9025)
widths = [float(r.get("width")) for r in shapes("pusht", "rect") if r.get("x") == "428"]
expect("pusht.svg: the bars", apart([w / 1.1 for w in widths], [100, 95, 80, 65, 15, 20, 0]), 0, 1)

# the average gain of 46.9 %, from the tables 1, 2 and 4 of the paper (mean of the last ten checkpoints; the best older
# method first, then the better of the two diffusion policies): state, images, and the tasks of several stages
STATE = {"Lift ph": (0.96, 1.00), "Lift mh": (0.99, 1.00), "Can ph": (0.91, 1.00), "Can mh": (0.90, 0.96), "Square ph": (0.73, 0.93), "Square mh": (0.59, 0.82), "Transport ph": (0.47, 0.84), "Transport mh": (0.20, 0.46),
         "ToolHang ph": (0.31, 0.87), "Push-T ph": (0.84, 0.91)}
IMAGE = {"Lift ph": (0.96, 1.00), "Lift mh": (0.95, 1.00), "Can ph": (0.88, 0.98), "Can mh": (0.90, 0.98), "Square ph": (0.59, 0.92), "Square mh": (0.38, 0.84), "Transport ph": (0.62, 0.93), "Transport mh": (0.24, 0.69),
         "ToolHang ph": (0.49, 0.73), "Push-T ph": (0.64, 0.84)}
STAGES = {"BlockPush p1": (0.96, 0.99), "BlockPush p2": (0.71, 0.94), "Kitchen p1": (1.00, 1.00), "Kitchen p2": (0.93, 1.00), "Kitchen p3": (0.74, 1.00), "Kitchen p4": (0.44, 0.99)}
gains = [(name, new / old - 1) for table in (STATE, IMAGE, STAGES) for name, (old, new) in table.items()]
expect("average gain with the mixed-human data", 100 * mean(g for _, g in gains), 46.7, 0.05)
expect("average gain without it", 100 * mean(g for name, g in gains if "mh" not in name), 39.7, 0.05)

print("\n" + ("OK" if not failed else f"{len(failed)} differ: " + "; ".join(failed)))
sys.exit(bool(failed))
