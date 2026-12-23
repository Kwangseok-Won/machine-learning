"""Every number of the lesson behavior-cloning computed again, and every formula by a second way (standard library only).

    python check/behavior-cloning.py            prints what was computed; last line OK, or the values that differ

The values named "lesson" are those of the roadmap's lesson at 5dc3c08, "page" those of our text. The numbers taken
from papers, the dataset and LeRobot are not computed here: check/behavior-cloning.md names the place of each.
"""
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "figures" / "behavior-cloning"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


# ------------------------------------------------------------------ demonstrations
section("시연 데이터")
expect("pairs of one episode, 30 Hz for 8 s", 30 * 8, 240)
expect("half of a 3.5 m lane", 3.5 / 2, 1.75)
expect("d_L at 0.5 m to the left", 1.75 - 0.5, 1.25)
expect("d_R at 0.5 m to the left", 1.75 + 0.5, 2.25)
offsets = [0.5]
while offsets[-1] > 0:
    offsets.append(offsets[-1] - 0.25)
for step, (offset, d_left, d_right, angle) in enumerate(zip(offsets, (1.25, 1.50, 1.75), (2.25, 2.00, 1.75), (4, 2, 0), strict=True), 1):
    expect(f"step {step}: d_L", 1.75 - offset, d_left)
    expect(f"step {step}: d_R", 1.75 + offset, d_right)
    expect(f"step {step}: expert's angle, 4 degrees per 0.5 m", 4 * offset / 0.5, angle)
expect("frames per episode of the dataset", 11939 / 50, 239, 0.5)
expect("seconds per episode of the dataset", 11939 / 50 / 30, 8, 0.05)
expect("check question: 30 Hz, 10 s, 40 times", 30 * 10 * 40, 12000)

# ------------------------------------------------------------------ loss and gradient
section("손실과 기울기")
PAIRS = [(1.0, 4.0), (2.0, 8.0)]


def loss(w: float, b: float) -> float:
    return sum((w * x + b - a) ** 2 for x, a in PAIRS) / len(PAIRS)


def gradient(w: float, b: float) -> tuple[float, float]:
    n = len(PAIRS)
    return 2 / n * sum((w * x + b - a) * x for x, a in PAIRS), 2 / n * sum(w * x + b - a for x, a in PAIRS)


expect("the expert's rule a = 4x at 0.5 m (x = d_R - d_L)", 4 * (2.25 - 1.25), 4)
expect("the expert's rule a = 4x at 1 m", 4 * ((1.75 + 1) - (1.75 - 1)), 8)
expect("first loss", loss(0, 0), 40)
expect("first gradient of w", gradient(0, 0)[0], -20)
expect("first gradient of b", gradient(0, 0)[1], -12)
h = 1e-6
for w, b in ((0.0, 0.0), (1.0, 0.6), (4.0, 1.0), (2.3, -1.7)):                    # second way: finite differences
    expect(f"finite difference in w at ({w:g}, {b:g})", (loss(w + h, b) - loss(w - h, b)) / (2 * h), gradient(w, b)[0], 1e-6)
    expect(f"finite difference in b at ({w:g}, {b:g})", (loss(w, b + h) - loss(w, b - h)) / (2 * h), gradient(w, b)[1], 1e-6)
rows = {0: (0, 0, 40), 1: (1, 0.6, 17.46), 2: (1.66, 0.99, 7.72), 10: (2.9289, 1.6356, 0.29), 100: (3.4684, 0.8602, 0.075), 1000: (3.9993, 0.0012, 0.0000)}
w = b = 0.0
largest_b = (0.0, 0)
for step in range(1001):
    if step in rows:
        want = rows[step]
        expect(f"step {step}: w", w, want[0], 0.00006)
        expect(f"step {step}: b", b, want[1], 0.00006)
        expect(f"step {step}: loss", loss(w, b), want[2], 0.0051 if step in (2, 10) else 0.0006)
    largest_b = max(largest_b, (b, step))
    dw, db = gradient(w, b)
    w, b = w - 0.05 * dw, b - 0.05 * db
print(f"    b is largest after step {largest_b[1]}: {largest_b[0]:.4f}")
expect("b is largest", largest_b[0], 1.64, 0.005)
expect("second step: gradient of w", gradient(1, 0.6)[0], -13.2)
expect("second step: gradient of b", gradient(1, 0.6)[1], -7.8)
expect("second step: loss", (5.76 + 29.16) / 2, 17.46)
expect("check question: gradient of w at (4, 1)", gradient(4, 1)[0], 3)
expect("check question: gradient of b at (4, 1)", gradient(4, 1)[1], 2)
expect("check question: new b", 1 - 0.05 * 2, 0.9)


