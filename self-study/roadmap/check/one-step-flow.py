"""Every number of the lesson one-step-flow computed again, and the formulas by a second way (standard library only).

    python check/one-step-flow.py      prints what was computed; last line OK, or the values that differ
"""
import math
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "one-step-flow"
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


def velocity(x: float, tau: float) -> float:
    return (2 * math.tanh(2 * tau * x / (1 - tau) ** 2) - x) / (1 - tau)


def path(noise: float, steps: int = 4000) -> list[float]:
    """The path of one noise in fine steps of the midpoint method (the lesson's code uses Euler's)."""
    xs, h = [noise], 1 / steps
    for i in range(steps):
        x, tau = xs[-1], i * h
        xs.append(x + h * velocity(x + h / 2 * velocity(x, tau), tau + h / 2))
    return xs


line = path(0.5)


def at(tau: float) -> float:
    return line[round(tau * 4000)]


def mean(tau: float) -> float:
    return (line[-1] - at(tau)) / (1 - tau)


print("[path from 0.5]")
expect("end", line[-1], 2, 0.001)
for tau, want in ((0, 0.50), (0.1, 0.46), (0.25, 0.47), (0.5, 0.85), (0.75, 1.43)):
    expect(f"place at {tau}", at(tau), want)
expect("velocity at the start", velocity(0.5, 0), -0.5, 1e-9)
expect("one step with it", 0.5 + velocity(0.5, 0), 0, 1e-9)
expect("mean velocity", mean(0), 1.5, 0.001)
other = path(-1.2)
expect("path from -1.2 ends at", other[-1], -2, 0.001)
expect("its velocity at the start", velocity(-1.2, 0), 1.2, 1e-9)
expect("its mean velocity", other[-1] + 1.2, -0.8, 0.001)

print("\n[reflow]")
expect("chance of a noise in -0.05 to 0.05", math.erf(0.05 / math.sqrt(2)), 0.04)
expect("loss of the question", (1.98 - 1.90) ** 2, 0.0064, 1e-9)
pairs = [(e, math.copysign(2, e)) for e in (-2, -1, -0.3, -0.01, 0.01, 0.3, 1, 2)]
holds("the new lines never cross", all((1 - t) * a[0] + t * a[1] <= (1 - t) * b[0] + t * b[1] for a, b in zip(pairs, pairs[1:]) for t in (0, 0.3, 0.6, 0.9, 1)))

print("\n[shortcut]")
first, second = (at(0.5) - 0.5) / 0.5, (line[-1] - at(0.5)) / 0.5
expect("first half", first, 0.70)
expect("second half", second, 2.30)
expect("their mean", (first + second) / 2, 1.50, 0.001)
expect("question: two small steps", 0.4 + 0.25 * 1.2 + 0.25 * 1.8, 1.15, 1e-9)
expect("question: one large step", 0.4 + 0.5 * 1.5, 1.15, 1e-9)

print("\n[MeanFlow]")
expect("mean velocity from 0.1 on", mean(0.1), 1.71)
expect("the same from the rounded place", (2 - 0.46) / 0.9, 1.71)
expect("rate over 0.1", (1.71 - 1.5) / 0.1, 2.1, 1e-9)
expect("rate over 0.005", (mean(0.005) - mean(0)) / 0.005, 2.0, 0.011)
for i in range(1, 9):
    tau, h = i / 10, 0.0025
    rate = (mean(tau + h) - mean(tau - h)) / (2 * h)
    expect(f"identity at {tau}", velocity(at(tau), tau) + (1 - tau) * rate, mean(tau), 0.002)
expect("question: mean velocity", 1 + 0.5 * 0.8, 1.4, 1e-9)
expect("question: distance", 0.5 * 1.4, 0.7, 1e-9)
script = KIT / "code" / "one-step-flow" / "identity.py"
printed = subprocess.run([sys.executable, "-I", "-B", str(script)], capture_output=True, text=True, encoding="utf-8").stdout
holds("the code of the page prints what the page shows", printed == script.with_suffix(".txt").read_text(encoding="utf-8"))
holds("the last two values of every line agree", all(row.split("rate=")[-1].split(" ")[0] == row.split("u=")[-1] for row in printed.splitlines()))
expect("more time for one training step (0.052 against 0.045 s)", 100 * (0.052 / 0.045 - 1), 16, 0.5)

print("\n[robots]")
expect("pi0.5: 274 to 83 ms", 274 / 83, 3.3, 0.05)
expect("diffusion policy: 192 to 21 ms", 192 / 21, 9, 0.2)
holds("36 comparisons", 23 + 4 + 2 + 7 == 36)
expect("SmolVLA on three tasks", (86.5 + 81.5 + 85.5) / 3, 84.5, 0.05)
expect("One-Step VLA on three tasks", (88 + 64 + 82) / 3, 78, 0.05)
expect("pi0 in one step", 46 + 2.7, 48.7, 1e-9)
expect("times faster", 73 / 48.7, 1.5)
expect("the wrong answer of question 4", 73 / 27, 2.7, 0.01)

print("\n[figures]")


def curves(name: str) -> list[list[tuple[float, float]]]:
    root = ET.parse(FIGURES / f"{name}.svg").getroot()
    return [[tuple(map(float, p.split(","))) for p in e.get("points").split()] for e in root.iter(SVG + "polyline")]


# name, x of tau 0, width, y of the value 0, pixels per unit
for name, left, width, zero, unit in (("consistency", 90, 420, 240, 80), ("shortcut", 90, 420, 240, 80), ("tangent-vs-chord", 90, 380, 160, 48), ("meanflow", 90, 380, 280, 109.1)):
    points = max(curves(name), key=len)
    off = max(abs(y - (zero - unit * line[min(4000, round((x - left) / width * 4000))])) for x, y in points)
    holds(f"{name}: the dotted path ({off:.1f} px)", off < 1.5)
root = ET.parse(FIGURES / "reflow.svg").getroot()
right = [tuple(float(e.get(k)) for k in ("x1", "y1", "x2", "y2")) for e in root.iter(SVG + "line") if e.get("x1") == "400" and e.get("x2") == "670" and e.get("y1") != e.get("y2")]
holds(f"reflow: {len(right)} lines on the right go to the side of their start", len(right) > 10 and all((y1 < 169) == (y2 < 169) for _, y1, _, y2 in right))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
