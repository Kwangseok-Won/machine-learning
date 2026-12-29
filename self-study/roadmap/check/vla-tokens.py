"""Every number of the lesson vla-tokens computed again (standard library only).

    python check/vla-tokens.py            prints what was computed; last line OK, or the values that differ

The numbers taken from papers, code and published files are not computed here: check/vla-tokens.md names the place of
each. The quantiles of BridgeData V2 and the parameter counts stand below as they were read on 2026-12-28.
"""
import json
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "vla-tokens"
LESSON = (KIT / "lessons" / "vla-tokens.md").read_text(encoding="utf-8")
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


def shapes(name: str, tag: str) -> list[ET.Element]:
    return list(ET.parse(FIGURES / f"{name}.svg").getroot().iter(SVG + tag))


def texts(name: str) -> str:
    return "\n".join("".join(e.itertext()) for e in shapes(name, "text"))


def to_bin(a: float, low: float, high: float, k: int = 256) -> int:
    return min(k - 1, math.floor((min(max(a, low), high) - low) / ((high - low) / k)))


def back(b: int, low: float, high: float, k: int = 256) -> float:
    return low + (b + 0.5) * (high - low) / k


# ------------------------------------------------------------------ sizes of the models
section("모델의 크기")
PARTS = {"DINOv2": 303_230_976, "SigLIP": 427_680_704, "projector": 71_385_600, "Llama 2": 6_738_939_904}   # safetensors headers
total = sum(PARTS.values())
expect("openvla-7b, all parameters", total, 7_541_237_184)
for name, count in PARTS.items():
    holds(f"{name} stands in the table", f"{count:,}개" in LESSON)
expect("in billions (deck page 61)", total / 1e9, 7.54, 5e-3)
expect("the three layers of the projector", (2176 + 1) * 8704 + (8704 + 1) * 4096 + (4096 + 1) * 4096, PARTS["projector"])
expect("both image encoders, in 0.1 billion", (PARTS["DINOv2"] + PARTS["SigLIP"]) / 1e8, 7.3, 0.05)
expect("SigLIP again: table 1, full minus frozen, in millions", 7188.1 - 6760.4, PARTS["SigLIP"] / 1e6, 0.1)
expect("two bytes each, GB", total * 2 / 1e9, 15.1, 0.05)
expect("RT-2-X to OpenVLA", 55e9 / total, 7, 0.5)

# ------------------------------------------------------------------ bins and tokens
section("칸과 토큰")
expect("bin of 10.3", to_bin(10.3, -128, 128), 138)
expect("back from 138", back(138, -128, 128), 10.5)
RANGES = [(-128, 128)] * 6 + [(0, 64)]
ACTION = [(10.3, 138, 10.5, .2), (45.8, 173, 45.5, -.3), (-30.6, 97, -30.5, .1), (60.2, 188, 60.5, .3), (0, 128, .5, .5), (-12.7, 115, -12.5, .2), (30.4, 121, 30.375, -.025)]
for i, ((a, b, value, error), (low, high)) in enumerate(zip(ACTION, RANGES, strict=True), 1):
    expect(f"dimension {i}: bin", to_bin(a, low, high), b)
    expect(f"dimension {i}: value", back(b, low, high), value)
    expect(f"dimension {i}: error", value - a, error)
expect("gripper 28.9: bin", to_bin(28.9, 0, 64), 115)
expect("bin 115 in the gripper's range", back(115, 0, 64), 28.875)
expect("bin 115 in the joint's range", back(115, -128, 128), -12.5)


def edges(n: int = 256) -> list[float]:                                                # ActionTokenizer: np.linspace(-1, 1, 256)
    return [-1 + 2 * i / (n - 1) for i in range(n)]


def published(x: float) -> tuple[int, float]:                                          # np.digitize, minus one, clipped to 0..254
    grid = edges()
    index = min(max(sum(1 for e in grid if e <= min(max(x, -1), 1)) - 1, 0), 254)
    return index, (grid[index] + grid[index + 1]) / 2


b, centre = published(10.3 / 128)
expect("the published code: number of intervals", len(edges()) - 1, 255)
expect("the published code: bin of 10.3", b, 137)
expect("the published code: value", centre * 128, 10.04, 5e-3)
index = min(max(32000 - 18002 - 1, 0), 254)                                            # predict_action with the token " cup"
expect("the token of cup as an action", (edges()[index] + edges()[index + 1]) / 2, 0.996, 5e-4)

section("분위수")
expect("width, minimum to maximum", 210 / 256, 0.82, 5e-3)
expect("bins where the values are", 20 / (210 / 256), 24, 0.5)
expect("the other bins", 256 - 20 / (210 / 256), 232, 0.5)
expect("width, quantiles", 20 / 256, 0.078, 5e-4)
expect("check question", (576 / 256) / (64 / 256), 9)
LOW = (-0.02872725307941437, -0.04170349963009357, -0.026093858778476715)              # bridge_orig, action, q01 and q99 of x, y, z in m
HIGH = (0.028309678435325586, 0.040855254605412394, 0.040161586627364146)
LARGEST = 0.41691166162490845
expect("x, 1 percent, mm", 1000 * LOW[0], -28.7, 0.05)
expect("x, 99 percent, mm", 1000 * HIGH[0], 28.3, 0.05)
expect("x, largest, mm", 1000 * LARGEST, 417, 0.5)


