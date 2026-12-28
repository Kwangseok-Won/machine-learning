"""Every number of the lesson autograd computed again, and every formula by a second way (standard library only).

    python check/autograd.py      prints what was computed; last line OK, or the values that differ

The graph of the lesson is a small reverse-mode class here; its gradients are compared with central differences.
The same numbers came out of PyTorch 2.16.0 on 2026-12-28 (check/autograd.md, part 3).
"""
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "autograd"
SVG = "{http://www.w3.org/2000/svg}"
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


def section(name: str) -> None:
    print(f"\n[{name}]")


def texts(name: str) -> str:
    return "\n".join("".join(e.itertext()) for e in ET.parse(FIGURES / f"{name}.svg").getroot().iter(SVG + "text"))


class Value:
    """A number that remembers from which numbers it was made, and the local slope toward each."""

    def __init__(self, x: float, parents=()):
        self.x, self.parents, self.grad = float(x), parents, 0.0

    def __add__(self, o):
        o = o if isinstance(o, Value) else Value(o)
        return Value(self.x + o.x, ((self, 1.0), (o, 1.0)))

    def __mul__(self, o):
        o = o if isinstance(o, Value) else Value(o)
        return Value(self.x * o.x, ((self, o.x), (o, self.x)))

    def square(self):
        return Value(self.x ** 2, ((self, 2 * self.x),))

    def sigmoid(self):
        s = sigmoid(self.x)
        return Value(s, ((self, s * (1 - s)),))

    def backward(self) -> None:
        order, seen = [], set()

        def visit(v) -> None:
            if id(v) not in seen:
                seen.add(id(v))
                for parent, _ in v.parents:
                    visit(parent)
                order.append(v)
        visit(self)
        self.grad = 1.0
        for v in reversed(order):
            for parent, slope in v.parents:
                parent.grad += v.grad * slope


def sigmoid(z: float) -> float:
    return 1 / (1 + math.exp(-z))


section("계산 그래프와 거꾸로 채우기")
for given, forward, slopes in (((2, -3, 10, -2), (-6, 4, -8), (6, -4, -2, 4, -2, -2)), ((1, 4, -1, 3), (4, 3, 9), (12, 3, 3, 3, 3, 3))):
    a, b, c, f = map(Value, given)
    p = a * b
    d = p + c
    out = d * f
    out.backward()
    holds(f"forward of {given}", (p.x, d.x, out.x) == forward)
    holds(f"gradients of a, b, c, f, p, d for {given}", tuple(v.grad for v in (a, b, c, f, p, d)) == slopes)


def formula(a: float, b: float, c: float, f: float) -> float:
    return (a * b + c) * f


base, h = [2, -3, 10, -2], 1e-6
for k, want in enumerate((6, -4, -2, 4)):
    up, down = list(base), list(base)
    up[k] += h
    down[k] -= h
    expect(f"central difference {'abcf'[k]}", (formula(*up) - formula(*down)) / (2 * h), want, 1e-6)
expect("a = 2.01: L", formula(2.01, -3, 10, -2), -7.94)
expect("d = 4.01: L", 4.01 * -2, -8.02)

section("여러 곳에 쓰인 값")
a, b = Value(3), Value(2)
out = a * b + a
out.backward()
expect("L = a b + a", a.grad, 3)
expect("L at 3.01", 3.01 * 2 + 3.01, 9.03)
a = Value(3)
(a * a).backward()
expect("L = a a", a.grad, 6)

section("방법마다의 횟수")
holds("9 and 80 million parameters", (9 * 2, 80_000_000 * 2) == (18, 160_000_000))

section("시그모이드와 뉴런 하나")
for z, want in ((0, 0.25), (1, 0.1966), (2, 0.1050), (4, 0.0177)):
    s = sigmoid(z)
    expect(f"slope at {z}", s * (1 - s), want, 5e-5)
    expect(f"slope at {z} by a difference", (sigmoid(z + h) - sigmoid(z - h)) / (2 * h), s * (1 - s), 1e-8)
