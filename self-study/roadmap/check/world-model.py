"""Every number of the lesson world-model computed again (standard library only).

    python check/world-model.py            prints what was computed; last line OK, or the values that differ

Numbers taken from papers and public pages are not computed here: check/world-model.md names the place of each.
"""
import json
import math
import random
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from itertools import product
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "world-model"
CODE = KIT / "code" / "world-model"
LESSON = (KIT / "lessons" / "world-model.md").read_text(encoding="utf-8")
SVG = "{http://www.w3.org/2000/svg}"
CANDIDATES = {"A": (1, 1, 1), "B": (1, 1, 0), "C": (1, 0, 0), "D": (0, 0, 0)}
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
    return [e for e in ET.parse(FIGURES / f"{name}.svg").getroot().iter(SVG + tag) if cls in (e.get("class") or "").split()]


def points(name: str, cls: str) -> list[tuple[float, float]]:
    return [tuple(map(float, p.split(","))) for p in shapes(name, "polyline", cls)[0].get("points").split()]


def imagine(cell: float, actions, w: float = 1, reward=lambda z: -abs(z - 4)) -> tuple[list[float], float]:
    cells = []
    for a in actions:
        cell += w * a
        cells.append(cell)
    return cells, sum(map(reward, cells))


def line_fit(xs: list[float], ys: list[float]) -> tuple[float, float]:
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sum((x - mx) ** 2 for x in xs)
    return slope, my - slope * mx


def best(cell: float, w: float = 1, reward=lambda z: -abs(z - 4)) -> str:
    return max(CANDIDATES, key=lambda n: imagine(cell, CANDIDATES[n], w, reward)[1])


# ------------------------------------------------------------------ learning w
records = [(1, 1, 2), (2, 1, 3), (3, -1, 2), (2, 0, 2)]
loss = lambda w: sum((z + w * a - after) ** 2 for z, a, after in records) / 4  # noqa: E731
for w, want in ((0, .75), (1, 0), (2, .75)):
    expect(f"loss at w = {w}", loss(w), want)
expect("the closed form of the best w", sum(a * (after - z) for z, a, after in records) / sum(a * a for _, a, _ in records), 1)
expect("numbers in one picture", 64 * 64 * 3, 12288)
expect("numbers in PlaNet's latent", 200 + 30, 230)

# ------------------------------------------------------------------ planning
for name, cells, total in (("A", [2, 3, 4], -3), ("B", [2, 3, 3], -4), ("C", [2, 2, 2], -6), ("D", [1, 1, 1], -9)):
    holds(f"{name} from cell 1: {cells}, {total}", imagine(1, CANDIDATES[name]) == (cells, total))
    path = points("candidates", f"plan-{name}")
    holds(f"candidates: the line of {name}", all(abs((262 - y) / 54 - v) < .001 for (_, y), v in zip(path, [1, *cells], strict=True)))
holds("from cell 3: C is best with 0, A gives -3", best(3) == "C" and imagine(3, CANDIDATES["C"])[1] == 0 and imagine(3, CANDIDATES["A"])[1] == -3)
holds("question: from cell 5", imagine(5, (-1, 0, 0))[1] == 0 and imagine(5, (-1, -1, 0))[1] == -2)
holds("A is the best of all 27 from cell 1", max(product((-1, 0, 1), repeat=3), key=lambda s: imagine(1, s)[1]) == (1, 1, 1))
expect("27 orders", 3 ** 3, 27)
expect("81 orders", 3 ** 4, 81)

