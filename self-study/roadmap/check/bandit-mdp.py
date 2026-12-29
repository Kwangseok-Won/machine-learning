"""Every number of the lesson bandit-mdp computed again, and every formula by a second way (standard library only).

    python check/bandit-mdp.py            prints what was computed; last line OK, or the values that differ (about 20 s)
    python check/bandit-mdp.py --full     the two simulations at the size the page names (about 2 minutes)

The values are those of our page. Where the roadmap's lesson at 5dc3c08 says something else, the line says so. The numbers
taken from papers, settings and the deck are not computed here: check/bandit-mdp.md names the place of each.
"""
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "figures" / "bandit-mdp"
SVG = "{http://www.w3.org/2000/svg}"
FULL = "--full" in sys.argv
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def labels(name: str) -> list[str]:
    return ["".join(t.itertext()).strip() for t in ET.parse(FIGURES / f"{name}.svg").iter(SVG + "text")]


def number(label: str) -> float:
    return float(label.replace("−", "-"))  # noqa: RUF001


# ------------------------------------------------------------------ the two machines
section("기대값과 평균")
B = {4: 0.5, 0: 0.5}
expect("expected value of A", 1 * 1, 1)
expect("expected value of B", sum(x * p for x, p in B.items()), 2)
expect("mean of four values, the fourth is 0", 4 + (0 - 4) / 4, 3)
q, rows = 0.0, []
for n, r in enumerate((6, 2, 4, 0), 1):
    q += (r - q) / n
    rows.append(q)
for n, want in enumerate((6, 4, 4, 3)):
    expect(f"6, 2, 4, 0: mean after {n + 1}", rows[n], want)
expect("the plain mean of 6, 2, 4, 0", sum((6, 2, 4, 0)) / 4, 3)
draws = (0, 0, 4, 4, 0, 4, 4, 0, 4, 4)
expect("ten pulls of B: mean", sum(draws) / 10, 2.4)
expect("ten pulls of B: mean after three", sum(draws[:3]) / 3, 1.33, 0.005)

section("greedy가 B를 버릴 확률")
# With 4s and 0s the mean of B lies below Q(A) = 1 as soon as n > 4k. The walk 4k - n goes up 3 or down 1 with chance 0.5,
# so the chance x that it ever comes one lower solves x = 0.5 + 0.5 x^4.
x = 0.5
for _ in range(200):
    x = 0.5 + 0.5 * x ** 4
expect("greedy gives B up at some time (the page: at least a half)", x, 0.544, 0.0005)
expect("the same as a root of x^3 + x^2 + x = 1", x ** 3 + x ** 2 + x, 1, 1e-9)
# Volume 2, section 1.3: the exploration draw precedes the untried-machine check.
book_rng = random.Random(0)
probabilities = [0.3, 0.5, 0.7]
counts, wins = [0] * 3, [0] * 3
for _ in range(1000):
    if book_rng.random() < 0.1 or 0 in counts:
        machine = book_rng.randrange(3)
    else:
        machine = max(range(3), key=lambda i: wins[i] / counts[i])
    counts[machine] += 1
    wins[machine] += int(book_rng.random() < probabilities[machine])
expect("book: selections of the best machine", counts[2], 885)
expect("book: wins across all machines", sum(wins), 672)

rng = random.Random(1)
gave_up = 0
for _ in range(20000):
    total = pulls = 0
    while pulls < 400:
        total, pulls = total + (4 if rng.random() < 0.5 else 0), pulls + 1
        if total < pulls:
            gave_up += 1
            break
expect("the same by 20,000 games", gave_up / 20000, x, 0.012)

section("ε-greedy와 UCB")
for eps, want in ((0.1, 1.95), (0.5, 1.75), (1.0, 1.5)):
    good = (1 - eps) + eps / 2
    expect(f"epsilon {eps}: reward per step", good * 2 + (1 - good) * 1, want)
expect("chance of B at epsilon 0.1", 0.9 + 0.1 * 0.5, 0.95)
expect("ten arms: chance of the best arm at most", 0.9 + 0.1 / 10, 0.91)
expect("Q(B) after 0 and 4", (0 + 4) / 2, 2)
for v, want in ((10, 2.303), (100, 4.605), (1000, 6.908)):
    expect(f"ln {v}", math.log(v), want, 0.0005)


