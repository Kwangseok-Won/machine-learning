"""Every number of the lesson pi0 computed again (standard library only).

    python check/pi0.py            prints what was computed; last line OK, or the values that differ

Numbers taken from papers, code and published files are not computed here: check/pi0.md names the place of each. The
shapes of the published weights stand below as they were read on 2026-12-28.
"""
import json
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "pi0"
LESSON = (KIT / "lessons" / "pi0.md").read_text(encoding="utf-8")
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


def shapes(name: str, tag: str, cls: str = "") -> list[ET.Element]:
    return [e for e in ET.parse(FIGURES / f"{name}.svg").getroot().iter(SVG + tag) if not cls or e.get("class") == cls]


# ------------------------------------------------------------------ speed
section("속도")
expect("6 Hz in ms", 1000 / 6, 167, 0.5)
expect("actions needed over actions made", 50 / 6, 8.3, 0.05)
expect("question: seven tokens of 0.03 s", 7 * .03, 0.21)
expect("question: actions in a second", 1 / .21, 4.8, 0.05)
expect("the four times of table 1: on board", 14 + 32 + 27, 73)
expect("off board", 73 + 13, 86)
expect("one step without the cache", 14 + 32 + 27 / 10, 48.7)
expect("ten steps without the cache", 10 * (14 + 32 + 2.7), 487)
expect("times longer", 487 / 73, 6.7, 0.05)
expect("question: with the cache", 20 + 40 + 10 * 3, 90)
expect("question: without", 10 * (20 + 40 + 3), 630)
expect("tokens that stay the same", 3 * 256 + 48 + 1, 817)

# ------------------------------------------------------------------ parameters
section("파라미터")
PUBLISHED, UNUSED = 3_501_372_176, 257_152 * 1024                                       # lerobot/pi0_base, header of model.safetensors
expect("the expert's output matrix", UNUSED, 263_323_648)
expect("what the computation uses", PUBLISHED - UNUSED, 3_238_048_528)
expect("in 0.1 billion", (PUBLISHED - UNUSED) / 1e8, 32.4, 0.05)
expect("deck page 61, in billions", PUBLISHED / 1e9, 3.50, 5e-3)


def gemma(width: int, mlp: int, heads: int = 8, size: int = 256, depth: int = 18) -> int:  # layers and final norm, without the embedding
    attention = width * heads * size + 2 * width * size + heads * size * width
    return depth * (attention + 3 * width * mlp + 2 * width) + width


VISION, PROJECTOR = 412_442_352, 2_361_344
INOUT = (32 + 1) * 1024 * 2 + (1024 + 1) * 32 + (2048 + 1) * 1024 + (1024 + 1) * 1024    # state, action in, action out, two layers of the time MLP
total = gemma(2048, 16384) + 257_152 * 2048 + gemma(1024, 4096) + VISION + PROJECTOR + INOUT
expect("second way: the sum of the parts from openpi's configuration", total, PUBLISHED - UNUSED)
expect("the action expert, in 0.1 billion", gemma(1024, 4096) / 1e8, 3, 0.15)
expect("PaliGemma, in 0.1 billion", (gemma(2048, 16384) + 257_152 * 2048 + VISION + PROJECTOR) / 1e8, 30, 1)
expect("projector", 1152 * 2048 + 2048, PROJECTOR)


def lora(width: int, mlp: int, r: int, heads: int = 8, size: int = 256) -> int:         # openpi: lora.Einsum and lora.FeedForward
    q = heads * r * (width + size)
    kv = 2 * r * (width + size)
    out = heads * r * (size + width)
    return 18 * (q + kv + out + 2 * r * (width + mlp) + r * (mlp + width))


small = lora(2048, 16384, 16) + lora(1024, 4096, 32)
expect("LoRA matrices", small, 49_987_584)
expect("image encoder and projector", VISION + PROJECTOR, 414_803_696)
expect("in and out", INOUT, 3_248_160)
expect("all that is trained", small + VISION + PROJECTOR + INOUT, 468_039_440)
expect("the small matrices' share, percent", 100 * small / 468_039_440, 10, 1)

