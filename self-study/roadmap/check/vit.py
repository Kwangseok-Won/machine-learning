"""Every number of the lesson vit computed again (standard library only).

    python check/vit.py      prints what was computed; last line OK, or the values that differ

check/vit_runs.txt holds what PyTorch says about the same models (check/vit_run.py). Accuracies and success rates are those of
papers: check/vit.md names the place of each.
"""
import math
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
    return "\n".join("".join(e.itertext()) for e in ET.parse(KIT / "figures" / "vit" / f"{name}.svg").getroot().iter(SVG + "text"))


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


TEXT = (KIT / "lessons" / "vit.md").read_text(encoding="utf-8")
RUNS = (KIT / "check" / "vit_runs.txt").read_text(encoding="utf-8")
PHOTO = [[0, 1, 1, 0], [0, 1, 1, 0], [0, 0, 1, 1], [0, 0, 1, 1]]
E = [[1, 1, 1, 1], [1, -1, 1, -1]]

print("[patches]")
expect("numbers of a photo", 3 * 224 * 224, 150528)
expect("pixels as tokens", 224 ** 2, 50176)
expect("their table, in hundred millions", 224 ** 4 / 1e8, 25, 0.5)
flat = [[PHOTO[r + a][c + b] for a in (0, 1) for b in (0, 1)] for r in (0, 2) for c in (0, 2)]
holds("the four patches", flat == [[0, 1, 0, 1], [1, 0, 1, 0], [0, 0, 0, 0], [1, 1, 1, 1]])
vectors = [times(E, x) for x in flat]
holds("times E", vectors == [[2, -2], [2, 2], [0, 0], [4, 0]])
moved = [[sum(E[k][2 * a + b] * PHOTO[r + a][c + b] for a in (0, 1) for b in (0, 1)) for k in (0, 1)] for r in (0, 2) for c in (0, 2)]
holds("the same by a filter moved two at a time", moved == vectors)
holds("question: top and bottom", times(E, [1, 1, 0, 0]) == times(E, [0, 0, 1, 1]) == [2, 0])
expect("question: 96 by 96", (96 // 16) ** 2, 36)
expect("numbers of one patch", 3 * 16 * 16, 768)
holds("PyTorch: 196 tokens of 768, matrix and convolution agree", "tokens 1 196 768" in RUNS and float(re.search(r"at most (\S+)", RUNS)[1]) < 1e-4)

print("[order and place]")
for name, order in (("A", [0, 1, 2, 3]), ("B", [3, 1, 2, 0])):
    tokens = [[0, 0]] + [vectors[i] for i in order]
    near(f"photo {name}: output of [CLS]", attend([0, 0], tokens, tokens)[1], [1.6, 0])
holds("the vectors stand in the figure", all(v in labels("patch-shuffle") for v in ("[2, −2]", "[2, 2]", "[0, 0]", "[4, 0]", "[1.6, 0]")))
change = re.search(r"without positions by (\S+) and with them by (\S+)", RUNS)
holds("PyTorch: the order counts only with positions", float(change[1]) < 1e-4 < 0.05 < float(change[2]))
expect("384: patches", (384 // 16) ** 2, 576)
expect("448: patches", (448 // 16) ** 2, 784)
expect("448: times", 784 / 196, 4)

print("[size]")
d = 768
block = 12 * d * d + 13 * d
parts = [d * d + d, d, 197 * d, 12 * block, 2 * d, d * 1000 + 1000]
holds("the parts stand in the text", all(f"{n:,}" in TEXT for n in parts) and "{,}872" in TEXT)
expect("sum", sum(parts), 86567656)
sizes = {m[1]: list(map(int, m[2].split())) for m in re.finditer(r"size (\S+) ([\d ]+)", RUNS)}
expect("PyTorch: B/16", sizes["B/16"][0], sum(parts))
expect("PyTorch: one block", sizes["B/16"][3], block)
expect("paper: Base, millions", sizes["B/16"][0] / 1e6, 86, 1)
expect("paper: Large, millions", sizes["L/16"][0] / 1e6, 307, 4)
expect("paper: Huge, millions", sizes["H/14"][0] / 1e6, 632, 1)
expect("against ResNet-18", sum(parts) / 11689512, 7.4, 0.05)

print("[cost and data]")
for side, tokens, table in ((32, 49, 2401), (16, 196, 38416), (14, 256, 65536), (8, 784, 614656)):
    expect(f"patch {side}: tokens", (224 // side) ** 2, tokens)
    expect(f"patch {side}: table", (224 // side) ** 4, table)
expect("448 with patch 14", (448 // 14) ** 2, 1024)
expect("table, times", 1024 ** 2 / 256 ** 2, 16)
expect("three cameras", 3 * 256, 768)
expect("first two parts of 73 ms", 14 + 32, 46)
expect("Large against Base", 307 / 86, 3.6, 0.05)
expect("JFT-300M: Large over Base", 87.12 - 84.15, 2.97, 1e-6)
expect("question: two cameras and 16 tokens", 2 * 256 + 16, 528)

if failed:
    sys.exit("differs: " + ", ".join(failed))
print("OK")
