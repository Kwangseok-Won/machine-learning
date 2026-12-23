"""Every number of the lesson ppo computed again, and every formula by a second way (standard library only).

    python check/ppo.py            prints what was computed; last line OK, or the values that differ (a second)

The values are those of our page. Where the roadmap's lesson at 5dc3c08 says something else, the line says so. The numbers
taken from papers, settings and the deck are not computed here: check/ppo.md names the place of each.
"""
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "figures" / "ppo"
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


def labels(name: str) -> list[str]:
    return ["".join(t.itertext()).strip().replace("−", "-") for t in ET.parse(FIGURES / f"{name}.svg").iter(SVG + "text")]  # noqa: RUF001


def drawn(name: str, *wanted: str) -> None:
    """The figure writes these pieces."""
    text = " | ".join(labels(name))
    missing = [w for w in wanted if w not in text]
    expect(f"figure {name} writes {', '.join(wanted)}", len(missing), 0)


def b(theta: float) -> float:
    """Chance of machine B: the policy of the two machines."""
    return math.exp(theta) / (1 + math.exp(theta))


def slope(function, at: float) -> float:
    return (function(at + h) - function(at - h)) / (2 * h)


# ------------------------------------------------------------------ one big update
section("한 번에 크게 바꾼 갱신")
expect("mean reward at 0", 0.5 * 1 + 0.5 * 2, 1.5)
expect("advantage of B with 0 coins", 0 - 1.5, -1.5)
expect("slope of ln B at 0", slope(lambda t: math.log(b(t)), 0), 0.5, 1e-8)
for eta, theta, p, pulls in ((0.1, -0.075, 0.4813, 481), (1, -0.75, 0.3208, 321), (10, -7.5, 0.000553, 0.55), (2, -1.5, 0.1824, 182)):
    new = eta * -1.5 * 0.5
    expect(f"eta {eta}: theta", new, theta)
    expect(f"eta {eta}: chance of B", b(new), p, 0.00005 if p > 0.01 else 0.0000005)
    expect(f"eta {eta}: B in 1000 pulls", 1000 * b(new), pulls, 0.5 if pulls > 1 else 0.005)
drawn("big-step", "0.5187", "0.4813", "0.6792", "0.3208", "0.9994", "0.000553", "약 481번", "약 0.55번")
true = (1 - b(-7.5)) * b(-7.5) * (2 - 1)
expect("true slope at -7.5", true, 0.00055, 0.000005)
expect("the same by a finite difference of the mean reward", slope(lambda t: 1 + b(t), -7.5), true, 1e-9)
theta, before, count = -7.5, 0.0, 0
while theta <= 0:
    before, theta, count = theta, theta + 10 * (1 - b(theta)) * b(theta), count + 1
expect("updates with the true slope until theta passes 0", count, 186)
expect("theta one update earlier", before, -0.46, 0.005)
expect("theta then", theta, 1.91, 0.005)
for start, p0, p1, a0, a1, times in ((0, 0.5, 0.7311, 0.5, 0.2689, 0.5379), (4, 0.9820, 0.9933, 0.0180, 0.0067, 0.3721)):
    expect(f"theta {start}: B", b(start), p0, 0.00005)
    expect(f"theta {start + 1}: B", b(start + 1), p1, 0.00005)
    expect(f"theta {start}: A", 1 - b(start), a0, 0.00005)
    expect(f"theta {start + 1}: A", 1 - b(start + 1), a1, 0.00005)
    expect("the chance of A is multiplied by", (1 - b(start + 1)) / (1 - b(start)), times, 0.00005)
expect("B rises by, from 4 to 5", b(5) - b(4), 0.0113, 0.00005)
drawn("sigmoid-steps", "0.7311", "+0.2311", "0.5379배", "+0.0113", "0.3721배")