# ------------------------------------------------------------------ attention
section("어텐션의 예")
scores = (1.95, .70, 0)
norm = sum(map(math.exp, scores))
for s, share, value, part in zip(scores, (.70, .20, .10), (10, 4, 2), (7.0, .8, .2), strict=True):
    expect(f"share of {s}", math.exp(s) / norm, share, 5e-3)
    expect("share times value", share * value, part)
expect("sum", .7 * 10 + .2 * 4 + .1 * 2, 8.0)

# ------------------------------------------------------------------ chunk
section("덩어리")
expect("20 Hz, seconds", 50 * .05, 2.5)
expect("numbers of a chunk", 50 * 18, 900)
expect("used by one arm", 50 * 7, 350)
expect("the torso", 18 - 14 - 3, 1)
expect("25 actions at 50 Hz, s", 25 * .02, 0.5)
expect("16 actions at 20 Hz, s", 16 * .05, 0.8)
expect("steps during 73 ms", math.ceil(73 / 20), 4)
expect("steps during 150 ms", math.ceil(150 / 20), 8)
expect("steps during 750 ms", math.ceil(750 / 20), 38)
expect("left of the chunk", 50 - 38, 12)
expect("the new chunk still has 25 after skipping four", min(25, 50 - 4), 25)
expect("control periods between inferences", 500 / 20, 25)
expect("PID runs for one target", 20 / 1, 20)
expect("GR00T N1, chunks in a second", 1000 / 63.9, 15.6, 0.05)

# ------------------------------------------------------------------ flow matching
section("흐름 맞추기")
A, noise = 2.0, -0.5
expect("half way", .5 * A + .5 * noise, 0.75)
expect("velocity", A - noise, 2.5)
expect("second way: finite difference", (((.5 + 1e-6) * A + (.5 - 1e-6) * noise) - .75) / 1e-6, 2.5, 1e-6)
expect("loss", (2.0 - 2.5) ** 2, 0.25)
x = noise
for i, want in enumerate((.125, .75, 1.375, 2.0)):
    x += .25 * 2.5
    expect(f"step {i + 1}", x, want)
expect("the wrong sign", noise + (noise - A), -3.0)
x, t = noise, 1.0                                                                       # openpi: time from 1 to 0, velocity noise - A, dt < 0
for _ in range(10):
    x, t = x - .1 * (noise - A), t - .1
expect("openpi's direction reaches the same action", x, A)
expect("question: place", .2 * 1.0 + .8 * 3.0, 2.6)
expect("question: velocity", 1.0 - 3.0, -2.0)
expect("question: the rest of the way", 2.6 + .8 * -2, 1.0)
rows = re.findall(r"^\| (0(?:\.\d)?) \| (−?[\d.]+) \| ([\d.]+) \| (−?[\d.]+) \| (−?[\d.]+) \|$", LESSON, re.M)  # noqa: RUF001
holds("ten rows in the table", len(rows) == 10)
random.seed(1)
x = .3
for row in rows:
    t, now, mean, v, new = (float(c.replace("−", "-")) for c in row)  # noqa: RUF001
    up, down = (math.exp(-(x - t * a) ** 2 / (2 * (1 - t) ** 2)) for a in (2, -2))       # second way: the two densities, no tanh
    m = 2 * (up - down) / (up + down)
    expect(f"tau {t}: mean", m, mean, 6e-4)
    expect(f"tau {t}: the formula in the text", 2 * math.tanh(2 * t * x / (1 - t) ** 2), m, 1e-9)
    expect(f"tau {t}: velocity", (m - x) / (1 - t), v, 6e-4)
    expect(f"tau {t}: place", x, now, 6e-4)
    x += .1 * (m - x) / (1 - t)
    expect(f"tau {t}: new place", x, new, 6e-4)
