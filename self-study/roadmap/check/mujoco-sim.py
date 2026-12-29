"""Every number of the lesson mujoco-sim computed again, and the formulas by a second way (standard library only).

    python check/mujoco-sim.py      prints what was computed; last line OK, or the values that differ

The runs in MuJoCo come from check/mujoco-sim_run.py through check/mujoco-sim_runs.txt. code/mujoco-sim/two_link.py needs NumPy: without it
the matrix is only worked out here.
"""
import importlib.util
import math
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
CODE, FIGURES = KIT / "code" / "mujoco-sim", KIT / "figures" / "mujoco-sim"
RUNS = (KIT / "check" / "mujoco-sim_runs.txt").read_text(encoding="utf-8")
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


def run(pattern: str) -> str:
    found = re.search(pattern, RUNS)
    if not found:
        failed.append(pattern)
        return "nan"
    return found.group(1)


print("[programs]")
for name in ("two_link", "soft_contact", "three_clocks"):
    if name == "two_link" and not importlib.util.find_spec("numpy"):
        continue
    out = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8")
    holds(f"{name}.py prints {name}.txt", out.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"))

print("[two links]")


def solve(elbow: float, t1: float, t2: float) -> tuple[float, float]:
    c = math.cos(elbow)
    a, b, d = 0.75 + 0.5 * c, 0.25 + 0.25 * c, 0.25                      # the closed formula; the program adds m J^T J
    det = a * d - b * b
    return (d * t1 - b * t2) / det, (a * t2 - b * t1) / det


for elbow, t, want in ((0, (1, 0), (4, -8)), (90, (1, 0), (2, -2)), (0, (0, 1), (-8, 20))):
    got = solve(math.radians(elbow), *t)
    expect(f"elbow {elbow}, torque {t}: shoulder", got[0], want[0], 1e-9)
    expect(f"elbow {elbow}, torque {t}: elbow", got[1], want[1], 1e-9)
    mujoco = eval(run(rf"elbow {elbow} torque \({t[0]}, {t[1]}\): M \[.*\] acceleration (\[.*\])"))
    holds("  the same in MuJoCo", max(abs(p - q) for p, q in zip(mujoco, want)) < 0.011)
expect("straight, the elbow held stiff", 1 * 0.5**2 + 1 * 1**2, 1.25, 1e-9)

print("[armature]")
expect("345 squared", 345**2, 119025, 0)
free = eval(run(r"inertia without (\[.*\])"))
whole = eval(run(r"inertia with armature (\[.*\])"))
for joint, low, high, places in ((1, 0.0047, 0.042, 5e-5), (2, 0.0011, 0.0346, 5e-5), (3, 0.0002, 0.0288, 5e-5)):
    expect(f"joint {joint} without", free[joint], low, places)
    expect(f"joint {joint} as it is", whole[joint], high, places)
holds("wrist: less than a hundredth of the armature", free[3] < 0.028 / 100)
for armature, elbow, wrist in (("0", 0.47, 1.13), ("0.028", 0.11, 0.13)):
    expect(f"one step at the limit, armature {armature}: elbow (deg)", float(run(rf"armature {armature}, one step: elbow ([\d.]+)")), elbow, 1e-9)
    expect("  wrist (deg)", float(run(rf"armature {armature}, one step: .*wrist ([\d.]+)")), wrist, 1e-9)
# by hand for one joint alone with its damping 0.6 N m s: (M + h damping) v = h torque. Between the free and the stiff neighbours of the run
expect("  the elbow without armature, neighbours stiff (deg)", math.degrees(0.005**2 * (2.94 - 0.052) / (0.00934 + 0.005 * 0.6)), 0.47, 0.15)
holds("goal in one jump: the base starts to brake 0.10 deg before it", "0.10 deg before the goal" in RUNS and "torque of that step -2.94" in RUNS)
expect("  and goes past it (deg)", float(run(r"goes past the goal by ([\d.]+)")), 4.6, 0.05)
expect("goal of the run (deg)", math.degrees(0.5), 28.6, 0.05)
expect("elbow shakes (deg)", eval(run(r"armature 0: last 0.5 s, swing \(deg\) (\[.*?\])"))[2], 2.3, 0.05)
expect("elbow holds (N m)", eval(run(r"as it is: last .*? largest torque (\[.*?\])"))[2], 0.47, 0.005)
holds("goal in 1 s: no shaking", max(eval(run(r"goal in 1 s: last 0.5 s, swing \(deg\) (\[.*?\])"))) < 0.02)
holds("integrator discrete: no shaking", max(eval(run(r"integrator discrete: last 0.5 s, swing \(deg\) (\[.*?\])"))) < 0.02)

print("[contact]")
for what, pattern, want in (("both 0.02", r"both 0.02: 1 kg ([\d.]+)", 0.108), ("10 g", r"10 g ([\d.]+)", 0.108), ("100 kg", r"100 kg ([\d.]+)", 0.108),
                            ("box 0.01, floor 0.02", r"box 0.01: floor 0.02 ([\d.]+)", 0.061), ("priority", r"box 0.01: .*priority ([\d.]+)", 0.027),
                            ("both 0.01", r"box 0.01: .*both ([\d.]+)", 0.027), ("h 0.01", r"both 0.01, h 0.01: ([\d.]+)", 0.108)):
    expect(what, float(run(pattern)), want, 0.0005)
expect("refsafe off: metres above the floor", -float(run(r"both 0.01, h 0.01: .*refsafe off (\S+)")) / 1000, 1.5, 0.05)
for what, pattern, want in (("b10's ball", r"\(b10\): contact solref \[0.02, 0.55\], rebound ([\d.]+)", 0.043), ("both 0.1", r"both 0.02 0.1: .*rebound ([\d.]+)", 0.461)):
    expect(what, float(run(pattern)), want, 1e-9)
expect("rebound of an ideal spring, damping ratio 0.1", 0.9 * math.exp(-2 * 0.1 * math.pi / math.sqrt(1 - 0.01)), 0.48, 0.005)


def settle(timeconst: float) -> float:
    """Rest depth (mm) of one point from the balance (1 - d) g = d k r, solved by halving. A second way beside the program."""
    low, high = 0.0, 0.01
    for _ in range(80):
        r = (low + high) / 2
        x = min(r / 0.001, 1)
        d = 0.9 + 0.05 * (2 * x * x if x <= 0.5 else 1 - 2 * (1 - x)**2)
        low, high = (r, high) if d * d / (0.95 * timeconst)**2 * r < (1 - d) * 9.81 else (low, r)
    return r * 1000


for timeconst, want in ((0.02, 0.367), (0.015, 0.230), (0.01, 0.108)):
    expect(f"balance of one point, timeconst {timeconst}", settle(timeconst), want, 0.0005)
for h, want in ((0.001, 0.002), (0.002, 0.004), (0.005, 0.01), (0.01, 0.02), (0.008, 0.016)):
    expect(f"shortest time constant for h {h}", 2 * h, want, 1e-12)

for ball, want in (("0.02 1", 27.3), ("-10000 -10", 38.6)):
    holds(f"b10, ball {ball}: {want} mm deep whatever it weighs", eval(run(rf"b10, ball {ball}: deepest .* kg (\[.*\])")) == [want] * 3)
expect("1 kg box pressed down with 30 N more (mm)", float(run(r"30 N more: ([\d.]+)")), 0.371, 1e-9)

print("[condim]")
expect("condim 3 rolls (m)", float(run(r"pyramidal, condim 3, third number 0.0001: after 10 s ([\d.]+)")), 5, 0.02)
expect("condim 6 rolls (m)", float(run(r"pyramidal, condim 6, third number 0.0001: after 10 s ([\d.]+)")), 4.96, 1e-9)
expect("condim 6 and 0.005 stops (s)", float(run(r"pyramidal, condim 6, third number 0.005: .*stops at ([\d.]+)")), 2.3, 0.05)
expect("bar, round tip, condim 4, default cone: after 0.5 s", eval(run(r"sphere \(.*condim 4, noslip 0, default .*: (\[.*\])"))[1], 90, 5)
for tip, condim, first, last in (("sphere", 3, 37.9, None), ("sphere", 4, 2.2, 24.2), ("box", 3, 0.4, 4.2), ("box", 4, 0.3, 2.8)):
    got = eval(run(rf"{tip} \(.*condim {condim}, noslip 0: (\[.*\])"))
    expect(f"bar, {tip}, condim {condim}, 0.1 s", got[0], first, 1e-9)
    holds("  past 90 degrees at 1 s" if last is None else f"  {last} degrees at 1 s", got[2] > 90 if last is None else got[2] == last)
holds("noslip 3: no turning", eval(run(r"sphere \(.*condim 4, noslip 3: (\[.*\])")) == [0, 0, 0])
expect("torque two fingers can hold", 2 * 0.005 * 3, 0.03, 1e-12)
expect("torque of the bar's weight", 0.05 * 9.81 * 0.03, 0.0147, 0.00005)

print("[SO-101]")
holds("options", "options 0.005 3 1 10.0 10 mass 0.645" in RUNS)                  # integrator 3 is implicitfast, cone 1 is elliptic
expect("error that reaches the limit (rad)", 2.94 / 998.22, 0.00295, 0.000005)
expect("  degrees", math.degrees(2.94 / 998.22), 0.17, 0.005)
urdf, mjcf = (-0.0079, -0.000218121, -0.0981274), (0.012, -0.000218, -0.098127)     # the two points in the frame of the gripper's body
expect("distance of the two points (mm)", 1000 * math.dist(urdf, mjcf), 19.9, 0.05)
expect("spring of b19, discrete, 0.021 s: farthest (m)", float(run(r"discrete, h 0.021: ([\d.]+)")), 0.1, 1e-9)
expect("spring of b19, discrete, 0.002 s: swing in the last period before 0.5 s (m)", float(run(r"discrete, h 0.002: .*, (\S+) m")), 0.0013, 1e-9)
holds("cup as one mesh: the ball lies on the rim", abs(float(run(r"one mesh: ([\d.]+)")) - 0.115) < 0.001)
holds("cup of five boxes: the ball is at the bottom", abs(float(run(r"five boxes: ([\d.]+)")) - 0.025) < 0.001)
holds("delay 0.02 s", "starts at 0.020 s" in RUNS)

print("[figures]")


def tree(name: str):
    return ET.parse(FIGURES / f"{name}.svg").getroot()


for cls, want in (("still", 0.47), ("shaking", 2.94)):
    line = next(p for p in tree("armature").iter(SVG + "polyline") if p.get("class") == cls)
    top = max(abs(160 - float(p.split(",")[1])) / 30 for p in line.get("points").split())
    expect(f"armature: largest torque of the line {cls}", top, want, 0.005)
taken = [round((float(r.get("x")) + 7 - 40) / 6.4) for r in tree("three-clocks").iter(SVG + "rect") if r.get("class") == "picture"]
holds(f"three-clocks: pictures at {taken}", taken == [0, 35, 70, 100])
corner = next(tree("position-saturation").iter(SVG + "polyline")).get("points").split()[2].split(",")
expect("position-saturation: the corner (rad)", (float(corner[0]) - 250) / 14166.7, 0.00295, 0.00001)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
