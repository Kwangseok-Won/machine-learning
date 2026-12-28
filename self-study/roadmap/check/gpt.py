"""Every number of the lesson gpt computed again (standard library only).

    python check/gpt.py      prints what was computed; last line OK, or the values that differ

check/gpt_runs.txt holds what PyTorch says about the same model (check/gpt_run.py). The losses of the four models are those of
the README of nanoGPT, the other numbers of papers stand with their place in check/gpt.md.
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
    return "\n".join("".join(e.itertext()) for e in ET.parse(KIT / "figures" / "gpt" / f"{name}.svg").getroot().iter(SVG + "text"))


def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def softmax(scores: list[float]) -> list[float]:
    total = sum(math.exp(s) for s in scores)
    return [math.exp(s) / total for s in scores]


TEXT = (KIT / "lessons" / "gpt.md").read_text(encoding="utf-8")
RUNS = (KIT / "check" / "gpt_runs.txt").read_text(encoding="utf-8")
LOGITS = [2.0, 1.0, 0.5, -1.0]
LOSSES = [3.12, 2.84, 2.67, 2.54]

print("[table of probabilities]")
near("powers of e", [math.exp(z) for z in LOGITS], [7.389, 2.718, 1.649, 0.368])
expect("their sum", sum(map(math.exp, LOGITS)), 12.124, 5e-4)
near("probabilities", softmax(LOGITS), [0.609, 0.224, 0.136, 0.030])
expect("pairs of tokens, in hundred millions", 50257 ** 2 / 1e8, 25, 0.5)

print("[mask and loss]")
near("place 3 without the mask", softmax([0, 1, 2, 3]), [0.032, 0.087, 0.237, 0.644])
near("place 3 with the mask", softmax([0, 1, 2, -math.inf]), [0.090, 0.245, 0.665, 0])
holds("the shares stand in the figure", all(w in labels("causal-mask") for w in "0.032 0.087 0.237 0.644 0.090 0.245 0.665".split()))
expect("questions of one step", 1024 * 512, 524288)
parts = [-math.log(p) for p in (0.5, 0.8, 0.609, 0.9)]
near("losses of the four places", parts, [0.693, 0.223, 0.496, 0.105])
expect("sum", sum(parts), 1.517, 6e-4)
expect("mean", sum(parts) / 4, 0.379, 5e-4)
expect("log of the vocabulary", math.log(50257), 10.82, 5e-3)
expect("log of 1000", math.log(1000), 6.91, 5e-3)
expect("question: 0.5, 0.5, 1", 2 * math.log(2) / 3, 0.462, 5e-4)
measured = re.search(r"loss before training ([\d.]+)", RUNS)[1]
holds("the loss before training stands in the text", f"{float(measured):.2f}였습니다" in TEXT)
holds("PyTorch: nothing before a changed token changes", "largest change before it 0.0 " in RUNS)

print("[structure]")
last = [2, 1]
near("tied table", [dot(last, e) for e in ([1, 0], [0, 1], [0.5, -0.5], [-0.5, 0])], LOGITS)


def gelu(x: float) -> float:
    return x * (1 + math.erf(x / math.sqrt(2))) / 2


near("GELU", [gelu(x) for x in (-2, -1, -0.5, 0, 0.5, 1, 2)], [-0.046, -0.159, -0.154, 0, 0.346, 0.841, 1.954], 6e-4)

print("[choosing]")
near("temperature 0.5", softmax([z / 0.5 for z in LOGITS]), [0.842, 0.114, 0.042, 0.002])
near("temperature 2", softmax([z / 2 for z in LOGITS]), [0.434, 0.263, 0.205, 0.097])
near("top-2", softmax(LOGITS[:2]), [0.731, 0.269])
expect("a token of 3 percent in 100 draws", 1 - 0.97 ** 100, 0.95, 5e-3)
expect("question: [1, 0] at 0.5", softmax([2, 0])[0], 0.881, 5e-4)


def falls_on(probabilities: list[float], number: float) -> int:
    total = 0.0
    for i, p in enumerate(probabilities):
        total += p
        if number < total:
            return i
    return len(probabilities) - 1


want = [1, 0, 2, 1]
holds("0.75 falls on the tokens of the figure", [falls_on(p, 0.75) for p in (softmax(LOGITS), softmax([z * 2 for z in LOGITS]), softmax([z / 2 for z in LOGITS]), softmax(LOGITS[:2]))] == want)
holds("the four tables stand in the figure", all(f"{p:.3f}" in labels("sampling-compare") for p in (0.609, 0.224, 0.136, 0.842, 0.114, 0.434, 0.263, 0.205, 0.097, 0.731, 0.269)))

print("[size]")
total, bare = [], []
for line in RUNS.splitlines():
    if line.startswith("size"):
        blocks, d, _, whole, rest, block = map(int, line.split()[1:])
        expect(f"{d}: one block", 12 * d * d + 13 * d, block)
        expect(f"{d}: without the two tables", blocks * block + 2 * d, rest)
        expect(f"{d}: all", rest + (50257 + 1024) * d, whole)
        holds(f"{d}: stands in the text", f"{whole:,}" in TEXT)
        total.append(whole)
        bare.append(rest)
holds("the parts of the smallest", all(f"{n:,}" in TEXT for n in (50257 * 768, 1024 * 768, 12 * (12 * 768 ** 2 + 13 * 768), 2 * 768)))
expect("twice the parameters", 2 ** -0.076, 0.949, 5e-4)
expect("four times", 4 ** -0.076, 0.90, 5e-3)
expect("ratio of 355M to 124M", bare[1] / bare[0], 3.55, 5e-3)
near("losses by the law", [LOSSES[0] * (n / bare[0]) ** -0.076 for n in bare], [3.12, 2.83, 2.66, 2.51], 5.1e-3)

if failed:
    sys.exit("differs: " + ", ".join(failed))
print("OK")
