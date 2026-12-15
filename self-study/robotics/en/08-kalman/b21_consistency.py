# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b21_consistency.py
import matplotlib.pyplot as plt
import numpy as np

from ekf_tools import run_ekf
from wheel_robot import wrap_angle
from wheel_scene import drive

plt.rcParams["axes.unicode_minus"] = False

log = drive(100.0, np.random.default_rng(0))
true_path, times = log["true"], np.array(log["time"])
estimates, covariances = run_ekf(log)
error = estimates - true_path
error[:, 2] = wrap_angle(error[:, 2])
stds = np.sqrt(np.diagonal(covariances, axis1=1, axis2=2))

nees = np.array([e @ np.linalg.solve(P, e) for e, P in zip(error, covariances)])   # size of the error measured with P
for i, label in enumerate(["x", "y", "heading"]):
    print(f"{label}: share of errors within ±2σ {np.mean(np.abs(error[:, i]) < 2 * stds[:, i]):.1%}")
print(f"NEES mean {nees.mean():.2f} (the state has 3 entries, so near 3 means honest), after 20 s only {nees[times > 20].mean():.2f}")

fig, axes = plt.subplots(3, 1, figsize=(8, 5.5), sharex=True)
for ax, i, label, scale in zip(axes, range(3), ["x error (m)", "y error (m)", "heading error (deg)"], [1, 1, 180 / np.pi]):
    ax.plot(times, error[:, i] * scale, color="tab:red", lw=1)
    ax.fill_between(times, -2 * stds[:, i] * scale, 2 * stds[:, i] * scale, color="gray", alpha=0.25)
    ax.set_ylabel(label)
axes[0].set_title("EKF error (red) and the ±2σ the filter reports (gray)", fontsize=10)
axes[-1].set_xlabel("time (s)")
fig.tight_layout()
fig.savefig("ekf_consistency.png", dpi=200)
print("Saved: ekf_consistency.png")