def bonus(t: float, n: float, c: float = 2.0) -> float:
    return c * math.sqrt(math.log(t) / n)


for arm, estimate, n, ratio, root, extra, total in (("A", 1.5, 80, 0.058, 0.240, 0.480, 1.98), ("B", 1.2, 15, 0.307, 0.554, 1.108, 2.31), ("C", 0.5, 5, 0.921, 0.960, 1.919, 2.42)):
    expect(f"arm {arm}: ln t / N", math.log(100) / n, ratio, 0.0005)
    expect(f"arm {arm}: root", math.sqrt(math.log(100) / n), root, 0.0005)
    expect(f"arm {arm}: bonus", bonus(100, n), extra, 0.0006)
    expect(f"arm {arm}: sum", estimate + bonus(100, n), total, 0.005)
expect("C pulled 15 times more, t is 115 by then (lesson: 0.960 at t = 100)", bonus(115, 20), 0.974, 0.0005)
expect("the lesson's value for t = 100", bonus(100, 20), 0.960, 0.0005)
expect("C not pulled until t = 1000", bonus(1000, 5), 2.351, 0.0005)
expect("four times N halves the bonus", bonus(100, 20) / bonus(100, 5), 0.5)
expect("question: X", 2 + math.sqrt(4 / 16), 2.5)
expect("question: Y", 1 + math.sqrt(4 / 1), 3)

section("UCB1의 폭이 맞는 조건")
expect("exp(-2 N width^2) with the width of UCB1 is t^-4", math.exp(-2 * 7 * (2 * math.log(50) / 7)), 50 ** -4, 1e-15)
width = math.sqrt(2 * math.log(100) / 10)
expect("machine B, N = 10, t = 100: width", width, 0.960, 0.0005)
above = sum(math.comb(10, k) for k in range(11) if 4 * k / 10 - 2 >= width) / 2 ** 10
expect("machine B: chance to lie above by the width (0 or 4, not between 0 and 1)", above, 0.0547, 0.00005)
expect("machine B: chance on either side", 2 * above, 0.109, 0.0005)
expect("the bound t^-4 at t = 100", 100.0 ** -4, 1e-8, 1e-20)
expect("with the width times the range 4 no such case is left", sum(1 for k in range(11) if abs(4 * k / 10 - 2) >= 4 * width), 0)
expect("N = 8 ln t / gap^2 makes the bonus half the gap", math.sqrt(2 * math.log(500) / (8 * math.log(500) / 0.3 ** 2)), 0.15)

section("arm 10개의 비교")


def testbed(problems: int, steps: int, seed: int) -> dict[str, tuple[list[float], list[float]]]:
    """Mean reward and share of the best arm per step for the three strategies of the figure."""
    rng, out = random.Random(seed), {}
    for kind in ("greedy", "epsilon", "ucb"):
        reward, best_share = [0.0] * steps, [0.0] * steps
        logs = [0.0] + [math.log(t) for t in range(1, steps + 1)]
        for _ in range(problems):
            means = [rng.gauss(0, 1) for _ in range(10)]
            best = means.index(max(means))
            estimates, counts = [0.0] * 10, [0] * 10
            for t in range(1, steps + 1):
                if kind == "epsilon" and rng.random() < 0.1:
                    arm = rng.randrange(10)
                elif kind == "ucb":
                    if t <= 10:
                        arm = counts.index(0)
                    else:
                        scores = [e + 2 * math.sqrt(logs[t] / n) for e, n in zip(estimates, counts, strict=True)]
                        arm = scores.index(max(scores))
                else:
                    top = max(estimates)
                    ties = [i for i, e in enumerate(estimates) if e == top]
                    arm = ties[0] if len(ties) == 1 else rng.choice(ties)
                r = rng.gauss(means[arm], 1)
                counts[arm] += 1
                estimates[arm] += (r - estimates[arm]) / counts[arm]
                reward[t - 1] += r / problems
                best_share[t - 1] += (arm == best) / problems
        out[kind] = reward, best_share
    return out


size = 2000 if FULL else 300
slack = 0.03 if FULL else 0.09
result = testbed(size, 1000, 3)
for kind, want, share in (("greedy", 1.04, 0.37), ("epsilon", 1.39, 0.80), ("ucb", 1.50, 0.86)):
    expect(f"{kind}: reward of the last 100 steps, {size} problems", sum(result[kind][0][-100:]) / 100, want, slack)
    expect(f"{kind}: share of the best arm", sum(result[kind][1][-100:]) / 100, share, slack)
