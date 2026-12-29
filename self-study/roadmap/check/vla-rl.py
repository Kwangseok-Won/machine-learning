"""Every number of the lesson vla-rl computed again (standard library only).

    python check/vla-rl.py            prints what was computed; last line OK, or the values that differ

Numbers taken from papers and public code are not computed here: check/vla-rl.md names the place of each.
"""
import json
import math
import random
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "vla-rl"
LESSON = (KIT / "lessons" / "vla-rl.md").read_text(encoding="utf-8")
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


def points(name: str, tag: str, cls: str) -> list[tuple[float, float]]:
    return [tuple(map(float, p.split(","))) for p in shapes(name, tag, cls)[0].get("points").split()]


def bell(x: float, mean: float = 0, sigma: float = 1) -> float:
    return math.exp(-((x - mean) / sigma) ** 2 / 2) / (sigma * math.sqrt(2 * math.pi))


def right_of_zero(mean: float) -> float:
    return .5 * (1 + math.erf(mean / math.sqrt(2)))


# ------------------------------------------------------------------ copying demonstrations
rate = lambda center: center * .95 + (1 - center) * .5  # noqa: E731
expect("copying 70 to 30", rate(.7), .815)
expect("below the center alone, points", 95 - 81.5, 13.5)
expect("question: 40 to 60", rate(.4), .68)
random.seed(1)
wins = sum(random.random() < (.95 if random.random() < .7 else .5) for _ in range(400_000)) / 400_000
expect("the same by drawing 400,000 attempts", wins, .815, .003)
bars = [float(shapes("demo-ceiling", "rect", f"rate-{k}")[0].get("width")) for k in ("center", "edge", "copy")]
for width, want in zip(bars, (95, 50, 81.5), strict=True):
    expect("demo-ceiling: a bar", width / 4.6, want, .05)

expect("a chunk that fails after a slip", .02 * .2, .004)
for n, never, mostly in ((10, .817, .961), (20, .668, .923), (40, .446, .852)):
    expect(f"{n} chunks, no recovery", .98 ** n, never, .0005)
    expect(f"{n} chunks, 80 percent recovered", (1 - .02 * .2) ** n, mostly, .0005)
for cls, p in (("fails", .98), ("recovers", .996)):
    x, y = points("recovery", "polyline", cls)[40]
    expect(f"recovery: the end of {cls}", (266 - y) / 220, p ** 40, .001)

# ------------------------------------------------------------------ advantages, and the program on the page
expect("baseline of 6 in 20", 6 / 20, .3)
expect("question: 2 in 10", 1 - 2 / 10, .8)
expect("GRPO: 3 in 8", 3 / 8, .375)
for won in (0, 1, 6, 19):
    a = [(1 if i < won else 0) - won / 20 for i in range(20)]
    holds(f"{won} in 20: the advantages add up to zero", abs(sum(a)) < 1e-9 and (won > 0 or not any(a)))
    ys = [float(e.get("cy")) for e in shapes("sparse-signal", "circle", f"episode-{won}")]
    holds(f"sparse-signal: {won} in 20", len(ys) == 20 and all(abs((190 - y) / 100 - v) < .001 for y, v in zip(ys, a, strict=True)))


def program(**changes: str) -> str:
    source = (KIT / "code" / "vla-rl" / "cup_rl.py").read_text(encoding="utf-8")
    for old, new in changes.values():
        assert old in source
        source = source.replace(old, new)
    return subprocess.run([sys.executable, "-c", source], capture_output=True, text=True, check=True).stdout


printed = program()
holds("the program prints what the page shows", printed == (KIT / "code" / "vla-rl" / "cup_rl.txt").read_text(encoding="utf-8"))
last = printed.split("\n")[-2].split()
expect("the program: the center at the end", float(last[3]), .984, .0005)
expect("the program: the success rate at the end", float(last[-1]), .943, .0005)
for seed in range(1, 6):
    end = float(program(seed=("random.seed(0)", f"random.seed({seed})")).split()[-1])
    holds(f"the program with seed {seed} also passes 0.93: {end}", end > .93)
