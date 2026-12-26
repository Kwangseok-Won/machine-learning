"""Every number of the lesson dagger computed again, and the disputed statements by a second way.

    python check/dagger.py        standard library only; last line OK, or the values that differ

The values named "written" are those of our text. Numbers taken from papers, slides and LeRobot's code are not computed
here: check/dagger.md names the place of each. The part on u and the two bounds is exact (fractions): u is found by trying
every wrong action on every step, the costs once step by step over the states and once by a formula.
"""
import math
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "figures" / "dagger"
SVG = "{http://www.w3.org/2000/svg}"
MINUS = "\N{MINUS SIGN}"                                                      # as the figures write it
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {float(value):.6g} (written {want:g})")
    if not good:
        failed.append(what)


def same(what: str, value: object, want: object) -> None:
    good = value == want
    shown = f"{float(value):.6g}, exactly" if isinstance(value, Fraction) else str(value)
    print(f"{'ok ' if good else 'BAD'} {what}: {shown}" + ("" if good else f" (written {want})"))
    if not good:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def shapes(name: str, tag: str) -> list[ET.Element]:
    return list(ET.parse(FIGURES / f"{name}.svg").iter(SVG + tag))


def points(line: ET.Element) -> list[tuple[float, float]]:
    return [(float(x), float(y)) for x, y in (p.split(",") for p in line.get("points").split())]


def labels(name: str) -> list[str]:
    return ["".join(t.itertext()).strip() for t in shapes(name, "text")]


def color(shape: ET.Element) -> str:
    """The name of the color variable, without the ending -f of the filled one: amber, blue, red, ..."""
    return (shape.get("fill") or "").removeprefix("var(--lf-").split(",")[0].removesuffix("-f")


def apart(a: list[float], b: list[float]) -> float:
    return max(abs(x - y) for x, y in zip(a, b, strict=True))


# ------------------------------------------------------------------ the lane and the demonstrations
section("차선과 시연")
HALF = 3.5 / 2                                                              # metres from the middle to the edge
expect("half the lane", HALF, 1.75)
expect("degrees per metre off", 4 / 0.5, 8)
for y, left, right, x, a in ((0.4, 1.35, 2.15, 0.8, 3.2), (0.6, 1.15, 2.35, 1.2, 4.8), (1.0, 0.75, 2.75, 2.0, 8.0), (0.8, 0.95, 2.55, 1.6, 6.4)):
    for what, value, want in (("left", HALF - y, left), ("right", HALF + y, right), ("x", 2 * y, x), ("answer 4x", 4 * 2 * y, a), ("answer 8y", 8 * y, a)):
        expect(f"{y} m off, {what}", value, want)
    if y != 0.8:                                                            # the check question has no figure
        for text in (f"dL = {left}, dR = {right}", f"x = dR {MINUS} dL = {x}", f"정답 a = 4x = {a}°"):
            same(f"new-labels.svg says '{text}'", text in labels("new-labels"), True)
drawn = [float(c.get("cx")) for c in shapes("new-labels", "circle")]
expect("new-labels.svg: the three places on one scale", (drawn[2] - drawn[1]) / (drawn[1] - drawn[0]), 2, 0.01)
bins = [30, 150, 320, 330, 140, 30]
expect("demonstrations in the bins", sum(bins), 1000)
expect("the same twice", sum(2 * n for n in bins), 2000)
expect("check question: five times as many, 0 to 0.1 m", 330 * 5, 1650)
bars = [float(r.get("height")) for r in shapes("demo-gap", "rect")[2:14]]
expect("demo-gap.svg: bars of 1000 steps", apart([h * 660 / bars[7] for h in bars[::2]], bins), 0, 0.3)
expect("demo-gap.svg: bars of 2000 steps", apart([h * 660 / bars[7] for h in bars[1::2]], [2 * n for n in bins]), 0, 0.3)


# ------------------------------------------------------------------ the drives of the iterations
section("회차")