first = [sum(result[k][0][:10]) / 10 for k in ("epsilon", "ucb")]
late = [sum(result[k][0][60:200]) / 140 for k in ("epsilon", "ucb")]
expect("UCB starts lower than epsilon-greedy (steps 1 to 10)", first[1] < first[0], 1)
expect("UCB lies higher from about step 50 on (steps 61 to 200)", late[1] > late[0], 1)

# ------------------------------------------------------------------ the 3 x 3 room
section("격자 방")
CHARGER, STAIRS, GAMMA = 3, 5, 0.9
MOVES = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
SIDES = {"up": ("left", "right"), "down": ("left", "right"), "left": ("up", "down"), "right": ("up", "down")}
CELLS = [c for c in range(1, 10) if c not in (CHARGER, STAIRS)]


def move(cell: int, action: str) -> int:
    row, col = divmod(cell - 1, 3)
    row, col = min(max(row + MOVES[action][0], 0), 2), min(max(col + MOVES[action][1], 0), 2)
    return 3 * row + col + 1


def reward(cell: int) -> float:
    return {CHARGER: 1.0, STAIRS: -1.0}.get(cell, 0.0)


def outcomes(cell: int, action: str, slip: bool) -> list[tuple[float, int]]:
    if not slip:
        return [(1.0, move(cell, action))]
    return [(0.8, move(cell, action))] + [(0.1, move(cell, side)) for side in SIDES[action]]


def q_value(values: dict[int, float], cell: int, action: str, gamma: float, slip: bool, extra=None) -> float:
    return sum(p * (reward(c) + (extra(cell, c) if extra else 0.0) + gamma * values.get(c, 0.0)) for p, c in outcomes(cell, action, slip))


def sweeps(gamma: float, slip: bool, extra=None, limit: float = 1e-4, most: int = 5000):
    values, history, changes = dict.fromkeys(CELLS, 0.0), [], []
    while len(changes) < most:
        new = {c: max(q_value(values, c, a, gamma, slip, extra) for a in MOVES) for c in CELLS}
        changes.append(max(abs(new[c] - values[c]) for c in CELLS))
        values = new
        history.append(values)
        if changes[-1] < limit:
            break
    return values, history, changes


def greedy(values, gamma, slip, extra=None) -> dict[int, list[str]]:
    out = {}
    for c in CELLS:
        scores = {a: q_value(values, c, a, gamma, slip, extra) for a in MOVES}
        out[c] = [a for a, s in scores.items() if s > max(scores.values()) - 1e-9]
    return out


expect("cell 2, right, slippery: expected reward of the step", 0.8 * 1 + 0.1 * 0 + 0.1 * -1, 0.7)
for path, want in (((7, 4, 1, 2, 3), 0.729), ((7, 4, 1, 2, 1, 2, 3), 0.590), ((7, 8, 5), -0.9)):
    g = sum(GAMMA ** k * reward(c) for k, c in enumerate(path[1:]))
    expect(f"return of the path {' '.join(map(str, path))}", g, want, 0.0005)

section("할인율과 제어 주기")
half = math.log(0.5) / math.log(0.99)
expect("ln 0.5", math.log(0.5), -0.693, 0.0005)
expect("ln 0.99", math.log(0.99), -0.01005, 0.000005)
expect("steps to a half at 0.99", half, 69, 0.05)
expect("seconds at 50 Hz", half * 0.02, 1.38, 0.005)
expect("seconds at 200 Hz", half * 0.005, 0.34, 0.006)
half2 = math.log(0.5) / math.log(0.9975)
expect("steps to a half at 0.9975", half2, 277, 0.2)
expect("seconds of it at 200 Hz", half2 * 0.005, 1.38, 0.006)
expect("1 / (1 - 0.99)", 1 / (1 - 0.99), 100, 1e-9)
expect("1 / (1 - 0.9975) steps of 0.005 s", 0.005 / (1 - 0.9975), 2, 1e-9)
expect("0.99 ^ 100", 0.99 ** 100, 0.37, 0.005)
expect("0.9975 ^ 4", 0.9975 ** 4, 0.99, 0.0001)
total = 0.0
for k, want in enumerate((1, 1.5, 1.75, 1.875)):
    total += 0.5 ** k
    expect(f"1 + 0.5 + ... with {k + 1} terms", total, want)
