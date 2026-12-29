"""Every number of the lesson pid-control computed again, and the formulas by a second way (standard library only).

    python check/pid-control.py      prints what was computed; last line OK, or the values that differ

The runs in MuJoCo come from check/pid-control_run.py through check/pid-control_runs.txt.
"""
import math
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "pid-control"
SVG = "{http://www.w3.org/2000/svg}"
J, MGL, DAMPING, KP, KD, GOAL = 0.2515, 4.9295, 0.02, 30, 5.7, math.radians(60)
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


def share(s: float) -> float:
    s = min(max(s, 0.0), 1.0)
    return s**3 * (10 - 15 * s + 6 * s * s)


def slope(f, s: float, h: float = 1e-4) -> float:
    return (f(s + h) - f(s - h)) / (2 * h)


print("[late tick]")
expect("D term with the noted period", -KD * 0.02 / 0.01, -11.4, 1e-9)
expect("D term with the measured time", -KD * 0.02 / 0.02, -5.7, 1e-9)

print("\n[the programs of the page]")
printed = {}
for name in ("gain_change", "moving_target", "below_policy"):
    script = KIT / "code" / "pid-control" / f"{name}.py"
    printed[name] = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(script)], capture_output=True, text=True, encoding="utf-8").stdout
    holds(f"{name}.py prints what the page shows", printed[name] == script.with_suffix(".txt").read_text(encoding="utf-8") != "")
runs = (KIT / "check" / "pid-control_runs.txt").read_text(encoding="utf-8")
rows = [tuple(map(float, m)) for m in re.findall(r"behind +(\S+) +end +(\S+) deg +torque jump +(\S+)", printed["moving_target"])]
same = [tuple(map(float, m)) for m in re.findall(r"^(?:ramp|minimum_jerk) \S+ worst (\S+) end (\S+) jump (\S+)$", runs, re.M)]
holds("moving target: eight rows, the same in MuJoCo", len(rows) == 8 and rows == same)
for row, want in zip(rows[4:], (20.89, 17.07, 1.85, 0.30)):
    expect("minimum jerk, furthest behind", row[0], want, 1e-9)
expect("ramp with the speed term, furthest behind", rows[2][0], 1.61, 1e-9)
expect("ramp with the speed term, torque jump", rows[2][2], 5.97, 1e-9)
expect("minimum jerk, largest torque jump", max(row[2] for row in rows[4:]), 0.18, 1e-9)
expect("droop of the page", rows[4][1], 7.47, 1e-9)
jumps = [float(v) for v in re.findall(r"torque jump +(\S+)", printed["below_policy"])]
holds("below a policy: four rows, the same in MuJoCo", len(jumps) == 4 and jumps == [float(v) for v in re.findall(r"^(?:stairs|lines) \S+ jump (\S+)$", runs, re.M)])
highest = [float(v) for v in re.findall(r"after the change: (\S+)", printed["gain_change"])]
holds("gain change: the same heights in MuJoCo", highest == [float(v) for v in re.findall(r"highest (\S+)", runs)] == [65.9, 60.1])

print("\n[minimum jerk]")
expect("share at a quarter of the time, of 60 deg", 60 * share(0.25), 6.2, 0.02)
expect("share at half the time", 60 * share(0.5), 30, 1e-9)
expect("fastest against the average", max(slope(share, i / 1000) for i in range(1, 1000)), 1.875, 1e-5)
expect("fastest, 60 deg in 1 s", 60 * 1.875, 112.5, 1e-9)
for s in (0.0, 1.0):
    h = 1e-3
    inside = 1 if s == 0 else -1
    holds(f"no speed and no acceleration at {s:g}", abs(share(s + inside * h) - s) < 11 * h**3)
top = max(slope(lambda x: slope(share, x), i / 1000, 1e-3) for i in range(5, 995))
expect("largest acceleration, 60 deg in 1 s (rad/s2)", GOAL * top, 6.05)
expect("the same by the closed form 10/sqrt(3)", GOAL * 10 / math.sqrt(3), 6.05)
expect("torque for it", J * 6.05, 1.52)
expect("torque in half the time", J * GOAL * 10 / math.sqrt(3) / 0.25, 6.08)


def jerk_cost(extra: float, wave: int) -> float:
    """Sum of the squared jerk of the curve plus a bump that leaves place, speed and acceleration of both ends alone."""
    n = 400

    def f(s: float) -> float:
        return s**3 * (10 - 15 * s + 6 * s * s) + extra * s**3 * (1 - s)**3 * math.cos(wave * math.pi * s)
    h = 1 / n
    return sum(((f(x + 1.5 * h) - 3 * f(x + 0.5 * h) + 3 * f(x - 0.5 * h) - f(x - 1.5 * h)) / h**3)**2 for x in ((i + 0.5) / n for i in range(n))) / n


