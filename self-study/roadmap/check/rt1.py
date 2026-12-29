"""Every number of the lesson rt1 computed again, and every formula by a second way (standard library only).

    python check/rt1.py            prints what was computed; last line OK, or the values that differ

The numbers taken from papers, code and published statistics are not computed here: check/rt1.md names the place of
each. The parameters of EfficientNet-B3 are counted from the block table of the published code, which stands below.
"""
import json
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "rt1"
LESSON = (KIT / "lessons" / "rt1.md").read_text(encoding="utf-8")
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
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


# ------------------------------------------------------------------ probabilities of the bins
section("칸별 확률")


def softmax(z: list[float]) -> list[float]:
    total = sum(math.exp(v) for v in z)
    return [math.exp(v) / total for v in z]


CENTERS = [-40, -20, 0, 20, 40]
A, B = softmax([0, 2, 0, 2, 0]), softmax([0, 0, 3, 0, 0])
expect("e squared", math.exp(2), 7.389, 5e-4)
expect("sum of e^z, model A", 3 + 2 * math.exp(2), 17.778, 5e-4)
for i, want in enumerate((0.056, 0.416, 0.056, 0.416, 0.056)):
    expect(f"model A, bin {i}", A[i], want, 5e-4)
expect("model A, sum", sum(A), 1)
expect("model B, middle bin", B[2], 0.834, 5e-4)
expect("model B, another bin", B[1], 0.0415, 5e-5)
random.seed(1)
draws = random.choices(CENTERS, A, k=200_000)                                         # second way: sampling itself
expect("samples of the -20 bin in 100", 100 * draws.count(-20) / len(draws), 42, 1)
expect("samples of the 0 bin in 100", 100 * draws.count(0) / len(draws), 6, 1)
expect("mean of the demonstrations", (5 * -20 + 5 * 20) / 10, 0)
expect("check question: samples of 0.1 in 100", 100 * 0.1, 10)

# ------------------------------------------------------------------ cross-entropy
section("교차 엔트로피")


def mean_loss(p: list[float], counts: list[int]) -> float:
    return sum(-n * math.log(q) for q, n in zip(p, counts, strict=True) if n) / sum(counts)


HALF = [0, 5, 0, 5, 0]
expect("loss of model A", mean_loss(A, HALF), 0.878, 5e-4)
expect("loss of model B", mean_loss(B, HALF), 3.18, 5e-3)
expect("loss at the ratios 0.5 and 0.5", mean_loss([0, .5, 0, .5, 0], HALF), 0.693, 5e-4)
expect("-log 0.7", -math.log(0.7), 0.357, 5e-4)
expect("-log 0.3", -math.log(0.3), 1.204, 5e-4)
expect("loss at 0.7 and 0.3, demonstrations 7 and 3", mean_loss([0, .7, 0, .3, 0], [0, 7, 0, 3, 0]), 0.611, 5e-4)
for counts, want in (([0, 5, 0, 5, 0], 0.5), ([0, 7, 0, 3, 0], 0.7), ([0, 2, 0, 8, 0], 0.2)):   # second way: a search
    best = min((i / 1000 for i in range(1, 1000)), key=lambda q: mean_loss([0, q, 0, 1 - q, 0], counts))
    expect(f"the best probability of bin 1 for {counts}", best, want, 1e-9)
for p, want in ((1, 0), (.8, .223), (.5, .693), (.416, .878), (.2, 1.609), (.0415, 3.18)):
    expect(f"-log {p}", -math.log(p), want, 2.5e-3)


def gradient(z: list[float], counts: list[int]) -> list[float]:
    return [q - n / sum(counts) for q, n in zip(softmax(z), counts, strict=True)]


z = [0.0, 2.0, 0.0, 2.0, 0.0]
for counts in ([0, 1, 0, 0, 0], HALF):                                                # second way: finite differences
    for k, g in enumerate(gradient(z, counts)):
        up, down = z.copy(), z.copy()
        up[k] += 1e-5
        down[k] -= 1e-5
        expect(f"gradient of score {k} for {counts}", (mean_loss(softmax(up), counts) - mean_loss(softmax(down), counts)) / 2e-5, g, 1e-7)
expect("gradient, the right bin", gradient(z, [0, 1, 0, 0, 0])[1], -0.584, 5e-4)
expect("mean gradient, bins 1 and 3", gradient(z, HALF)[1], -0.084, 5e-4)
expect("mean gradient, a bin that never was right", gradient(z, HALF)[2], 0.056, 5e-4)
for _ in range(4000):
    z = [v - 0.5 * g for v, g in zip(z, gradient(z, HALF), strict=True)]
