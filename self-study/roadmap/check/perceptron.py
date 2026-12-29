"""Every number of the lesson perceptron computed again, and every formula by a second way (standard library only).

    python check/perceptron.py      prints what was computed; last line OK, or the values that differ

Numbers taken from papers, manuals and code are not computed here: check/perceptron.md names the place of each.
"""
import math
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "perceptron"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []
INPUTS = [(0, 0), (0, 1), (1, 0), (1, 1)]
ANSWERS = {"AND": (0, 0, 0, 1), "OR": (0, 1, 1, 1), "XOR": (0, 1, 1, 0)}


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.8g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def texts(name: str) -> str:
    return "\n".join("".join(e.itertext()) for e in ET.parse(FIGURES / f"{name}.svg").getroot().iter(SVG + "text"))


def answers(w1: float, w2: float, b: float) -> tuple[int, ...]:
    return tuple(int(w1 * x1 + w2 * x2 + b > 0) for x1, x2 in INPUTS)


def train(name: str, rate: str, start=("0", "0", "0"), epochs: int = 1000):
    """The rule of the lesson with exact fractions: per epoch (misses, numbers at its end), and the steps that missed."""
    w1, w2, b = map(Fraction, start)
    eta, rows, missed = Fraction(rate), [], []
    for epoch in range(epochs):
        misses = 0
        for k, ((x1, x2), y) in enumerate(zip(INPUTS, ANSWERS[name])):
            change = eta * (y - int(w1 * x1 + w2 * x2 + b > 0))
            if change:
                misses += 1
                missed.append(4 * epoch + k + 1)
                w1, w2, b = w1 + change * x1, w2 + change * x2, b + change
        rows.append((misses, (float(w1), float(w2), float(b))))
        if not misses:
            break
    return rows, missed


section("곱해 더하고 0과 견주기")
for (x1, x2), want in zip(INPUTS, (-1.5, -0.5, -0.5, 0.5)):
    expect(f"z of [{x1}, {x2}] with b = -1.5", x1 + x2 - 1.5, want)
holds("b = -1.5 is AND", answers(1, 1, -1.5) == ANSWERS["AND"])
holds("b = -0.5 is OR", answers(1, 1, -0.5) == ANSWERS["OR"])
holds("b = -2.5 is always 0", answers(1, 1, -2.5) == (0, 0, 0, 0))
holds("b = +1.5 is always 1", answers(1, 1, 1.5) == (1, 1, 1, 1))
holds("a positive factor changes no answer", all(answers(k, k, -1.5 * k) == ANSWERS["AND"] for k in (0.1, 2, 10)))

section("규칙")
z = 0.1 + 0.1 + 0.1
expect("z of [1, 1] after one change", z, 0.3)
expect("from -1", -1 + z, -0.7)
w = [0.2 - 0.1 * 0, 0.1 - 0.1 * 1, 0 - 0.1]
expect("question: w2", w[1], 0)
expect("question: z after", w[1] + w[2], -0.1)

section("AND")
rows, missed = train("AND", "0.1")
want = [(1, (0.1, 0.1, 0.1)), (3, (0.2, 0.1, 0)), (3, (0.2, 0.1, -0.1)), (2, (0.2, 0.2, -0.1)), (1, (0.2, 0.1, -0.2)), (0, (0.2, 0.1, -0.2))]
holds("the table of six epochs", rows == want)
expect("misses in all", len(missed), 10)
ten_rows, ten_missed = train("AND", "1")
holds("rate 1: same steps missed, same epochs, ten times the numbers", ten_missed == missed and len(ten_rows) == 6 and ten_rows[-1][1] == (2, 1, -2))
for rate, epochs in (("0.01", 62), ("0.1", 8), ("1", 4)):
    expect(f"from [0.5, -0.3], 0.2 with rate {rate}: epochs", len(train("AND", rate, ("0.5", "-0.3", "0.2"))[0]), epochs)
holds("(1.02, 0) is answered 1 by the line that was found", 0.2 * 1.02 - 0.2 > 0)

