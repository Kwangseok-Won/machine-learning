"""Every number of the lesson kalman-filter computed again, its two programs run again (needs NumPy).

    python check/kalman-filter.py            prints what was computed; last line OK, or the values that differ

check/kalman-filter-ekf.txt holds what the package's own Ekf class gave (check/kalman-filter-ekf.sh makes it again).
"""
import math
import re
import runpy
import subprocess
import sys
from pathlib import Path

try:
    import numpy as np
except ImportError:
    sys.exit("check/kalman-filter.py needs NumPy")

KIT = Path(__file__).resolve().parent.parent
CODE = KIT / "code" / "kalman-filter"
LESSON = (KIT / "lessons" / "kalman-filter.md").read_text(encoding="utf-8")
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


print("[programs]")
for name in ("fuse_settings", "sensor_faults"):
    printed = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, check=True).stdout
    holds(f"{name}.py prints what the page shows", printed == (CODE / f"{name}.txt").read_text(encoding="utf-8"))

print("\n[against the Ekf class of the package]")
real = {}
for row in (KIT / "check" / "kalman-filter-ekf.txt").read_text(encoding="utf-8").splitlines():
    label, _, rest = row.partition(": ")
    sigma, _, state = rest.partition(" | ")
    real[label] = ({k: float(v) for k, v in re.findall(r"(\w+) (-?[\d.]+)", sigma.removeprefix("sigma "))},
                   {k: float(v) for k, v in re.findall(r"(\w+) (-?[\d.]+)", state)})
ours = runpy.run_path(str(CODE / "fuse_settings.py"), run_name="ours")
drive, W, S, G, Q = (ours[k] for k in ("drive", "WHEELS", "SIDEWAYS", "GYRO", "DEFAULT_Q"))
cases = {"wheels": (60, W, Q), "sideways": (60, [*W, S], Q), "gyro": (60, [*W, S, G], Q), "Q / 100": (60, [*W, S, G], Q / 100),
         "silent": (20, [*W, S], Q, 10)}
for label, arguments in cases.items():
    x, P = drive(*arguments)
    said = np.sqrt(np.diag(P))
    want = real[label]
    near(f"{label}: sigma x, y, yaw", [said[0], said[1], said[2]], [want[0]["x"], want[0]["y"], want[0]["yaw"]], .005)    # they start from the first message, ours from a known place
    near(f"{label}: state x, y, vx", [x[0], x[1], x[3]], [want[1]["x"], want[1]["y"], want[1]["vx"]], .0006)
near("sigma z after 60 s without two_d_mode", real["no two_d_mode"][0]["z"], 825, .5)
near("gyro alive, wheels silent: the speed stays", [real["silent, gyro alive"][1]["vx"], real["silent, gyro alive"][1]["x"]], [.5, 10], .001)
turning = [float(v) for v in re.findall(r"variance [\d.]+: ([\d.]+) rad", (CODE / "fuse_settings.txt").read_text(encoding="utf-8"))]
theirs = [real[k][0]["yaw"] for k in ("turning, 10 per second, variance 0.01", "turning, 10 per second, variance 0", "turning, 100 per second, variance 0.01", "turning, 100 per second, variance 0")]
near("turning with slipping wheels: the headings on the page and those of the class", turning, theirs, .008)
near("the default Q", [Q[0, 0], Q[1, 1], Q[2, 2]], [.05, .05, .06])

print("\n[noise]")
near("a variance of 1e-9 as a standard deviation", math.sqrt(1e-9), .00003, .000002)
near("60 s of the default Q: x (m), yaw (rad), yaw (deg)", [math.sqrt(.05 * 60), math.sqrt(.06 * 60), math.degrees(math.sqrt(.06 * 60))], [1.73, 1.90, 109], .3)
near("10 m in 20 s with 0.1 m of error", .1**2 / 20, .0005)
near("the default is 100 times that", .05 / .0005, 100)
rng = np.random.default_rng(3)
walks = rng.normal(0, math.sqrt(.0005 * .1), (4000, 200)).sum(axis=1)     # 20 s at 10 Hz, an error of its own in every step
near("4000 drives whose steps have that variance: spread of the ends", walks.std(), .1, .004)
near("13.8 as a distance", math.sqrt(13.8), 3.7, .02)

print("\n[differential]")
true_sigma, stated = math.sqrt(2) * .1 / .1, math.sqrt((.01 + .01) * .1)
near("noise of the difference and what the node states", [true_sigma, stated, true_sigma / stated], [1.41, .045, 32], .5)
near("the stated variance", stated**2, .002)
z = rng.normal(0, .1, 100_000)
near("the same by drawing", np.std(np.diff(z) / .1), true_sigma, .02)

print("\n[faults, 300 other runs]")
faults = runpy.run_path(str(CODE / "sensor_faults.py"), run_name="faults")["run"]
rms, sigma, late, early = {}, {}, {}, {}
for fault, gate in (("nothing", np.inf), ("landmark silent", np.inf), ("both silent", np.inf), ("landmark moved", np.inf), ("landmark moved", 3), ("wheels frozen", np.inf)):
    runs = [faults(fault, gate, 1000 + k) for k in range(300)]
    key = fault + ("" if gate == np.inf else " gate")
    rms[key] = math.sqrt(np.mean([r[0][-1] ** 2 for r in runs]))
    sigma[key] = np.mean([r[1][-1] for r in runs])
    late[key] = np.mean([v for r in runs for t, v in r[2] if t >= 30] or [0])
    early[key] = np.mean([v for r in runs for t, v in r[2] if 20 <= t < 22] or [0])
    print(f"    {key:20s} error {rms[key]:.3f}, sigma {sigma[key]:.3f}, NIS {early[key]:.1f} then {late[key]:.1f}")
near("nothing wrong: error and sigma agree", rms["nothing"], sigma["nothing"], .006)
near("landmark silent: error and sigma agree", rms["landmark silent"], sigma["landmark silent"], .012)
near("both silent", [rms["both silent"], sigma["both silent"]], [7.5, 5.2], .2)
near("landmark moved", [rms["landmark moved"], sigma["landmark moved"], late["landmark moved"]], [.5, .03, 1], .06)
holds("landmark moved: the NIS is high at first", early["landmark moved"] > 12)
holds("with the gate the error is smaller and the NIS stays high", rms["landmark moved gate"] < .45 and late["landmark moved gate"] > 7)
near("wheels frozen", [rms["wheels frozen"], late["wheels frozen"] / 100], [2.2, 3.7], .15)

print("\n[signs, REP 103: x ahead, y left, z up; an accelerometer at rest reads +g upwards]")
up, g = np.array([0, 0, 1.0]), 9.8


def about(axis: str, degrees: float) -> np.ndarray:
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) if axis == "x" else np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


near("left side up (roll +90): the reading", about("x", 90).T @ up * g, [0, 9.8, 0])
near("that lifts the left side", (about("x", 90) @ np.array([0, 1, 0]))[2], 1)
near("front down (pitch +90): the reading", about("y", 90).T @ up * g, [-9.8, 0, 0])
near("that lowers the front", (about("y", 90) @ np.array([1, 0, 0]))[2], -1)

print("\n[the text]")
for words in ("2.59rad", "3.00rad", "625m", "33m", "825m", "1.73", "1.90", "109°", "0.0005", "0.002", "32배", "0.39m", "370", "0.00003"):
    holds(f"the page says {words}", words in LESSON)
print("\nOK" if not failed else "\nDIFFERENT: " + "; ".join(failed))
sys.exit(bool(failed))
