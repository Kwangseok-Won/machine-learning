"""Every number of the lesson off-policy computed again, and every formula by a second way (standard library only).

    python check/off-policy.py            prints what was computed; last line OK, or the values that differ (a few seconds)

The values are those of our page. Where the roadmap's lesson at 5dc3c08 says something else, the line says so. The numbers
taken from papers, settings and the deck are not computed here: check/off-policy.md names the place of each.
"""
import math
import random
import sys
import xml.etree.ElementTree as ET
from itertools import product
from pathlib import Path
from statistics import median

FIGURES = Path(__file__).resolve().parent.parent / "figures" / "off-policy"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []
h = 1e-6


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def drawn(name: str, *wanted: str) -> None:
    """The figure writes these pieces."""
    text = " | ".join("".join(t.itertext()).strip().replace("−", "-") for t in ET.parse(FIGURES / f"{name}.svg").iter(SVG + "text"))  # noqa: RUF001
    missing = [w for w in wanted if w not in text]
    expect(f"figure {name} writes {', '.join(wanted)}", len(missing), 0)


def slope(function, at: float) -> float:
    return (function(at + h) - function(at - h)) / (2 * h)


# ------------------------------------------------------------------ the opening and the table
section("머리와 Q 표")
expect("a million steps at 10 a second: seconds", 1_000_000 / 10, 100_000)
expect("in hours (nearly 28)", 100_000 / 3600, 27.8, 0.05)
expect("Q-learning: target", 0 + 0.9 * 1.0, 0.9)
expect("Q-learning: new Q", 0.5 + 0.1 * (0.9 - 0.5), 0.54, 1e-12)
expect("four numbers in 10 parts", 10 ** 4, 10_000)
expect("four numbers in 100 parts", 100 ** 4, 100_000_000)
grid = {(r, c): 3 * r + c + 1 for r, c in product(range(3), repeat=2)}
cell = {n: rc for rc, n in grid.items()}
V = dict.fromkeys(cell, 0.0)
MOVES = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}


def q(n: int, move: str) -> float:
    """The room of the lesson bandit-mdp: cell 3 is the charger (+1, end), cell 5 the stairs (-1, end)."""
    r, c = cell[n][0] + MOVES[move][0], cell[n][1] + MOVES[move][1]
    to = grid.get((r, c), n)
    return 1.0 if to == 3 else -1.0 if to == 5 else 0.9 * V[to]


for _ in range(60):
    V |= {n: max(q(n, m) for m in MOVES) for n in cell if n not in (3, 5)}
for n, row in ((1, (0.81, 0.73, 0.81, 0.9)), (2, (0.9, -1, 0.81, 1)), (4, (0.81, 0.66, 0.73, -1)), (9, (0.9, 0.81, 0.73, 0.81))):
    expect(f"the Q table drawn for cell {n}", max(abs(round(q(n, m), 2) - w) for m, w in zip(MOVES, row, strict=True)), 0)
expect("cells times moves", 7 * 4, 28)
drawn("table-vs-network", "0.73", "0.66", "7칸 × 4행동 = 28칸", "4.2", "5.0")

section("CartPole이 한 걸음에 움직이는 양")


def cartpole(control, seed: int, steps: int = 500) -> tuple[list[float], list[float], int]:
    """Gymnasium's equations (cartpole.py, euler): degrees and metres moved in each step, and how many steps it stood."""
    rng = random.Random(seed)
    x, v, th, om = (rng.uniform(-0.05, 0.05) for _ in range(4))
    turned, moved = [], []
    for _ in range(steps):
        force = 10.0 if control(x, v, th, om) else -10.0
        temp = (force + 0.05 * om * om * math.sin(th)) / 1.1
        acc = (9.8 * math.sin(th) - math.cos(th) * temp) / (0.5 * (4 / 3 - 0.1 * math.cos(th) ** 2 / 1.1))
        xacc = temp - 0.05 * acc * math.cos(th) / 1.1
        x, v, th2, om = x + 0.02 * v, v + 0.02 * xacc, th + 0.02 * om, om + 0.02 * acc
        turned.append(abs(math.degrees(th2 - th)))
        moved.append(0.02 * abs(v))
        th = th2
        if abs(x) > 2.4 or abs(th) > math.radians(12):
            break
    return turned, moved, len(turned)