# ------------------------------------------------------------------ compounding error
section("오차 누적")


def drift(limit: float, push: float, steps: int) -> list[float]:
    y = [0.0]
    for _ in range(steps):
        beyond = max(0.0, y[-1] - limit)
        y.append(y[-1] + push + (beyond if y[-1] > limit + 1e-12 else 0.0))
    return y


path = drift(0.3, 0.1, 7)
for step, want in enumerate((0.0, 0.1, 0.2, 0.3, 0.4, 0.6, 1.0, 1.8)):
    expect(f"y after step {step}", path[step], want, 1e-9)
for k in range(1, 5):                                                                 # second way: closed form
    expect(f"closed form 0.2 + 0.1 * 2^{k}", 0.2 + 0.1 * 2 ** k, path[3 + k], 1e-9)
expect("first step beyond 1.75 m", next(i for i, y in enumerate(path) if y > 1.75), 7)
question = drift(0.4, 0.2, 5)
for step, want in enumerate((0.0, 0.2, 0.4, 0.6, 1.0, 1.8)):
    expect(f"check question: y after step {step}", question[step], want, 1e-9)
expect("check question: first step beyond 1.75 m", next(i for i, y in enumerate(question) if y > 1.75), 5)

# ------------------------------------------------------------------ distribution shift and the bound
section("distribution shift")
expect("T eps for 100 and 0.01", 100 * 0.01, 1)
expect("T^2 eps for 100 and 0.01", 100 ** 2 * 0.01, 100)
expect("T eps for 50 and 0.02", 50 * 0.02, 1)
expect("T^2 eps for 50 and 0.02", 50 ** 2 * 0.02, 50)


def wrong_steps(errors: list[float]) -> float:
    """Expected wrong steps when everything after the first mistake is wrong. errors[t] = chance of a first mistake at t."""
    clean, total = 1.0, 0.0
    for e in errors:
        clean *= 1 - e
        total += 1 - clean
    return total


even = wrong_steps([0.01] * 100)
expect("wrong steps when every step can start it with 1 %", even, 37, 0.5)
expect("the same in closed form", 100 - 0.99 * (1 - 0.99 ** 100) / 0.01, even, 1e-9)
generator = random.Random(0)
runs = 40000
total = 0
for _ in range(runs):                                                                 # third way: a simulation
    first = next((t for t in range(100) if generator.random() < 0.01), 100)
    total += 100 - first
expect("the same by simulation, 40,000 episodes", total / runs, even, 0.6)
expect("all mistakes in the first step", wrong_steps([1.0] + [0.0] * 99), 100)
worst = 0.0
for _ in range(2000):                                                                 # the bound T^2 eps on random cases
    length = generator.randint(2, 60)
    errors = [generator.random() ** generator.choice((1, 4, 12)) for _ in range(length)]
    worst = max(worst, wrong_steps(errors) / (length ** 2 * sum(errors) / length))
print(f"    wrong steps / (T^2 eps) on 2,000 random cases: at most {worst:.3f}")
if worst > 1:
    failed.append("the bound")
for first in range(1, 11):
    expect(f"T = 10, first mistake at step {first}", 10 - first + 1, 11 - first)
bars = [float(t.text) for t in ET.parse(FIGURES / "state-distribution.svg").iter(SVG + "text") if t.get("fill", "").startswith("var(--lf-amber") and re.fullmatch(r"\d+", t.text or "")]
expect("the histogram of 1000 steps adds up", sum(bars), 1000)

# ------------------------------------------------------------------ the action head
section("action head")
expect("numbers of a 224 x 224 photo", 224 * 224 * 3, 150528)
expect("input of the head", 512 + 7, 519)
hidden, output = 256 * (519 + 1), 7 * (256 + 1)
expect("parameters of the hidden layer", hidden, 133120)
expect("parameters of the output layer", output, 1799)
expect("parameters of the head", hidden + output, 134919)
expect("the same counted as matrices and biases", 519 * 256 + 256 + 256 * 7 + 7, 134919)


