"""Every number of the lesson derivatives computed again, its two programs run again, its figures read (needs NumPy).

    python check/derivatives.py            prints what was computed; last line OK, or the values that differ
"""
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import numpy as np
except ImportError:
    sys.exit("check/derivatives.py needs NumPy")

KIT = Path(__file__).resolve().parent.parent
CODE, FIGURES = KIT / "code" / "derivatives", KIT / "figures" / "derivatives"
CLASS = KIT.parent / "robotics" / "en" / "08-kalman" / "cv_data.py"
LESSON = (KIT / "lessons" / "derivatives.md").read_text(encoding="utf-8")
failed: list[str] = []


def near(what: str, value, want, tolerance: float = 1e-9) -> None:
    good = bool(np.allclose(value, want, atol=tolerance, rtol=0))
    print(f"{'ok ' if good else 'BAD'} {what}: {np.round(np.asarray(value, dtype=float), 6).tolist()} (written {want})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


print("[encoder]")
STEP = 360 / 4096
near("one step in degrees", STEP, .088, .0005)
near("one step at 100 Hz in rad/s and deg/s", [math.radians(STEP) * 100, STEP * 100], [.15, 8.8], .02)
rng = np.random.default_rng(5)
for rate, low, high, one in ((10, 9.7, 10.5, .88), (100, 8.8, 17.6, 8.8), (1000, 0, 87.9, 87.9)):
    seen = set()
    for start in rng.random(200):                  # any place of the shaft at the start gives the same two speeds
        ticks = np.floor((10 * np.arange(0, 3, 1 / rate)) / STEP + start)
        seen |= set(np.round(np.diff(ticks)).astype(int))
    near(f"{rate} Hz: the speeds that occur", [k * STEP * rate for k in sorted(seen)], [low, high], .05)
    near(f"{rate} Hz: one step", STEP * rate, one, .02)
near("readings per step at 1000 Hz", STEP / .01, 9, .3)
near("20 readings: 2 or 3 steps over 20 ms", [2 * STEP / .02, 3 * STEP / .02], [8.8, 13.2], .02)
t = np.array([0, .02])
near("a steadily changing speed: difference over 20 ms is the speed 10 ms ago", np.diff(3 * t + 7 * t**2) / .02, 3 + 2 * 7 * .01)

print("\n[window]")
space: dict = {}
exec(compile(CLASS.read_text(encoding="utf-8"), CLASS.name, "exec"), space)  # noqa: S102   the class data of chapter 8
time, speed, place, z = (np.asarray(space[k]) for k in ("TIMES", "TRUE_VELOCITY", "TRUE_POSITION", "MEASUREMENTS"))
near("neighbours, scored as section 8.4 does", math.sqrt(np.mean((np.diff(z, prepend=z[0])[10:] / .1 - speed[10:]) ** 2)), 1.406, .0005)
scored = np.arange(50, 250)


def rms(e) -> float:
    return math.sqrt(np.mean(np.square(e)))


run = (CODE / "difference_window.txt").read_text(encoding="utf-8")
rows = [[float(v) if v.strip(" -") else math.nan for v in line.replace(" s ", " ").split("|")] for line in run.splitlines()[1:-1]]
for width, noise, lag, past, centred in rows:
    k = round(width * 10)
    near(f"{width} s: noise, lag, past", [.1 * math.sqrt(2) / width, rms((place[scored] - place[scored - k]) / width - speed[scored]), rms((z[scored] - z[scored - k]) / width - speed[scored])], [noise, lag, past], .0006)
    if k % 2 == 0:
        near(f"{width} s: centred", rms((z[scored + k // 2] - z[scored - k // 2]) / width - speed[scored]), centred, .0006)
every = {k: rms((z[scored] - z[scored - k]) / k * 10 - speed[scored]) for k in range(1, 51)}
print("    past only, all intervals: best", min(every, key=every.get) / 10, "s", round(min(every.values()), 4))
near("1.6 s is best among the eight, its error", [min(rows, key=lambda r: r[3])[0], min(r[3] for r in rows)], [1.6, .115])
holds("no other interval is better by more than 0.002", min(every.values()) > .115 - .002)
near("times smaller than at 0.1 s", rows[0][3] / .115, 12, .5)
near("RMS of the acceleration 0.15 cos(t / 2)", .15 / math.sqrt(2), .106, .0005)
near("where the two shares are equal", [2 * math.sqrt(2) * .1, math.sqrt(2 * math.sqrt(2) * .1 / .106)], [.283, 1.6], .04)
many = {k: np.mean([rms((place[scored] + n[scored] - place[scored - k] - n[scored - k]) / k * 10 - speed[scored]) for n in np.random.default_rng(9).normal(0, .1, (400, 300))]) for k in (10, 14, 16, 18, 24)}
print("    mean of 400 other noises:", {k / 10: round(v, 3) for k, v in many.items()})
holds("with other noise too, 1.4 to 1.8 s is best", min(many, key=many.get) in (14, 16, 18))
F, Q = space["constant_velocity_model"](.1)


def kalman(series) -> float:
    x, P, out = np.array([series[0], 0.]), np.diag([.01, 1.]), []
    for value in series:
        x, P = F @ x, F @ P @ F.T + Q
        gain = P[:, 0] / (P[0, 0] + .01)
        x, P = x + gain * (value - x[0]), P - np.outer(gain, P[0])
        out.append(x[1])
    return rms(np.array(out)[scored] - speed[scored])


near("Kalman filter on the same samples", kalman(z), .088, .0005)
wins = [kalman(place + n) < min(rms((place[scored] + n[scored] - place[scored - k] - n[scored - k]) / k * 10 - speed[scored]) for k in range(5, 31)) for n in np.random.default_rng(11).normal(0, .1, (40, 300))]
print("    better than every difference over the past in", sum(wins), "of 40 other noises")
holds("  in most of them", sum(wins) >= 34)
near("the centred 3.0 s needs the measurement of", 3.0 / 2, 1.5)
errors = {h: abs((math.sin(1 + h) - math.sin(1 - h)) / 2 / h - math.cos(1)) for h in (1e-2, 1e-6, 1e-12)}
holds("a formula: 1e-6 is better than 1e-2 and than 1e-12", errors[1e-6] < min(errors[1e-2], errors[1e-12]))

print("\n[integral]")
near("gyro of period 1 after 30 s in degrees: noise, bias", np.degrees([.01 * math.sqrt(30 * .01), .02 * 30]), [.31, 34.4], .03)
n, dt = 6000, .01
white = np.random.default_rng(1).normal(0, 1, (1500, n))
v = np.cumsum(white, axis=1) * dt
near("noise integrated once and twice, counted against the formula", [v[:, -1].std() / math.sqrt(60 * dt), (np.cumsum(v, axis=1)[:, -1] * dt).std() / math.sqrt(60**3 * dt / 3)], [1, 1], .06)
near("accelerometer noise 0.5, 60 s, twice, in m", .5 * math.sqrt(60**3 * .01 / 3), 13, .5)
table = [[float(x) for x in m] for m in re.findall(r"^\| [^|]+ \| ([\d.]+) \| ([\d.]+)m \| ([\d.]+)m \|$", LESSON, re.MULTILINE)]
holds("three rows", len(table) == 3)
for (a, ten, sixty), size in zip(table, (.01, 9.81 * math.sin(math.radians(.3)), 9.81 * math.sin(math.radians(1))), strict=True):
    near("acceleration, 10 s, 60 s", [size, size * 50, size * 1800], [a, ten, sixty], .5 if sixty > 50 else .05)
    near("  acceleration", size, a, .0005)
eps, tilt = math.radians(1), math.radians(12)
g = 9.81


def turn(a: float) -> np.ndarray:
    return np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])     # x, z of the body in the world, pitch a


reading = turn(tilt).T @ np.array([0, g])                                          # standing still: gravity only
near("standing still, pitch 1 degree wrong: what stays along x", abs((turn(tilt + eps) @ reading - [0, g])[0]), g * math.sin(eps))
near("0.29 degrees for 10 s", .5 * 9.81 * math.sin(math.radians(.29)) * 100, 2.5, .05)

print("\n[questions]")
near("180, 18, 1.8 and 1800 deg/s", [.36 * 500, .36 / .02, .36 / .2, .36 * 5000], [180, 18, 1.8, 1800])
near("9 m, 36 m, 0.6 m/s, 18", [.01 * 900, .01 * 3600, .02 * 30, .02 * 900], [9, 36, .6, 18])

print("\n[programs and figures]")
for name in ("encoder_speed", "difference_window"):
    again = subprocess.run([sys.executable, "-B", str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8", cwd=CODE, check=True)
    holds(f"{name}.py prints {name}.txt", again.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"))
with tempfile.TemporaryDirectory() as folder:
    subprocess.run([sys.executable, "-B", str(KIT / "check" / "derivatives-figures.py"), folder], capture_output=True, check=True)
    holds("window.svg is what check/derivatives-figures.py draws", (Path(folder) / "window.svg").read_bytes() == (FIGURES / "window.svg").read_bytes())
svg = (FIGURES / "encoder-noise.svg").read_text(encoding="utf-8")
lines = [np.array([list(map(float, p.split(","))) for p in pts.split()]) for pts in re.findall(r'<polyline points="([^"]+)"', svg)]
if not lines:
    lines = [np.array([list(map(float, p)) for p in re.findall(r"(-?[\d.]+)[ ,](-?[\d.]+)", d)]) for d in re.findall(r'<path d="([^"]{200,})"', svg)]
fast = [np.ptp(line[:, 1]) for line in lines if np.ptp(line[:, 1]) > 0]
print("    heights of the curves in px:", np.round(fast, 1).tolist())
near("encoder-noise.svg: 87.9 of 100 on 140 px, 8.8 of 20 on 140 px, 4.4 of 20", sorted(fast), sorted([.879 * 140, 8.79 / 20 * 140, 4.39 / 20 * 140]), 1)

print("\n" + (f"{len(failed)} values differ: " + "; ".join(failed) if failed else "OK"))
sys.exit(bool(failed))