holds("gradient steps lead towards (0, 0.5, 0, 0.5, 0)", abs(softmax(z)[1] - .5) < 1e-3 and softmax(z)[0] < 1e-3)

# ------------------------------------------------------------------ bins and back
section("칸 번호와 값")


def to_bin(a: float, low: float, high: float, k: int) -> int:
    return min(k - 1, math.floor((min(max(a, low), high) - low) / ((high - low) / k)))


def back(b: int, low: float, high: float, k: int) -> float:
    return low + (b + 0.5) * (high - low) / k


for a, b, value in ((17, 3, 20), (-23, 1, -20), (70, 4, 40), (-60, 0, -40), (50, 4, 40)):
    expect(f"bin of {a} in five", to_bin(a, -50, 50, 5), b)
    expect(f"value of bin {b} in five", back(b, -50, 50, 5), value)
expect("bin of 62 in four", to_bin(62, 0, 100, 4), 2)
expect("back from bin 2 in four", back(2, 0, 100, 4), 62.5)
expect("left end as the value of 29.9", 29.9 - 10, 19.9)
for a, b, value in ((10.3, 138, 10.5), (-0.4, 127, -0.5)):
    expect(f"bin of {a} in 256", to_bin(a, -128, 128, 256), b)
    expect(f"value of bin {b} in 256", back(b, -128, 128, 256), value)
for k, width, error, share in ((16, 16, 8, 62.5), (256, 1, .5, 3.9), (4096, .0625, .03125, .24)):
    expect(f"{k} bins: width", 256 / k, width)
    worst = max(abs(back(to_bin(a, -128, 128, k), -128, 128, k) - a) for a in (random.uniform(-128, 128) for _ in range(200_000)))
    expect(f"{k} bins: the largest error of 200,000 values", worst, error, error * 1e-3)
    expect(f"{k} bins: 1000 values spread over them", 1000 / k, share, 0.01)


def code_token(a: float, low: float, high: float) -> int:                              # action_tokenizer.py, tokenize()
    return int((a - low) / (high - low) * 255)


def code_value(b: int, low: float, high: float) -> float:                              # detokenize()
    return b / 255 * (high - low) + low


expect("the code's formula: 10.3", 138.3 / 256 * 255, 137.76, 5e-3)
expect("the code's bin of 10.3", code_token(10.3, -128, 128), 137)
expect("the code's value of bin 137", code_value(137, -128, 128), 9.54, 5e-3)
expect("the code's error at 10.3", 10.3 - code_value(137, -128, 128), 0.76, 5e-3)
errors = [a - code_value(code_token(a, -128, 128), -128, 128) for a in (random.uniform(-128, 128) for _ in range(200_000))]
expect("the code's largest error", max(errors), 256 / 255, 1e-3)
expect("256 / 255", 256 / 255, 1.004, 5e-4)
holds("the code's value is never above the original", min(errors) > -1e-9)

# ------------------------------------------------------------------ tokens and dimensions
section("행동 토큰과 차원")
expect("scores of one step", 11 * 256, 2816)
losses = [-math.log(p) for p in (0.5, 0.8, 0.25)]
for got, want in zip(losses, (0.693, 0.223, 1.386), strict=True):
    expect("loss of one dimension", got, want, 5e-4)
expect("their sum", sum(losses), 2.303, 5e-4)
holds("256^11 is about 3e26", 3.0e26 < 256 ** 11 < 3.2e26)
xy = [(random.choice((-20, 20)), random.choice((-20, 20))) for _ in range(200_000)]
expect("x and y drawn apart: pairs of no demonstration", sum(x == y for x, y in xy) / len(xy), 0.5, 0.01)
expect("check question: two of eight", 2 * 0.5 ** 3, 0.25)

# ------------------------------------------------------------------ image tokens, FiLM, parameters
section("사진 토큰과 FiLM")
expect("tokens of one image", 9 * 9, 81)
expect("tokens of six images", 6 * 81, 486)
expect("tokens of four images", 4 * 81, 324)
W_GAMMA, W_BETA = [[1, -1], [-1, 1]], [[0, -1], [-1, 0]]
MAPS = [[3, 0, 0, 1], [0, 1, 0, 3]]
for e, gamma, beta, result in (([1, 0], [2, 0], [0, -1], [[6, 0, 0, 2], [-1] * 4]), ([0, 1], [0, 2], [-1, 0], [[-1] * 4, [0, 2, 0, 6]])):
    g = [1 + sum(w * v for w, v in zip(row, e, strict=True)) for row in W_GAMMA]
    b = [sum(w * v for w, v in zip(row, e, strict=True)) for row in W_BETA]
    holds(f"e = {e}: gamma {g}, beta {b}", (g, b) == (gamma, beta))
    holds(f"e = {e}: the two channels", [[gc * x + bc for x in row] for gc, bc, row in zip(g, b, MAPS, strict=True)] == result)