best = jerk_cost(0, 0)
expect("squared jerk of the curve (exact 720)", best, 720, 8)
holds("every bump makes it larger", all(jerk_cost(e, w) > best for e in (-1, -0.1, 0.1, 1) for w in (0, 1, 2, 3)))

print("\n[following]")
expect("60 deg/s in rad/s", GOAL, 1.047)
expect("brake of the D term", KD * GOAL, 5.97)
expect("error that beats it (rad)", KD * GOAL / KP, 0.199, 0.0005)
expect("error that beats it (deg)", math.degrees(KD * GOAL / KP), 11.4, 0.05)


def chase(target, ki: float, gravity: str, seconds: float, then: float | None = None) -> list[tuple[float, float, float, float]]:
    """(time, target, angle, I term), angles in degrees; ki becomes `then` after 4 s, multiplied at the end as in pid.py.
    The gravity torque is given in advance for the target, for the angle itself, or not at all."""
    angle = speed = old = total = 0.0
    out = []
    for k in range(round(seconds * 100)):
        t = k * 0.01
        gain = then if then is not None and k >= 400 else ki
        error = target(t) - angle
        total += error * 0.01
        torque = KP * error + gain * total - KD * (angle - old) / 0.01 + {"target": MGL * math.sin(target(t)), "angle": MGL * math.sin(angle), "": 0.0}[gravity]
        out.append((t, math.degrees(target(t)), math.degrees(angle), gain * total))
        old = angle
        for _ in range(10):
            speed += (torque - MGL * math.sin(angle) - DAMPING * speed) / J * 0.001
            angle += speed * 0.001
    return out


steady = chase(lambda t: GOAL * t, 0, "angle", 3)
expect("the same error in a long ramp whose gravity is held exactly", max(r - a for _, r, a, _ in steady[250:]), 11.4, 0.1)
log = chase(lambda t: GOAL * share(t), 100, "target", 6)
expect("question 2: ki 100, furthest behind", max(r - a for _, r, a, _ in log), 12.0, 0.05)
expect("question 2: ki 100, highest", max(a for _, _, a, _ in log), 71.4, 0.05)
log = chase(lambda t: GOAL, 30, "", 14.01, 15)
expect("question 1: torque that holds 60 deg", MGL * math.sin(GOAL), 4.27)
expect("question 1: half of it", MGL * math.sin(GOAL) / 2, 2.13, 0.006)
expect("question 1: lowest", min(a for t, _, a, _ in log if t >= 4), 56.7, 0.05)
expect("question 1: ten seconds later", log[1400][2], 59.97)
expect("question in the text: speed (deg/s)", 45 * 1.875, 84.4, 0.05)
expect("question in the text: speed (rad/s)", math.radians(45 * 1.875), 1.473, 0.0005)
expect("question in the text: torque", KD * math.radians(45 * 1.875), 8.39)
expect("question in the text: error (rad)", KD * math.radians(45 * 1.875) / KP, 0.280, 0.0005)
expect("question in the text: error (deg)", math.degrees(KD * math.radians(45 * 1.875) / KP), 16.0, 0.05)

print("\n[elbow, runs in MuJoCo]")
elbow = {tuple(m[:3]): tuple(map(float, m[3:])) for m in re.findall(r"^(\w+) (\S+) (pid|compensated) elbow (\S+) to (\S+) shoulder acceleration (\S+) spike \S+$", runs, re.M)}
for key, want in ((("step", "0.5"), (-13.88, 5.48, 89)), (("ramp", "0.5"), (-4.51, 0, 16)), (("minimum_jerk", "0.5"), (-7.52, 2.45, 25)), (("minimum_jerk", "1.0"), (-3.73, 0, 9)),
                  (("minimum_jerk", "0.8"), (-4.47, 0, 13)), (("ramp", "1.0"), (-4.02, 0, 8))):
    holds(f"{key} {want}", elbow[(*key, "pid")] == want)
order = [("step", "0.5"), ("minimum_jerk", "0.5"), ("ramp", "0.5"), ("minimum_jerk", "1.0")]
for which in ("pid", "compensated"):
    widths = [elbow[(*k, which)][1] - elbow[(*k, which)][0] for k in order]
    pushes = [elbow[(*k, which)][2] for k in order]
    holds(f"{which}: widths {', '.join(f'{w:.1f}' for w in widths)} in the order of the accelerations", widths == sorted(widths, reverse=True) and pushes == sorted(pushes, reverse=True))