def resnet18(classes: int) -> int:
    """Parameters of ResNet-18 from its layers (He et al. 2015, table 1): convolutions, batch normalization, last layer."""
    count = 7 * 7 * 3 * 64 + 2 * 64
    before = 64
    for channels in (64, 128, 256, 512):
        for block in range(2):
            count += 3 * 3 * before * channels + 2 * channels + 3 * 3 * channels * channels + 2 * channels
            if block == 0 and before != channels:
                count += before * channels + 2 * channels
            before = channels
    return count + 512 * classes + classes


expect("parameters of ResNet-18, counted from its layers", resnet18(1000), 11689512)
expect("its last layer", 512 * 1000 + 1000, 513000)
expect("without the last layer", resnet18(1000) - 513000, 11176512)
inputs = (0.5, 1.0, 2.0)
z1 = sum(p * q for p, q in zip((1, -1, 0.5), inputs, strict=True)) + 0
z2 = sum(p * q for p, q in zip((2, -1, -0.5), inputs, strict=True)) + 0
expect("hidden neuron 1", max(0, z1), 0.5)
expect("hidden neuron 2 before ReLU", z2, -1)
expect("output", 2 * max(0, z1) + 3 * max(0, z2) + 1, 2)
expect("error against 2.5", 2 - 2.5, -0.5)
expect("its square", (2 - 2.5) ** 2, 0.25)

# ------------------------------------------------------------------ several joints
section("정규화")
errors = [2, -1, 3, 0, 1, -2, -10]
expect("sum of squares", sum(e * e for e in errors), 119)
expect("MSE of the seven", sum(e * e for e in errors) / 7, 17)
expect("share of the gripper", 100 / 7, 14.3, 0.05)
expect("gradient of the gripper", 2 / 7 * -10, -2.86, 0.005)
expect("gradient of joint 1", 2 / 7 * 2, 0.57, 0.005)
targets = [0.0] * 7
for j in (0, 6):                                                                      # second way: finite differences
    def mean_square(shift: float, j: int = j) -> float:
        out = [t + e for t, e in zip(targets, errors, strict=True)]
        out[j] += shift
        return sum((o - t) ** 2 for o, t in zip(out, targets, strict=True)) / 7
    expect(f"finite difference for output {j + 1}", (mean_square(h) - mean_square(-h)) / (2 * h), 2 / 7 * errors[j], 1e-6)
bars = ET.parse(FIGURES / "joint-errors.svg")
grid = {float(t.text.replace("−", "-")): float(t.get("y")) for t in bars.iter(SVG + "text") if t.get("text-anchor") == "end" and re.fullmatch(r"[−-]?\d+", t.text or "")}  # noqa: RUF001
per_degree = (max(grid.values()) - min(grid.values())) / (max(grid) - min(grid))
heights = {"amber": [], "blue": []}
zero = next(y for v, y in grid.items() if v == 0) - 4                                  # the label stands 4 units below its line
for rect in bars.iter(SVG + "rect"):
    tone = re.match(r"var\(--lf-(amber|blue)-f", rect.get("fill", ""))
    if tone and float(rect.get("width")) > 15:
        top, height = float(rect.get("y")), float(rect.get("height"))
        value = (zero - top if top < zero - 1 else -height) / per_degree
        heights[tone.group(1)].append(0.0 if height <= 1.5 else value)                  # a zero is drawn as a thin bar
drawn = [round(o - t) for t, o in zip(heights["amber"], heights["blue"], strict=True)]
expect("errors drawn in the figure differ from the text in", sum(a != b for a, b in zip(drawn, errors, strict=True)), 0)
STD_PAN, STD_GRIPPER = 44.56300727198868, 8.999043111627136                            # meta/stats.json of the dataset, "action"
expect("standard deviation of shoulder_pan", STD_PAN, 44.56, 0.005)
expect("standard deviation of the gripper", STD_GRIPPER, 9.0, 0.005)
expect("44.56 squared", 44.56 ** 2, 1986, 0.5)
expect("ratio of the squares", STD_PAN ** 2 / STD_GRIPPER ** 2, 24.5, 0.05)
expect("one standard deviation after standardization, shoulder_pan", (8.02 + STD_PAN - 8.02) / STD_PAN, 1, 1e-9)
expect("check question: sum", 9 + 1 + 1 + 0 + 0 + 1 + 9, 21)
expect("check question: MSE", 21 / 7, 3)

# ------------------------------------------------------------------ fewer numbers
section("사진 줄이기")
expect("photo and joints together", 150528 + 7, 150535)
raw = 256 * (150535 + 1)
expect("parameters of the first layer without a summary", raw, 38537216)
expect("as a multiple of the head", raw / 134919, 286, 0.5)
expect("parameters of the head when the photo is 4 numbers", 256 * (4 + 7 + 1) + 7 * (256 + 1), 4871)
expect("numbers of an 8 x 6 photo", 8 * 6 * 3, 144)