for n, want in ((10, 0.66), (17, 0.50), (25, 0.36)):
    expect(f"question: 0.96 ^ {n}", 0.96 ** n, want, 0.005)
expect("question: 17 steps at 25 Hz", 17 / 25, 0.68)
expect("question: 0.99 ^ 4", 0.99 ** 4, 0.961, 0.0005)
expect("the class: 1000 steps of reward 1 at 0.99", (1 - 0.99 ** 1000) / 0.01, 100, 0.005)
expect("the class: 10 after 50 steps at 0.9", 10 * 0.9 ** 50, 0.05, 0.005)
expect("the class: 10 after 50 steps at 0.99", 10 * 0.99 ** 50, 6.05, 0.005)

section("보상 설계")
for v, want in ((0, 1), (-1, 0.37), (-4, 0.018)):
    expect(f"exp({v})", math.exp(v), want, 0.005 if v == -1 else 0.0005)
expect("velocity off by 0.5 m/s", math.exp(-0.5 ** 2 / 0.25), 0.37, 0.005)
expect("velocity off by 1 m/s", math.exp(-1 / 0.25), 0.018, 0.0005)


def distance(cell: int) -> int:
    row, col = divmod(cell - 1, 3)
    return row + abs(col - 2)


def closer(cell: int, after: int) -> float:
    return 0.1 if distance(after) < distance(cell) else 0.0


expect("back and forth at 0.99", 0.99 * 0.1 / (1 - 0.99 ** 2), 4.975, 0.0005)
expect("the same as a long sum", sum(0.1 * 0.99 ** k for k in range(1, 4001, 2)), 4.975, 0.0005)
expect("back and forth at 0.9", 0.9 * 0.1 / (1 - 0.81), 0.47, 0.005)
for gamma, straight in ((0.99, False), (0.9, True)):
    values, _, _ = sweeps(gamma, False, closer, 1e-10)
    expect(f"bonus for every step nearer, gamma {gamma}: cell 2 goes into the charger", greedy(values, gamma, False, closer)[2] == ["right"], straight)
for gamma in (0.9, 0.99):
    def shaped(cell: int, after: int, g: float = gamma) -> float:
        return g * -0.1 * distance(after) + 0.1 * distance(cell)
    expect(f"potential, gamma {gamma}: once around", shaped(2, 1) + gamma * shaped(1, 2), 0.1 * (1 - gamma ** 2), 1e-12)
    expect(f"potential, gamma {gamma}: round and round for ever", (shaped(2, 1) + gamma * shaped(1, 2)) / (1 - gamma ** 2), 0.1, 1e-12)
    plain, with_shape = sweeps(gamma, False, None, 1e-10)[0], sweeps(gamma, False, shaped, 1e-10)[0]
    expect(f"potential, gamma {gamma}: the same best actions", greedy(plain, gamma, False) == greedy(with_shape, gamma, False, shaped), 1)

section("가치와 Bellman 식")


def follow(policy: dict[int, str], gamma: float, slip: bool) -> dict[int, float]:
    values = dict.fromkeys(CELLS, 0.0)
    for _ in range(3000):
        values = {c: q_value(values, c, policy[c], gamma, slip) for c in CELLS}
    return values


SHORT = {1: "right", 2: "right", 4: "up", 6: "up", 7: "up", 8: "right", 9: "up"}
short = follow(SHORT, GAMMA, False)
for c, want in ((1, 0.9), (2, 1), (4, 0.81), (6, 1), (7, 0.729), (8, 0.81), (9, 0.9)):
    expect(f"shortest way: V({c})", short[c], want)
always = follow(dict.fromkeys(CELLS, "right"), GAMMA, False)
for c, want in ((1, 0.9), (2, 1), (4, -1), (6, 0), (7, 0), (8, 0), (9, 0)):
    expect(f"always right: V({c})", always[c], want)
