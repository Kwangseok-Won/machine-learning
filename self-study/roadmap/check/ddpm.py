"""Every number of the lesson ddpm computed again, and the formulas by a second way (standard library only).

    python check/ddpm.py      prints what was computed; last line OK, or the values that differ

The samples of 1000 steps come from check/ddpm_run.py (numpy) through check/ddpm_runs.txt.
"""
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "ddpm"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 0.0051) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


def texts(name: str) -> str:
    return "\n".join("".join(e.itertext()) for e in ET.parse(FIGURES / f"{name}.svg").getroot().iter(SVG + "text"))


def bell(z: float) -> float:
    return math.exp(-z * z / 2) / math.sqrt(2 * math.pi)


def below(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


print("[one shot]")
expect("share of z in -0.25 to 0.25", below(0.25) - below(-0.25), 0.20)
expect("share of z in -0.05 to 0.05 (figure)", below(0.05) - below(-0.05), 0.04)

print("\n[shrink and add]")
centre, variance, wide = 2.0, 0.0, 0.0
table = {1: (1.60, 0.36), 2: (1.28, 0.59), 3: (1.02, 0.74), 5: (0.66, 0.89), 10: (0.21, 0.99), 20: (0.02, 1.00)}
for t in range(1, 21):
    centre, variance, wide = 0.8 * centre, 0.64 * variance + 0.36, wide + 0.36
    if t in table:
        expect(f"centre after {t}", centre, table[t][0])
        expect(f"variance after {t}", variance, table[t][1])
    if t in (1, 3, 10):
        holds(f"figure, widths after {t}: {math.sqrt(wide):.2f} and {math.sqrt(variance):.2f}",
              f"{math.sqrt(wide):.2f}".rstrip("0") in texts("add-vs-shrink") and f"{math.sqrt(variance):.2f}".rstrip("0") in texts("add-vs-shrink"))
expect("two steps at once: share of the data", math.sqrt(0.64**2), 0.64, 1e-9)
expect("two steps at once: share of the noise", math.sqrt(0.48**2 + 0.36), 0.768, 0.0005)

print("\n[schedule of five steps]")
beta = [0.1, 0.2, 0.3, 0.4, 0.5]
bar = [math.prod(1 - b for b in beta[: i + 1]) for i in range(5)]
for t, (whole, data, noise) in enumerate(((0.9, 0.95, 0.32), (0.72, 0.85, 0.53), (0.504, 0.71, 0.70), (0.3024, 0.55, 0.84), (0.1512, 0.39, 0.92)), 1):
    expect(f"bar alpha {t}", bar[t - 1], whole, 1e-9)
    expect(f"share of the data {t}", math.sqrt(bar[t - 1]), data)
    expect(f"share of the noise {t}", math.sqrt(1 - bar[t - 1]), noise)
expect("x3 from 2 and 0.5", 0.71 * 2 + 0.70 * 0.5, 1.77, 1e-9)
expect("x2 from -2 and 1", 0.85 * -2 + 0.53, -1.17, 1e-9)
expect("back from x3 to x0", (1.77 - 0.35) / 0.71, 2, 1e-9)
expect("noise of 1.42 at step 3", (1.42 - 0.71 * 2) / 0.70, 0, 1e-9)
expect("noise of 1.42 at step 1", (1.42 - 0.95 * 2) / 0.32, -1.5, 1e-9)
expect("loss of the training step", (0.5 - 0.3) ** 2, 0.04, 1e-9)

print("\n[schedules of 1000 steps]")
linear, product = [], 1.0
for i in range(1000):
    product *= 1 - (1e-4 + (0.02 - 1e-4) * i / 999)
    linear.append(product)


def cosine(t: float) -> float:
    return math.cos((t + 0.008) / 1.008 * math.pi / 2) ** 2


expect("linear, share of the data left at 1000", math.sqrt(linear[999]), 0.006, 0.0005)
expect("linear at 500", math.sqrt(linear[499]), 0.280, 0.0005)
expect("cosine at 500", math.sqrt(cosine(0.5) / cosine(0)), 0.703, 0.0005)
expect("linear, share of the data at 750 (last quarter)", math.sqrt(linear[749]), 0.058, 0.0005)

print("\n[large and small steps]")
expect("five steps of beta 0.87 leave", math.sqrt(0.13**5), 0.006, 0.0005)
plus, minus = (0.2 - 2 * math.sqrt(0.13)) / math.sqrt(0.87), (0.2 + 2 * math.sqrt(0.13)) / math.sqrt(0.87)
expect("noise if it was +2", plus, -0.56)
expect("noise if it was -2", minus, 0.99)
share = bell(plus) / (bell(plus) + bell(minus))
expect("chance of +2", share, 0.58)
expect("mean of the guess", 2 * share - 2 * (1 - share), 0.33, 0.0101)
expect("width of a step of 0.018", math.sqrt(0.018), 0.13)

print("\n[two answers for one input]")
expect("noise of 0.2 at step 5 if +2", (0.2 - 2 * math.sqrt(bar[4])) / math.sqrt(1 - bar[4]), -0.63)
expect("noise of 0.2 at step 5 if -2", (0.2 + 2 * math.sqrt(bar[4])) / math.sqrt(1 - bar[4]), 1.06)


def heights(x: float, t: int) -> tuple[float, float]:
    a, s = math.sqrt(bar[t - 1]), math.sqrt(1 - bar[t - 1])
    return bell((x - 2 * a) / s) / s, bell((x + 2 * a) / s) / s


def answer(x: float, t: int) -> float:
    up, down = heights(x, t)
    return (x - math.sqrt(bar[t - 1]) * 2 * (up - down) / (up + down)) / math.sqrt(1 - bar[t - 1])


up, down = heights(0.2, 5)
expect("height of the + curve at 0.2, step 5", up, 0.36)
expect("height of the - curve at 0.2, step 5", down, 0.25)
expect("chance of +2 at 0.2, step 5", up / (up + down), 0.59)
expect("guess of the data", 2 * (up - down) / (up + down), 0.36)
up, down = heights(0.2, 2)
expect("chance of +2 at 0.2, step 2", up / (up + down), 0.92)
up, down = heights(1.0, 2)
expect("height of the + curve at 1.0, step 2", up, 0.32)
expect("chance of +2 at 1.0, step 2", up / (up + down), 1.00)

print("\n[one step back]")
expect("share of step 3 in the noise", 0.3 / (1 - bar[2]), 0.60)
expect("the other part of the variance", 0.7 * (1 - bar[1]), 0.196, 1e-9)
expect("the two parts together", 0.3 + 0.7 * (1 - bar[1]), 1 - bar[2], 1e-9)
expect("answer of the network at 0.60, step 5", answer(0.60, 5), 0.23)
taken, back, fresh = 0.5 / math.sqrt(1 - bar[4]), 1 / math.sqrt(0.5), math.sqrt(0.5)
for what, value, want in (("coefficient", taken, 0.54), ("back", back, 1.41), ("fresh noise", fresh, 0.71)):
    expect(what, value, want)
left = 0.60 - taken * answer(0.60, 5)
expect("after taking away and growing back", left * back, 0.67)
expect("the same from the rounded numbers", (0.60 - 0.54 * 0.23) * 1.41, 0.67)
expect("x4", left * back + fresh * 0.3, 0.88)
expect("question: coefficient of step 2", 0.2 / math.sqrt(1 - bar[1]), 0.38)
expect("question: back at step 2", 1 / math.sqrt(0.8), 1.12)
expect("question", (1 - 0.38 * 0.5) * 1.12, 0.91)
# The coefficient a second way: the mean of x(t-1) given x(t) and x0, from equation (7) of the paper.
for t in range(2, 6):
    a, b, now, before = 1 - beta[t - 1], beta[t - 1], bar[t - 1], bar[t - 2]
    x0, e = 1.3, -0.4
    xt = math.sqrt(now) * x0 + math.sqrt(1 - now) * e
    mean = (math.sqrt(before) * b * x0 + math.sqrt(a) * (1 - before) * xt) / (1 - now)
    expect(f"equation (7) and the lesson's step at {t}", (xt - b / math.sqrt(1 - now) * e) / math.sqrt(a), mean, 1e-12)
# The same share by simulation: two independent noises whose sum is known.
rng = random.Random(0)
pairs = [(rng.gauss(0, math.sqrt(0.3)), rng.gauss(0, math.sqrt(0.196))) for _ in range(200000)]
expect("share of step 3 by simulation", sum(a * (a + b) for a, b in pairs) / sum((a + b) ** 2 for a, b in pairs), 0.605, 0.01)

print("\n[the weight that the simple loss drops]")
weights = [(1e-4 + (0.02 - 1e-4) * i / 999) / (2 * (1 - (1e-4 + (0.02 - 1e-4) * i / 999)) * (1 - linear[i])) for i in range(1000)]
holds(f"it is largest at small t: {weights[0]:.3f} at 1, {weights[99]:.4f} at 100, {weights[999]:.4f} at 1000", weights[0] == max(weights) and weights[0] > 40 * weights[999])

print("\n[runs]")
runs = (KIT / "check" / "ddpm_runs.txt").read_text(encoding="utf-8")
lesson = (KIT / "lessons" / "ddpm.md").read_text(encoding="utf-8")
widths = {fresh: [tuple(map(float, m)) for m in re.findall(rf"fresh noise {fresh} +seed \d: (\S+) (\S+)", runs)] for fresh in ("True", "False")}
holds(f"with fresh noise the width is 0.50 {widths['True']}", len(widths["True"]) == 3 and all(w == 0.50 for _, w in widths["True"]))
holds(f"without it 0.14 around 1.45 {widths['False']}", all(w == 0.14 and abs(m - 1.45) < 0.011 for m, w in widths["False"]))
ends = re.findall(r"ddpm seed \d: (\S+) (\d+)", runs)
holds(f"half and half, none between {ends}", len(ends) == 3 and all(abs(float(s) - 0.5) < 0.015 and n == "0" for s, n in ends))
row = re.search(r"\| −1\.5와 1\.5 사이에 떨어진 비율 \| (.+) \|", lesson).group(1).split(" | ")
steps = {int(s): float(v) for s, v in re.findall(r"^ddim +(\d+): (\S+)", runs, re.M)}
for s, written in zip((1, 2, 3, 5, 10, 20), row):
    expect(f"ddim {s}", 100 * steps[s], float(written.rstrip("%")), 0.5 if s != 10 else 0.05)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
