"""Every number of the lesson transformer computed again, and the formulas by a second way (standard library only).

    python check/transformer.py      prints what was computed; last line OK, or the values that differ

The same numbers came out of PyTorch 2.16.0 on 2026-12-28: scaled_dot_product_attention, LayerNorm and the parameters of
TransformerEncoderLayer(512, 8, 2048) and (512, 8, 3200). Scores of papers: check/transformer.md names the place of each.
"""
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []
Matrix = list[list[float]]


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.8g} (written {want:g})")
    if not good:
        failed.append(what)


def near(what: str, values: list[float], wants: list[float], tolerance: float = 5.1e-4) -> None:
    good = len(values) == len(wants) and all(abs(a - b) <= tolerance for a, b in zip(values, wants))
    print(f"{'ok ' if good else 'BAD'} {what}: {[round(v, 5) for v in values]} (written {wants})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


def labels(name: str) -> str:
    return "\n".join("".join(e.itertext()) for e in ET.parse(KIT / "figures" / "transformer" / f"{name}.svg").getroot().iter(SVG + "text"))


def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def softmax(scores: list[float]) -> list[float]:
    total = sum(math.exp(s) for s in scores)
    return [math.exp(s) / total for s in scores]


def attend(q: list[float], keys: Matrix, values: Matrix, divide: float = 1.0) -> tuple[list[float], list[float]]:
    weights = softmax([dot(q, k) / divide for k in keys])
    return weights, [sum(w * v[i] for w, v in zip(weights, values)) for i in range(len(values[0]))]


def times(rows: Matrix, x: list[float]) -> list[float]:
    return [dot(row, x) for row in rows]


X = [[1, 0], [0, 1], [1, -1]]
WQ, WK, WV = [[0, 1], [1, 0]], [[1, 0], [0, 1]], [[1, 1], [0, 1]]

print("[average and plain scores]")
near("average", [sum(x[i] for x in X) / 3 for i in range(2)], [0.667, 0])
near("scores of the third token", [dot(X[2], x) for x in X], [1, -1, 2])
weights, out = attend(X[2], X, X)
near("its weights", weights, [0.259, 0.035, 0.705])
near("its new vector", out, [0.965, -0.670])
holds("plain scores are the same both ways", all(dot(a, b) == dot(b, a) for a in X for b in X))
random.seed(1)
pairs = [([random.gauss(0, 1) for _ in range(5)], [random.gauss(0, 1) for _ in range(5)]) for _ in range(2000)]
holds("of vectors of one length none scores higher than the vector itself", all(dot(a, b) / math.sqrt(dot(b, b) / dot(a, a)) <= dot(a, a) + 1e-9 for a, b in pairs))
near("softmax of 2, 1", softmax([2, 1]), [0.731, 0.269])
near("softmax of 3, 2", softmax([3, 2]), [0.731, 0.269])
near("softmax of 3, 3, 3", softmax([3, 3, 3]), [0.333] * 3)

print("[query, key, value]")
Q, K, V = ([times(w, x) for x in X] for w in (WQ, WK, WV))
holds("the table of the three vectors", Q == [[0, 1], [1, 0], [-1, 1]] and K == [[1, 0], [0, 1], [1, -1]] and V == [[1, 0], [1, 1], [0, -1]])
want = [[0.245, 0.665, 0.090], [0.422, 0.155, 0.422], [0.114, 0.844, 0.042]]
for i, scores in enumerate(([0, 1, -1], [1, 0, 1], [-1, 1, -2])):
    near(f"row {i}: scores", [dot(Q[i], k) for k in K], scores)
    weights, out = attend(Q[i], K, V)
    near(f"row {i}: weights", weights, want[i])
    holds(f"row {i}: the weights stand in the figure", all(f"{w:.3f}" in labels("attention-matrix") for w in want[i]))
near("output of the third token", out, [0.958, 0.802])
near("powers of e and their sum", [math.exp(-1), math.exp(1), math.exp(-2), math.exp(-1) + math.exp(1) + math.exp(-2)], [0.368, 2.718, 0.135, 3.221])
weights, scaled = attend(Q[2], K, V, math.sqrt(2))
near("divided by the root of 2: weights", weights, [0.178, 0.734, 0.088])
near("divided by the root of 2: output", scaled, [0.9121, 0.6457], 5e-5)
for d in (4, 64):
    sample = [sum(random.gauss(0, 1) * random.gauss(0, 1) for _ in range(d)) for _ in range(20000)]
    mean = sum(sample) / len(sample)
    expect(f"spread of the scores, {d} numbers", math.sqrt(sum((s - mean) ** 2 for s in sample) / len(sample)) / math.sqrt(d), 1, 0.03)
near("figure: 1, 0, -1", softmax([1, 0, -1]), [0.665, 0.245, 0.090])
near("figure: 8, 0, -8", softmax([8, 0, -8]), [0.99966, 0.00034, 0.0000001], 6e-6)
expect("figure: the middle score up by 0.5", softmax([1, 0.5, -1])[1] - softmax([1, 0, -1])[1], 0.103, 5e-4)
expect("figure: the same with eight times the scores", softmax([8, 0.5, -8])[1] - softmax([8, 0, -8])[1], 0.0002, 5e-5)
expect("question: [2, 1] with [1, 3]", dot([2, 1], [1, 3]), 5)

print("[position]")
order = [2, 1, 0]
near("the third token first: same output", attend(Q[2], [K[i] for i in order], [V[i] for i in order])[1], [0.958, 0.802])


def place(pos: int, d: int) -> list[float]:
    return [f(pos / 10000 ** (2 * i / d)) for i in range(d // 2) for f in (math.sin, math.cos)]


near("place 0", place(0, 2), [0, 1])
near("place 2", place(2, 2), [0.909, -0.416])
near("third token at place 2", [a + b for a, b in zip(X[2], place(2, 2))], [1.909, -1.416])
near("place 3 of four numbers", place(3, 4), [0.141, -0.990, 0.030, 1.000])
expect("figure: slow number at place 12", math.sin(0.12), 0.12, 5e-4)
expect("figure: one round of the fast number", 2 * math.pi, 6, 0.3)
expect("slowest pair of 512: places for one round", 2 * math.pi * 10000 ** (510 / 512), 60600, 50)
k, slow = 3, 1 / 100
for pos in (0, 7, 40):                                    # a turn by k: the same matrix for every place
    s, c = math.sin(pos * slow), math.cos(pos * slow)
    near(f"place {pos} turned by three", [s * math.cos(k * slow) + c * math.sin(k * slow), c * math.cos(k * slow) - s * math.sin(k * slow)], [math.sin((pos + k) * slow), math.cos((pos + k) * slow)], 1e-12)

print("[heads]")
near("head 1", attend([1, 0], [[1, 0], [0, 1], [0, 1]], [[1, 0], [0, 1], [0, 0]])[1], [0.576, 0.212])
near("head 1, weights", attend([1, 0], [[1, 0], [0, 1], [0, 1]], [[1, 0], [0, 1], [0, 0]])[0], [0.576, 0.212, 0.212])
near("head 2", attend([0, 1], [[1, 0], [1, 0], [0, 1]], [[0, 0], [1, 0], [0, 1]])[1], [0.212, 0.576])
expect("512 in 8 heads", 512 / 8, 64)
expect("1024 in 16 heads", 1024 / 16, 64)

print("[residual and normalization]")
expect("three layers of 0.1", 0.1 ** 3, 0.001)
expect("three layers of 1.1", 1.1 ** 3, 1.331)
h, f = 1e-6, lambda x: 0.1 * x
expect("slope of x + f(x)", (0.7 + h + f(0.7 + h) - (0.7 - h) - f(0.7 - h)) / (2 * h), 1.1, 1e-6)
for x in ([1, 1, 5, 5], [10, 10, 50, 50]):
    mean = sum(x) / 4
    spread = math.sqrt(sum((v - mean) ** 2 for v in x) / 4)
    near(f"normalized {x}, mean {mean:g}, spread {spread:g}", [(v - mean) / spread for v in x], [-1, -1, 1, 1])

print("[block]")
wide = times([[1, 0], [0, 1], [1, -1], [-1, 1]], [1, 2])
near("four numbers of [1, 2]", wide, [1, 2, -1, 1])
near("after ReLU", [max(0, v) for v in wide], [1, 2, 0, 1])
attention = 4 * (512 * 512 + 512)
expect("attention", attention, 1050624)
expect("two normalizations", 2 * 2 * 512, 2048)
for width, ffn, total, share in ((2048, 2099712, 3152384, 2 / 3), (3200, 3280512, 4333184, 3 / 4)):
    expect(f"FFN {width}", 512 * width + width + width * 512 + 512, ffn)
    expect(f"block with FFN {width}", attention + ffn + 2048, total)
    expect(f"share of FFN {width}", ffn / total, share, 0.01)
expect("one camera", (300 + 2) ** 2, 91204)
expect("four cameras", (4 * 300 + 2) ** 2, 1444804)
expect("how many times", 1444804 / 91204, 16, 0.2)
expect("50 queries, one camera", 50 * 302, 15100)

text = (KIT / "lessons" / "transformer.md").read_text(encoding="utf-8")
code = {name: eval(rows.replace(".", ".0")) for name, rows in re.findall(r"^([QKV]) = torch\.tensor\((.+)\)$", text, re.M)}  # noqa: S307
holds("the code holds the same Q, K and V", (code["Q"], code["K"], code["V"]) == (Q, K, V))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