slippery = follow(SHORT, GAMMA, True)
expect("slippery, shortest way: V(2)", slippery[2], 0.7692, 0.00005)
expect("the same solved by hand: 0.7 / (1 - 0.09)", 0.7 / (1 - 0.1 * 0.9), slippery[2], 1e-9)
expect("0.9 x 0.7692", 0.9 * 0.7692, 0.6923, 0.00005)
expect("right side of the equation", 0.8 + 0.0692 - 0.1, 0.7692)
for a, want in (("right", 0.9), ("down", 0.729), ("up", 0.81), ("left", 0.81)):
    expect(f"Q(1, {a})", q_value(short, 1, a, GAMMA, False), want)
half_gamma = follow(SHORT, 0.5, False)
for c, want in ((2, 1), (1, 0.5), (4, 0.25)):
    expect(f"question: gamma 0.5, V({c})", half_gamma[c], want)

section("value iteration")
values, history, changes = sweeps(GAMMA, False)
TABLE = {1: (0, 1, 0, 1, 0, 0, 0), 2: (0.9, 1, 0, 1, 0, 0, 0.9), 3: (0.9, 1, 0.81, 1, 0, 0.81, 0.9), 4: (0.9, 1, 0.81, 1, 0.729, 0.81, 0.9)}
for k, row in TABLE.items():
    for c, want in zip(CELLS, row, strict=True):
        expect(f"sweep {k}: V({c})", history[k - 1][c], want)
expect("nothing changes in sweep 5", changes[4], 0)
drawn = [number(t) for t in labels("vi-sweeps") if re.fullmatch(r"[−\d.]+", t)]  # noqa: RUF001
grids = [drawn[i:i + 16][9:] for i in range(0, 80, 16)]
expect("the figure draws sweeps 0 to 4", sum(abs(a - b) for g, k in zip(grids[1:], range(1, 5), strict=True) for a, b in zip(g, TABLE[k], strict=True)), 0)
expect("cell 7: up and right are equally good", greedy(values, GAMMA, False)[7] == ["up", "right"], 1)
slip9, _, changes9 = sweeps(GAMMA, True)
for k, want in enumerate((0.7, 0.504, 0.263)):
    expect(f"slippery: change of sweep {k + 1}", changes9[k], want, 0.0005)
expect("slippery: first sweep with a change under 0.0001", len(changes9), 12)
slip99 = sweeps(0.99, True, None, 1e-12)[0]
slip9 = sweeps(0.9, True, None, 1e-12)[0]
V9, V99 = (0.6485, 0.7692, 0.4032, 0.7692, 0.3589, 0.4032, 0.6485), (0.8753, 0.8974, 0.7871, 0.8974, 0.7783, 0.7871, 0.8753)
for name, got, want in (("0.9", slip9, V9), ("0.99", slip99, V99)):
    for c, w in zip(CELLS, want, strict=True):
        expect(f"slippery, gamma {name}: V*({c})", got[c], w, 0.00005)
drawn = [number(t) for t in labels("slip-policy") if re.fullmatch(r"0\.\d{4}", t)]
expect("the figure draws both", sum(abs(a - b) for a, b in zip(drawn, V9 + V99, strict=True)), 0)
want9 = {1: ["right"], 2: ["right"], 4: ["up"], 6: ["up"], 7: ["up", "right"], 8: ["right"], 9: ["up"]}
want99 = {1: ["right"], 2: ["up"], 4: ["left"], 6: ["right"], 7: ["up", "right"], 8: ["down"], 9: ["up"]}
expect("slippery, gamma 0.9: the actions of the table", greedy(slip9, 0.9, True) == want9, 1)
expect("slippery, gamma 0.99: the actions of the table", greedy(slip99, 0.99, True) == want99, 1)
expect("gamma 0.99: Q(2, up)", q_value(slip99, 2, "up", 0.99, True), 0.8974, 0.00005)
expect("gamma 0.99: Q(2, right)", q_value(slip99, 2, "right", 0.99, True), 0.7888, 0.00005)
expect("its parts", 0.7107 + 0.0867 + 0.1, 0.8974)

section("Q-러닝")
expect("one update", 0.5 + 0.1 * (0.9 - 0.5), 0.54)
for alpha, want in ((1.0, 1), (0.5, 0.72)):
    q = 0.0
    for target in (1, 1, -1, 1, 1):
        q += alpha * (target - q)
    expect(f"targets 1, 1, -1, 1, 1 with alpha {alpha}", q, want, 0.005)