def drive(known: int, slip: int = 1, experts: tuple[int, ...] = (), steps: int = 15) -> tuple[list[int], bool]:
    """Places of one episode in tenths of a metre, one per step and the last one after it, and whether the car left the lane.
    known: the farthest place with an answer. slip: tenths per step where the answer is known. experts: steps of the expert."""
    y, places = 0, [0]
    for step in range(steps):
        if step not in experts:
            y += slip + max(0, y - known)
        places.append(y)
        if y > 17.5:
            return places, True
    return places, False


def formula(known: int, step: int) -> int:
    """The same place without a loop: one tenth per step, and past the known part the surplus doubles, 0.1 * (2 ** k - 1)."""
    return step if step <= known + 1 else known + 2 ** (step - known) - 1


written = {2: ([0, 1, 2, 3, 4, 6, 10, 18], True), 3: ([*range(12), 13, 17, 25], True), 4: (list(range(16)), False)}
known, pairs, visits = 3, 1000, {place: 0 for place in range(18)}
errors: dict[int, Fraction] = {}
table = {2: (3, 7, 7, 700, 1700), 3: (10, 14, 14, 1400, 3100), 4: (17, 15, 15, 1500, 4600)}
beyond = {2: (3, 300, 0.18), 3: (10, 1300, 0.42), 4: (11, 2400, 0.52)}
curves = {i: points(line) for i, line in zip((2, 3, 4), shapes("iteration-rollouts", "polyline"), strict=True)}
panels = [[r for r in shapes("iteration-data", "rect")[1:-2] if float(r.get("y")) >= top and float(r.get("y")) < top + 140] for top in (40, 180, 320)]
for i in (2, 3, 4):
    places, left = drive(known)
    same(f"iteration {i}: the places (0.1 m)", (places, left), written[i])
    same(f"iteration {i}: the same by the formula", places, [formula(known, step) for step in range(len(places))])
    expect(f"iteration-rollouts.svg: the line of iteration {i}", apart([(310 - y) / 10 for _, y in curves[i]], places), 0, 1e-6)
    recorded = places[:-1]                                                  # the place after the last step is not recorded
    want_known, steps, count, new, total = table[i]
    expect(f"iteration {i}: known part (0.1 m)", known, want_known)
    expect(f"iteration {i}: steps driven", len(places) - 1, steps)
    expect(f"iteration {i}: places recorded", len(set(recorded)), count)
    pairs += 100 * len(recorded)
    expect(f"iteration {i}: new pairs", 100 * len(recorded), new)
    expect(f"iteration {i}: pairs in all", pairs, total)
    for place in recorded:
        visits[place] += 100
    outside = [place for place in recorded if place > 3]
    expect(f"iteration {i}: places beyond 0.3 m", len(outside), beyond[i][0])
    far = sum(n for place, n in visits.items() if place > 3)
    expect(f"iteration {i}: pairs beyond 0.3 m", far, beyond[i][1])
    expect(f"iteration {i}: their share", far / pairs, beyond[i][2], 0.005)
    amber = [float(r.get("height")) * 4 for r in panels[i - 2] if color(r) == "amber"]
    blue = {round((float(r.get("x")) - 143) / 21.737): float(r.get("height")) * 4 for r in panels[i - 2] if color(r) == "blue"}
    expect(f"iteration-data.svg, panel {i - 1}: demonstrations", apart(amber, bins), 0, 1e-6)
    same(f"iteration-data.svg, panel {i - 1}: pairs of DAgger", blue, {place: float(n) for place, n in visits.items() if n})
    text = f"회차 {i} 뒤: 모두 {pairs}쌍, 0.3m 바깥 {far}쌍"
    same(f"iteration-data.svg says '{text}'", text in labels("iteration-data"), True)
    drifts = [b - a for a, b in pairwise(places)]
    errors[i] = Fraction(sum(drifts), 10 * len(drifts))
    same(f"iteration {i}: the sum of the drifts is the last place", sum(drifts), places[-1])
    known = max(known, *recorded)
