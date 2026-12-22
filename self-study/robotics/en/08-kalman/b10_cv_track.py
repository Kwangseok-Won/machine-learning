# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b10_cv_track.py
import matplotlib.pyplot as plt
import numpy as np

from cv_data import DT, MEASUREMENTS, TIMES, TRUE_POSITION, TRUE_VELOCITY, constant_velocity_model
from kalman_tools import predict, update

plt.rcParams["axes.unicode_minus"] = False

F, Q = constant_velocity_model(q=0.1)
H = np.array([[1.0, 0.0]])                       # measure the position only
R = np.array([[0.1**2]])
x, P = np.array([MEASUREMENTS[0], 0.0]), np.diag([0.1**2, 1.0])
estimates, stds = [], []
for z in MEASUREMENTS:
    x, P = predict(x, P, F, Q)
    x, P, _, _ = update(x, P, np.array([z]), H, R)
    estimates.append(x)
    stds.append(np.sqrt(np.diag(P)))
estimates, stds = np.array(estimates), np.array(stds)
diff_velocity = np.diff(MEASUREMENTS, prepend=MEASUREMENTS[0]) / DT    # velocity from plain differences of the position measurements


def rms(a: np.ndarray) -> float:
    return float(np.sqrt(np.mean(a[10:] ** 2)))     # leave out the first second


print(f"Position RMS: measured {rms(MEASUREMENTS - TRUE_POSITION):.3f} m -> Kalman {rms(estimates[:, 0] - TRUE_POSITION):.3f} m")
print(f"Velocity RMS: differences {rms(diff_velocity - TRUE_VELOCITY):.3f} m/s -> Kalman {rms(estimates[:, 1] - TRUE_VELOCITY):.3f} m/s")
print(f"Standard deviation the filter reports: position {stds[-1, 0]:.3f} m, velocity {stds[-1, 1]:.3f} m/s")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
axes[0].plot(TIMES, MEASUREMENTS - TRUE_POSITION, ".", ms=2, color="gray", label="measurement error")
axes[0].plot(TIMES, estimates[:, 0] - TRUE_POSITION, color="tab:red", label="Kalman error")
axes[0].fill_between(TIMES, -2 * stds[:, 0], 2 * stds[:, 0], color="tab:red", alpha=0.15, label="±2σ")
axes[0].set_ylabel("position error (m)")
axes[1].plot(TIMES, diff_velocity, color="gray", lw=0.6, label="measurement differences")
axes[1].plot(TIMES, TRUE_VELOCITY, color="black", lw=2, label="true velocity")
axes[1].plot(TIMES, estimates[:, 1], color="tab:red", label="Kalman estimate")
axes[1].set_ylim(-1, 2)
axes[1].set_ylabel("velocity (m/s)")
for ax in axes:
    ax.set_xlabel("time (s)")
    ax.legend(fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig("cv_track.png", dpi=200)
print("Saved: cv_track.png")