never = program(success=('{"center": 0.95, "edge": 0.50}', '{"center": 0.0, "edge": 0.0}'))
holds("no success, no change", len(set(re.findall(r"center (\S+)", never))) == 1)
expect("SimpleVLA-RL, table 7: 100 demonstrations", sum((9.4, 7.8, 7.8, 10.1, 1.2)) / 5, 7.3, .06)
expect("and with RL", sum((51.6, 25.0, 27.2, 18.8, 4.3)) / 5, 25.4, .06)
expect("1,000 demonstrations", sum((28.1, 37.5, 28.7, 17.1, 29.7)) / 5, 28.2, .06)
expect("and with RL", sum((61.2, 45.3, 37.5, 39.6, 68.3)) / 5, 50.4, .06)

# ------------------------------------------------------------------ rewards
for each, release, chunks, want in ((.1, 3, 20, 1.3), (.1, None, 20, 1.9), (.02, 3, 20, 1.06), (.02, None, 20, .38), (.02, None, 60, 1.18)):
    total = sum(each * (n >= 1 and (release is None or n <= release)) + (n == release) for n in range(chunks))
    expect(f"{each} for a chunk, release {release}, {chunks} chunks", total, want)
for release, want in ((3, 1.1), (None, .1)):
    scores = [.1 * (n >= 1) + (release is not None and n >= release) for n in range(20)]
    expect(f"only the change counts, release {release}", sum(b - a for a, b in zip([0, *scores], scores, strict=False)), want)
for cls, want in (("place-chunk", 1.3), ("hold-chunk", 1.9), ("place-difference", 1.1), ("hold-difference", .1)):
    expect(f"reward-hacking: {cls}", (270 - points("reward-hacking", "polyline", cls)[-1][1]) / 100, want, .001)
value = lambda left, fail=0: sum([-1] * left + [-fail])  # noqa: E731
expect("20 steps before a success", value(20), -20)
expect("5 steps before a success", value(5), -5)
holds("any way to a failure is worth less than -100", all(value(n, 100) <= -100 for n in range(50)) and value(1, 100) < -100)

# ------------------------------------------------------------------ tokens
expect("old probability of the action", .5 * .8 * .25, .1)
expect("new probability of the action", .6 * .8 * .25, .12)
expect("ratio", .12 / .1, 1.2)
expect("the same with logarithms", math.exp(sum(map(math.log, (.6, .8, .25))) - sum(map(math.log, (.5, .8, .25)))), 1.2)
expect("question: ratios multiplied", 1.1 * 1.0 * .9, .99)
expect("56 tokens, one percent each", 1.01 ** (7 * 8), 1.75, .005)
expect("VLA-RL, mean of four suites", (90.2 + 91.8 + 82.2 + 59.8) / 4, 81.0, .01)
expect("OpenVLA, mean of four suites", (84.7 + 88.4 + 79.2 + 53.7) / 4, 76.5, .01)

# ------------------------------------------------------------------ the density of a = 2e + 1
area = right_of_zero(.5) - .5
expect("the area from 0 to 0.5", area, .191, .0006)
expect("the height at 0", bell(0), .399, .0005)
expect("the height at 1", bell(0) / 2, .199, .0006)
expect("the same from the normal distribution with mean 1 and deviation 2", bell(1, 1, 2), bell(0) / 2, 1e-12)
draws = [2 * random.gauss(0, 1) + 1 for _ in range(400_000)]
expect("the same by drawing: share within 0.1 of 1, by width", sum(abs(a - 1) < .1 for a in draws) / 400_000 / .2, .199, .004)
expect("rates of change of a chunk of pi0", (50 * 18) ** 2, 810_000)
for name, scale in (("noise", 1), ("action", 2)):
    p = points("flow-density", "polygon", f"{name}-area")
    size = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1], strict=True))) / 2
    expect(f"flow-density: the area under {name}", size / (48 * 380), area, .001)

# ------------------------------------------------------------------ noise in every step
steps = ((-.5, 2.5, 2.6, .85, .75, .8), (.85, 2.3, 2.3, 1.95, 2.0, 2.0))
ratio, logs = 1, 0
for start, old_v, new_v, got, old_mean, new_mean in steps:
    expect("old mean", start + .5 * old_v, old_mean)
    expect("new mean", start + .5 * new_v, new_mean)
    ratio *= bell(got, new_mean, .1) / bell(got, old_mean, .1)
    logs += ((got - old_mean) ** 2 - (got - new_mean) ** 2) / (2 * .1 ** 2)
expect("height at a distance of 0.1", bell(.1, 0, .1), 2.42, .005)
expect("height at a distance of 0.05", bell(.05, 0, .1), 3.52, .005)
expect("ratio of the way", ratio, 1.455, .0005)
expect("the same from the squares alone", math.exp(logs), ratio, 1e-9)