controls = {"angle and its speed": lambda x, v, t, o: t + 0.3 * o > 0, "with the cart": lambda x, v, t, o: 0.05 * x + 0.1 * v + t + 0.3 * o > 0, "more of the cart": lambda x, v, t, o: 0.1 * x + 0.2 * v + 1.5 * t + 0.4 * o > 0}
turn, move = [], []
for name, control in controls.items():
    runs = [cartpole(control, seed) for seed in range(20)]
    print(f"    {name}: stood {median(r[2] for r in runs):.0f} steps, median {median(a for r in runs for a in r[0]):.3f} degrees and {median(a for r in runs for a in r[1]):.4f} m in a step")
    turn.append(median(a for r in runs for a in r[0]))
    move.append(median(a for r in runs for a in r[1]))
expect("the pole turns about this many degrees in a step (the lesson says 0.04)", median(turn), 0.17, 0.02)
expect("the cart moves a few millimetres (0.002 to 0.004 m; the lesson says 0.002)", median(move), 0.003, 0.001)

section("비슷하게 계산하는 식")
expect("prediction at x = 2", 0.2 * 2, 0.4)
expect("slope of the squared error", slope(lambda w: (w * 2 - 0.9) ** 2, 0.2), -2, 1e-6)
expect("new w", 0.2 - 0.1 * -2, 0.4)
for x, before, after in ((1, 0.2, 0.4), (2, 0.4, 0.8), (3, 0.6, 1.2)):
    expect(f"Q({x}) before and after", abs(0.2 * x - before) + abs(0.4 * x - after), 0, 1e-12)
drawn("generalization", "x = 2: 0.4 → 0.8", "x = 1: 0.2 → 0.4", "x = 3: 0.6 → 1.2")

# ------------------------------------------------------------------ the target that moves
section("따라 움직이는 목표")
w = 1.0
for target, gap, new in ((1.8, 0.8, 1.4), (2.52, 1.12, 1.96), (3.528, 1.568, 2.744)):
    expect(f"w {w:g}: target", 0.9 * 2 * w, target, 1e-12)
    expect(f"w {w:g}: gap", 1.8 * w - w, gap, 1e-12)
    w += 0.5 * (1.8 * w - w)
    expect("new w", w, new, 1e-12)
expect("the fourth gap", 0.8 * w, 2.20, 0.005)
expect("half the gap is a gradient step of 0.25", 0.25 * -slope(lambda v: (v - 1.8) ** 2, 1.0), 0.4, 1e-6)
expect("the target grew by", 2.52 - 1.8, 0.72, 1e-12)
w, gaps = 1.0, []
for _ in range(4):
    gaps.append(1.8 - w)
    w += 0.5 * (1.8 - w)
expect("with a copy that stands still: 0.8, 0.4, 0.2, 0.1", sum(abs(a - b) for a, b in zip(gaps, (0.8, 0.4, 0.2, 0.1), strict=True)), 0, 1e-12)
w = 1.0
for gap, new in ((-0.2, 0.9), (-0.18, 0.81)):
    expect("gamma 0.4: gap", 0.8 * w - w, gap, 1e-12)
    w += 0.5 * (0.8 * w - w)
    expect("gamma 0.4: w", w, new, 1e-12)
for g in (0.3, 0.45, 0.55, 0.9):
    w = 1.0
    for _ in range(200):
        w += 0.5 * (2 * g * w - w)
    expect(f"gamma {g}: grows without end exactly when 2 gamma > 1", float(w > 1), float(2 * g > 1))
drawn("moving-target", "0.8", "1.12", "1.57", "2.20", "0.4", "0.2", "0.1")

# ------------------------------------------------------------------ DQN
section("DQN의 두 장치")
bar, seen = 1.0, []
for _ in range(3):
    bar = 0.1 * 1.8 + 0.9 * bar
    seen.append(bar)
expect("soft update 1.08, 1.152, 1.217", max(abs(a - b) for a, b in zip(seen, (1.08, 1.152, 1.217), strict=True)), 0, 0.0005)
expect("tau 0.005 in percent of the way", 0.005 * 100, 0.5)
drawn("soft-update", "1.08", "1.152", "1.217")
bar, seen = 1.0, []
for _ in range(3):
    bar *= 1.8                                               # w has reached the target 1.8 bar, then it is copied
    seen.append(bar)