def bridge(x: float, axis: int) -> float:                                              # there and back through the published code
    low, high = LOW[axis], HIGH[axis]
    return 0.5 * (published(2 * (x - low) / (high - low) - 1)[1] + 1) * (high - low) + low


expect("the largest x comes back as, mm", 1000 * bridge(LARGEST, 0), 28.2, 0.05)
random.seed(3)
for axis, want in enumerate((0.11, 0.16, 0.13)):
    half = 1000 * (HIGH[axis] - LOW[axis]) / 255 / 2
    expect(f"half a bin, axis {axis}, mm", half, want, 5e-3)
    worst = max(1000 * abs(bridge(x, axis) - x) for x in (random.uniform(LOW[axis], HIGH[axis]) for _ in range(4000)))   # second way
    expect(f"largest error of 4,000 values, axis {axis}, mm", worst, half, 2e-3)
expect("range of x, mm", 1000 * (HIGH[0] - LOW[0]), 57.0, 0.05)

# ------------------------------------------------------------------ losses
section("손실")
p = (0.5, 0.8, 0.25)
for q, want in zip(p, (0.693, 0.223, 1.386), strict=True):
    expect(f"-log {q}", -math.log(q), want, 5e-4)
expect("sum", -sum(map(math.log, p)), 2.303, 5e-4)
expect("mean", -sum(map(math.log, p)) / 3, 0.768, 5e-4)
expect("second way: the log of the product", -math.log(math.prod(p)) / 3, 0.768, 5e-4)
expect("-log 0.95", -math.log(.95), 0.051, 5e-4)
expect("-log 0.05", -math.log(.05), 2.996, 5e-4)
loss = -.95 * math.log(.95) - .05 * math.log(.05)
expect("loss without reading the instruction", loss, 0.199, 5e-4)
expect("the part of the red cups", -.95 * math.log(.95), 0.049, 5e-4)
expect("the part of the blue cups", -.05 * math.log(.05), 0.150, 5e-4)
expect("the loss that is left", loss / math.log(2), 0.29, 5e-3)
best = min((i / 1000 for i in range(1, 1000)), key=lambda q: -.95 * math.log(q) - .05 * math.log(1 - q))
expect("0.95 is the best such a model can do", best, 0.95)

# ------------------------------------------------------------------ tables of the RT-2 paper
section("RT-2 논문의 표")
TABLE6 = {("5B", "처음부터"): ((0, 10, 46, 0, 0, 0), 9), ("5B", "미세조정"): ((24, 38, 79, 50, 36, 23), 42), ("5B", "co-fine-tuning"): ((60, 38, 67, 29, 44, 24), 44),
          ("55B", "미세조정"): ((60, 62, 75, 38, 57, 19), 52), ("55B", "co-fine-tuning"): ((70, 62, 96, 48, 63, 35), 63)}
for (size, way), (row, printed) in TABLE6.items():
    expect(f"{size} {way}: mean of the six columns", sum(row) / 6, printed, 0.7)
    holds(f"{size} {way}: the row on the page", re.search(rf"\| {size} \| [^|]*{way} \| {printed}% \|", LESSON) is not None)
expect("55B co-fine-tuning, mean", sum(TABLE6[("55B", "co-fine-tuning")][0]) / 6, 62.3, 0.05)
expect("larger model", 63 - 44, 19)
expect("co-fine-tuning, 55B", 63 - 52, 11)
expect("co-fine-tuning, 5B", 44 - 42, 2)
for row, printed in (((16, 16, 20), 17), ((36, 43, 43), 40), ((82, 46, 53), 60)):
    expect(f"table 5: mean of {row}", sum(row) / 3, printed, 1)
    holds("the row on the page", "| " + " | ".join(f"{v}%" for v in (*row, printed)) + " |" in LESSON)

# ------------------------------------------------------------------ data, new robots, LoRA
section("데이터와 미세조정")
expect("demonstrations seen, in 10,000", 97 * 27, 2619)
expect("in one day", 97 * 27 / 14, 187, 0.5)
expect("bin 138 on a robot with half the range", back(138, -64, 64), 5.25)
expect("bin 128, first robot", back(128, -128, 128), 0.5)
expect("bin 128, second robot", back(128, 0, 256), 128.5)
expect("a matrix of 4096 by 4096, in 10,000", 4096 ** 2 / 1e4, 1678, 0.5)
expect("rank 32", 4096 * 32 * 2, 262_144)
expect("its share, percent", 100 * 262_144 / 4096 ** 2, 1.6, 0.05)
expect("rank 8 beside 1000 by 1000", 8 * 2000, 16_000)
expect("one part in", 1e6 / 16_000, 62.5)
expect("LoRA's share of OpenVLA, percent", 100 * 97.6 / 7188.1, 1.4, 0.05)