# ------------------------------------------------------------------ only the good records
share = .7
for turn, center, success in ((0, .7, .815), (1, .816, .867), (2, .894, .902), (3, .941, .924), (4, .968, .936), (5, .983, .942)):
    expect(f"round {turn}: center", share, center, .0005)
    expect(f"round {turn}: success", rate(share), success, .0005)
    expect(f"round {turn}: center by the closed form", .7 * .95 ** turn / (.7 * .95 ** turn + .3 * .5 ** turn), share, 1e-12)
    share = share * .95 / rate(share)

# ------------------------------------------------------------------ choosing the noise
expect("noise above 0, mean 1", right_of_zero(1), .841, .0005)
expect("success with mean 0", right_of_zero(0) * .9 + (1 - right_of_zero(0)) * .6, .75)
expect("success with mean 1", right_of_zero(1) * .9 + (1 - right_of_zero(1)) * .6, .852, .0005)
expect("how rare 3 is beside 0", bell(0) / bell(3), 90, .1)

# ------------------------------------------------------------------ positive and negative
center_won, center_lost, edge_won, edge_lost = 70 * .95, 70 * .05, 30 * .5, 30 * .5
expect("center and success", center_won, 66.5, 1e-9)
expect("successes", center_won + edge_won, 81.5, 1e-9)
expect("labels by the outcome: center among positive", center_won / (center_won + edge_won), .816, .0005)
expect("labels by the outcome: success", rate(center_won / (center_won + edge_won)), .867, .0005)
expect("advantage of the center", .95 - .815, .135)
expect("advantage of the edge", .5 - .815, -.315)
widths = {y: [float(e.get("width")) + 2 for e in shapes("advantage-label", "rect", f"positive-{y}")] for y in (60, 180)}
expect("advantage-label: positive by the outcome", sum(widths[60]) / 5.8, 81.5, .1)
expect("advantage-label: positive by the critic", sum(widths[180]) / 5.8, 70, .1)

# ------------------------------------------------------------------ simulation and the real robot
expect("hours for 1,000 episodes", 1000 * 30 / 3600, 8.3, .05)
expect("runs of 64", math.ceil(1000 / 64), 16)
expect("seconds", 16 * 10, 160)
expect("question: minutes for 200 episodes", 200 * 30 / 60, 100)
expect("SimpleVLA-RL on the real arm, before", (38 + 2 + 0 + 30) / 4, 17.5)
expect("and after", (70 + 10 + 14 + 60) / 4, 38.5)
expect("ConRFT before", (50 + 55 + 30 + 55 + 30 + 20 + 35 + 40) / 8, 39.4, .05)
expect("ConRFT after", (90 + 100 + 100 + 100 + 100 + 100 + 80 + 100) / 8, 96.3, .06)
holds("intervention: 17 and 3 chunks", len(shapes("intervention", "rect", "policy")) == 17 and len(shapes("intervention", "rect", "human")) == 3)


def wilson(wins: int, tries: int, z: float = 1.96) -> tuple[float, float]:
    p, scale = wins / tries, 1 + z * z / tries
    middle, half = p + z * z / (2 * tries), z * math.sqrt(p * (1 - p) / tries + z * z / (4 * tries * tries))
    return 100 * (middle - half) / scale, 100 * (middle + half) / scale


for wins, low, high in ((5, 11, 47), (18, 70, 97), (15, 53, 89), (19, 76, 99)):
    a, b = wilson(wins, 20)
    expect(f"{wins} of 20, low", a, low, .5)
    expect(f"{wins} of 20, high", b, high, .5)

# ------------------------------------------------------------------ the class's pages
pages = json.loads((KIT.parent / "decks" / "data" / "learn4.json").read_text(encoding="utf-8"))["pages"]
for page, words in ((4, ("규칙을 적는다", "보상을 적는다", "시범을 보인다")), (65, ("VLM은 네 번 모두 \"No.\"", "검출기와 깊이"))):
    holds(f"learn4 page {page}: {', '.join(words)}", all(w in pages[page - 1]["text"] for w in words))
holds("the lesson has no dashes", not re.search("[–—]", LESSON))

print(f"\n{'OK' if not failed else 'DIFFERENT: ' + ', '.join(failed)}")
sys.exit(bool(failed))