# ------------------------------------------------------------------ the ratio
section("확률 비율")
expect("theta 0.5: B", b(0.5), 0.6225, 0.00005)
expect("theta 0.5: A", 1 - b(0.5), 0.3775, 0.00005)
expect("ratio of B", b(0.5) / 0.5, 1.2449, 0.00005)
expect("ratio of A", (1 - b(0.5)) / 0.5, 0.7551, 0.00005)
expect("from the log-probabilities", math.exp(math.log(b(0.5)) - math.log(0.5)), b(0.5) / 0.5, 1e-12)
expect("ln 0.6225", math.log(0.6225), -0.4740, 0.00005)
expect("the difference of the two logs", math.log(b(0.5)) - math.log(0.5), 0.2191, 0.00005)
expect("e to that power", math.exp(0.2191), 1.245, 0.0005)
drawn("ratio-bars", "0.3775", "0.6225", "0.7551", "1.2449")
expect("class: 20 % becomes 60 %", 0.6 / 0.2, 3.0, 1e-12)
expect("question: 0.5 / 0.4", 0.5 / 0.4, 1.25)
expect("question: 0.3 / 0.4", 0.3 / 0.4, 0.75, 1e-12)
expect("0.01 becomes 0.5", 0.5 / 0.01, 50)

section("옛 자료를 다시 쓰기 (importance sampling)")
new, old = b(2), 0.5
expect("theta 2: ratio of A", (1 - new) / old, 0.2384, 0.00005)
expect("theta 2: ratio of B", new / old, 1.7616, 0.00005)
cases = (("A", 0.5, (1 - new) / old, 1, -new, 0.1192, -0.1050), ("B, 4 coins", 0.25, new / old, 4, 1 - new, 0.4404, 0.2100), ("B, 0 coins", 0.25, new / old, 0, 1 - new, 0.4404, 0))
for name, share, ratio, reward, grad, weight, part in cases:
    expect(f"{name}: share times ratio", share * ratio, weight, 0.00005)
    expect(f"{name}: its part of the slope", share * ratio * reward * grad, part, 0.00005)
total = sum(share * ratio * reward * grad for _, share, ratio, reward, grad, _, _ in cases)
expect("the sum", total, 0.105, 0.0005)
expect("the true slope at 2", slope(lambda t: 1 + b(t), 2), total, 1e-8)
expect("without the ratio the sign is wrong", sum(share * reward * grad for _, share, _, reward, grad, _, _ in cases), -0.3212, 0.00005)
random.seed(1)
draws, acc = 200_000, 0.0
for _ in range(draws):                                       # sampled at theta 0, weighted for theta 2
    if random.random() < 0.5:
        acc += (new / old) * (4 if random.random() < 0.5 else 0) * (1 - new)
    else:
        acc += (1 - new) / old * 1 * -new
expect("the same from 200000 samples of the old policy", acc / draws, 0.105, 0.005)
drawn("reuse-weights", "0.2384", "1.7616", "0.1192", "0.4404", "-0.1050", "+0.2100", "0.105")

# ------------------------------------------------------------------ the surrogate objective and KL
section("surrogate objective")
expect("slope of ratio x 2.5 at 0", slope(lambda t: b(t) / 0.5 * 2.5, 0), 1.25, 1e-8)
expect("the policy gradient there: 2.5 x 0.5", 2.5 * slope(lambda t: math.log(b(t)), 0), 1.25, 1e-8)
expect("theta 0.01: ratio", b(0.01) / 0.5, 1.005, 0.00001)
expect("theta 0.01: the term", b(0.01) / 0.5 * 2.5, 2.5125, 0.00003)
for theta0, adv in ((0.7, 1.3), (-1.2, -0.8)):
    expect(f"theta_old {theta0}: both slopes agree", slope(lambda t: b(t) / b(theta0) * adv, theta0), adv * slope(lambda t: math.log(b(t)), theta0), 1e-8)
expect("the unlucky sample: L = -3 B", b(0.3) / 0.5 * -1.5, -3 * b(0.3), 1e-12)


def kl(p: tuple[float, ...], q: tuple[float, ...]) -> float:
    return sum(x * math.log(x / y) for x, y in zip(p, q, strict=True))


half = (0.5, 0.5)
expect("KL of 0.6/0.4 from 0.5/0.5", kl(half, (0.6, 0.4)), 0.0204, 0.00005)
expect("first part", 0.5 * math.log(0.5 / 0.6), -0.0912, 0.00005)
expect("second part", 0.5 * math.log(0.5 / 0.4), 0.1116, 0.00005)
expect("KL of a policy from itself", kl(half, half), 0)
expect("KL after theta 1", kl(half, (1 - b(1), b(1))), 0.1201, 0.00005)
expect("KL after theta -7.5", kl(half, (1 - b(-7.5), b(-7.5))), 3.06, 0.005)

# ------------------------------------------------------------------ clipping
section("자른 목표")