section("XOR")
rows, missed = train("XOR", "1")
expect("misses in 1000 epochs", len(missed), 3997)
holds("from the third epoch: four misses, back to [-1, 0], 1", all(r == (4, (-1, 0, 1)) for r in rows[2:]))
grid = [i / 4 for i in range(-12, 13)]
holds("no numbers of a grid answer XOR", not any(answers(a, b, c) == ANSWERS["XOR"] for a in grid for b in grid for c in grid))
points = [(*x, 1) for x in INPUTS]
signs = [1 if y else -1 for y in ANSWERS["AND"]]


def margin(v: tuple[float, ...]) -> float:
    return min(s * sum(a * b for a, b in zip(p, v)) for s, p in zip(signs, points)) / math.sqrt(sum(a * a for a in v))


expect("AND: margin of (2, 2, -3)", margin((2, 2, -3)), 1 / math.sqrt(17), 1e-12)
best = max(margin((math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)))
           for t in (math.pi * i / 180 for i in range(1, 180)) for p in (math.pi * j / 90 for j in range(180)))
holds("no other direction has a larger margin", best <= 1 / math.sqrt(17) + 1e-12 and best > 0.23)
expect("the bound", 3 / margin((2, 2, -3)) ** 2, 51, 1e-9)

section("두 층")
h1, h2 = answers(1, 1, -0.5), answers(-1, -1, 1.5)
holds("h1 and h2 of the table", h1 == (0, 1, 1, 1) and h2 == (1, 1, 1, 0))
holds("the output is XOR", tuple(int(a + b - 1.5 > 0) for a, b in zip(h1, h2)) == ANSWERS["XOR"])

section("활성화 함수")


def sigmoid(v: float) -> float:
    return 1 / (1 + math.exp(-v))


expect("sigmoid(0.10)", sigmoid(0.10), 0.5250, 5e-5)
expect("sigmoid(0.11)", sigmoid(0.11), 0.5275, 5e-5)
expect("change", sigmoid(0.11) - sigmoid(0.10), 0.0025, 5e-5)
expect("change by the slope", sigmoid(0.1) * (1 - sigmoid(0.1)) * 0.01, 0.0025, 5e-5)
for v, s, e in ((-2, 0.119, -0.865), (-0.5, 0.378, -0.393), (0, 0.5, 0), (0.5, 0.622, 0.5), (2, 0.881, 2)):
    expect(f"sigmoid({v})", sigmoid(v), s, 5e-4)
    expect(f"ELU({v})", v if v > 0 else math.exp(v) - 1, e, 5e-4)
holds("two layers without an activation function are one", all(abs(3 * (2 * x + 1) - 1 - (6 * x + 2)) < 1e-12 for x in (-1.5, 0, 2.7)))

section("MLP")
sizes = (48, 128, 64, 32, 12)
layers = [a * b + b for a, b in zip(sizes, sizes[1:])]
holds("parameters of the four layers", layers == [6272, 8256, 2080, 396])
expect("in all", sum(layers), 17004)
expect("inputs", 3 + 3 + 3 + 3 + 12 + 12 + 12, 48)
expect("seconds per decision", 4 * 0.005, 0.02)
expect("question: 6 inputs, 32 neurons", 6 * 32 + 32, 224)

section("그림의 글자")
for name, words in {"and-boundary": ("x₁ + x₂ = 1.5",), "bias-shift": ("b = −0.5 → OR", "b = −1.5 → AND", "b = −2.5 → 항상 0"), "update-rule": ("0.1 + 0.1 + 0.1 = 0.3 → ŷ = 1",),
                    "and-learned": ("2x₁ + x₂ = 2", "w = [0.2, 0.1], b = −0.2", "w = [2, 1], b = −2"), "xor-points": ("(0.5, 0.5)",), "xor-two-layer": ("OR · b = −0.5", "NAND · b = 1.5", "AND · b = −1.5"),
                    "xor-band": ("h₁ (OR): x₁ + x₂ = 0.5", "h₂ (NAND): x₁ + x₂ = 1.5"), "sigmoid-vs-step": ("시그모이드: 0.5250 → 0.5275",),
                    "robot-mlp": ("입력 48", "뉴런 128", "뉴런 64", "뉴런 32", "출력 12", "가중치와 편향: 6,272 + 8,256 + 2,080 + 396 = 17,004개 · 0.02초마다(50Hz) 한 번 계산")}.items():
    holds(f"{name}: {', '.join(words)}", all(word in texts(name) for word in words))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