same("iteration 5 drives as iteration 4", drive(known), written[4])
expect("check question: pairs at 1.0 m after iteration 3", sum(100 for i in (2, 3) for place in written[i][0][:-1] if place == 10), 200)
expect("only demonstrations: pairs within 0.3 m after 4600", 4600 / 1000 * sum(bins), 4600)
for i, drifted, steps, mean in ((2, 1.8, 7, 0.26), (3, 2.5, 14, 0.18), (4, 1.5, 15, 0.10)):
    expect(f"mean drift per step of policy {i}", errors[i], mean, 0.005)
    expect(f"mean drift per step of policy {i}, from the written sum", drifted / steps, float(errors[i]))
heights = [float(r.get("height")) for r in shapes("own-error", "rect")[2:8]]
expect("own-error.svg: the bars", apart([h / 700 for h in heights], [0.1, float(errors[2]), 0.1, float(errors[3]), 0.1, 0.1]), 0, 1e-3)
for slip_known, places, left in ((3, [0, 2, 4, 7, 13, 25], 5), (13, [0, 2, 4, 6, 8, 10, 12, 14, 17, 23], 9), (17, [0, 2, 4, 6, 8, 10, 12, 14, 16, 18], 9)):
    same(f"0.2 m per step, known to {slip_known / 10} m: places and step", (drive(slip_known, 2)[0], len(drive(slip_known, 2)[0]) - 1), (places, left))
same("0.2 m per step: what each iteration knows", (max(3, 13), max(13, 17), max(17, 16)), (13, 17, 17))
expect("1.75 / 0.2", 1.75 / 0.2, 8.75)
same("the policy's own steering stored as the answer: the known part stays and the drive too", drive(3), written[2])

# ------------------------------------------------------------------ what the policy steers and what is stored
section("실행한 조향과 정답")
arrows = [(float(e.get("x1")), float(e.get("y1")), float(e.get("x2")), float(e.get("y2"))) for e in shapes("label-vs-executed", "line")[2:8]]
path = points(shapes("label-vs-executed", "polyline")[0])
expect("the path of the figure: places in metres", apart([(192 - y) / 80 for _, y in path], [0.3, 0.4, 0.6, 1.0, 1.8]), 0, 1e-6)
for k, (y, policy, expert) in enumerate(((0.4, 1.1, 3.2), (0.6, 1.6, 4.8), (1.0, 2.7, 8.0))):
    expect(f"{y} m off: a third of the answer", 8 * y / 3, policy, 0.05)
    (x0, y0), (x1, y1) = path[k + 1], path[k + 2]
    heading = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for name, arrow, angle in (("policy", arrows[2 * k], 8 * y / 3), ("expert", arrows[2 * k + 1], expert)):
        turn = math.degrees(math.atan2(arrow[3] - arrow[1], arrow[2] - arrow[0])) - heading
        expect(f"{y} m off: turn of the {name}'s arrow, five times the angle, to the right", turn / 5, angle, 0.02)

section("다시 학습")
data = [(1, 4), (2, 8), (0.8, 3.2)]
expect("squared errors of 3x", sum((3 * x - a) ** 2 for x, a in data), 5.64)
expect("squared errors of 4x", sum((4 * x - a) ** 2 for x, a in data), 0)
expect("the best line through 0, by least squares", sum(x * a for x, a in data) / sum(x * x for x, _ in data), 4)