print("\n[below a policy]")
stairs = [60 * (share((n + 1) / 30) - share(n / 30)) for n in range(30)]
expect("largest stair (deg)", max(stairs), 3.74)
expect("ticks for one target", 1000 / 30, 33, 0.5)
expect("kick of the D term alone", KD * math.radians(max(stairs)) / 0.001, 372, 1)
expect("the stair in rad", math.radians(max(stairs)), 0.0653, 0.00005)
halves = [GOAL * (share(n // 2 / 30) + n % 2 * (share((n // 2 + 1) / 30) - share(n // 2 / 30)) / 2) for n in range(61)]
expect("LeRobot, multiplier 2: its largest stair against the whole one", math.degrees(max(b - a for a, b in zip(halves, halves[1:]))) / max(stairs), 0.5, 1e-9)
expect("P term for one stair", KP * math.radians(max(stairs)), 1.96, 0.006)
expect("gravity given in advance for the same stair", MGL * max(math.sin(GOAL * share((n + 1) / 30)) - math.sin(GOAL * share(n / 30)) for n in range(30)), 0.28, 0.02)
expect("rate written as 0.033 s", 1 / 30, 0.033, 0.0005)
stiff = {(m[0], m[2]): m for m in re.findall(r"^kp (\d+) kd (\S+) period (\S+) ratio (\S+) from 3 to 20 s (\S+) to (\S+)$", runs, re.M)}
for key, want in ((("30", "0.001"), ("5.7", "0.02", "52.5", "52.5")), (("30", "0.033"), ("5.7", "0.75", "52.5", "52.5")), (("200", "0.001"), ("14.3", "0.06", "58.8", "58.8")), (("200", "0.033"), ("14.3", "1.88", "46.2", "67.4"))):
    m = stiff[key]
    holds(f"{key}: {m}", (m[1], m[3], m[4], m[5]) == want)
expect("critical kd for kp 200", 2 * math.sqrt(J * (200 + MGL / 2)), 14.3, 0.05)
expect("question 3: ticks", 0.05 / 0.002, 25, 1e-9)
expect("question 3: rad", math.radians(3), 0.0524, 0.0001)
expect("question 3: rate", math.radians(3) / 0.002, 26.2, 0.05)
expect("question 3: torque", KD * math.radians(3) / 0.002, 149, 0.5)

print("\n[numbers of the lesson that were replaced by those of the pendulum]")


def cart(gravity: float, push: float) -> tuple[float, float]:
    """The lesson's cart: 1 kg, 2 N down the rail, 0 to 1 m in 2 s along minimum jerk, kp 4, kd 4, 0.01 s."""
    x = v = worst = 0.0
    for k in range(400):
        t = k * 0.01
        r, rd = share(t / 2), (30 * (t / 2)**2 * (1 - t / 2)**2 / 2 if t < 2 else 0)
        rdd = 60 * (t / 2) * (1 - t / 2) * (1 - t) / 4 if t < 2 else 0
        worst = max(worst, abs(r - x))
        v += (4 * (r - x) + 4 * (rd - v) + gravity + push * rdd - 2) * 0.01
        x += v * 0.01
    return worst, x


for used, want in (((0, 0), (0.50, 0.52)), ((2, 0), (0.15, 1.01)), ((2, 1), (0.003, 1.00))):
    got = cart(*used)
    holds(f"cart {used}: {got[0]:.3f} {got[1]:.3f} (the lesson: {want})", abs(got[0] - want[0]) < 0.0051 and abs(got[1] - want[1]) < 0.0051)

print("\n[figures]")


def curves(name: str) -> dict[str, list[tuple[float, float]]]:
    root = ET.parse(FIGURES / f"{name}.svg").getroot()
    return {e.get("class"): [tuple(map(float, p.split(","))) for p in e.get("points").split()] for e in root.iter(SVG + "polyline")}


lines = curves("targets")
holds("targets: the angle curve", all(abs(280 - 205 * 60 * share((x - 60) / 280) / 70 - y) < 0.2 for x, y in lines["jerk-angle"]))
holds("targets: the speed curve", all(abs(280 - 205 * 60 * 30 * s**2 * (1 - s)**2 / 120 - y) < 0.2 for x, y in lines["jerk-speed"] for s in [(x - 440) / 280]))
lines = curves("tracking")
behind = [(a[1] - b[1]) * 65 / 270 for a, b in zip(lines["gravity"], lines["target"])]
expect("tracking: the orange line, furthest behind", max(behind), 17.1, 0.06)
expect("tracking: the green line, furthest behind", max(abs(a[1] - b[1]) for a, b in zip(lines["all"], lines["target"])) * 65 / 270, 0.3, 0.05)
lines = curves("below-policy")
steps = [y1 - y2 for (x1, y1), (x2, y2) in zip(lines["stairs-target"], lines["stairs-target"][1:]) if x1 == x2 and y1 != y2]
holds(f"below-policy: {len(steps)} stairs in 0.2 s", len(steps) == 5 and max(steps) * 30 / 160 < 3.75)
jumps = [(y1 - y2) * 4 / 110 for (x1, y1), (x2, y2) in zip(lines["stairs-torque"], lines["stairs-torque"][1:]) if x1 == x2 and y1 - y2 > 5]
holds(f"below-policy: torque jumps {min(jumps):.2f} to {max(jumps):.2f}", len(jumps) == 5 and 1.8 < min(jumps) and max(jumps) < 2.3)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
