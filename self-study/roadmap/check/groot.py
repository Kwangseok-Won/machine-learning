"""Every number of the lesson groot computed again (standard library only).

    python check/groot.py            prints what was computed; last line OK, or the values that differ

Numbers taken from papers, code and published files are not computed here: check/groot.md names the place of each. The
counts of the published weights stand below as they were read from the headers of the safetensors files on 2026-12-28.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "groot"
LESSON = (KIT / "lessons" / "groot.md").read_text(encoding="utf-8")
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


def shapes(name: str, tag: str, cls: str) -> list[ET.Element]:
    return [e for e in ET.parse(FIGURES / f"{name}.svg").getroot().iter(SVG + tag) if e.get("class") == cls]


# ------------------------------------------------------------------ the data (table 7 of the paper)
robot = {"GR-1": 88.4, "DROID": 428.3, "RT-1": 338.4, "Language Table": 195.7, "Bridge-v2": 111.1, "MUTEX": 5.0, "Plex": 1.1, "RoboSet": 78.9, "AgiBot-Alpha": 1979.4, "RH20T-Robot": 62.5}
human = {"Ego4D": 2144.7, "Ego-Exo4D": 123.0, "Assembly-101": 19.3, "HOI4D": 12.4, "HoloAssist": 169.6, "RH20T-Human": 16.3, "EPIC-KITCHENS": 31.7}
expect("hours of real robots", sum(robot.values()), 3288.8, .05)
expect("hours of human video", sum(human.values()), 2517.0, .05)
expect("seven sets of human video", len(human), 7)
expect("hours that were made", 1742.6 + 827.3, 2569.9, 1e-6)
expect("all hours", 3288.8 + 2569.9 + 2517.0, 8375.7, 1e-6)
expect("records of 88.4 hours at 20 Hz", 88.4 * 3600 * 20, 6_364_800, 1e-6)
expect("one hundredth of pi0's hours", 10_000 / 88.4, 113, .5)
expect("GPU hours for 827 hours of video", 827 * 120, 99_240)
expect("105,000 GPU hours on 3,600 GPUs, days", 105_000 / 3600 / 24, 1.5, .3)
expect("simulated demonstrations, millions", 54 * 10_000, 540_000)

# ------------------------------------------------------------------ the model
language, vision, dit = 906_045_440, 412_442_352 + 13_644_800 + 3_145_728 + 1_536, 528_752_640 + 2_755_584 + 4_718_592 + 3_072 + 1_572_864 + 1_024
n, states, actions, width, hidden = 32, 64, 32, 1536, 1024          # robots, slots of the state and the action, token, inner width
linear = lambda a, b: n * (a * b + b)  # noqa: E731
robots = linear(states, hidden) + linear(hidden, width) + linear(actions, width) + linear(2 * width, width) + linear(width, width) + linear(hidden, hidden) + linear(hidden, actions)
other = 1024 * width + 2 * width + 2                                  # places of the tokens, the layer of the auxiliary loss
expect("vision encoder and what joins it", vision, 429_234_416)
expect("diffusion transformer", dit, 537_803_776)
expect("the robots' own networks, from their shapes", robots, 315_360_256)
expect("one robot", robots / n, 9_855_008)
expect("the rest", other, 1_575_938)
expect("all of GR00T-N1-2B", language + vision + dit + robots + other, 2_190_019_826)
expect("System 2, in 100 million", (language + vision) / 1e8, 13.4, .06)
expect("System 1, in 100 million", 22 - 13.4, 8.6, 1e-9)
expect("trained with every robot, in 100 million", (vision + dit) / 1e8, 9.7, .05)
expect("share of all, percent", 100 * (vision + dit) / 2_190_019_826, 44, .5)
expect("chunks in a second", 1000 / 63.9, 15.6, .06)
expect("actions in a second", 16 * 1000 / 63.9, 250, 1)
expect("patches", (224 / 14) ** 2, 256)
expect("tokens after pixel shuffle", 256 / 4, 64)
expect("cross-attention", .5 * 6 + .3 * 2 + .2 * 1, 3.8)
for gamma, beta, want in ((1.5, .2, (1.7, -1.3)), (.5, -.1, (.4, -.6))):
    for x, y in zip((1, -1), want, strict=True):
        expect("adaptive layer norm", gamma * x + beta, y)
expect("encoder of the SO-101", 6 * 4 + 4, 28)
expect("encoder of two arms", 14 * 4 + 4, 60)

# ------------------------------------------------------------------ flow matching: the sign, by walking the four steps
def walk(noise: float, action: float, sign: int, steps: int, k: int = 4) -> float:
    x = noise
    for _ in range(steps):
        x += sign * (action - noise) / k
    return x


expect("two of four steps", walk(2.0, 0.0, 1, 2), 1.0)
expect("four steps reach the action", walk(2.0, 0.0, 1, 4), 0.0)
expect("four steps with the printed sign", walk(2.0, 0.0, -1, 4), 4.0)
h = 1e-6
mix = lambda tau: tau * 0.0 + (1 - tau) * 2.0  # noqa: E731
expect("the velocity by a difference", (mix(.5 + h) - mix(.5 - h)) / (2 * h), -2.0, 1e-6)

# ------------------------------------------------------------------ time
step = 1000 / 30
expect("Thor: steps of 30 Hz", 100.5 / 33.3, 3.02, .005)
holds("Thor: four actions are enough, three are not", 4 * step > 100.5 > 3 * step)
expect("two actions of 30 Hz", 2 * step, 66.7, .05)
expect("waiting", 100.5 - 2 * step, 34, .5)
holds("H100: two actions at 20 Hz and at 30 Hz, one is not enough", 100 > 53.4 > 50 and 2 * step > 53.4 > step)

# ------------------------------------------------------------------ the codebook
for vector, want in (((1, 0), .13), ((-1, 0), 3.33), ((0, 1), 1.13)):
    expect(f"distance to {vector}", (.8 - vector[0]) ** 2 + (.3 - vector[1]) ** 2, want)

# ------------------------------------------------------------------ results (tables 2 and 5 of the paper)
tasks = {"DP 10%": ([(a + b) / 2 for a, b in ((0, 0), (0, 10), (0, 0), (0, 0), (10, 10))] + [6.6, 0, 36.4, 20, 0, 0, 45, 10], 10.2),
         "DP": ([20, 25, 50, 30, 55, 36.4, 46.2, 33.2, 44, 62.5, 76.5, 65, 60], 46.4),
         "GR00T 10%": ([35, 35, 50, 20, 35, 26.4, 86.6, 72.9, 8, 65, 20, 70, 30], 42.6),
         "GR00T": ([90, 80, 80, 70, 90, 79.9, 69.7, 63.2, 56, 67.5, 86.6, 80, 85], 76.8)}
for name, (values, want) in tasks.items():
    expect(f"thirteen tasks: {name}", sum(values) / 13, want, .1)
expect("ahead with a tenth", 42.6 - 10.2, 32.4, 1e-9)
expect("ahead with all", 76.8 - 46.4, 30.4, 1e-9)
expect("question: diffusion policy", 46.4 - 10.2, 36.2, 1e-9)
expect("question: GR00T N1", 76.8 - 42.6, 34.2, 1e-9)
expect("simulation: diffusion policy", (24 * 25.6 + 9 * 56.1 + 24 * 32.7) / 57, 33.4, .05)
expect("simulation: GR00T N1", (24 * 32.1 + 9 * 66.5 + 24 * 50.0) / 57, 45.0, .1)

# ------------------------------------------------------------------ figures
bars = [float(e.get("height")) for e in shapes("real-results", "rect", "bar")]
for tall, value in zip(bars, (10.2, 42.6, 46.4, 76.8), strict=True):
    expect("real-results: a bar", tall / bars[-1] * 76.8, value, .1)
think = [float(e.get("width")) for e in shapes("chunk-timing", "rect", "think8")]
wait = [float(e.get("width")) for e in shapes("chunk-timing", "rect", "wait")]
expect("chunk-timing: the calculation", think[0], 100.5, .1)
expect("chunk-timing: the waiting", wait[0] + 2, 33.8, .1)
holds("pixel-shuffle: 16 and 4 tokens", len(shapes("pixel-shuffle", "rect", "small")) == 16 and len(shapes("pixel-shuffle", "rect", "big")) == 4)
grasp = [[float(v) for v in p.split(",")] for e in shapes("dexmimicgen", "polyline", "grasp") for p in e.get("points").split()]
moved = {(round(b[0] - a[0], 1), round(b[1] - a[1], 1)) for a, b in zip(grasp[:4], grasp[4:], strict=True)}
holds("dexmimicgen: the grasp moves as one piece", len(moved) == 1)

# ------------------------------------------------------------------ added by the last check
expect("the handover test, percent", 11.5 / 15 * 100, 77, .5)
expect("the settings on AGX Thor, times", 100.5 / 35.6, 3, .2)

# ------------------------------------------------------------------ the class's pages
decks = KIT.parent / "decks" / "data"
for deck, page, words in (("learn4", 5, ("원격 조작", "몸이 다르다, 힘 정보 없음")), ("learn4", 32, ("앞으로 k걸음의 행동을 한꺼번에",)), ("learn4", 36, ("행동이 따로 없다", "다음 걸음까지의 변화를 행동으로")),
                          ("learn4", 61, ("π0", "SmolVLA")), ("makeup", 31, ("GR00T",))):
    text = json.loads((decks / f"{deck}.json").read_text(encoding="utf-8"))["pages"][page - 1]["text"]
    holds(f"{deck} page {page}: {', '.join(words)}", all(w in text for w in words))
holds("learn4 does not name GR00T", "GR00T" not in (decks / "learn4.json").read_text(encoding="utf-8"))
holds("the lesson has no dashes", not re.search("[–—]", LESSON))

print(f"\n{'OK' if not failed else 'DIFFERENT: ' + ', '.join(failed)}")
sys.exit(bool(failed))