# ------------------------------------------------------------------ who drives: beta
section("β")
experts = (1, 4, 8)
mixed, left = drive(3, 1, experts)
same("beta-mix: the places (0.1 m)", (mixed, left), ([0, 1, 1, 2, 3, 3, 4, 6, 10, 10, 18], True))
lines = [points(line) for line in shapes("beta-mix", "polyline")]
expect("beta-mix.svg: the dashed line is the policy alone", apart([(280 - y) / 11.5 for _, y in lines[0]], written[2][0]), 0, 1e-6)
expect("beta-mix.svg: the solid line", apart([(280 - y) / 11.5 for _, y in lines[1]], mixed), 0, 1e-6)
same("beta-mix.svg: who drives", [t for t in labels("beta-mix") if t in ("P", "E")], ["E" if s in experts else "P" for s in range(10)])
same("answers of the ten steps, tenths of a degree", [8 * y for y in mixed[:-1]], [0, 8, 8, 16, 24, 24, 32, 48, 80, 80])
expect("steps of the expert in ten at 0.5, on average", 0.5 * 10, 5)
expect("the mean of 8 and 2 degrees that nobody steers", 0.5 * 8 + 0.5 * 2, 5)
expect("beta of iteration 5 at p = 0.5", 0.5 ** 4, 0.0625)
expect("steps of the expert in 100", 0.5 ** 4 * 100, 6.25)
schedules = [[1.0, 0, 0, 0, 0, 0], [0.5 ** i for i in range(6)], [0.85 ** i for i in range(6)]]
for name, schedule, line in zip(("1[i = 1]", "0.5", "0.85"), schedules, shapes("beta-schedule", "polyline"), strict=True):
    expect(f"beta-schedule.svg: {name}", apart([(300 - y) / 240 for _, y in points(line)], schedule), 0, 3e-4)
expect("0.85 twice", 0.85 ** 2, 0.72, 0.005)
for schedule, want in zip(schedules, (0, 150, 434), strict=True):
    expect("steps of the expert among 600 of iteration 3", schedule[2] * 600, want, 0.51)

# ------------------------------------------------------------------ u and the bounds
section("u와 두 상한")
RIGHT, WRONG = 0, 1


def lane(off: int, action: int) -> int:
    """Quarter metres off after the step: the right action takes one away, a wrong one leaves the car 0.5 m off."""
    return 2 if action == WRONG else max(off - 1, 0)


def cliff(off: int, action: int) -> int:
    """The same lane without a way back."""
    return 2 if action == WRONG or off else 0


def is_off(off: int, action: int, after: int) -> int:
    return int(after > 0)


def is_wrong(off: int, action: int, after: int) -> int:
    return int(action == WRONG)


def expert_cost(world, cost, off: int, steps: int) -> int:
    total = 0
    for _ in range(steps):
        after = world(off, RIGHT)
        total, off = total + cost(off, RIGHT, after), after
    return total


def largest_rise(world, cost, length: int) -> int:
    """u: over every step and place, the cost of one wrong action with the expert after it, less that of the expert alone."""
    rises = []
    for left_over in range(length):
        for off in (0, 1, 2):
            spoiled, kept = world(off, WRONG), world(off, RIGHT)
            rises.append(cost(off, WRONG, spoiled) + expert_cost(world, cost, spoiled, left_over)
                         - cost(off, RIGHT, kept) - expert_cost(world, cost, kept, left_over))
    return max(rises)


def expected(world, cost, wrong: dict[int, Fraction], length: int) -> Fraction:
    """The exact mean cost of a policy that errs with probability wrong[off], starting in the middle."""
    chance, total = {0: Fraction(1)}, Fraction(0)
    for _ in range(length):
        following: dict[int, Fraction] = {}
        for off, p in chance.items():
            for action, q in ((WRONG, wrong[off]), (RIGHT, 1 - wrong[off])):
                after = world(off, action)
                total += p * q * cost(off, action, after)
                following[after] = following.get(after, Fraction(0)) + p * q
        chance = following
    return total


