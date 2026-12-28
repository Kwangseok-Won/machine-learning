"""Every number of the lesson linear-regression computed again, and every formula by a second way (standard library only).

    python check/linear-regression.py      prints what was computed; last line OK, or the values that differ

Numbers taken from papers, manuals and code are not computed here: check/linear-regression.md names the place of each.
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "linear-regression"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []
THREE = [(1, 5), (2, 8), (3, 11)]
FOUR = [(1, 5.5), (2, 7.5), (3, 10.5), (4, 14.5)]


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


def loss(w: float, b: float, data=THREE) -> float:
    return sum((w * x + b - y) ** 2 for x, y in data) / len(data)


def gradient(w: float, b: float, data=THREE) -> tuple[float, float]:
    errors = [w * x + b - y for x, y in data]
    return 2 / len(data) * sum(e * x for e, (x, _) in zip(errors, data)), 2 / len(data) * sum(errors)


def descend(rate: float, steps: int, data=THREE) -> list[tuple[float, float, float]]:
    w = b = 0.0
    path = []
    for _ in range(steps + 1):
        path.append((w, b, loss(w, b, data)))
        gw, gb = gradient(w, b, data)
        w, b = w - rate * gw, b - rate * gb
    return path


def fit(data) -> tuple[float, float]:
    """Least squares by the averages (the normal equation of the lesson)."""
    n = len(data)
    mx, my = sum(x for x, _ in data) / n, sum(y for _, y in data) / n
    mxx, mxy = sum(x * x for x, _ in data) / n, sum(x * y for x, y in data) / n
    w = (mxy - mx * my) / (mxx - mx * mx)
    return w, my - w * mx


section("손실")
expect("L(2, 1)", loss(2, 1), 9.67, 5e-3)
expect("L(0, 0)", loss(0, 0), 70)
expect("L(3, 2)", loss(3, 2), 0)
expect("question: MSE of x + 1", loss(1, 1, [(1, 3), (2, 5)]), 2.5)
w, b = fit([(1, 5), (2, 8), (3, 11), (4, 14)])
expect("clean four points, w", w, 3)
expect("clean four points, b", b, 2)
w, b = fit([(1, 5), (2, 8), (3, 11), (4, 24)])
expect("with 24 cm, w", w, 6)
expect("with 24 cm, b", b, -3)

section("기울기")
expect("L(2.01, 1)", loss(2.01, 1), 9.5338, 5e-7)
expect("L(1.99, 1)", loss(1.99, 1), 9.800467, 5e-7)
expect("one-sided ratio", (loss(2.01, 1) - loss(2, 1)) / 0.01, -13.29, 5e-3)
expect("two-sided ratio", (loss(2.01, 1) - loss(1.99, 1)) / 0.02, -13.3333, 5e-5)
expect("formula, w", gradient(2, 1)[0], -13.33, 5e-3)
expect("formula, b", gradient(2, 1)[1], -6)
for w, want in ((1, -18.67), (3, 0), (5, 18.67)):
    expect(f"slope of the loss at w = {w}, b = 2", gradient(w, 2)[0], want, 5e-3)
for w in (0, 1.3, 4.7):
    expect(f"14/3 (w - 3)^2 at {w}", loss(w, 2), 14 / 3 * (w - 3) ** 2, 1e-9)
e0, e1 = 2 * 2 + 1 - 8, 2.01 * 2 + 1 - 8
expect("one point: change of e", e1 - e0, 0.02, 1e-12)
expect("one point: change of e squared", e1 ** 2 - e0 ** 2, -0.1196, 1e-9)
expect("one point: whole ratio", (e1 ** 2 - e0 ** 2) / 0.01, -11.96, 1e-9)
expect("width 1e-5", (loss(1e-5, 0) - loss(-1e-5, 0)) / 2e-5, -36.0000000001, 6e-11)
expect("width 1e-15", (loss(1e-15, 0) - loss(-1e-15, 0)) / 2e-15, -42.6, 0.05)

section("경사하강법")
path = descend(0.01, 3000)
table = {0: (0, 0, 70, -36, -16), 1: (0.36, 0.16, 55.34, -32.00, -14.24), 5: (1.44, 0.64, 21.63, -19.97, -8.95), 20: (2.93, 1.32, 0.68, -3.38, -1.64),
         100: (3.20, 1.55, 0.029, 0.05, -0.11), 1000: (3.02, 1.95, 0.0004, 0.005, -0.012), 3000: (3.0002, 1.9996, 0.00000002, 0.00004, -0.0001)}
digits = {0: (0, 0, 0, 0, 0), 1: (2, 2, 2, 2, 2), 5: (2, 2, 2, 2, 2), 20: (2, 2, 2, 2, 2), 100: (2, 2, 3, 2, 2), 1000: (2, 2, 4, 3, 3), 3000: (4, 4, 8, 5, 4)}
for step, row in table.items():
    values = (*path[step], *gradient(*path[step][:2]))
    for name, value, want, places in zip(("w", "b", "loss", "dw", "db"), values, row, digits[step]):
        expect(f"step {step}, {name}", value, want, 0.5 * 10 ** -places + 1e-12)
holds("w passes 3 and comes back", max(p[0] for p in path) > 3.2 and abs(path[-1][0] - 3) < 1e-3)
holds("w runs above 3 while b is below 2 (from step 25)", all(p[0] > 3 and p[1] < 2 for p in path[25:]))
for name, step in (("w = 0.36, b = 0.16", 1), ("w = 1.442, b = 0.6425", 5), ("w = 2.9294, b = 1.3206", 20)):
    holds(f"figure gd-line-steps: {name}", name in texts("gd-line-steps") and all(abs(float(v) - path[step][i]) < 6e-5 for i, v in enumerate(re.findall(r"[\d.]+", name))))

section("학습률")
for rate, want in ((0.1, (1, 0.8, 0.64, 0.512)), (0.75, (1, -0.5, 0.25, -0.125)), (1.5, (1, -2, 4, -8))):
    w = 1.0
    for k, value in enumerate(want):
        expect(f"rate {rate}, step {k}", w, value, 1e-9)
        w -= rate * 2 * w
expect("2w^2 with 0.6, two steps", (1 - 4 * 0.6) ** 2, 1.96, 1e-9)
for k, want in enumerate((70, 103.92, 154.29, 229.10)):
    expect(f"rate 0.2, loss {k}", descend(0.2, 4)[k][2], want, 5e-3)
holds("rate 0.17 converges", descend(0.17, 3000)[-1][2] < 1e-20)


def loss_products(w: float, b: float) -> float:
    """The loss with products instead of powers: Python raises an error where a power overflows, a product becomes inf."""
    return sum((w * x + b - y) * (w * x + b - y) for x, y in THREE) / 3


w = b = 0.0
steps = 0
while not math.isinf(loss_products(w, b)):
    gw, gb = gradient(w, b)
    w, b, steps = w - 0.2 * gw, b - 0.2 * gb, steps + 1
expect("rate 0.2: the step whose loss is infinite", steps, 1782)

section("입력의 크기")
tens = [(10 * x, y) for x, y in THREE]
expect("first step with inputs times ten", descend(0.01, 1, tens)[1][2], 4840, 5)
expect("ticks per radian", 4096 / (2 * math.pi), 652, 0.5)
expect("squared", (4096 / (2 * math.pi)) ** 2, 420000, 6000)
trace, determinant = 28 / 3 + 2, 28 / 3 * 2 - 16
big = (trace + math.sqrt(trace ** 2 - 4 * determinant)) / 2
small = determinant / big
expect("large eigenvalue", big, 11.09, 5e-3)
expect("small eigenvalue", small, 0.24, 5e-3)
expect("ratio", big / small, 46, 0.5)
expect("limit of the rate", 2 / big, 0.18, 5e-3)
expect("limit with b fixed", 3 / 14, 0.21, 5e-3)
holds("the limit by running: 0.180 falls, 0.181 grows", descend(0.18, 400)[-1][2] < 70 < descend(0.181, 400)[-1][2])
holds("a sum with 0.1 is a mean with 0.3, above the limit", 0.3 > 2 / big)

section("한 번에 푸는 식")
expect("three points, w", fit(THREE)[0], 3)
expect("three points, b", fit(THREE)[1], 2)
expect("first equation", 14 / 3 * 3 + 2 * 2, 18)
expect("four points, w", fit(FOUR)[0], 3)
expect("four points, b", fit(FOUR)[1], 2)
for name, value, want in (("mean x", 10 / 4, 2.5), ("mean x^2", 30 / 4, 7.5), ("mean y", 38 / 4, 9.5), ("mean xy", sum(x * y for x, y in FOUR) / 4, 27.5)):
    expect(name, value, want)
expect("volts for 10 cm", 8 / 3, 2.67, 5e-3)
expect("loss of the best line", loss(3, 2, FOUR), 0.25)
holds("no neighbour is better", all(loss(3 + i / 50, 2 + j / 50, FOUR) >= 0.25 for i in range(-20, 21) for j in range(-20, 21)))
w = b = 0.0
for _ in range(20000):
    gw, gb = gradient(w, b, FOUR)
    w, b = w - 0.05 * gw, b - 0.05 * gb
expect("four points by descent, w", w, 3, 1e-6)

section("시험 데이터")


def curve(x: float) -> float:
    return 0.5 * x * x + 0.5 * x + 4.5


holds("the curve meets all four points", all(abs(curve(x) - y) < 1e-12 for x, y in FOUR))
expect("curve at 5 V", curve(5), 19.5)
expect("curve, squared error", (curve(5) - 17.5) ** 2, 4)
expect("line, squared error", (17 - 17.5) ** 2, 0.25)

section("로봇")
current, torque = (2.1, 2.3, 2.7), (3.8, 4.1, 4.8)
top, bottom = sum(i * t for i, t in zip(current, torque)), sum(i * i for i in current)
expect("sum of I tau", top, 30.37)
expect("sum of I squared", bottom, 16.99)
expect("k", top / bottom, 1.79, 5e-3)

def misfit(k: float) -> float:
    return sum((k * i - t) ** 2 for i, t in zip(current, torque))


holds("no k nearby is better", misfit(top / bottom) < min(misfit(top / bottom - 0.01), misfit(top / bottom + 0.01)))
expect("300 units", 300 * 2.69 / 1000, 0.807)
expect("torque at 300", 1.79 * 0.807, 1.44, 5e-3)
marks = [(0.1, 151), (0.2, 198), (0.3, 251)]
s, c = fit(marks)
expect("pixels per metre", s, 500, 1e-6)
expect("offset", c, 100, 1e-6)
for (x, y), want in zip(marks, (-1, 2, -1)):
    expect(f"error at {x} m", s * x + c - y, want, 1e-6)
expect("question: k", (2 + 7.2) / 5, 1.84)

section("그림의 글자")
for name, words in {"residuals": ("L = (4 + 9 + 16) / 3 ≈ 9.67",), "outlier-pull": ("y = 3x + 2", "y = 6x − 3"), "loss-curve": ("기울기 −18.67", "기울기 0", "기울기 +18.67"),
                    "lr-number-line": ("η = 0.1", "η = 0.75", "η = 1.5"), "overfit-extrapolate": ("19.5", "17", "17.5"), "robot-fits": ("τ = 1.79 × I", "500 × X + 100")}.items():
    holds(f"{name}: {', '.join(words)}", all(word in texts(name) for word in words))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