def clip(x: float, low: float = 0.8, high: float = 1.2) -> float:
    return min(max(x, low), high)


def objective(r: float, adv: float, eps: float = 0.2) -> float:
    return min(r * adv, clip(r, 1 - eps, 1 + eps) * adv)


expect("ratio 1.3, advantage 2: not clipped", 1.3 * 2, 2.6, 1e-12)
expect("clipped", clip(1.3) * 2, 2.4, 1e-12)
expect("the objective takes", objective(1.3, 2), 2.4, 1e-12)
for r, adv, moves in ((0.7, 2, 2), (1.0, 2, 2), (1.3, 2, 0), (0.7, -2, 0), (1.0, -2, -2), (1.3, -2, -2)):
    expect(f"ratio {r}, advantage {adv}: slope in the ratio", (objective(r + h, adv) - objective(r - h, adv)) / (2 * h), moves, 1e-6)
table = {2: ((1.4, 1.8, 2.0, 2.2, 2.6, 3.0), (1.6, 1.8, 2.0, 2.2, 2.4, 2.4), (1.4, 1.8, 2.0, 2.2, 2.4, 2.4)),
         -2: ((-1.4, -1.8, -2.0, -2.2, -2.6, -3.0), (-1.6, -1.8, -2.0, -2.2, -2.4, -2.4), (-1.6, -1.8, -2.0, -2.2, -2.6, -3.0))}
for adv, (plain, cut, least) in table.items():
    for r, x, y, z in zip((0.7, 0.9, 1.0, 1.1, 1.3, 1.5), plain, cut, least, strict=True):
        expect(f"advantage {adv}, ratio {r}: the three rows", abs(r * adv - x) + abs(clip(r) * adv - y) + abs(objective(r, adv) - z), 0, 1e-9)
for adv, values in ((1, ((0.5, 0.5), (1.0, 1.0), (1.5, 1.2), (2.0, 1.2))), (-1, ((0.5, -0.8), (1.0, -1.0), (1.5, -1.5), (2.0, -2.0)))):
    for r, want in values:
        expect(f"class, advantage {adv:+d}, ratio {r}", objective(r, adv), want, 1e-12)
expect("class, clip 0.1", objective(1.5, 1, 0.1), 1.1, 1e-12)
expect("question: 0.6 x -1", 0.6 * -1, -0.6)
expect("question: 0.8 x -1", clip(0.6) * -1, -0.8)
expect("question: the smaller", objective(0.6, -1), -0.8)
drawn("clip-objective", "r = 0.7 → 1.4", "r = 1.3 → 2.4", "r = 0.7 → -1.6", "r = 1.3 → -2.6")

section("같은 자료로 여러 에폭")


def epochs(adv: float, eta: float, count: int, clipped: bool) -> list[tuple[float, float, float]]:
    """(chance of B, ratio, slope) before each update, one sample of B at theta_old = 0; then the state after the last."""
    theta, out = 0.0, []
    for _ in range(count + 1):
        p, r = b(theta), b(theta) / 0.5
        g = adv * p * (1 - p) / 0.5
        if clipped and ((adv > 0 and r > 1.2) or (adv < 0 and r < 0.8)):
            g = 0.0
        out.append((p, r, g))
        theta += eta * g
    return out


free, held = epochs(-1.5, 0.5, 10, False), epochs(-1.5, 0.5, 10, True)
for n, p, r in ((1, 0.5, 1), (2, 0.4073, 0.8147), (3, 0.3236, 0.6473), (10, 0.0922, 0.1843), (11, 0.0822, 0.1644)):
    expect(f"without the clip, line {n}: B", free[n - 1][0], p, 0.00005)
    expect(f"without the clip, line {n}: ratio", free[n - 1][1], r, 0.0001)
for n, p, r, g in ((1, 0.5, 1, -0.75), (2, 0.4073, 0.8147, -0.7242), (3, 0.3236, 0.6473, 0), (11, 0.3236, 0.6473, 0)):
    expect(f"with the clip, line {n}: B", held[n - 1][0], p, 0.00005)
    expect(f"with the clip, line {n}: ratio", held[n - 1][1], r, 0.0001)
    expect(f"with the clip, line {n}: slope", held[n - 1][2], g, 0.00005)