lengths = (5, 10, 20, 50)
same("one mistake on the lane costs two steps, whatever the length", [largest_rise(lane, is_off, t) for t in lengths], [2, 2, 2, 2])
same("counting wrong actions, it costs one", [largest_rise(lane, is_wrong, t) for t in lengths], [1, 1, 1, 1])
same("without a way back it costs all the steps", [largest_rise(cliff, is_off, t) for t in lengths], list(lengths))
same("without a way back, counting wrong actions, one", [largest_rise(cliff, is_wrong, t) for t in lengths], [1, 1, 1, 1])
places, off = [], 0
for step in range(1, 11):                                                   # one mistake on step 4, the expert after it
    off = lane(off, WRONG if step == 4 else RIGHT)
    places.append(off / 4)
same("mistake on step 4, then the expert: metres off after each step", places, [0, 0, 0, 0.5, 0.25, 0, 0, 0, 0, 0])
off, stays = 0, 0
for step in range(1, 11):                                                   # the policy errs from step 4 on
    off = lane(off, WRONG if step >= 4 else RIGHT)
    stays += off > 0
expect("mistake on step 4, then wrong wherever it is off: steps off", stays, 7)
cells = [color(r) == "red" for r in shapes("mistake-chain-dagger", "rect")[1:]]
same("mistake-chain-dagger.svg: red steps", ([k + 1 for k in range(10) if cells[k]], [k + 1 for k in range(10) if cells[10 + k]]), ([4, 5, 6, 7, 8, 9, 10], [4, 5]))
for epsilon, length, cloned, corrected in ((Fraction(1, 100), 10, 0.53, 0.19), (Fraction(1, 100), 20, 1.97, 0.39), (Fraction(1, 100), 40, 7.23, 0.79), (Fraction(1, 10), 10, 4.1, 1.81)):
    lost = expected(lane, is_off, {0: epsilon, 1: Fraction(1), 2: Fraction(1)}, length)   # right in the middle, always wrong elsewhere
    back = expected(lane, is_off, {0: epsilon, 1: epsilon, 2: epsilon}, length)
    fallen = expected(cliff, is_off, {0: epsilon, 1: epsilon, 2: epsilon}, length)
    expect(f"epsilon {float(epsilon)}, {length} steps: behavior cloning", float(lost), cloned, 0.05 if epsilon == Fraction(1, 10) else 0.005)
    same("  the same by the formula", lost, sum(1 - (1 - epsilon) ** t for t in range(1, length + 1)))
    expect(f"epsilon {float(epsilon)}, {length} steps: DAgger", float(back), corrected, 0.005)
    same("  the same by the formula", back, epsilon + (length - 1) * (1 - (1 - epsilon) ** 2))
    same("  DAgger without a way back costs as much as behavior cloning", fallen, lost)
    same("  under the bounds", (lost <= length ** 2 * epsilon, back <= 2 * length * epsilon, fallen <= length * length * epsilon), (True, True, True))
    same("  behavior cloning: wrong actions, as many as steps off", expected(lane, is_wrong, {0: epsilon, 1: Fraction(1), 2: Fraction(1)}, length), lost)
    same("  DAgger: wrong actions, epsilon per step", expected(lane, is_wrong, {0: epsilon, 1: epsilon, 2: epsilon}, length), length * epsilon)
for length, first, second in ((10, 1, 0.2), (20, 4, 0.4), (40, 16, 0.8)):
    expect(f"bounds at 0.01, {length} steps: behavior cloning", length ** 2 * 0.01, first)
    expect(f"bounds at 0.01, {length} steps: DAgger", 2 * length * 0.01, second)
for a, b in ((10, 20), (20, 40)):
    costs = [float(expected(lane, is_off, {0: Fraction(1, 100), 1: Fraction(1), 2: Fraction(1)}, t)) for t in (a, b)]
    expect(f"behavior cloning from {a} to {b} steps, times", costs[1] / costs[0], 3.7, 0.05)
    costs = [float(expected(lane, is_off, {0: Fraction(1, 100), 1: Fraction(1, 100), 2: Fraction(1, 100)}, t)) for t in (a, b)]
    expect(f"DAgger from {a} to {b} steps, times", costs[1] / costs[0], 2, 0.06)