expect("swish(-1)", -1 / (1 + math.exp(1)), -0.27, 5e-3)
expect("a start of 0.2 and 5", 0.2 * 3 + 5, 5.6)
holds("check question: (1, 4) with 3 and -2", [3 * x - 2 for x in (1, 4)] == [1, 10])

# film_efficientnet_encoder.py: DEFAULT_BLOCKS_ARGS (kernel, repeats, in, out, expand, strides), se_ratio 0.25; B3 = width 1.2, depth 1.4
BLOCKS = [(3, 1, 32, 16, 1), (3, 2, 16, 24, 6), (5, 2, 24, 40, 6), (3, 3, 40, 80, 6), (5, 3, 80, 112, 6), (5, 4, 112, 192, 6), (3, 1, 192, 320, 6)]


def width(filters: int) -> int:
    wanted = filters * 1.2
    new = max(8, int(wanted + 4) // 8 * 8)
    return new + 8 if new < 0.9 * wanted else new


stem = width(32)
net = 3 * 3 * 3 * stem + 4 * stem + 7                                                 # stem, its norm, the input's normalization
outs = []
for kernel, repeats, first, out, expand in BLOCKS:
    before, after = width(first), width(out)
    for j in range(math.ceil(1.4 * repeats)):
        inside, squeezed = before * expand, max(1, int(before * 0.25))
        if expand != 1:
            net += before * inside + 4 * inside
        net += kernel * kernel * inside + 4 * inside                                  # depthwise convolution and its norm
        net += inside * squeezed + squeezed + squeezed * inside + inside              # squeeze and excitation
        net += inside * after + 4 * after
        outs.append(after)
        before = after
net += width(320) * width(1280) + 4 * width(1280)
film = sum(2 * (512 + 1) * c for c in [*outs, 512])
last = width(1280) * 512
expect("MBConv blocks", len(outs), 26)
expect("FiLM layers", len([*outs, 512]), 27)
expect("parameters of EfficientNet-B3 without its classifier", net, 10_783_535)
expect("in units of ten thousand", net / 1e4, 1078, 0.5)
expect("parameters of FiLM (ten thousand)", film / 1e4, 423, 0.5)
expect("the 1x1 convolution to 512 (ten thousand)", last / 1e4, 79, 0.5)
expect("their sum (ten thousand)", (net + film + last) / 1e4, 1580, 1)

# ------------------------------------------------------------------ TokenLearner, attention, time
section("TokenLearner와 계산 시간")
expect("attention scores of 486 tokens", 486 ** 2, 236_196)
expect("attention scores of 48 tokens", 48 ** 2, 2304)
expect("their ratio", 486 ** 2 / 48 ** 2, 102.5, 0.05)
expect("tokens in the code", 6 * (8 + 11), 114)
expect("their scores", 114 ** 2, 12_996)
expect("tokens in the code without TokenLearner", 6 * (81 + 11), 552)
expect("their scores", 552 ** 2, 304_704)
expect("their ratio", 552 ** 2 / 114 ** 2, 23, 0.5)
TOKENS = [(4, 0), (0, 0), (0, 0), (0, 4)]
for name, weights, want in (("A", (.7, .1, .1, .1), (2.8, .4)), ("B", (.1, .1, .1, .7), (.4, 2.8))):
    expect(f"weights of {name}", sum(weights), 1)
    for axis in (0, 1):
        expect(f"new token {name}, number {axis}", sum(w * t[axis] for w, t in zip(weights, TOKENS, strict=True)), want[axis])
expect("check question: 100 tokens to 25", 100 ** 2 / 25 ** 2, 16)
expect("millions of parameters", 16 + 19, 35)
expect("one step at 3 Hz", 1 / 3, 0.333, 5e-4)
expect("15 ms times 2.4", 15 * 2.4, 36)
expect("steps in a second at 1.9 s", 1 / 1.9, 0.53, 5e-3)
holds("280 ms fit into one step", 280 < 1000 / 3)

# ------------------------------------------------------------------ data and results
section("데이터와 결과")
SKILLS = (130, 337, 8, 8, 3, 3, 84, 162, 9)
expect("instructions", sum(SKILLS), 744)
expect("demonstrations of one instruction", 130_000 / 744, 175, 0.5)
expect("share of moving", 100 * 337 / 744, 45, 0.5)
expect("RT-1 over Gato on unseen instructions", 76 - 52, 24)
expect("RT-1 over BC-Z on unseen instructions", 76 - 19, 57)
TABLE2 = {"Gato": (65, 52, 43, 35), "BC-Z": (72, 19, 47, 41), "BC-Z XL": (56, 43, 23, 35), "RT-1": (97, 76, 83, 59)}
for model, row in TABLE2.items():
    holds(f"the row of {model}", f"| {model} | " + " | ".join(f"{v}%" for v in row) + " |" in LESSON)
expect("mean of symbols, reasoning and persons (RT-2, table 5)", (16 + 16 + 20) / 3, 17, 0.5)
low, high, step = -math.pi / 2, math.pi / 2, 1 / 3
expect("bin number of the pouring rotation before rounding", (step - low) / (high - low) * 256, 155.2, 0.05)
expect("bin of the pouring rotation", to_bin(step, low, high, 256), 155)
expect("degrees of 1 rad", math.degrees(1), 57, 0.5)
q01, q99 = -0.3517994859814644, 0.5892666035890578                                     # OpenVLA's config.json, fractal20220817_data, roll
expect("roll, 1 percent", q01, -0.352, 5e-4)
expect("roll, 99 percent", q99, 0.589, 5e-4)
expect("its bin", to_bin(q01, low, high, 256), 99)
expect("its bin", to_bin(q99, low, high, 256), 176)
holds("the code's own formula puts the rotation inside too", code_token(q01, low, high) < code_token(step, low, high) < code_token(q99, low, high))

# ------------------------------------------------------------------ figures
section("그림")
root = ET.parse(FIGURES / "results.svg").getroot()
values = [int(t) for t in re.findall(r"^\d+$", texts("results"), re.MULTILINE)]
holds("results: the sixteen values stand by test and model", values == [TABLE2[m][i] for i in range(4) for m in TABLE2])
bars = [e for e in root.iter(SVG + "rect") if 20 < float(e.get("width")) < 40]
if len(bars) >= 16:
    heights = [float(e.get("height")) for e in bars[:16]]
    holds("results: the bars have the heights of the values", all(abs(h / v - heights[0] / values[0]) < 0.02 for h, v in zip(heights, values, strict=True)))
else:
    holds(f"results: sixteen bars ({len(bars)})", False)
bars = [float(e.get("height")) for e in ET.parse(FIGURES / "ce-compare.svg").getroot().iter(SVG + "rect") if e.get("width") == "40"]
holds("ce-compare: ten bars in proportion", len(bars) == 10 and all(abs(h - 140 * p) < 0.2 for h, p in zip(bars, A + B, strict=True)))
squares = [float(e.get("width")) for e in ET.parse(FIGURES / "attention-cost.svg").getroot().iter(SVG + "rect") if e.get("width") == e.get("height")]
expect("attention-cost: ratio of the two areas", (squares[0] / squares[1]) ** 2, 102.5, 0.6)
holds("film: no word of ReLU, both channels at -1", "ReLU" not in texts("film") and texts("film").count("γ = 0인 채널은 모두 −1") >= 1)
holds("rt1-overview: the mode is called 모드", "모드 1개" in texts("rt1-overview") and "봉우리" not in texts("rt1-overview"))
holds("joint-256: 138 and 10.5", "138번 칸" in texts("joint-256") and "10.5°" in texts("joint-256"))
holds("independent-dims: 0.5", "0.25 + 0.25 = 0.5" in texts("independent-dims"))
holds("tokenlearner: both new tokens", all(w in texts("tokenlearner") for w in ("(2.8, 0.4)", "(0.4, 2.8)")))

# ------------------------------------------------------------------ added by the last check
section("without both ways to save time")
holds("15 ms times 2.4 and 1.7 is about 61 ms", round(15 * 2.4 * 1.7) == 61)

# ------------------------------------------------------------------ the class's pages
section("교안")
pages = json.loads((KIT.parent / "decks" / "data" / "learn4.json").read_text(encoding="utf-8"))["pages"]
for page, words in ((30, ("0%", "평균")), (31, ("혼합 가우시안", "확산 정책")), (33, ("100%",)), (34, ("사전학습 가중치",)), (48, ("874",)), (57, ("집기(대상)", "놓기(대상)")),
                    (61, ("RT-2",)), (62, ("큰 모델 하나를 제어 주기마다", "범위·속도 제한"))):
    holds(f"learn4 page {page}: {', '.join(words)}", all(w in pages[page - 1]["text"] for w in words))
holds("the deck never names RT-1", not any("RT-1" in p["text"] for p in pages))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
