"""Every number of the lesson policy-gradient computed again, and every formula by a second way (standard library only).

    python check/policy-gradient.py            prints what was computed; last line OK, or the values that differ (a few seconds)

The values are those of our page. Where the roadmap's lesson at 5dc3c08 says something else, the line says so. The numbers
taken from papers, settings and the deck are not computed here: check/policy-gradient.md names the place of each.
"""
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from itertools import product
from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "figures" / "policy-gradient"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def labels(name: str) -> list[str]:
    return ["".join(t.itertext()).strip().replace("−", "-") for t in ET.parse(FIGURES / f"{name}.svg").iter(SVG + "text")]  # noqa: RUF001


def sigmoid(theta: float) -> float:
    return math.exp(theta) / (1 + math.exp(theta))


# ------------------------------------------------------------------ the policy of the two machines
section("확률로 고르는 정책")
for theta, b in ((-2, 0.1192), (-1, 0.2689), (0, 0.5), (1, 0.7311), (2, 0.8808)):
    expect(f"theta {theta}: chance of B", sigmoid(theta), b, 0.00005)
    expect(f"theta {theta}: chance of A", 1 - sigmoid(theta), 1 - b, 0.00005)
drawn = sorted(float(t) for t in labels("argmax-vs-softmax") if re.fullmatch(r"0\.\d{4}|0\.5", t))
expect("the figure draws the same five", sum(min(abs(d - v) for v in (0.1192, 0.2689, 0.5, 0.7311, 0.8808)) for d in drawn), 0)
expect("question: theta 3", sigmoid(3), 0.953, 0.0005)
expect("question: e^3", math.exp(3), 20.09, 0.005)
expect("question: 1 / 21.09", 1 / 21.09, 0.047, 0.0005)

section("기대 보상과 gradient ascent")


def j(theta: float, a: float = 1.0, b: float = 2.0) -> float:
    return (1 - sigmoid(theta)) * a + sigmoid(theta) * b


h = 1e-6
expect("J at 0", j(0), 1.5)
expect("chance of B at 0.01", sigmoid(0.01), 0.5025, 0.000001)
expect("J at 0.01", j(0.01), 1.5025, 0.000001)
expect("slope of J at 0", (j(h) - j(-h)) / (2 * h), 0.25, 1e-8)
expect("one step of size 1", sigmoid(0.25), 0.5622, 0.00005)
for theta, a, b, want in ((0, 1, 2, 0.25), (2, 1, 2, 0.105), (0, 3, 2, -0.25)):
    p = sigmoid(theta)
    formula = (1 - p) * p * (b - a)
    expect(f"theta {theta}, machines {a} and {b}: the formula", formula, want, 0.0005)
    expect("the same by a finite difference", (j(theta + h, a, b) - j(theta - h, a, b)) / (2 * h), formula, 1e-8)
drawn = [float(t) for t in labels("objective-j") if re.fullmatch(r"1\.\d{4}", t)]
expect("the figure's values at -2 and 2", abs(drawn[0] - round(j(-2), 4)) + abs(drawn[1] - round(j(2), 4)), 0, 1e-9)

section("log-derivative trick")
expect("sum of q times the slopes", 1 * -0.25 + 2 * 0.25, 0.25)
expect("the same as an average", 0.5 * (1 * -0.5) + 0.5 * (2 * 0.5), 0.25)
expect("ln 0.5", math.log(0.5), -0.6931, 0.00005)
for theta in (-1.0, 0.0, 2.0):
    p = sigmoid(theta)
    expect(f"theta {theta}: slope of ln pi(B) is 1 - pi(B)", (math.log(sigmoid(theta + h)) - math.log(sigmoid(theta - h))) / (2 * h), 1 - p, 1e-8)
    expect(f"theta {theta}: slope of ln pi(A) is -pi(B)", (math.log(1 - sigmoid(theta + h)) - math.log(1 - sigmoid(theta - h))) / (2 * h), -p, 1e-8)
expect("theta 2: slope for B", 1 - sigmoid(2), 0.1192, 0.00005)
expect("theta 2: slope for A", -sigmoid(2), -0.8808, 0.00005)
CASES = ((0.5, 1.0, -0.5), (0.25, 4.0, 0.5), (0.25, 0.0, 0.5))                    # theta 0: chance, reward, slope of ln pi
expect("mean of the estimate", sum(p * r * g for p, r, g in CASES), 0.25)
for x, want in ((2, 0.4988), (0.5, 1.9803), (0.25, 3.9221)):
    expect(f"slope of ln at {x} with a step of 0.01", (math.log(x + 0.01) - math.log(x)) / 0.01, want, 0.00005)