expect("chance of a mistake in the last two steps", 1 - 0.99 ** 2, 0.0199, 1e-6)
expect("ten steps of DAgger by hand", 0.01 + 9 * 0.0199, 0.19, 0.002)
marks = [c for c in shapes("bound-compare", "circle")]
for color_name, power, factor, want in (("red", 2, 1, (0.4, 1.6, 3.6, 6.4, 10)), ("green", 1, 2, (0.4, 0.8, 1.2, 1.6, 2))):
    values = [(290 - float(c.get("cy"))) / 25 for c in marks if color(c) == color_name]
    expect(f"bound-compare.svg: the {color_name} marks", apart(values, list(want)), 0, 1e-6)
    expect("  and what they are", apart(values, [factor * 0.1 * t ** power for t in (2, 4, 6, 8, 10)]), 0, 1e-6)
red, green = (points(line) for line in shapes("bound-compare", "polyline"))
expect("bound-compare.svg: the curve", max(abs((290 - y) / 25 - 0.1 * ((x - 70) / 40) ** 2) for x, y in red), 0, 0.003)
expect("bound-compare.svg: the straight line", max(abs((290 - y) / 25 - 0.2 * (x - 70) / 40) for x, y in green), 0, 1e-6)
expect("a robot of 10 decisions a second in 30 seconds", 10 * 30, 300)
expect("the bounds at 300 steps, times", 300 / 2, 150)
expect("check question: behavior cloning", 20 * 20 * 0.05, 20)
expect("check question: DAgger", 2 * 20 * 0.05, 2)
chosen = [errors[i] for i in (2, 3, 4)]
in_hindsight = [Fraction(sum(1 + max(0, y - 17) for y in written[i][0][:-1]), 10 * (len(written[i][0]) - 1)) for i in (2, 3, 4)]
same("policy 4 on the places of every round, metres per step", in_hindsight, [Fraction(1, 10)] * 3)
expect("the sum of the chosen policies", float(sum(chosen)), 0.54, 0.005)
expect("the sum of policy 4", float(sum(in_hindsight)), 0.30)
regret = float(sum(chosen) - sum(in_hindsight))
expect("regret", regret, 0.24, 0.005)
expect("regret per round after 3", regret / 3, 0.08, 0.005)
expect("regret per round after 10", regret / 10, 0.024, 0.0005)

# ------------------------------------------------------------------ people
section("사람")
for what, value, want in (("one episode", 10 * 60, 600), ("one iteration", 600 * 20, 12000), ("five iterations", 12000 * 5, 60000),
                          ("seconds at one answer per 0.1 s", 60000 / 10, 6000), ("minutes", 6000 / 60, 100)):
    expect(what, value, want)
taken = [r for r in shapes("hg-dagger", "rect")[1:] if color(r) == "amber" and float(r.get("width")) < 100]
spans = [((float(r.get("x")) - 40) / 520 * 600, float(r.get("width")) / 520 * 600) for r in taken]
expect("hg-dagger.svg: where the person takes over", apart([s for s, _ in spans], [120, 300, 470]), 0, 0.1)
expect("hg-dagger.svg: for how long", apart([w for _, w in spans], [20, 20, 20]), 0, 0.1)
expect("answers of three times 20 steps", 3 * 20, 60)
expect("their share", 60 / 600, 0.1)
expect("demonstrations of ALOHA Unleashed", 5345 + 3313, 8658)
expect("their hours at one minute each", 8658 / 60, 144, 0.5)
expect("hours of the easy ones alone", 5345 / 60, 89, 0.5)
expect("times the hours of RaC", 8658 / 60 / 5, 29, 0.5)
expect("class: 17 of 25 in percent", 17 / 25 * 100, 68)

print()
print("OK" if not failed else "differs: " + "; ".join(failed))
sys.exit(1 if failed else 0)