expect("only A, copied each time: 1.8, 3.24, 5.83", max(abs(a - b) for a, b in zip(seen, (1.8, 3.24, 5.83), strict=True)), 0, 0.005)
bar = 1.0
for y, new in ((1.8, 0.76), (1.368, 0.6736), (1.2125, 0.6425), (1.1565, 0.6313)):
    expect("target of A", 1.8 * bar, y, 0.00005)
    v = bar
    for _ in range(4000):                                    # gradient descent on the mean of the two squared errors
        v -= 0.05 * ((v - 1.8 * bar) + 2 * (2 * v - 1))
    expect("w at the end of this stretch, by gradient descent", v, new, 0.00005)
    expect("the same by (y + 2) / 5", (1.8 * bar + 2) / 5, v, 1e-9)
    bar = v
expect("third copy, rounded (the lesson writes 0.643)", 0.642496, 0.642, 0.0005)
for _ in range(60):
    bar = (1.8 * bar + 2) / 5
expect("the limit", bar, 0.625, 1e-12)
expect("Q(1) and Q(2) there", abs(bar - 0.625) + abs(2 * bar - 1.25), 0, 1e-12)
drawn("phase-compare", "1.8", "3.24", "5.83", "0.76", "0.674", "0.625")
expect("updates while a transition stays", 1_000_000 / 4, 250_000)
expect("times it is drawn", 250_000 * 32 / 1_000_000, 8)
rng = random.Random(0)
size, tracked, hits = 500, 0, []
for start in range(40):
    count = 0
    for step in range(size):
        if step % 4 == 0:
            count += sum(rng.randrange(size) == tracked for _ in range(32))
    hits.append(count)
expect("the same in a small simulation (40 transitions, buffer 500)", sum(hits) / len(hits), 8, 1.5)
expect("one transition: PPO of the class", 10, 10)
expect("one transition: SAC, batch 256, one update a step", 256 / 1, 256)
expect("one transition: RLPD, 128 of its own, 20 updates a step", 128 * 20, 2560)
expect("50 million frames of 4 at 60 a second: seconds", 50_000_000 * 4 / 60, 3_333_333, 0.5)
expect("in days (the paper: around 38)", 50_000_000 * 4 / 60 / 86400, 38.6, 0.05)
for name, d, want in (("goes on", 0, 8.2), ("cut by the time limit", 0, 8.2), ("fell", 1, 1)):
    expect(f"question, {name}", 1 + 0.9 * (1 - d) * max(6, 8), want, 1e-12)

# ------------------------------------------------------------------ overestimation
section("크게 잡는 Q")
pairs = list(product((1.3, 0.7), repeat=2))
expect("mean of the larger", sum(max(p) for p in pairs) / 4, 1.15, 1e-12)
expect("mean of the smaller", sum(min(p) for p in pairs) / 4, 0.85, 1e-12)
expect("mean of one estimate", sum(p[0] for p in pairs) / 4, 1, 1e-12)
ten = list(product((1.3, 0.7), repeat=10))
expect("ten actions: mean of the largest", sum(max(p) for p in ten) / len(ten), 1.2994, 0.00005)
drawn("overestimation", "= 1.15", "= 0.85")
target_net, online_net = (5.2, 4.6), (4.4, 5.0)
expect("DQN takes", max(target_net), 5.2)
expect("Double DQN takes", target_net[max((0, 1), key=lambda a: online_net[a])], 4.6)
rng = random.Random(3)
plain = double = 0.0
for _ in range(200_000):                                     # ten equal actions of value 1; the copy shares half of its noise
    shared = [rng.gauss(0, 0.2) for _ in range(10)]
    a = [1 + s + rng.gauss(0, 0.2) for s in shared]
    b = [1 + s + rng.gauss(0, 0.2) for s in shared]
    plain += max(b)
    double += b[max(range(10), key=lambda k: a[k])]
plain, double = plain / 200_000, double / 200_000
print(f"    ten equal actions, half of the noise shared: DQN {plain:.3f}, Double DQN {double:.3f}, true value 1")
expect("with shared noise Double DQN is lower but still above 1", float(1.01 < double < plain), 1)

