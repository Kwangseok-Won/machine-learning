"""Every number of the lesson pytorch-mlp computed again, and every formula by a second way (standard library only).

    python check/pytorch-mlp.py      prints what was computed; last line OK, or the values that differ

The same numbers came out of PyTorch 2.16.0 on 2026-12-28. Defaults of PyTorch and LeRobot and numbers of papers are not
computed here: check/pytorch-mlp.md names the place of each. The curve is read from check/pytorch-mlp_runs.txt.
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "pytorch-mlp"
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


section("묶음")
X, W, b = ((1, 0, 2), (2, 1, 0)), ((1, 2, -1), (0, 1, 1)), (0, 1)
holds("H", [[sum(p * q for p, q in zip(x, w)) + c for w, c in zip(W, b)] for x in X] == [[-1, 3], [4, 2]])
expect("inputs", 28 * 28, 784)
expect("first layer", 256 * (784 + 1), 200960)
expect("second layer", 10 * (256 + 1), 2570)
expect("in all", 200960 + 2570, 203530)

section("소프트맥스와 교차 엔트로피")


def softmax(z) -> list[float]:
    top = max(z)
    e = [math.exp(v - top) for v in z]
    return [v / sum(e) for v in e]


def loss(z, answer: int) -> float:
    top = max(z)
    return top - z[answer] + math.log(sum(math.exp(v - top) for v in z))


z = (2.0, 1.0, 0.1)
for v, want in zip(z, (7.389, 2.718, 1.105)):
    expect(f"e to the {v}", math.exp(v), want, 5e-4)
expect("their sum", sum(map(math.exp, z)), 11.213, 5e-4)
for k, want in enumerate((0.659, 0.242, 0.099)):
    expect(f"probability {k}", softmax(z)[k], want, 5e-4)
expect("loss", loss(z, 0), 0.417, 5e-4)
expect("loss from the probability", -math.log(softmax(z)[0]), loss(z, 0))
expect("(0, 2, 0): probability", softmax((0, 2, 0))[0], 0.107, 5e-4)
expect("(0, 2, 0): loss", loss((0, 2, 0), 0), 2.240, 5e-4)
expect("ln 10", math.log(10), 2.30, 5e-3)
for k, want in enumerate((-0.341, 0.242, 0.099)):
    up, down = list(z), list(z)
    up[k] += 1e-5
    down[k] -= 1e-5
    expect(f"gradient {k} by a difference", (loss(up, 0) - loss(down, 0)) / 2e-5, want, 5e-4)
    expect(f"gradient {k} by the rule", softmax(z)[k] - (k == 0), want, 5e-4)
holds("e to the 89 is over float32, e to the 88 is not", math.exp(88) < (2 - 2 ** -23) * 2.0 ** 127 < math.exp(89))
holds("the same with 1000 more", all(abs(p - q) < 1e-9 for p, q in zip(softmax(z), softmax((1002, 1001, 1000.1)))))
expect("loss for a gap of 115", loss((0, 115), 0), 115)
holds("e to the -115 is under the smallest float32", math.exp(-115) < 2.0 ** -149)

section("미니배치")
expect("steps of an epoch of MNIST", 60000 / 100, 600)
expect("steps of an epoch, ALOHA", 20000 / 8, 2500)
expect("epochs", 100000 / 2500, 40)
g = (-4, -2, 1, 1)
expect("mean", sum(g) / 4, -1)
pairs = {((g[i] + g[j]) / 2, (sum(g) - g[i] - g[j]) / 2) for i in range(4) for j in range(i)}
holds("pairs of two: -3 and 1, -1.5 and -0.5", {(-3.0, 1.0), (-1.5, -0.5)} <= pairs | {q[::-1] for q in pairs})
expect("question: epochs", 30000 / (12000 / 8), 20)

section("최적화기")
u, seen = 0.0, []
for _ in range(4):
    u = 0.9 * u + 1
    seen.append(round(u, 4))
holds("buffer 1, 1.9, 2.71, 3.439", seen == [1, 1.9, 2.71, 3.439])
expect("its limit", 1 / (1 - 0.9), 10, 1e-9)
u, high = 0.0, 0.0
for k in range(100):
    u = 0.9 * u + (-1) ** k
    high = max(high, abs(u))
expect("alternating: never above", high, 1)


def run(name: str, scale: float, steps: int = 60) -> float:
    w, m, v = 5.0, 0.0, 0.0
    for t in range(1, steps + 1):
        grad = 2 * scale * w
        if name == "SGD":
            w -= 0.1 * grad
        elif name == "momentum":
            m = 0.9 * m + grad
            w -= 0.1 * m
        else:
            m, v = 0.9 * m + 0.1 * grad, 0.999 * v + 0.001 * grad ** 2
            w -= 0.1 * (m / (1 - 0.9 ** t)) / (math.sqrt(v / (1 - 0.999 ** t)) + 1e-8)
    return w


for scale, row in ((1, (0.00, -0.18, 0.48)), (0.01, (4.43, 1.48, 0.48))):
    for name, want in zip(("SGD", "momentum", "Adam"), row):
        expect(f"{name} on {scale} w^2", run(name, scale), want, 5e-3)
for grad in (0.02, 2, 200, -4, -400):
    m, v = 0.1 * grad, 0.001 * grad ** 2
    expect(f"Adam's first step for {grad}", (m / 0.1) / (math.sqrt(v / 0.001) + 1e-8), math.copysign(1, grad), 1e-6)
expect("without the correction", 0.2 / math.sqrt(0.004), 3.16, 5e-3)


def rate(step: int) -> float:
    return 1e-4 * (step / 500 if step < 500 else 0.5 * (1 + math.cos(math.pi * (step - 500) / (100000 - 500))))


for step, want in ((250, 5e-5), (500, 1e-4), (50250, 5e-5), (100000, 0)):
    expect(f"rate at {step}", rate(step), want, 1e-12)

section("한 걸음")
w = 1 - 0.1 * 0.5
expect("after step 1", w, 0.95)
expect("cleared", w - 0.1 * 0.3, 0.92)
expect("not cleared", w - 0.1 * (0.5 + 0.3), 0.87)
expect("length", math.hypot(30, 40), 50)
holds("clipped", (30 * 10 / 50, 40 * 10 / 50) == (6, 8))

section("입력")
expect("gripper", (40 - 20) / 25, 0.8)
expect("joint", (0.5 - 0.2) / 0.5, 0.6)
expect("how many times", (0.1 * 40) / (0.1 * 0.5), 80)
expect("waist, from the numbers in the statistics file", (-0.0741 + 0.0074) / 0.0122, -5.47, 6e-3)

section("학습 곡선")
runs = (KIT / "check" / "pytorch-mlp_runs.txt").read_text(encoding="utf-8")
curve = [(int(e), float(t), float(v)) for e, t, v in re.findall(r"^(\d+) (\S+) (\S+)$", runs, re.M)]
best = min(curve, key=lambda row: row[2])
holds("best at epoch 53", best[0] == 53)
expect("best", best[2], 0.187, 5e-4)
expect("end, validation", curve[-1][2], 0.724, 5e-4)
expect("end, training", curve[-1][1], 0.009, 5e-4)
seeds = [(float(a), float(c)) for a, c in re.findall(r"^seed \d+ best (\S+) at \d+ end (\S+)$", runs, re.M)]
holds("17 of 20 seeds end more than 10 percent higher", len(seeds) == 20 and sum(c > 1.1 * a for a, c in seeds) == 17)

section("메모리")
for name, n, want in (("MLP in MB", 203530 / 1e6, 3.3), ("ACT in GB", 0.08, 1.28), ("pi0 in GB", 3.3, 52.8), ("question in GB", 1, 16)):
    expect(name, n * 16, want, 5e-2 if name.startswith("MLP") else 1e-9)
expect("accumulated without dividing", -3 + 1, -2)
expect("accumulated, divided by 2", -3 / 2 + 1 / 2, -1)

section("그림의 글자")
for name, words in {"linear-batch": ("(2, 3)", "(3, 2)", "(2, 2)"), "mlp-shapes": ("(B, 784)", "(B, 256)", "(B, 10)", "203,530"), "logit-gradient": ("−0.341", "0.242", "0.099"),
                    "minibatch-epoch": ("12 ÷ 4 = 3",), "optimizer-compare": ("L = w²", "L = 0.01w²", "모멘텀"), "lr-schedule": ("50,250걸음: 0.00005", "100,000걸음: 0"),
                    "training-loop": ("4. 기울기 지우기", "5. 역전파"), "loss-curve": ("에폭 53", "0.187", "0.724", "0.009"), "gpu-memory": ("1.28GB", "52.8GB", "11GB", "24GB", "80GB")}.items():
    holds(f"{name}: {', '.join(words)}", all(word in texts(name) for word in words))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