expect("the slope is -3 A B", -3 * b(0.4) * (1 - b(0.4)), slope(lambda t: b(t) / 0.5 * -1.5, 0.4), 1e-8)
expect("the clipped term of the sample", 0.8 * -1.5, -1.2, 1e-12)
expect("chance of 4 coins afterwards", 0.3236 * 0.5, 0.1618, 0.00005)
drawn("clip-epochs", "0.4073", "0.3236", "0.0822")
up = epochs(2.5, 0.5, 3, True)
expect("a lucky sample, one step of 0.5: slope", up[0][2], 1.25, 1e-12)
expect("theta after it", 0.5 * up[0][2], 0.625)
expect("B after it", up[1][0], 0.6514, 0.00005)
expect("ratio after it: past 1.2 (the lesson says the rise stays inside about 1.2)", up[1][1], 1.3027, 0.00005)
expect("then the slope is", up[1][2], 0)
small = epochs(2.5, 0.05, 40, True)
stop = next(k for k, (_, r, _) in enumerate(small) if r > 1.2)
expect("with steps of 0.05 it passes 1.2 after this many updates", stop, 7)
expect("and stays at the ratio", small[-1][1], 1.2127, 0.0001)

# ------------------------------------------------------------------ GAE
section("GAE")
V = [3, 3, 2, 2, 0]


def deltas(values: list[float], rewards: list[float], gamma: float) -> list[float]:
    return [rewards[t] + gamma * values[t + 1] - values[t] for t in range(len(rewards))]


def gae(d: list[float], decay: float) -> list[float]:
    out, running = [0.0] * len(d), 0.0
    for t in reversed(range(len(d))):
        running = d[t] + decay * running
        out[t] = running
    return out


d = deltas(V, [1, 1, 1, 1], 1)
expect("the four deltas are 1, 0, 1, -1", sum(abs(x - y) for x, y in zip(d, (1, 0, 1, -1), strict=True)), 0)
for lam, want in ((0, 1), (0.5, 1.125), (1, 1)):
    expect(f"lambda {lam}: advantage of step 0 from the sum", sum(lam ** k * x for k, x in enumerate(d)), want, 1e-12)
    expect(f"lambda {lam}: from the back", gae(d, lam)[0], want, 1e-12)
expect("lambda 1 is the return minus V", 4 - 3, gae(d, 1)[0])
expect("lambda 0.5: all four are 1.125, 0.25, 0.5, -1", sum(abs(x - y) for x, y in zip(gae(d, 0.5), (1.125, 0.25, 0.5, -1), strict=True)), 0, 1e-12)
steps = [sum([1] * n) + V[n] - V[0] for n in range(1, 5)]
expect("with 1, 2, 3, 4 rewards: 1, 1, 2, 1", sum(abs(x - y) for x, y in zip(steps, (1, 1, 2, 1), strict=True)), 0)
expect("each is the sum of so many deltas", sum(abs(steps[n - 1] - sum(d[:n])) for n in range(1, 5)), 0)
shares = [0.5, 0.25, 0.125, 0.125]
expect("the shares (1 - lambda) lambda^k and the rest", sum(abs(x - y) for x, y in zip(shares, [0.5 * 0.5 ** k for k in range(3)] + [0.5 ** 3], strict=True)), 0)
expect("the weighted mean of the four", sum(w * x for w, x in zip(shares, steps, strict=True)), 1.125)
random.seed(2)
values = [random.uniform(-2, 2) for _ in range(7)] + [0.0]
rewards = [random.uniform(-1, 1) for _ in range(7)]
gamma, lam = 0.9, 0.7
dd = deltas(values, rewards, gamma)
nstep = [sum(gamma ** k * rewards[k] for k in range(n)) + gamma ** n * values[n] - values[0] for n in range(1, 8)]
expect("random numbers, gamma 0.9: n rewards = n deltas", sum(abs(nstep[n - 1] - sum(gamma ** k * dd[k] for k in range(n))) for n in range(1, 8)), 0, 1e-12)
mix = sum((1 - lam) * lam ** (n - 1) * nstep[n - 1] for n in range(1, 7)) + lam ** 6 * nstep[6]
expect("random numbers: the weighted mean is GAE", mix, gae(dd, gamma * lam)[0], 1e-12)
wrong = deltas([3, 5, 2, 2, 0], [1, 1, 1, 1], 1)
expect("a critic that says 5: deltas 3, -2, 1, -1", sum(abs(x - y) for x, y in zip(wrong, (3, -2, 1, -1), strict=True)), 0)
for lam, value, off in ((0, 3, 2), (0.5, 2.125, 1), (1, 1, 0)):
    expect(f"lambda {lam}: advantage with that critic", gae(wrong, lam)[0], value, 1e-12)
    expect(f"lambda {lam}: off by", gae(wrong, lam)[0] - gae(d, lam)[0], off, 1e-12)