# ------------------------------------------------------------------ continuous actions
section("연속된 행동의 최댓값과 행위자")


def bowl(a: float) -> float:
    return 1 - (a - 0.5) ** 2


for a, want in ((-2, -5.25), (-1, -1.25), (0, 0.75), (1, 0.75), (2, -1.25)):
    expect(f"Q at {a}", bowl(a), want)
expect("the largest", bowl(0.5), 1)
expect("six joints, five values each", 5 ** 6, 15625)
a = 0.0
for want in (0.25, 0.375, 0.4375):
    expect(f"slope at {a}", slope(bowl, a), -2 * (a - 0.5), 1e-6)
    a += 0.25 * -2 * (a - 0.5)
    expect("next action", a, want, 1e-12)
drawn("continuous-max", "a = -2: -5.25", "0.75", "0.4375")

# ------------------------------------------------------------------ SAC: entropy and the soft policy
section("SAC의 엔트로피와 온도")


def entropy(*p: float) -> float:
    return -sum(x * math.log(x) for x in p if x > 0)


for p, want in (((0.5, 0.5), 0.693), ((0.9, 0.1), 0.325), ((1.0, 0.0), 0)):
    expect(f"entropy of {p}", entropy(*p), want, 0.0005)
for p, part in ((0.5, 0.347), (0.9, 0.095), (0.1, 0.230)):
    expect(f"{p} x -ln {p}", -p * math.log(p), part, 0.0005)
for p, want in ((0.9, -0.105), (0.5, -0.693), (0.25, -1.386), (0.1, -2.303)):
    expect(f"ln {p}", math.log(p), want, 0.0005)
expect("four even actions", entropy(0.25, 0.25, 0.25, 0.25), 1.386, 0.0005)
drawn("entropy-bars", "= 0.693", "= 0.325", "= 0")


def soft(p: float, alpha: float, q1: float = 1.0, q2: float = 0.9) -> float:
    return p * q1 + (1 - p) * q2 + alpha * entropy(p, 1 - p)


for p, mean, ent, bonus, total in ((1, 1.0, 0, 0, 1.0), (0.9, 0.99, 0.325, 0.0325, 1.0225), (0.731, 0.9731, 0.582, 0.0582, 1.0313), (0.5, 0.95, 0.693, 0.0693, 1.0193)):
    expect(f"p {p}: the row", max(abs(p + (1 - p) * 0.9 - mean), abs(entropy(p, 1 - p) - ent) / 10, abs(0.1 * entropy(p, 1 - p) - bonus), abs(soft(p, 0.1) - total)), 0, 0.0001)
for alpha, q2, want, tolerance in ((0.1, 0.9, 0.731, 0.0005), (1, 0.9, 0.525, 0.0005), (0.1, 0.0, 0.99995, 0.00001), (1, 0.0, 0.7311, 0.00005)):
    best = max((k / 100_000 for k in range(1, 100_000)), key=lambda p: soft(p, alpha, 1.0, q2))
    expect(f"alpha {alpha}, Q 1.0 and {q2}: best p by search", best, want, tolerance)
    expect("the same by the softmax of Q / alpha", 1 / (1 + math.exp(-(1.0 - q2) / alpha)), want, tolerance)
expect("the value there", 0.1 * math.log(math.exp(10) + math.exp(9)), 1.0313, 0.00005)
for p in (0.2, 0.6, 0.95):
    s = 1 / (1 + math.exp(-1))
    kl = p * math.log(p / s) + (1 - p) * math.log((1 - p) / (1 - s))
    expect(f"p {p}: value = the best value - alpha KL", soft(p, 0.1), 0.1 * math.log(math.exp(10) + math.exp(9)) - 0.1 * kl, 1e-12)
drawn("soft-policy", "p = 0.731: 1.031", "p = 0.5: 1.019", "0.9: 1.023")
expect("target: bonus", -0.1 * math.log(0.5), 0.069, 0.0005)
expect("target: next state", 0.9 + 0.069, 0.969, 1e-12)
expect("target", 0 + 0.9 * (0.9 - 0.1 * math.log(0.5)), 0.872, 0.0005)
expect("question: bonus", -0.1 * math.log(0.25), 0.1386, 0.00005)
expect("question: next state", 0.9 - 0.1 * math.log(0.25), 1.0386, 0.00005)
expect("question: target", 0.9 * (0.9 - 0.1 * math.log(0.25)), 0.935, 0.0005)
drawn("soft-target", "작은 값 0.9", "= 0.069", "= 0.969", "= 0.872")