expect("ln 0.25", math.log(0.25), -1.3863, 0.00005)
logits = [1.0, 0.0, 0.0]
probs = [math.exp(z) / sum(map(math.exp, logits)) for z in logits]
for k, want in enumerate((0.5761, 0.2119, 0.2119)):
    expect(f"three actions: chance {k + 1}", probs[k], want, 0.00005)
for k, want in enumerate((0.4239, -0.2119, -0.2119)):
    def picked(z: float, k: int = k) -> float:
        moved = [v + (z if i == k else 0.0) for i, v in enumerate(logits)]
        return moved[0] - math.log(sum(map(math.exp, moved)))
    expect(f"three actions, the first was chosen: slope in logit {k + 1}", (picked(h) - picked(-h)) / (2 * h), want, 0.00005)

# ------------------------------------------------------------------ REINFORCE
section("REINFORCE의 여덟 걸음")
STEPS = (("B", 4, 0, 0.5, 0.5, 0.2, 0.2), ("A", 1, 0.2, 0.5498, -0.5498, -0.0550, 0.1450), ("B", 0, 0.1450, 0.5362, 0.4638, 0, 0.1450), ("B", 4, 0.1450, 0.5362, 0.4638, 0.1855, 0.3305),
         ("A", 1, 0.3305, 0.5819, -0.5819, -0.0582, 0.2724), ("B", 4, 0.2724, 0.5677, 0.4323, 0.1729, 0.4453), ("B", 0, 0.4453, 0.6095, 0.3905, 0, 0.4453), ("B", 4, 0.4453, 0.6095, 0.3905, 0.1562, 0.6015))
theta, bars = 0.0, [0.5]
for k, (action, r, before, chance, slope, change, after) in enumerate(STEPS, 1):
    p = sigmoid(theta)
    g = 1 - p if action == "B" else -p
    for name, value, want in (("theta", theta, before), ("chance of B", p, chance), ("slope", g, slope), ("change", 0.1 * r * g, change)):
        expect(f"step {k}: {name}", value, want, 0.00006)
    theta += 0.1 * r * g
    bars.append(sigmoid(theta))
    expect(f"step {k}: new theta", theta, after, 0.00006)
expect("chance of B in the end", sigmoid(theta), 0.6460, 0.00005)
drawn = [float(t) for t in labels("reinforce-steps") if re.fullmatch(r"0\.\d{4}", t)]
expect("the figure's bars", max(min(abs(d - b) for b in bars) for d in drawn), 0, 0.00006)
expect("question: new theta after A", 0.6015 + 0.1 * 1 * -0.6460, 0.5369, 0.00005)
p = sigmoid(2)
expect("old data at theta 2", 0.5 * -p + 0.25 * 4 * (1 - p), -0.3212, 0.00005)
expect("4 times 0.1192", 4 * 0.1192, 0.4768)
expect("fresh data at theta 2", (1 - p) * -p + p * 0.5 * 4 * (1 - p), 0.105, 0.0005)

# ------------------------------------------------------------------ episodes
section("에피소드와 reward-to-go")
expect("chance of the trajectory", 0.6 * 0.8 * 0.7 * 0.8, 0.2688)
for v, want in ((0.6, -0.5108), (0.8, -0.2231), (0.7, -0.3567)):
    expect(f"ln {v}", math.log(v), want, 0.00005)
expect("ln of the chance (lesson: -1.3137, the sum of the rounded parts)", math.log(0.2688), -1.3138, 0.00005)
expect("the figure writes the same", sum(t.endswith("-1.3138") for t in labels("trajectory-prob")), 1)
expect("0.6 to 0.65 changes the first part by", math.log(0.65) - math.log(0.6), 0.0800, 0.00005)
expect("G0 of 1, 1, 1 at 0.99", 1 + 0.99 + 0.99 ** 2, 2.9701)
expect("G1", 1 + 0.99, 1.99)
expect("question: G1 and G0 of 0, 0, 1 at 0.9", 0.9 * 1 + 10 * (0.9 * 0.9), 0.9 + 10 * 0.81)