expect("one step from 0.3", .3 + (0 - .3), 0)
near = [0, 0]
for _ in range(400_000):
    tau = .999 * (1 - random.betavariate(1.5, 1))
    near[0] += abs(tau - .1) < .02
    near[1] += abs(tau - .9) < .02
expect("density at 0.1", math.sqrt((.999 - .1) / .999), .949, 5e-4)
expect("density at 0.9", math.sqrt((.999 - .9) / .999), .315, 5e-4)
expect("ratio", .949 / .315, 3.0, 0.05)
expect("second way: 400,000 draws", near[0] / near[1], 3.0, 0.15)

# ------------------------------------------------------------------ data
section("데이터")
expect("steps, in 10,000", 10_600 + 79_700, 90_300)
expect("100 times the data", 100 ** .43, 7.2, 0.05)
expect("903M steps at 50 Hz, hours", 903e6 / 50 / 3600, 5017, 0.5)
expect("single arms at 20 Hz, hours", 106e6 / 20 / 3600 + 797e6 / 50 / 3600, 5900, 5)
expect("question: steps of five hours", 5 * 3600 * 50, 900_000)
expect("numbers of a second, two arms", 50 * 14, 700)
expect("slower", 750 / 73, 10, 0.5)

# ------------------------------------------------------------------ figures
section("그림")
holds("speed: 6 actions, 50 needed", len(shapes("speed", "rect", "action-1")) == 6 and len(shapes("speed", "rect", "need")) == 50)
w = [float(e.get("width")) for e in shapes("speed", "rect", "infer")] + [float(e.get("width")) for e in shapes("speed", "rect", "chunk")]
expect("speed: 73 ms beside 167 ms", (w[6] + 2) / (w[0] + 2), 73 / (1000 / 6), 0.01)
holds("attention-mask: 34 cells to read, 15 closed", len(shapes("attention-mask", "rect", "seen")) == 9 + 4 + 21 and len(shapes("attention-mask", "rect", "hidden")) == 49 - 34)
line = shapes("euler", "polyline", "ten")[0].get("points").split()
holds("euler: eleven places", len(line) == 11)
low, high = (float(p.split(",")[1]) for p in (line[-1], shapes("euler", "polyline", "ten")[1].get("points").split()[-1]))
expect("euler: the fourth step on the scale", (float(line[4].split(",")[1]) - (low + high) / 2) / (low - high) * 4, .314, 0.01)
holds("kv-cache: once and ten times", len(shapes("kv-cache", "rect", "violet-f")) == 11 and len(shapes("kv-cache", "rect", "amber-f")) == 20)
holds("sync-async: only the upper row waits", len(shapes("sync-async", "rect", "wait")) == 2 and len(shapes("sync-async", "rect", "infer")) == 4)
bars = [float(e.get("width")) for e in shapes("fast", "rect", "time")]
expect("fast: 73 to 750", bars[0] / bars[1], 73 / 750, 1e-3)

# ------------------------------------------------------------------ the class's pages
section("교안")
pages = json.loads((KIT.parent / "decks" / "data" / "learn4.json").read_text(encoding="utf-8"))["pages"]
for page, words in ((31, ("50단계",)), (32, ("앞으로 k걸음의 행동을 한꺼번에",)), (61, ("π0", "3.50B", "흐름 맞추기, 덩어리", "덩어리 50", "이 맥에서는 돌리지 않았다", "통계로 정규")),
                    (62, ("큰 모델 하나를 제어 주기마다", "VLA에게 넘긴다(π0 논문)"))):
    holds(f"learn4 page {page}: {', '.join(words)}", all(w in pages[page - 1]["text"] for w in words))

print(f"\n{'OK' if not failed else 'DIFFERENT: ' + ', '.join(failed)}")
sys.exit(bool(failed))