section("정규 분포에서 뽑는 행위자")
expect("u", 0.2 + 0.5 * 0.6, 0.5, 1e-12)
expect("mu + 0.1 moves u by 0.1", (0.3 + 0.5 * 0.6) - 0.5, 0.1, 1e-12)


def normal(x: float, mu: float, sigma: float) -> float:
    return math.exp(-((x - mu) ** 2) / (2 * sigma ** 2)) / (sigma * math.sqrt(2 * math.pi))


expect("half of ln(2 pi e)", 0.5 * math.log(2 * math.pi * math.e), 1.42, 0.005)
for sigma, want in ((0.5, 0.73), (1.0, 1.42), (0.1, -0.88)):
    step = sigma / 200
    integral = -sum(normal(k * step, 0, sigma) * math.log(normal(k * step, 0, sigma)) * step for k in range(-2000, 2001))
    expect(f"sigma {sigma}: entropy by the integral", integral, math.log(sigma) + 0.5 * math.log(2 * math.pi * math.e), 1e-6)
    expect(f"sigma {sigma}: as written", integral, want, 0.005)
expect("ln 2 pi", math.log(2 * math.pi), 1.838, 0.0005)
expect("within one sigma", math.erf(1 / math.sqrt(2)), 0.68, 0.005)
expect("tanh 0.5", math.tanh(0.5), 0.462, 0.0005)
expect("tanh 2", math.tanh(2), 0.964, 0.0005)
expect("torque", 2 * math.tanh(0.5), 0.924, 0.0005)
expect("slope of tanh at 2", slope(math.tanh, 2), 0.071, 0.0005)
expect("a stretch of 0.1 becomes", 0.1 * slope(math.tanh, 2), 0.007, 0.0005)
expect("-ln of the slope", -math.log(1 - math.tanh(2) ** 2), 2.65, 0.005)
u, eps = 0.8, 1e-4                                            # the density of a = tanh(u) by counting probability in a small stretch
mass = 0.5 * (math.erf((math.atanh(math.tanh(u) + eps) - 0.2) / (0.5 * math.sqrt(2))) - math.erf((math.atanh(math.tanh(u) - eps) - 0.2) / (0.5 * math.sqrt(2))))
expect("ln of the density of tanh u: by counting and by the formula", math.log(mass / (2 * eps)), math.log(normal(u, 0.2, 0.5)) - math.log(1 - math.tanh(u) ** 2), 1e-6)
drawn("gaussian", "u = 0.5", "엔트로피 0.73", "엔트로피 1.42")
drawn("tanh-squash", "a = 0.462", "0.924")

section("온도를 저절로 맞추기")
expect("sigma whose entropy is -1", math.exp(-1 - 1.42), 0.09, 0.002)
expect("entropy -1.5: alpha", 0.2 - 0.1 * (-1.5 + 1), 0.25, 1e-12)
expect("entropy -0.5: alpha", 0.2 - 0.1 * (-0.5 + 1), 0.15, 1e-12)
for ent, goal in ((-1.5, -1), (0.4, -6)):                    # J(alpha) = mean of -alpha (ln pi + goal), and the mean of ln pi is -entropy
    expect(f"entropy {ent}, goal {goal}: slope of the loss", slope(lambda al: -al * (-ent + goal), 0.2), ent - goal, 1e-6)

# ------------------------------------------------------------------ the robot
section("실물 로봇의 표본")
expect("20 minutes in seconds", 20 * 60, 1200)
expect("transitions at 10 a second", 1200 * 10, 12_000)
expect("updates at 20 a step", 12_000 * 20, 240_000)
expect("controller steps for one goal of the policy", 1000 / 10, 100)
expect("Minitaur: steps of 400 full episodes", 400 * 500, 200_000)
expect("the class's pendulum: 200000 steps of 0.01 s in minutes", 200_000 * 0.01 / 60, 33, 0.5)

print()
print("OK" if not failed else "differs: " + "; ".join(failed))
sys.exit(1 if failed else 0)
