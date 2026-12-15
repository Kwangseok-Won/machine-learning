# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b12_ziegler_nichols.py
import numpy as np

PERIOD, DELAY = 0.02, 0.1         # 50 Hz; the measurement arrives 0.1 s late (the point robot of chapter 1, section 1.4)
DELAY_TICKS = round(DELAY / PERIOD)


def run_point(kp: float, ki: float, kd: float, seconds: float = 10.0, wind: float = -0.2) -> np.ndarray:
    """A 1-D point robot heading for a target 1 m ahead. The wind always pushes at -0.2 m/s. Returns the position log."""
    log, integral, prev_error = [0.0], 0.0, None
    for _ in range(round(seconds / PERIOD)):
        error = 1.0 - log[max(len(log) - 1 - DELAY_TICKS, 0)]   # decide with the measurement that arrived late
        integral += error * PERIOD
        derivative = 0.0 if prev_error is None else (error - prev_error) / PERIOD
        prev_error = error
        speed = kp * error + ki * integral + kd * derivative
        log.append(log[-1] + (speed + wind) * PERIOD)
    return np.array(log)


def growth_ratio(kp: float) -> float:
    """Late swing width / early swing width of a P-only run. 1 means it keeps swinging with exactly the same width."""
    x = run_point(kp, 0, 0, seconds=20, wind=0.0)
    n = len(x)
    return np.ptp(x[3 * n // 4:]) / np.ptp(x[n // 4:n // 2])


# Step 1: raise the P gain and find the 'ultimate gain' Ku at which the swing neither shrinks nor grows (bisection)
low, high = 1.0, 40.0
for _ in range(40):
    mid = (low + high) / 2
    low, high = (low, mid) if growth_ratio(mid) > 1 else (mid, high)
Ku = (low + high) / 2
x = run_point(Ku, 0, 0, seconds=20, wind=0.0)
upward_crossings = np.flatnonzero(np.diff(np.sign(x[500:] - 1.0)) > 0)   # ticks where it crosses the target going up
Tu = np.mean(np.diff(upward_crossings)) * PERIOD
print(f"Ultimate gain Ku = {Ku:.2f}, oscillation period Tu = {Tu:.2f} s")

# Step 2: put them into the Ziegler-Nichols table
recipes = {"P": (0.5 * Ku, 0, 0), "PI": (0.45 * Ku, 0.54 * Ku / Tu, 0),
           "PID": (0.6 * Ku, 1.2 * Ku / Tu, 0.075 * Ku * Tu)}
for name, (kp, ki, kd) in recipes.items():
    x = run_point(kp, ki, kd)
    outside = np.abs(x - 1.0) > 0.02
    settle = f"{(np.flatnonzero(outside)[-1] + 1) * PERIOD:.2f} s" if not outside[-1] else " never"
    print(f"{name:3s}: kp={kp:5.2f} ki={ki:5.2f} kd={kd:4.2f} -> farthest {x.max():.3f} m, "
          f"end {x[-1]:.3f} m, time to settle within ±2 cm {settle}")