# ------------------------------------------------------------------ CEM
mean, spread = 0.0, 2.0
for k, (drawn, new_mean, new_spread) in enumerate((((-2, -1, 1, 2), 1.5, .5), ((1, 1.5, 2, 2.5), 2.25, .25), ((2, 2.25, 2.5, 2.75), 2.625, .125))):
    circles = sorted((float(e.get("cx")) - 300) / 88 for e in shapes("cem", "circle", f"drawn-{k}"))
    holds(f"cem: round {k + 1} shows the drawn values", all(abs(a - b) < .001 for a, b in zip(circles, drawn, strict=True)))
    peak = max(points("cem", f"bell-{k}"), key=lambda p: -p[1])[0]
    expect(f"cem: the top of bell {k + 1}", (peak - 300) / 88, mean, .12)
    kept = sorted(drawn, key=lambda a: abs(1 + a - 4))[:2]
    mean = sum(kept) / 2
    spread = math.sqrt(sum((a - mean) ** 2 for a in kept) / 2)
    expect(f"round {k + 1}: mean", mean, new_mean)
    expect(f"round {k + 1}: spread", spread, new_spread)
expect("PlaNet: predictions for one choice", 1000 * 10 * 12, 120_000)
holds("question: 3 and 5 give 4 and 1", (3 + 5) / 2 == 4 and math.sqrt(((3 - 4) ** 2 + (5 - 4) ** 2) / 2) == 1)

# ------------------------------------------------------------------ errors
for w, cells in ((1.5, [2.5, 4, 5.5]),):
    got = imagine(1, (1, 1, 1), w)[0]
    holds("w = 1.5 imagines 2.5, 4, 5.5, off by 0.5, 1, 1.5", got == cells and [a - b for a, b in zip(got, (2, 3, 4), strict=True)] == [.5, 1, 1.5])
for name, dreamt, real in (("A", -3, -3), ("B", -1.5, -4), ("C", -4.5, -6), ("D", -9, -9)):
    holds(f"{name} with w = 1.5: {dreamt} imagined, {real} real", imagine(1, CANDIDATES[name], 1.5)[1] == dreamt and imagine(1, CANDIDATES[name])[1] == real)
for factor, want in ((1.2, 1.49), (1, 1), (.5, .39)):
    e = 0.0
    for _ in range(5):
        e = factor * e + .2
    expect(f"error after five steps, factor {factor}", e, want, .005)
    if factor != 1:
        expect(f"the same in closed form, factor {factor}", .2 * (factor ** 5 - 1) / (factor - 1), e)
    expect(f"error: the end of the line of {factor}", (280 - points("error", f"grow-{factor:g}".replace(".", "-"))[-1][1]) / 150, e, .001)
one = sum((z + 1.5 - (z + 1)) ** 2 for z in (1, 2, 3))
many = sum((a - b) ** 2 for a, b in zip(imagine(1, (1, 1, 1), 1.5)[0], (2, 3, 4), strict=True))
holds("one step at a time 0.75, in a chain 3.5", (one, many) == (.75, 3.5))
expect("question: w = 0.8, four steps", imagine(0, (1,) * 4, .8)[0][-1], 3.2)
expect("rewards -2 and -1 and the value 0", -2 - 1 + 0, -3)
holds("PlaNet: 12 choices are 24 to 96 steps", (12 * 2, 12 * 8) == (24, 96))

# ------------------------------------------------------------------ replanning, and the two programs on the page
cell, story = 1, []
for _ in range(4):
    name = best(cell, 1.5)
    story.append((cell, name, imagine(cell, CANDIDATES[name], 1.5)[1]))
    cell += CANDIDATES[name][0]
holds("replanning with w = 1.5: B, C, C, D", story == [(1, "B", -1.5), (2, "C", -1.5), (3, "C", -1.5), (4, "D", 0)])
robots = [(float(e.get("cx")) - 200) / 78 for e in shapes("mpc", "circle", "robot")]
holds("mpc: the robot at 1, 2, 3, 4", robots == [1, 2, 3, 4])
holds("question: from cell 6", imagine(6, (-1, 0, 0), 1.5)[1] == -1.5 and imagine(6, (-1, -1, 0), 1.5)[1] == -2.5)
for name in ("rail", "cem"):
    out = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, check=True).stdout
    holds(f"{name}.py prints {name}.txt", out == (CODE / f"{name}.txt").read_text(encoding="utf-8"))
