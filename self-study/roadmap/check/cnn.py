"""Every number of the lesson cnn computed again (standard library only).

    python check/cnn.py      prints what was computed; last line OK, or the values that differ

The same numbers came out of PyTorch 2.16.0 on 2026-12-28 (the receptive fields there from the gradient of one output
cell). Numbers of papers and of the textbook are not computed here: check/cnn.md names the place of each.
"""
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value, want, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance if isinstance(want, (int, float)) else value == want
    print(f"{'ok ' if good else 'BAD'} {what}: {value} (written {want})")
    if not good:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def pad(x, p: int):
    wide = len(x[0]) + 2 * p
    return [[0] * wide for _ in range(p)] + [[0] * p + list(row) + [0] * p for row in x] + [[0] * wide for _ in range(p)]


def conv(x, k, stride: int = 1, padding: int = 0):
    x, n = pad(x, padding), len(k)
    return [[sum(k[u][v] * x[i + u][j + v] for u in range(n) for v in range(n)) for j in range(0, len(x[0]) - n + 1, stride)]
            for i in range(0, len(x) - n + 1, stride)]


def size(h: int, k: int, p: int = 0, s: int = 1) -> int:
    return (h + 2 * p - k) // s + 1


ONE = [[0, 0, 1, 0, 0], [0, 1, 1, 0, 0], [0, 0, 1, 0, 0], [0, 0, 1, 0, 0], [0, 1, 1, 1, 0]]
MOVED = [[0, *row[:-1]] for row in ONE]
UPRIGHT = [[-1, 2, -1]] * 3
LEVEL = [[-1] * 3, [2] * 3, [-1] * 3]

section("한 줄로 펴기")
expect("a photo of 480 x 640", 480 * 640 * 3, 921600)
expect("a photo of 224 x 224", 224 * 224 * 3, 150528)
expect("256 neurons on it", 256 * (150528 + 1), 38535424)
expect("256 neurons on 480 x 640, over 230 million", 256 * (921600 + 1) > 230_000_000, True)
expect("white cells", sum(map(sum, ONE)), 8)
expect("still under the pattern after one step", sum(a * b for p, q in zip(ONE, MOVED) for a, b in zip(p, q)), 3)

section("합성곱")
expect("upright filter", conv(ONE, UPRIGHT), [[-1, 5, -3], [-1, 5, -3], [-1, 4, -1]])
expect("level filter", conv(ONE, LEVEL), [[2, 2, 0], [-1, -1, 0], [-1, -2, -1]])
expect("the moved picture", conv(MOVED, UPRIGHT), [[-1, -1, 5], [-1, -1, 5], [-1, -1, 4]])
expect("question 3 x 4", conv([[0, 0, 1, 0]] * 3, UPRIGHT), [[-3, 6]])
expect("all white", conv([[1] * 3] * 3, UPRIGHT), [[0]])

section("크기")
expect("stride 2", conv(ONE, UPRIGHT, 2), [[-1, -3], [-1, -1]])
expect("padding 1", conv(ONE, UPRIGHT, 1, 1), [[-1, 0, 3, -2, 0], [-1, -1, 5, -3, 0], [-1, -1, 5, -3, 0], [-1, -1, 4, -1, -1], [-1, 0, 2, 0, -1]])
for (h, k, p, s), want in {(5, 3, 0, 1): 3, (5, 3, 0, 2): 2, (5, 3, 1, 1): 5, (224, 7, 3, 2): 112, (32, 5, 0, 1): 28, (32, 3, 1, 2): 16}.items():
    expect(f"{h}, {k}, {p}, {s}", size(h, k, p, s), want)
    expect("  counted", len(range(0, h + 2 * p - k + 1, s)), want)

section("파라미터")
expect("linear layer", 9 * (25 + 1), 234)
expect("filter", 9 + 1, 10)
expect("64 filters on colour", 64 * (3 * 9 + 1), 1792)
expect("question: 16 to 32", 32 * (16 * 9 + 1), 4640)
x = [[[1, 0, 2], [0, 1, 0], [1, 2, 1]], [[0, 1, 1], [1, 0, 0], [2, 1, 0]]]
two = [conv(x[0], [[1, 0], [0, 1]]), conv(x[1], [[0, 1], [1, 0]])]
expect("two channels", (two[0][0][0], two[1][0][0], two[0][0][0] + two[1][0][0] + 1), (2, 2, 5))
expect("two 3 x 3 are fewer than one 5 x 5", 2 * 64 * 64 * 9 < 64 * 64 * 25, True)

section("풀링")
m = [[1, 3, 0, 2], [2, 0, 1, 1], [0, 1, 4, 0], [2, 2, 0, 1]]
expect("max pooling", [[max(m[i + a][j + b] for a in (0, 1) for b in (0, 1)) for j in (0, 2)] for i in (0, 2)], [[3, 2], [2, 4]])

section("LeNet")
expect("sizes", (size(28, 5, 2), size(28, 2, 0, 2), size(14, 5), size(10, 2, 0, 2)), (28, 14, 10, 5))
layers = (6 * (25 + 1), 16 * (6 * 25 + 1), 400 * 120 + 120, 120 * 84 + 84, 84 * 10 + 10)
expect("layers", layers, (156, 2416, 48120, 10164, 850))
expect("in all", sum(layers), 61706)
expect("under a third of the MLP", sum(layers) < 203530 / 3, True)
expect("most of it in the linear layers", sum(layers[2:]) / sum(layers) > 0.9, True)

section("수용 영역")
field, step = 1, 1
seen = []
for k, s in [(7, 2), (3, 2)] + [(3, 2 if stage and not i else 1) for stage in range(4) for i in range(4)]:
    field, step = field + (k - 1) * step, step * s
    seen.append((field, step))
expect("ResNet-18", [seen[i] for i in (0, 1, 5, 9, 13, 17)], [(7, 2), (11, 4), (43, 4), (99, 8), (211, 16), (435, 32)])
low, high = 0, 0                    # a second way: the cells that one cell of the last map can reach, layer by layer from the top
for k, s in reversed([(7, 2), (3, 2)] + [(3, 2 if stage and not i else 1) for stage in range(4) for i in range(4)]):
    low, high = low * s, high * s + k - 1
expect("from the top", high - low + 1, 435)
expect("ten 3 x 3", 1 + 10 * 2, 21)

section("로봇")
total = math.exp(2) + 8
column = {1: (math.exp(2) + 2) / total, 0: 3 / total, -1: 3 / total}
mean = sum(place * p for place, p in column.items())
expect("spatial softmax", mean, 0.415, 5e-4)
expect("average", 2 / 9, 0.22, 5e-3)
expect("cells, 480 x 640", (480 // 32, 640 // 32, 15 * 20), (15, 20, 300))
expect("question: tokens", (384 // 32) * (512 // 32), 192)

section("그림의 글자")
for name, words in {"shift-mlp": ("8개", "3개"), "conv-first": ("−1",), "conv-slide": ("출력 (0, 1) = 5",), "conv-two-filters": ("세로선 필터", "가로선 필터"), "conv-shift": ("오른쪽으로 한 칸 옮긴 사진",),
                    "stride-padding": ("(5 − 3) ÷ 2 + 1 = 2",), "multi-channel": ("2 + 2 + 1",), "max-pool": ("출력 2×2",), "receptive-field": ("5×5",)}.items():
    text = "\n".join("".join(e.itertext()) for e in ET.parse(KIT / "figures" / "cnn" / f"{name}.svg").getroot().iter(SVG + "text"))
    expect(name, all(word in text for word in words), True)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