holds("nowhere above 0.25", max(sigmoid(z / 100) * (1 - sigmoid(z / 100)) for z in range(-900, 901)) == 0.25)
w1, w2, bias = Value(0.5), Value(0.5), Value(-1)
loss = ((w1 * 1 + w2 * 1 + bias).sigmoid() + -1).square()
loss.backward()
holds("loss 0.25, gradients -0.25", loss.x == 0.25 and (w1.grad, w2.grad, bias.grad) == (-0.25,) * 3)
expect("prediction after the update", sigmoid(0.75 + 0.75 - 0.75), 0.6792, 5e-5)
expect("loss after the update", (sigmoid(0.75) - 1) ** 2, 0.1029, 5e-5)

section("XOR 신경망")
DATA = (((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 0))
START = (1, 1, 0, 1, 1, -1, 1, -1, 0)      # w11 w12 b1 w21 w22 b2 v1 v2 b3


def graph(p, x, y):
    z1 = p[0] * x[0] + p[1] * x[1] + p[2]
    z2 = p[3] * x[0] + p[4] * x[1] + p[5]
    h1, h2 = z1.sigmoid(), z2.sigmoid()
    z3 = p[6] * h1 + p[7] * h2 + p[8]
    yhat = z3.sigmoid()
    return (yhat + -y).square(), (yhat, z3, h1, h2, z1, z2)


def predict(p, x) -> float:
    h1, h2 = sigmoid(p[0] * x[0] + p[1] * x[1] + p[2]), sigmoid(p[3] * x[0] + p[4] * x[1] + p[5])
    return sigmoid(p[6] * h1 + p[7] * h2 + p[8])


def mean_loss(p) -> float:
    return sum((predict(p, x) - y) ** 2 for x, y in DATA) / 4


params = [Value(v) for v in START]
err, inner = graph(params, (1, 0), 1)
err.backward()
yhat, z3, h1, h2, z1, z2 = inner
for name, value, want in (("h1", h1.x, 0.7311), ("h2", h2.x, 0.5), ("z3", z3.x, 0.2311), ("prediction", yhat.x, 0.5575), ("squared error", err.x, 0.1958)):
    expect(name, value, want, 5e-5)
for name, v, want in (("prediction", yhat, -0.8850), ("z3", z3, -0.2183), ("h1", h1, -0.2183), ("h2", h2, 0.2183), ("z1", z1, -0.0429), ("z2", z2, 0.0546)):
    expect(f"gradient of {name}", v.grad, want, 6e-5)
for name, v, want in zip("w11 w12 b1 w21 w22 b2 v1 v2 b3".split(), params, (-0.0429, 0, -0.0429, 0.0546, 0, 0.0546, -0.1596, -0.1092, -0.2183)):
    expect(f"gradient of {name}", v.grad, want, 6e-5)
up, down = [(predict((w, *START[1:]), (1, 0)) - 1) ** 2 for w in (1.01, 0.99)]
expect("w11 = 1.01", up, 0.19537031, 5e-9)
expect("w11 = 0.99", down, 0.19622879, 5e-9)
expect("their slope", (up - down) / 0.02, -0.0429, 5e-5)
expect("question: h1", -0.2183 * 2, -0.4366)
expect("question: z1", -0.4366 * 0.1966, -0.0858, 5e-5)


def train(start, steps: int, watch=()):
    p, seen = list(start), {}
    for step in range(steps + 1):
        if step in watch:
            seen[step] = (mean_loss(p), [predict(p, x) for x, _ in DATA])
        if step == steps:
            return p, seen
        total = [0.0] * 9
        for x, y in DATA:
            q = [Value(v) for v in p]
            graph(q, x, y)[0].backward()
            total = [t + v.grad / 4 for t, v in zip(total, q)]
        p = [v - t for v, t in zip(p, total)]


section("배운 뒤")
p, seen = train(START, 2000, (0, 1, 100, 200, 500, 1000, 2000))
for step, row in {0: (0.2478, 0.558, 0.558, 0.537), 100: (0.2270, 0.475, 0.534, 0.497), 500: (0.0258, 0.158, 0.844, 0.173), 2000: (0.0020, 0.048, 0.957, 0.045)}.items():
    got = seen[step]
    holds(f"step {step}: {row}", abs(got[0] - row[0]) < 5.1e-5 and all(abs(got[1][k] - v) < 5.1e-4 for k, v in ((0, row[1]), (1, row[2]), (2, row[2]), (3, row[3]))))
expect("step 200", seen[200][0], 0.1789, 5e-5)
expect("step 1000", seen[1000][0], 0.0059, 5e-5)
expect("[0, 1] before", (seen[0][1][1] - 1) ** 2, 0.1958, 5e-5)
expect("[0, 1] after one step", (seen[1][1][1] - 1) ** 2, 0.2051, 5e-5)
holds("the mean fell in that step", seen[1][0] < seen[0][0])
expect("line of h1", -p[2] / p[0], 0.43, 5e-3)
expect("line of h2", -p[5] / p[3], 1.54, 5e-3)
expect("v1", p[6], 7.84, 5e-3)
expect("v2", p[7], -8.35, 5e-3)

section("기울기 소실")
for n, want, tolerance in ((1, 0.25, 0), (2, 0.0625, 0), (3, 0.0156, 5e-5), (5, 0.00098, 5e-6), (10, 0.00000095, 5e-9)):
    expect(f"0.25 to the {n}", 0.25 ** n, want, tolerance)
expect("three layers at 0.9", (0.9 * 0.1) ** 3, 0.00073, 5e-6)
holds("between a quarter and a fifth", all(1 / 5.1 <= abs(v / z3.grad) <= 1 / 4 + 1e-12 for v in (z1.grad, z2.grad)))

section("시작 값")
q = [Value(0) for _ in range(9)]
total = [0.0] * 9
for x, y in DATA:
    q = [Value(0) for _ in range(9)]
    graph(q, x, y)[0].backward()
    total = [t + v.grad for t, v in zip(total, q)]
holds("all zero: nine mean gradients are zero", all(abs(t) < 1e-15 for t in total))
SAME = (1, 1, 0, 1, 1, 0, 1, 1, 0)
q = [Value(v) for v in SAME]
err, inner = graph(q, (1, 0), 1)
err.backward()
expect("same start: z1", inner[4].grad, -0.0113, 5e-5)
expect("same start: z2", inner[5].grad, -0.0113, 5e-5)
p, seen = train(SAME, 20000, (2000, 20000))
holds("the two neurons stay equal", p[:3] == p[3:6])
expect("[1, 1] after 2,000 steps", seen[2000][1][3], 0.670, 5e-4)
expect("loss after 20,000 steps", seen[20000][0], 0.167, 5e-4)
expect("the best one line can do: 2/3 for three points", (2 * (1 / 3) ** 2 + (2 / 3) ** 2) / 4, 1 / 6)
p2000, _ = train(SAME, 2000)
expect("weight after 2,000 steps", p2000[0], 5.34, 5e-3)
expect("bias after 2,000 steps", p2000[2], -0.38, 5e-3)
p, seen = train((1, 1, 0, 1, 1, 0, 1, 0.5, 0), 2000, (2000,))
holds("v2 = 0.5: all four right after 2,000 steps", [round(v) for v in seen[2000][1]] == [0, 1, 1, 0])
expect("bound of nn.Linear for 2 inputs", 1 / math.sqrt(2), 0.71, 5e-3)

section("그림의 글자")
for name, words in {"computational-graph": ("a = 2", "기울기 6", "기울기 −4", "기울기 4", "L = −8"), "chain-rule": ("(−3) × 1 × (−2) = 6",), "fan-out": ("기울기 2 + 1 = 3", "9.03"),
                    "sigmoid-slope": ("0.1966", "0.1050", "0.0177"), "xor-net-forward": ("h₁ = 0.7311", "0.1958"), "xor-net-backward": ("v₁: −0.1596", "v₂: −0.1092", "w₂₁: 0.0546"),
                    "xor-loss": ("0.2478", "0.1789", "0.0258", "0.0059", "0.0020"), "xor-learned": ("0.43", "1.54", "0.048", "0.957", "0.045"), "symmetry": ("−0.0113", "0.670", "0.069", "0.662"),
                    "autograd-graph": ("a.grad = 6", "b.grad = −4", "c.grad = −2", "f.grad = 4")}.items():
    holds(f"{name}: {', '.join(words)}", all(word in texts(name) for word in words))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
