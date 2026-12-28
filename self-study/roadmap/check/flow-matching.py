"""Every number of the lesson flow-matching computed again, and the formulas by a second way (standard library only).

    python check/flow-matching.py      prints what was computed; last line OK, or the values that differ
"""
import math
import random
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "flow-matching"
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


def bell(z: float) -> float:
    return math.exp(-z * z / 2) / math.sqrt(2 * math.pi)


def guess(x: float, tau: float) -> float:
    """Mean of the data of the lines through (tau, x), for data at -2 and +2: the short formula of the lesson."""
    return 2 * math.tanh(2 * tau * x / (1 - tau) ** 2)


def guess_by_bells(x: float, tau: float) -> float:
    """The same from the heights of the two bell curves."""
    up, down = bell((x - 2 * tau) / (1 - tau)), bell((x + 2 * tau) / (1 - tau))
    return 2 * (up - down) / (up + down)


def walk(x: float, times: list[float]) -> list[float]:
    places = [x]
    for a, b in zip(times, times[1:]):
        x += (b - a) * (guess(x, a) - x) / (1 - a)
        places.append(x)
    return places


def even(steps: int) -> list[float]:
    return [i / steps for i in range(steps + 1)]


def between(times: list[float], cells: int = 4000) -> float:
    """Chance that a start drawn from N(0, 1) ends between -1.5 and 1.5, added up over the bell curve."""
    width = 5 / cells
    return sum(2 * bell((i + 0.5) * width) * width for i in range(cells) if abs(walk((i + 0.5) * width, times)[-1]) < 1.5)


print("[velocity of one line]")
expect("velocity from -1 to 2", 2 - -1, 3, 0)
expect("place at 0.5", 0.5 * -1 + 0.5 * 2, 0.5, 0)
for tau, x, want in ((0, -1, 3), (0.4, 1, 1.67), (0.6, 2, 0), (0.5, 0, 4)):
    expect(f"rule at tau {tau}, x {x}", (2 - x) / (1 - tau), want)
rng = random.Random(0)
worst = 0.0
for _ in range(1000):
    e, d, tau = rng.gauss(0, 1), rng.choice((-2, 2)), rng.random() * 0.99
    worst = max(worst, abs((d - ((1 - tau) * e + tau * d)) / (1 - tau) - (d - e)))
holds(f"data minus noise is what is left over the time left ({worst:.1e})", worst < 1e-9)

print("\n[the mean]")
for c, a, b, mean in ((4, 0, 64, 32), (2, 4, 36, 20), (0, 16, 16, 16)):
    holds(f"answer {c}", ((4 - c) ** 2, (-4 - c) ** 2, ((4 - c) ** 2 + (-4 - c) ** 2) / 2) == (a, b, mean))
expect("question of three lines", (4 + 4 - 4) / 3, 1.33)
up, down = bell(1.5) / 0.5, bell(2.5) / 0.5
expect("height at 1.5 widths", up, 0.26)
expect("height at 2.5 widths", down, 0.035, 0.0005)
expect("chance of +2", up / (up + down), 0.88)
expect("mean of the data", guess(0.25, 0.5), 1.52)
expect("velocity there", (guess(0.25, 0.5) - 0.25) / 0.5, 2.54, 0.0101)
holds("the short formula and the two bells agree", all(abs(guess(x / 10, t / 10) - guess_by_bells(x / 10, t / 10)) < 1e-9 for x in range(-15, 16) for t in range(9)))
# A second way: draw lines, keep the ones that pass near (0.5, 0.25), average their velocities.
near = [(d - e) for e, d in ((rng.gauss(0, 1), rng.choice((-2, 2))) for _ in range(400000)) if abs(0.5 * e + 0.5 * d - 0.25) < 0.02]
expect(f"mean velocity of {len(near)} drawn lines near (0.5, 0.25)", sum(near) / len(near), 2.54, 0.12)

print("\n[steps]")
for steps, want in ((1, 0), (2, 1.52), (4, 2), (10, 2)):
    expect(f"{steps} steps from 0.5", walk(0.5, even(steps))[-1], want)
expect("first of two steps", walk(0.5, even(2))[1], 0.25, 1e-9)
fine = even(4000)
holds("fine steps: a positive start ends at +2, a negative one at -2", all(abs(walk(s, fine)[-1] - math.copysign(2, s)) < 0.01 for s in (0.05, 0.5, 1.5, -0.05, -0.5, -1.5)))
paths = [walk(s, fine) for s in (-1.5, -0.4, 0.1, 0.3, 0.4, 1.2)]
holds("the paths keep their order", all(a[i] <= b[i] + 1e-9 for a, b in zip(paths, paths[1:]) for i in range(0, 4001, 50)))
script = KIT / "code" / "flow-matching" / "steps.py"
printed = subprocess.run([sys.executable, "-I", "-B", str(script)], capture_output=True, text=True, encoding="utf-8").stdout
holds("the code of the page prints what the page shows", printed == script.with_suffix(".txt").read_text(encoding="utf-8"))

print("\n[beside DDIM]")
bars, product = [], 1.0
for i in range(1000):
    product *= 1 - (1e-4 + (0.02 - 1e-4) * i / 999)
    bars.append(product)


def linear(t: int) -> float:
    return bars[t - 1]