printed = (CODE / "rail.txt").read_text(encoding="utf-8")
holds("three times too far stops at 3, backwards runs away", "[1, 2, 3, 3]\n" in printed and printed.count("[1, 0, -1, -2]") == 2)
stay, go = imagine(3, (0, 0, 0), 3)[1], max(imagine(3, s, 3)[1] for s in product((-1, 0, 1), repeat=3) if s[0] == 1)
holds("w = 3 at cell 3: standing still wins without a tie", stay > go)

# ------------------------------------------------------------------ rewards never seen
slope, base = line_fit([0, 1, 2, 3], [-4, -3, -2, -1])
holds("the line through four rewards is z - 4", abs(slope - 1) < 1e-9 and abs(base + 4) < 1e-9)
expect("it predicts for cell 6", 6 * slope + base, 2)
expect("A from cell 3 in this model", imagine(3, CANDIDATES["A"], 1, lambda z: z - 4)[1], 3)
slope, base = line_fit(list(range(7)), [-abs(z - 4) for z in range(7)])
holds(f"a line through all seven still rises ({slope:.3f}) and still picks A", slope > 0 and best(3, 1, lambda z: slope * z + base) == "A")
expect("reward: the guess at cell 6", (160 - points("reward", "line-guess")[-1][1]) / 32, 2, .001)
expect("reward: the truth at cell 6", (160 - points("reward", "truth")[-1][1]) / 32, -2, .001)

# ------------------------------------------------------------------ Pendulum-v1 with random torque (gymnasium's formula: g 10, m 1, l 1, dt 0.05, torque 2, speed 8)
random.seed(0)
near = lambda th: abs((th + math.pi) % (2 * math.pi) - math.pi) < math.radians(20)  # noqa: E731
start = upright = 0
RUNS = 2000
for _ in range(RUNS):
    th, speed = random.uniform(-math.pi, math.pi), random.uniform(-1, 1)
    start += near(th)
    for _ in range(200):
        speed = max(-8, min(8, speed + (15 * math.sin(th) + 3 * random.uniform(-2, 2)) * .05))
        th += speed * .05
        upright += near(th)
expect("upright at the start, percent", 100 * start / RUNS, 11, 1.5)
expect("the same by the angle", 100 * 40 / 360, 11, .2)
expect("upright on average, percent", 100 * upright / RUNS / 200, 4, .5)

# ------------------------------------------------------------------ Dreamer, DayDreamer, V-JEPA 2-AC
expect("return", -9 + -2, -11)
expect("the critic is off by", -8 - -11, 3)
expect("question: return", -6 + -1.5, -7.5)
expect("commands in one hour", 20 * 3600, 72_000)
expect("4 minutes to 16 seconds", 240 / 16, 15)
expect("question: per candidate", (240 / 800) / (16 / 8000), 150)
w = [float(e.get("width")) for e in shapes("spaces", "rect", "seconds")]
expect("spaces: the two bars", w[0] / w[1], 15, .01)
expect("two-ways: 12 steps by 10 rounds", len(shapes("two-ways", "rect", "round")), 120)


def wilson(wins: int, tries: int, z: float = 1.96) -> tuple[float, float]:
    p, scale = wins / tries, 1 + z * z / tries
    middle, half = p + z * z / (2 * tries), z * math.sqrt(p * (1 - p) / tries + z * z / (4 * tries * tries))
    return 100 * (middle - half) / scale, 100 * (middle + half) / scale


for wins, low, high in ((78, 69, 85), (72, 63, 80)):
    a, b = wilson(wins, 100)
    expect(f"{wins} of 100, low", a, low, .5)
    expect(f"{wins} of 100, high", b, high, .5)

# ------------------------------------------------------------------ the class's page
pages = json.loads((KIT.parent / "decks" / "data" / "learn2b.json").read_text(encoding="utf-8"))["pages"]
holds("learn2b page 46: measure, solve, first input, again", all(w in pages[45]["text"] for w in ("1 재기", "2 풀기", "3 첫 입력만", "4 다시")))
holds("the lesson has no dashes", not re.search("[–—]", LESSON))

print(f"\n{'OK' if not failed else 'DIFFERENT: ' + ', '.join(failed)}")
sys.exit(bool(failed))