# Two steps, B with chance 0.6 in each, reward 1 at the end only if both are right, gamma 0.9 (theta is shared).
P = 0.6
exact = 0.9 * 2 * P * P * (1 - P)
theta6 = math.log(P / (1 - P))
expect("two steps: slope of E[G0]", exact, 0.2592)
expect("the same by a finite difference", (0.9 * sigmoid(theta6 + h) ** 2 - 0.9 * sigmoid(theta6 - h) ** 2) / (2 * h), exact, 1e-8)
plain = weighted = whole = 0.0
for first, second in product((True, False), repeat=2):
    chance = (P if first else 1 - P) * (P if second else 1 - P)
    r2 = 1.0 if first and second else 0.0
    g = [(1 - P) if first else -P, (1 - P) if second else -P]
    plain += chance * (0.9 * r2 * g[0] + r2 * g[1])
    weighted += chance * (0.9 * r2 * g[0] + 0.9 * r2 * g[1])
    whole += chance * 0.9 * r2 * (g[0] + g[1])
expect("with G0 for both steps", whole, exact)
expect("with G_t (lesson: the same mean)", plain, 0.2736)
expect("with gamma^t G_t", weighted, 0.2592)

# ------------------------------------------------------------------ variance and baseline
section("분산과 기준선")


def spread(theta: float, b: float, extra: float = 0.0) -> tuple[float, float]:
    """Mean and variance of (r - b) times the slope of ln pi, one sample."""
    p = sigmoid(theta)
    rows = ((1 - p, (1 + extra - b) * -p), (p / 2, (4 + extra - b) * (1 - p)), (p / 2, (extra - b) * (1 - p)))
    mean = sum(c * v for c, v in rows)
    return mean, sum(c * (v - mean) ** 2 for c, v in rows)


expect("variance without a baseline", spread(0, 0)[1], 1.0625)
expect("its three parts", 0.28125 + 0.765625 + 0.015625, 1.0625)
for b, want in ((0, 1.0625), (0.5, 0.75), (1, 0.5625), (1.5, 0.5), (2, 0.5625), (2.5, 0.75), (3, 1.0625), (4, 2.0625)):
    mean, var = spread(0, b)
    expect(f"baseline {b}: variance", var, want)
    expect(f"baseline {b}: mean", mean, 0.25)
drawn = [float(t) for t in labels("baseline-variance") if re.fullmatch(r"[01]\.\d{2,4}|0\.5", t)]
expect("the figure's points", sum(v in drawn for v in (1.0625, 0.75, 0.5625, 0.5)), 4)
for theta, mean_reward, best in ((0, 1.5, 1.5), (1, 1.7311, 1.2689)):
    p = sigmoid(theta)
    expect(f"theta {theta}: mean reward", j(theta), mean_reward, 0.00005)
    grid = min((spread(theta, k / 10000)[1], k / 10000) for k in range(30001))[1]
    expect(f"theta {theta}: baseline with the least variance", grid, best, 0.0001)
    expect("the same as 2 - pi(B)", 2 - p, best, 0.00005)
expect("theta 1: variance without a baseline", spread(1, 0)[1], 0.528, 0.0005)
expect("theta 1: with the mean reward", spread(1, j(1))[1], 0.253, 0.0006)
expect("theta 1: with the best baseline", spread(1, 2 - sigmoid(1))[1], 0.212, 0.0006)
expect("question: baseline 1", 0.5 * 0 + 0.25 * 1.5 + 0.25 * -0.5, 0.25)
expect("the own mean of each machine as baseline: mean of the estimate", 0.5 * 0 + 0.25 * (2 * 0.5) + 0.25 * (-2 * 0.5), 0)


def wrong_sign(n: int, values: tuple[float, float, float]) -> float:
    """Chance that the mean of n samples lies below 0, by all combinations."""
    out = 0.0
    for a in range(n + 1):
        for b4 in range(n - a + 1):
            b0 = n - a - b4
            if a * values[0] + b4 * values[1] + b0 * values[2] < -1e-12:
                out += math.comb(n, a) * math.comb(n - a, b4) * 0.5 ** a * 0.25 ** b4 * 0.25 ** b0
    return out


for n, var, sign in ((1, 1.0625, 0.5), (2, 0.5313, 0.5), (4, 0.2656, 0.3125), (8, 0.1328, 0.2524)):
    expect(f"{n} samples: variance", 1.0625 / n, var, 0.00005)
    expect(f"{n} samples: chance of the wrong sign", wrong_sign(n, (-0.5, 2.0, 0.0)), sign, 0.00005)