expect("the same with alpha 1/n", sum((1, 1, -1, 1, 1)) / 5, 0.6)
table = dict.fromkeys((7, 4, 1, 2), 0.0)
for episode, row in enumerate(((0, 0, 0, 1), (0, 0, 0.9, 1), (0, 0.81, 0.9, 1), (0.729, 0.81, 0.9, 1)), 1):
    for c, after in ((7, 4), (4, 1), (1, 2), (2, 3)):
        table[c] = 1.0 if after == 3 else 0.9 * table[after]
    for c, want in zip((7, 4, 1, 2), row, strict=True):
        expect(f"alpha 1, episode {episode}: Q of cell {c}", table[c], want)
q = 0.0
for want in (0.5, 0.75, 0.875):
    q += 0.5 * (1 - q)
    expect("alpha 0.5: Q(2, right)", q, want)
expect("question: target", 0.9 * 0.81, 0.729)
expect("question: new Q", 0.5 + 0.5 * (0.9 * 0.81 - 0.5), 0.6145)


def learn(rng: random.Random, ties: str, start: str) -> tuple[bool, list[int]]:
    """3,000 episodes with alpha 0.5 and epsilon 0.2: is the best Q of every cell V* within 0.01, and which cells are not?"""
    names = list(MOVES)
    table = {c: [0.0] * 4 for c in CELLS}
    for _ in range(3000):
        cell = 7 if start == "cell 7" else rng.choice(CELLS)
        while cell in table:
            row = table[cell]
            if rng.random() < 0.2:
                a = rng.randrange(4)
            else:
                best = [i for i in range(4) if row[i] == max(row)]
                a = best[0] if ties == "first" else rng.choice(best)
            after = move(cell, names[a])
            row[a] += 0.5 * (reward(after) + (0.9 * max(table[after]) if after in table else 0.0) - row[a])
            cell = after
    wrong = [c for c in CELLS if abs(max(table[c]) - short[c]) > 0.01]
    return not wrong, wrong


runs = 300 if FULL else 60
outcomes_ = [learn(random.Random(seed), "random", "cell 7") for seed in range(runs)]
right = sum(good for good, _ in outcomes_)
expect(f"{runs} runs from cell 7: share with every cell right (the page: about a half)", right / runs, 0.52, 0.08 if FULL else 0.18)
side = sum(1 for good, wrong in outcomes_ if not good and (set(wrong) <= {8, 9, 6} or set(wrong) <= {4, 1, 2}))
expect("runs that went wrong: the wrong cells lie on the way not taken (share)", side / max(1, runs - right), 1, 0.12)
expect(f"{runs} runs from random cells: share with every cell right", sum(learn(random.Random(seed), "random", "any")[0] for seed in range(runs)) / runs, 1)

section("수업의 격자 방 (교안 learn3c 36~40쪽, b07_qlearning.py)")
ROOM = ("......", "......", "......", "S####C")


def step_room(cell: tuple[int, int], action: str) -> tuple[tuple[int, int], float, bool]:
    row, col = min(max(cell[0] + MOVES[action][0], 0), 3), min(max(cell[1] + MOVES[action][1], 0), 5)
    if ROOM[row][col] == "#":
        return (3, 0), -100.0, False
    return (row, col), -1.0, ROOM[row][col] == "C"


room = {(r, c): 0.0 for r in range(4) for c in range(6) if ROOM[r][c] in ".S"}


def room_q(cell, action):
    after, r, over = step_room(cell, action)
    return r + (0.0 if over else 0.99 * room[after])


for _ in range(200):
    room = {cell: max(room_q(cell, a) for a in MOVES) for cell in room}
for a, want in (("up", -6.8), ("down", -7.7), ("left", -7.7), ("right", -106.7)):
    expect(f"start cell, {a}: the best score", room_q((3, 0), a), want, 0.05)
expect("seven steps of -1", -(1 - 0.99 ** 7) / 0.01, -6.79, 0.005)
expect("the stairs", -100 + 0.99 * -6.79, -106.7, 0.05)
cell, steps = (3, 0), 0
while ROOM[cell[0]][cell[1]] != "C":
    cell, steps = step_room(cell, max(MOVES, key=lambda a: room_q(cell, a)))[0], steps + 1
expect("steps of the best way", steps, 7)

print()
print("OK" if not failed else "differs: " + "; ".join(failed))
sys.exit(1 if failed else 0)