def cosine(t: int) -> float:
    return min(max((math.cos((t / 1000 + 0.008) / 1.008 * math.pi / 2) / math.cos(0.008 / 1.008 * math.pi / 2)) ** 2, 1e-9), 1)


def stops(schedule, steps: int) -> list[float]:
    marks = [round(1000 * (steps - j) / steps) for j in range(steps)]
    return [math.sqrt(schedule(t)) / (math.sqrt(schedule(t)) + math.sqrt(1 - schedule(t))) for t in marks] + [1.0]


def ddim(x: float, schedule, steps: int) -> float:
    """DDIM as its paper writes it, with a network that names the noise exactly."""
    marks = [round(1000 * (steps - j) / steps) for j in range(steps + 1)]
    for t, s in zip(marks, marks[1:]):
        a, b = math.sqrt(schedule(t)), math.sqrt(1 - schedule(t))
        data = 2 * math.tanh(2 * a * x / b**2)
        noise = (x - a * data) / b
        x = data if s == 0 else math.sqrt(schedule(s)) * data + math.sqrt(1 - schedule(s)) * noise
    return x


gap = 0.0
for schedule in (linear, cosine):
    for steps in (2, 4, 10):
        for start in (-1.3, -0.2, 0.1, 0.6, 1.7):
            a, b = math.sqrt(schedule(1000)), math.sqrt(1 - schedule(1000))
            gap = max(gap, abs(ddim(start, schedule, steps) - walk(start / (a + b), stops(schedule, steps))[-1]))
holds(f"DDIM and Euler with DDIM's stops end at the same value ({gap:.1e})", gap < 1e-9)
for tau, want in zip(stops(linear, 4), (0.006, 0.055, 0.226, 0.512)):
    expect("stop of the linear schedule", tau, want, 0.0005)
expect("shares at step 500", math.sqrt(linear(500)), 0.280, 0.0005)
expect("shares at step 500, noise", math.sqrt(1 - linear(500)), 0.960, 0.0005)
rows = {name: [float(v.rstrip("%")) for v in cells.split(" | ")] for name, cells in re.findall(
    r"^\| (흐름 맞추기|DDIM, linear 일정|DDIM, 코사인 일정) \| (.+) \|$", (KIT / "lessons" / "flow-matching.md").read_text(encoding="utf-8"), re.M)}
for name, times in (("흐름 맞추기", even), ("DDIM, linear 일정", lambda n: stops(linear, n)), ("DDIM, 코사인 일정", lambda n: stops(cosine, n))):
    for steps, written in zip((1, 2, 3, 5), rows[name]):
        expect(f"{name}, {steps}", 100 * between(times(steps)), written, 0.5 if written >= 1 else 0.05)
expect("end from 0.1 with the linear stops", walk(0.1, stops(linear, 4))[-1], 0.79)

print("\n[figures]")


def lines(name: str) -> list[list[tuple[float, float]]]:
    root = ET.parse(FIGURES / f"{name}.svg").getroot()
    return [[tuple(map(float, p.split(","))) for p in e.get("points").split()] for e in root.iter(SVG + "polyline")]


off = max(abs(y - (175 - 48.35 * walk((175 - pts[0][1]) / 48.35, even(400))[round((x - 60) / 400 * 400)])) for pts in lines("marginal-field") for x, y in pts[::10])
holds(f"marginal-field: the blue lines follow the velocity ({off:.1f} px)", off < 2.5)
root = ET.parse(FIGURES / "marginal-field.svg").getroot()
worst = 0.0
for e in root.iter(SVG + "line"):
    if e.get("marker-end"):
        x1, y1, x2, y2 = (float(e.get(k)) for k in ("x1", "y1", "x2", "y2"))
        tau, x = (x1 - 60) / 400, (175 - y1) / 48.35
        worst = max(worst, abs(math.atan2(-(y2 - y1), x2 - x1) - math.atan2(48.35 * (guess(x, tau) - x) / (1 - tau), 400)))
holds(f"marginal-field: the arrows point along the velocity ({worst:.3f} rad)", worst < 0.03)
root, worst = ET.parse(FIGURES / "velocity-field.svg").getroot(), 0.0
for e in root.iter(SVG + "line"):
    if e.get("marker-end"):
        x1, y1, x2, y2 = (float(e.get(k)) for k in ("x1", "y1", "x2", "y2"))
        worst = max(worst, abs(math.atan2(-(y2 - y1), x2 - x1) - math.atan2((y1 - 91.1) / (460 - x1), 1)))
holds(f"velocity-field: the arrows point at 2 at tau = 1 ({worst:.3f} rad)", worst < 0.03)
plain = [pts for pts in lines("euler-steps") if len(pts) < 20]
for pts, steps in zip(plain, (1, 2, 4, 10)):
    good = all(abs(y - (154 - 42.3 * w)) < 0.3 for (_, y), w in zip(pts, walk(0.5, even(steps))))
    holds(f"euler-steps: {steps} steps", len(pts) == steps + 1 and good)
root = ET.parse(FIGURES / "crossing.svg").getroot()
holds("crossing: eighteen lines on the left", sum(1 for e in root.iter(SVG + "line") if e.get("stroke-opacity") == "0.8") == 18)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