expect("4 samples and the baseline: variance", 0.5 / 4, 0.125)
expect("4 samples and the baseline: chance of the wrong sign", wrong_sign(4, (0.25, 1.25, -0.75)), 0.1445, 0.00005)
expect("1 sample and the baseline: chance of the wrong sign", wrong_sign(1, (0.25, 1.25, -0.75)), 0.25)
expect("10 more coins: variance", spread(0, 0, 10)[1], 33.5625)
expect("10 more coins: mean", spread(0, 0, 10)[0], 0.25)
for theta in (0.0, 0.7):
    p = sigmoid(theta)
    expect(f"theta {theta}: mean of the slopes of ln pi", (1 - p) * -p + p * (1 - p), 0)


def play(actions: list[tuple[str, float]], b: float = 0.0) -> list[float]:
    theta, out = 0.0, [0.5]
    for action, r in actions:
        p = sigmoid(theta)
        theta += 0.1 * (r - b) * ((1 - p) if action == "B" else -p)
        out.append(sigmoid(theta))
    return out


for k, (got, want) in enumerate(zip(play([("A", 1), ("B", 0), ("A", 1), ("B", 0), ("A", 1), ("B", 4)]), (0.5, 0.4875, 0.4875, 0.4753, 0.4753, 0.4635, 0.5171), strict=True)):
    expect(f"A, B 0, A, B 0, A, B 4: chance of B after {k}", got, want, 0.00006)
theta = 0.0
for want in (-0.05, -0.0488, -0.0475):
    change = -0.1 * sigmoid(theta)
    expect("change of theta by A", change, want, 0.00006)
    theta += change
expect("the jump by B 4", 0.1 * 4 * (1 - sigmoid(theta)), 0.2146, 0.00006)
ten = [("A", 11), ("B", 14), ("B", 10), ("A", 11)]
for b, want in ((0, (0.5, 0.3659, 0.5837, 0.6801, 0.5015)), (11.5, (0.5, 0.5062, 0.5370, 0.5197, 0.5262))):
    for k, (got, w) in enumerate(zip(play(ten, b), want, strict=True)):
        expect(f"10 more coins, baseline {b}: chance of B after {k}", got, w, 0.00006)


def train(baseline: bool, runs: int, seed: int) -> list[float]:
    """Chance of B after 200 steps with 10 more coins on every pull; the baseline is the mean of the rewards so far."""
    rng, out = random.Random(seed), []
    for _ in range(runs):
        theta = mean = 0.0
        for n in range(200):
            p = sigmoid(theta)
            picked_b = rng.random() < p
            r = 10 + ((4 if rng.random() < 0.5 else 0) if picked_b else 1)
            theta += 0.1 * (r - (mean if baseline else 0.0)) * ((1 - p) if picked_b else -p)
            mean += (r - mean) / (n + 1)
        out.append(sigmoid(theta))
    return sorted(out)


for baseline, mean, low, high, bad in ((False, 0.644, 0.008, 0.994, 0.352), (True, 0.934, 0.909, 0.956, 0.0)):
    ends = train(baseline, 4000, 5)
    name = "with the mean so far" if baseline else "without a baseline"
    expect(f"{name}: mean chance of B", sum(ends) / 4000, mean, 0.03)
    expect(f"{name}: lower tenth", ends[400], low, 0.01)
    expect(f"{name}: upper tenth", ends[3600], high, 0.01)
    expect(f"{name}: share under 0.5", sum(v < 0.5 for v in ends) / 4000, bad, 0.03)

# ------------------------------------------------------------------ advantage, actor-critic
section("이점과 행위자-비평가")
expect("advantage of A and B at theta 0", (1 - 1.5) + 10 * (2 - 1.5), -0.5 + 10 * 0.5)
expect("value 40, return 30", 40 - 0.01 * (40 - 30), 39.9)
expect("then return 50", 39.9 - 0.01 * (39.9 - 50), 40.001)


def advantage(r: float, v_next: float, v: float, gamma: float = 0.99) -> float:
    return r + gamma * v_next - v


expect("0.99 x 9.5", 0.99 * 9.5, 9.405)
expect("advantage", advantage(1, 9.5, 10), 0.405)
expect("the critic says 12", advantage(1, 12, 10), 2.88)
expect("question: the critic says 7", advantage(1, 7, 10), -2.07)
expect("0.99 x 7", 0.99 * 7, 6.93)
expect("the critic says 8", advantage(1, 8, 10), -1.08)
expect("change of the actor", 0.1 * 0.405 * 0.5, 0.02025)
expect("new chance of right", sigmoid(0.02025), 0.5051, 0.00005)
expect("new value", 10 + 0.1 * 0.405, 10.0405)
expect("change of the actor at 8", 0.1 * -1.08 * 0.5, -0.054)
expect("new chance of right at 8", sigmoid(-0.054), 0.4865, 0.00005)
expect("new value at 8", 10 + 0.1 * -1.08, 9.892)
v = 0.0
for r in (4, 1, 0, 4):
    v += 0.1 * (r - v)