expect("what the critic should say: 4.125, 3.25, 2.5, 1", sum(abs(x + v - w) for x, v, w in zip(gae(d, 0.5), V, (4.125, 3.25, 2.5, 1), strict=False)), 0, 1e-12)
expect("0.99 x 0.95", 0.99 * 0.95, 0.9405, 1e-12)
expect("after 10 steps", 0.9405 ** 10, 0.54, 0.005)
expect("after 50 steps", 0.9405 ** 50, 0.047, 0.0005)
expect("class: about this many steps, 1 / (1 - 0.9405)", 1 / (1 - 0.9405), 17, 0.5)
q = gae([2, 0, -2], 0.5)
expect("question: -2, -1, 1.5", abs(q[2] + 2) + abs(q[1] + 1) + abs(q[0] - 1.5), 0, 1e-12)
drawn("gae-weights", "Â₀ = 1.125", "0.125")
drawn("gae", "= 1.125", "= 0.25", "= 0.5", "4.125, 3.25, 2.5, 1")

section("수업의 네 걸음 예 (교안 learn3c 68, 144쪽)")
cv, cr = [0.5, 0.6, 0.8, 0.9, 0.0], [0, 0, 0, 1]
cd = deltas(cv, cr, 0.9)
expect("deltas 0.04, 0.12, 0.01, 0.1", sum(abs(x - y) for x, y in zip(cd, (0.04, 0.12, 0.01, 0.1), strict=True)), 0, 1e-12)
for lam, row in ((0, (0.04, 0.12, 0.01, 0.1)), (0.5, (0.105, 0.145, 0.055, 0.1)), (0.9, (0.197, 0.194, 0.091, 0.1)), (0.95, (0.212, 0.202, 0.095, 0.1)), (1, (0.229, 0.21, 0.1, 0.1))):
    expect(f"lambda {lam}: the row of the deck", max(abs(x - y) for x, y in zip(gae(cd, 0.9 * lam), row, strict=True)), 0, 0.0005)
g = [0.0] * 5
for t in reversed(range(4)):
    g[t] = cr[t] + 0.9 * g[t + 1]
expect("lambda 1 is G - V", max(abs(g[t] - cv[t] - gae(cd, 0.9)[t]) for t in range(4)), 0, 1e-12)
expect("step 1 with lambda 0.95: 0.04 + 0.855 x 0.202", 0.04 + 0.855 * 0.2016, 0.212, 0.0005)
expect("0.9 x 0.95", 0.9 * 0.95, 0.855, 1e-12)

section("중간에 끊긴 자료")
cut = deltas([3, 3, 2, 2, 2], [1, 1, 1, 1], 1)
expect("the last delta", cut[3], 1)
expect("1.375, 0.75, 1.5, 1", sum(abs(x - y) for x, y in zip(gae(cut, 0.5), (1.375, 0.75, 1.5, 1), strict=True)), 0, 1e-12)
expect("question: V(s4) = 3", deltas([3, 3, 2, 2, 3], [1, 1, 1, 1], 1)[3], 2)
expect("steps of an episode of 20 s", 20 / 0.02, 1000, 1e-9)
expect("collections of 24 steps in one episode", 1000 / 24, 42, 0.5)
expect("24 steps in seconds", 24 * 0.02, 0.48, 1e-12)
gamma = 0.99                                                  # what rsl_rl does at a time-out: gamma V(s_t) in the reward, next value 0
expect("time-out in rsl_rl: delta of the last step", (1 + gamma * 10) + 0 - 10, 1 + gamma * 10 - 10, 1e-12)

# ------------------------------------------------------------------ value loss, entropy, the whole loss
section("가치 손실과 entropy bonus")
expect("value loss of step 0", (3 - 4.125) ** 2, 1.2656, 0.00005)


def entropy(*p: float) -> float:
    return -sum(x * math.log(x) for x in p)