def mask_values(us: tuple[int, ...], vs: tuple[int, ...]) -> tuple[int, float, float, float]:
    """Area, centre and the direction of the long side; the direction from second moments (the second way)."""
    cells = [(u, v) for u in us for v in vs]
    n = len(cells)
    cu, cv = sum(u for u, _ in cells) / n, sum(v for _, v in cells) / n
    uu, vv, uv = (sum(f(u - cu, v - cv) for u, v in cells) / n for f in (lambda p, q: p * p, lambda p, q: q * q, lambda p, q: p * q))
    return n, cu, cv, math.degrees(0.5 * math.atan2(2 * uv, uu - vv)) % 180


for name, got, want in (("lying", mask_values((2, 3, 4, 5), (2, 3)), (8, 3.5, 2.5, 0)), ("standing", mask_values((5, 6), (1, 2, 3, 4)), (8, 5.5, 2.5, 90))):
    for label, value, wanted in zip(("area", "u", "v", "angle"), got, want, strict=True):
        expect(f"{name} object: {label}", value, wanted, 1e-9)

# ------------------------------------------------------------------ end-to-end
section("end-to-end")
expect("angle at u = 250", 40 + (60 - 40) * (250 - 200) / 100, 50)
expect("circumference with 3.14", 2 * 3.14 * 30, 188.4, 0.01)
expect("arc of 10 degrees", 188.4 * 10 / 360, 5.2, 0.05)
expect("arc with pi", math.radians(10) * 30, 5.2, 0.05)
expect("straight distance (chord)", 2 * 30 * math.sin(math.radians(5)), 5.2, 0.05)
expect("angle at u = 500 if the rule went on", 20 + 20 * (500 - 100) / 100, 100)
expect("check question: angle at u = 150", 20 + 20 * 50 / 100, 30)
expect("check question: error", 30 - 20, 10)

# ------------------------------------------------------------------ two answers
section("multimodal")
demos = [-20.0] * 5 + [20.0] * 5


def mse(value: float, answers: list[float]) -> float:
    return sum((value - a) ** 2 for a in answers) / len(answers)


for value, want in ((-20, 800), (-10, 500), (0, 400), (10, 500), (20, 800)):
    expect(f"MSE at {value} degrees", mse(value, demos), want)
grid_best = min((mse(v / 100, demos), v / 100) for v in range(-3000, 3001))[1]          # second way: search
expect("the value with the least MSE", grid_best, 0, 1e-9)
expect("gradient at 0", 2 / 10 * (5 * 20 + 5 * -20), 0)
uneven = [-20.0] * 7 + [20.0] * 3
expect("7 to 3: the mean", sum(uneven) / 10, -8)
expect("7 to 3: the value with the least MSE", min((mse(v / 100, uneven), v / 100) for v in range(-3000, 3001))[1], -8, 1e-9)
expect("7 to 3: MSE at -8", mse(-8, uneven), 336)
expect("7 to 3: MSE at -20", mse(-20, uneven), 480)
expect("500 to 500: the mean", sum([-20.0] * 500 + [20.0] * 500) / 1000, 0)
near = {-22: 2, -20: 5, -18: 3, 18: 3, 20: 5, 22: 2}
expect("demonstrations before the box", sum(near.values()), 20)
expect("their mean", sum(k * v for k, v in near.items()) / 20, 0)
counts = [int(t.text) for t in ET.parse(FIGURES / "action-histogram.svg").iter(SVG + "text") if t.get("fill", "").startswith("var(--lf-amber") and re.fullmatch(r"\d+", t.text or "")]
expect("the right histogram draws the table", sum(a != b for a, b in zip(counts[-6:], near.values(), strict=True)), 0)
expect("the left histogram", sum(counts[:-6]), 20)
expect("check question: 4 at -30, 6 at +20", (4 * -30 + 6 * 20) / 10, 0)

# ------------------------------------------------------------------ ways out
section("평균 피하기")
expect("input units of ALVINN", 30 * 32 + 8 * 32 + 1, 1217)
bins = {-20: 0.5, 20: 0.5, 0: 0.0}
expect("the bin with the highest chance is never 0 degrees", max(bins, key=bins.get) == 0, 0)

print()
print("OK" if not failed else "differs: " + "; ".join(failed))
sys.exit(1 if failed else 0)