expect("value with a fixed learning rate 0.1 after 4, 1, 0, 4", v, 0.7726, 0.00005)
expect("their plain mean", (4 + 1 + 0 + 4) / 4, 2.25)
expect("the figure of the three methods names the condition for no bias", sum("(γ = 1)" in t for t in labels("estimators")), 2)
expect("the weights of GAE without gamma add up to 1", sum((1 - 0.95) * 0.95 ** k for k in range(2000)), 1, 1e-9)

# ------------------------------------------------------------------ continuous actions
section("가우시안 정책")
expect("target angle of the example", -0.8 + 0.5 * (0.2 + 1 * 0.5), -0.45)
expect("target angle of the mean", -0.8 + 0.5 * 0.2, -0.7)
expect("0.5 rad in degrees", math.degrees(0.5), 28.6, 0.05)


def log_p(a: float, mu: float, s: float) -> float:
    return math.log(math.exp(-(a - mu) ** 2 / (2 * s * s)) / (s * math.sqrt(2 * math.pi)))


for a, mu, s in ((0.7, 0.2, 1.0), (0.4, -0.1, 0.5), (1.4, 0.3, 0.6)):
    expect(f"a {a}: slope in mu", (log_p(a, mu + h, s) - log_p(a, mu - h, s)) / (2 * h), (a - mu) / s ** 2, 1e-7)
    expect(f"a {a}: slope in sigma", (log_p(a, mu, s + h) - log_p(a, mu, s - h)) / (2 * h), ((a - mu) ** 2 - s ** 2) / s ** 3, 1e-7)
    expect(f"a {a}: the three parts of ln p", -math.log(s) - 0.5 * math.log(2 * math.pi) - (a - mu) ** 2 / (2 * s * s), log_p(a, mu, s), 1e-12)
expect("knee: slope in mu", (0.7 - 0.2) / 1 ** 2, 0.5)
expect("knee: ln p", log_p(0.7, 0.2, 1), -1.0439, 0.00005)
expect("knee: half of ln 2 pi", 0.5 * math.log(2 * math.pi), 0.9189, 0.00005)
expect("knee: slope in sigma", (0.25 - 1) / 1, -0.75)
expect("question: slope in mu", (0.4 + 0.1) / 0.5 ** 2, 2)
expect("four robots' settings: samples of one collection", 4096 * 24, 98304)
expect("samples of one update", 98304 / 4, 24576)
expect("updates from one collection", 5 * 4, 20)

# ------------------------------------------------------------------ the class's toy problem
section("수업의 장난감 문제 (교안 learn3c 47~50쪽, b10과 b11)")
SD = 0.5
expect("best mean reward with a spread of 0.5", -(SD ** 2), -0.25)


def expected_reward(mu: float) -> float:
    return -((mu - 1.5) ** 2 + SD ** 2)


expect("true slope at 0", (expected_reward(h) - expected_reward(-h)) / (2 * h), 3.0, 1e-7)
# One estimate is z / 0.5 times the reward, z normal: -0.5 z^3 + 3 z^2 + 2 k z with k = extra - 2.25.
for extra, sd, back in ((0, 1.88, 0.018), (100, 49.10, 0.480), (10, 3.69, 0.222)):
    k = extra - 2.25
    exact_sd = math.sqrt(3.75 + 27 + 4 * k * k - 6 * k - 9) / 4
    expect(f"reward + {extra}: spread of the mean of 16 (the deck measured {sd})", exact_sd, sd, 0.02 * sd)
    expect(f"reward + {extra}: about this share points backwards", 0.5 * math.erfc(3 / exact_sd / math.sqrt(2)), back, 0.04)
expect("baseline from the same 16: mean of the estimate (the deck measured 2.84)", 3 * 15 / 16, 2.84, 0.05)
mu = 0.0
for _ in range(200):
    mu += 0.05 * 2 * (1.5 - mu)
expect("200 exact steps of 0.05 (the deck: 1.490)", mu, 1.49, 0.02)

print()
print("OK" if not failed else "differs: " + "; ".join(failed))
sys.exit(1 if failed else 0)