# ------------------------------------------------------------------ precision and speed
section("정밀도와 속도")
expect("circle of 300 mm", 2 * 3.14 * 300, 1884)
for k, error, move in ((16, 8, 41.9), (256, 0.5, 2.6)):
    expect(f"{k} bins: half a bin", 256 / k / 2, error)
    expect(f"{k} bins: at the end of the arm, mm", 1884 * error / 360, move, 0.05)
    expect("second way: the arc", 300 * math.radians(error), move, 0.05)
expect("6 Hz", 1 / 6, 0.167, 5e-4)
expect("from 6 to 50", 50 / 6, 8.3, 0.05)
expect("seven times 0.02 s", 1 / (7 * .02), 7, 0.2)
expect("tokens of eight steps", 7 * 8, 56)
expect("seven tokens, 0.01 s each", 1 / .07, 14.3, 0.05)
expect("eight tokens", 1 / .08, 12.5)
for latency, actions, rate in ((0.2396, 1, 4.2), (0.0735, 8, 108.8), (0.0729, 8, 109.7), (0.1120, 8, 71.4)):
    expect(f"{actions} actions in {latency} s", actions / latency, rate, 0.1)
expect("eight actions at 50 Hz, s", 8 / 50, 0.16)
holds("the next chunk is ready before", 0.112 < 0.16)

# ------------------------------------------------------------------ figures
section("그림")
bars = [float(e.get("height")) for e in shapes("size-generalization", "rect") if e.get("width") == "80"]
holds("size-generalization: five bars in proportion", len(bars) == 5 and all(abs(h - 3 * v) < 0.6 for h, v in zip(bars, (9, 42, 44, 52, 63), strict=True)))
bars = [float(e.get("width")) for e in shapes("finetune-strategies", "rect") if e.get("height") == "24"]
holds("finetune-strategies: five bars in proportion", len(bars) == 5 and all(abs(w - 3.75 * v) < 0.6 for w, v in zip(bars, (69.7, 30.3, 47.0, 62.1, 68.2), strict=True)))
kinds = [e.get("class") for e in shapes("speed-timeline", "rect")]
expect("speed-timeline: actions of OpenVLA in a second", kinds.count("action-1"), math.floor(1 / 0.2396))
expect("speed-timeline: actions of OpenVLA-OFT", kinds.count("action-8"), 8 * math.floor(1 / 0.112))
expect("speed-timeline: actions at 50 Hz", kinds.count("need"), 50)
holds("generate-actions: the seven bins of the table", re.findall(r"칸 (\d+)\n(?=\d\n|RT-2)", texts("generate-actions") + "\n") == [str(b) for _, b, _, _ in ACTION])
holds("generate-actions: who masks and who does not", "RT-2는 행동 토큰 밖의 점수를 막고" in texts("generate-actions"))
holds("vla-overview: the counted size, no layer count", "약 7.3억 개" in texts("vla-overview") and "2층" not in texts("vla-overview"))
holds("data-to-robot: both counts", all(w in texts("data-to-robot") for w in ("60개", "100만", "70개", "200만", "97만")))
holds("bin-precision: both rows", all(w in texts("bin-precision") for w in ("41.9mm", "2.6mm")))
holds("grounding-failure: both losses", all(w in texts("grounding-failure") for w in ("0.693", "0.199")))
squares = [e.get("fill") for e in shapes("grounding-failure", "rect") if e.get("width") == "15"]
holds("grounding-failure: 95 and 5 squares", sorted(squares.count(c) for c in set(squares)) == [5, 95])
holds("quantile-range: widths and bins", all(w in texts("quantile-range") for w in ("0.82°", "0.078°", "24칸", "232칸", "255번 칸")))

# ------------------------------------------------------------------ added by the last check
section("trials and the six cells of RT-2's table 6")
tuned, together = (24, 38, 79, 50, 36, 23), (60, 38, 67, 29, 44, 24)
holds("5B: three cells up, two down", (sum(b > a for a, b in zip(tuned, together)), sum(b < a for a, b in zip(tuned, together))) == (3, 2))
holds("5B: the means 42 and 44", round(sum(tuned) / 6) == 42 and round(sum(together) / 6) == 44)
holds("230 rollouts for each model", 17 * 10 + 12 * 5 == 230 and 17 + 12 == 29)
holds("LoRA is less than one rollout of 33 behind", (69.7 - 68.2) / 100 * 33 < 1)

# ------------------------------------------------------------------ the class's pages
section("교안")
pages = json.loads((KIT.parent / "decks" / "data" / "learn4.json").read_text(encoding="utf-8"))["pages"]
for page, words in ((32, ("행동 덩어리",)), (48, ("874",)), (49, ("Is there a red box on the table? No. 틀림",)), (61, ("RT-2", "7.54B", "관절 상태", "통계로 정규")),
                    (62, ("큰 모델 하나를 제어 주기마다", "시연으로 배운 일이면 무엇이든(접기, 닦기)", "그 로봇의 시연으로 미세조정"))):
    holds(f"learn4 page {page}: {', '.join(words)}", all(w in pages[page - 1]["text"] for w in words))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
