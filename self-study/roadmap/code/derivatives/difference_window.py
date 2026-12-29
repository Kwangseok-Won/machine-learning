"""Speed from noisy positions: differences over several intervals, and the Kalman filter."""
import numpy as np

DT = 0.1
TIMES = np.arange(0, 30, DT)
SPEED = 0.5 + 0.3 * np.sin(0.5 * TIMES)
POSITION = 0.5 * TIMES - 0.6 * np.cos(0.5 * TIMES) + 0.6
measured = POSITION + np.random.default_rng(1).normal(0, 0.1, len(TIMES))
SCORED = np.arange(50, 250)  # 5 s to 25 s: every interval below has its measurements


def rms(error: np.ndarray) -> float:
    return float(np.sqrt(np.mean(error**2)))


print("interval | noise | lag   | past only | centred")
for steps in (1, 2, 6, 10, 16, 20, 30, 50):
    width = steps * DT
    noise = np.sqrt(2) * 0.1 / width  # expected from the noise alone
    lag = rms((POSITION[SCORED] - POSITION[SCORED - steps]) / width - SPEED[SCORED])  # without any noise
    past = rms((measured[SCORED] - measured[SCORED - steps]) / width - SPEED[SCORED])
    centred = "  -  "
    if steps % 2 == 0:
        half = steps // 2
        centred = f"{rms((measured[SCORED + half] - measured[SCORED - half]) / width - SPEED[SCORED]):.3f}"
    print(f"  {width:.1f} s  | {noise:.3f} | {lag:.3f} |   {past:.3f}   | {centred}")

F = np.array([[1, DT], [0, 1]])
Q = 0.1 * np.array([[DT**4 / 4, DT**3 / 2], [DT**3 / 2, DT**2]])
x, P = np.array([measured[0], 0.0]), np.diag([0.1**2, 1.0])
speeds = []
for z in measured:
    x, P = F @ x, F @ P @ F.T + Q
    K = P[:, 0] / (P[0, 0] + 0.1**2)
    x, P = x + K * (z - x[0]), P - np.outer(K, P[0])
    speeds.append(x[1])
print(f"Kalman filter, past only: {rms(np.array(speeds)[SCORED] - SPEED[SCORED]):.3f}")
