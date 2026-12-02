# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b13_gain_grid.py
import matplotlib.pyplot as plt
import numpy as np

from pendulum_scene import run
from practical_pid import PracticalPID
from step_metrics import step_metrics

plt.rcParams["axes.unicode_minus"] = False

TARGET = np.deg2rad(60)
kp_values = [10, 20, 30, 45, 60, 80]
kd_values = [1, 2, 3, 4, 6, 8, 10]
settle = np.full((len(kp_values), len(kd_values)), np.nan)
overshoot = np.zeros_like(settle)
for i, kp in enumerate(kp_values):
    for j, kd in enumerate(kd_values):
        log = run(PracticalPID(kp, kp, kd, period=0.01), TARGET, duration=4.0)   # ki is tied to kp, so only two gains are swept
        metrics = step_metrics(log["time"], log["angle"], 0.0, TARGET)
        settle[i, j], overshoot[i, j] = metrics["settle"], metrics["overshoot"]

fastest = np.unravel_index(np.nanargmin(settle), settle.shape)
masked = np.where(overshoot <= 5, settle, np.nan)                # only those with overshoot of 5% or less
fastest_gentle = np.unravel_index(np.nanargmin(masked), settle.shape)
for name, (i, j) in [("Fastest to settle", fastest), ("Fastest with overshoot of 5% or less", fastest_gentle)]:
    print(f"{name}: kp={kp_values[i]}, kd={kd_values[j]} -> settling {settle[i, j]:.2f} s, overshoot {overshoot[i, j]:.1f}%")
print(f"Did not settle: {np.isnan(settle).sum()} of {settle.size} combinations")

fig, ax = plt.subplots(figsize=(7, 4))
image = ax.imshow(settle, cmap="viridis_r", vmin=0, vmax=3, origin="lower")
for i in range(len(kp_values)):
    for j in range(len(kd_values)):
        label = "X" if np.isnan(settle[i, j]) else f"{settle[i, j]:.2f}\n{overshoot[i, j]:.0f}%"
        ax.text(j, i, label, ha="center", va="center", fontsize=7,
                color="black" if np.isnan(settle[i, j]) or settle[i, j] < 1.5 else "white")
ax.set_xticks(range(len(kd_values)), kd_values)
ax.set_yticks(range(len(kp_values)), kp_values)
ax.set_xlabel("kd")
ax.set_ylabel("kp (ki = kp)")
fig.colorbar(image, label="settling time (s)")
fig.tight_layout()
fig.savefig("gain_grid.png", dpi=200)
print("Saved: gain_grid.png")