for p, want in (((0.5, 0.5), 0.6931), ((0.9, 0.1), 0.3251), ((1 - b(-7.5), b(-7.5)), 0.0047)):
    expect(f"entropy of {p[0]:.5f}", entropy(*p), want, 0.00005)
expect("ln 0.9", math.log(0.9), -0.1054, 0.00005)
expect("ln 0.1", math.log(0.1), -2.3026, 0.00005)
expect("nothing is above the even split", max(entropy(x / 100, 1 - x / 100) for x in range(1, 100)), entropy(0.5, 0.5), 1e-12)
expect("question: the loss", -0.1 + 0.5 * 2 - 0.01 * 0.5, 0.895, 1e-12)

# ------------------------------------------------------------------ one iteration
section("PPO의 한 회차")
expect("CartPole: samples", 4 * 128, 512)
expect("CartPole: updates", 4 * (512 / 128), 16)
expect("class: mini-batches", 2048 / 64, 32)
expect("class: updates", 32 * 10, 320)
expect("class: rounds of 150000 steps", 150_000 // 2048, 73)
expect("class: all updates", 73 * 320, 23360)
expect("clip fraction 2 of 8", 2 / 8, 0.25)
drawn("minibatch-epochs", "표본 512개", "고침 16", "4 × 4 = 16번")
drawn("ppo-loop", "4개 × 128걸음 = 표본 512개", "16번 고침")

# ------------------------------------------------------------------ continuous actions
section("연속된 행동의 비율")


def density(a: float, mu: float, sigma: float) -> float:
    return math.exp(-((a - mu) ** 2) / (2 * sigma ** 2)) / (sigma * math.sqrt(2 * math.pi))


expect("the density sums to 1", sum(density(x / 1000, 0.5, 1) for x in range(-8000, 9000)) / 1000, 1, 1e-6)
expect("1 / sqrt(2 pi)", 1 / math.sqrt(2 * math.pi), 0.3989, 0.00005)
expect("old policy at 0.8", density(0.8, 0, 1), 0.2897, 0.00005)
expect("new policy at 0.8", density(0.8, 0.5, 1), 0.3814, 0.00005)
expect("exponents", (0.8 ** 2 / 2 - 0.32) + (0.3 ** 2 / 2 - 0.045), 0, 1e-12)
expect("ratio", density(0.8, 0.5, 1) / density(0.8, 0, 1), 1.3165, 0.00005)
expect("from the exponents alone", math.exp(0.32 - 0.045), 1.3165, 0.00005)
expect("two joints", 1.1 * 1.2, 1.32, 1e-12)
expect("the same by adding logs", math.exp(math.log(1.1) + math.log(1.2)), 1.32, 1e-12)
expect("twelve joints of 1.02 each", 1.02 ** 12, 1.27, 0.005)
expect("question: 1.1 x 1.0 x 0.9", 1.1 * 1.0 * 0.9, 0.99, 1e-12)
drawn("gaussian-ratio", "0.2897", "0.3814", "1.3165")
s_old, s_new, m_old, m_new = 1.0, 0.9, 0.0, 0.3
formula = math.log(s_new / s_old) + (s_old ** 2 + (m_old - m_new) ** 2) / (2 * s_new ** 2) - 0.5
integral = sum(density(x / 1000, m_old, s_old) * math.log(density(x / 1000, m_old, s_old) / density(x / 1000, m_new, s_new)) for x in range(-9000, 9000)) / 1000
expect("KL of two normal distributions: rsl_rl's formula against the integral", formula, integral, 1e-6)

# ------------------------------------------------------------------ many robots
section("수천 대를 함께 돌리는 설정")
expect("samples of one collection", 4096 * 24, 98304)
expect("one mini-batch", 98304 / 4, 24576)
expect("times the 128 of CartPole", 24576 / 128, 192)
expect("updates", 5 * 4, 20)
expect("learning rate after one cut", 1e-3 / 1.5, 6.7e-4, 0.05e-4)
expect("steps of 1500 rounds", 1500 * 98304, 147_456_000)
expect("question: samples", 2048 * 48, 98304)
expect("question: one mini-batch", 98304 / 8, 12288)
expect("question: updates", 8 * 5, 40)
drawn("parallel-batch", "환경 4096개", "= 98,304개", "24,576개씩", "5 × 4 = 20번", "KL > 0.02", "KL < 0.005")

print()
print("OK" if not failed else "differs: " + "; ".join(failed))
sys.exit(1 if failed else 0)
