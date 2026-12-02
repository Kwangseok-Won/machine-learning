# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b20_ekf_run.py
import matplotlib.pyplot as plt
import numpy as np

from ekf_tools import errors, run_ekf
from wheel_robot import move
from wheel_scene import LANDMARKS, drive

plt.rcParams["axes.unicode_minus"] = False

log = drive(100.0, np.random.default_rng(0))
true_path = log["true"]
state, odo_path = np.zeros(3), []
for distance, turn in log["odometry"]:
    state = move(state, distance, turn)
    odo_path.append(state)
odo_path = np.array(odo_path)
ekf_path, _ = run_ekf(log)

print("               | pos mean | pos max  | pos end  | heading mean | heading max")
for label, path in [("odometry only", odo_path), ("EKF", ekf_path)]:
    pos_err, heading_err = errors(path, true_path)
    heading_err_deg = np.rad2deg(np.abs(heading_err))
    print(f" {label:13s} | {pos_err.mean():.3f} m  | {pos_err.max():.3f} m  | {pos_err[-1]:.3f} m  | "
          f"   {heading_err_deg.mean():5.2f} deg |    {heading_err_deg.max():5.2f} deg")

fig, ax = plt.subplots(figsize=(6, 6))
ice = plt.Rectangle((1.2 - 0.35, 1.2 - 0.6), 0.7, 1.2, color="lightblue", label="ice patch")
ax.add_patch(ice)
ax.plot(true_path[:, 0], true_path[:, 1], color="black", lw=2.5, label="true path")
ax.plot(odo_path[:, 0], odo_path[:, 1], color="tab:orange", lw=1.2, label="odometry only")
ax.plot(ekf_path[:, 0], ekf_path[:, 1], color="tab:red", lw=1.2, ls="--", label="EKF")
ax.plot(LANDMARKS[:, 0], LANDMARKS[:, 1], "g^", ms=12, label="landmarks")
ax.plot(0, 0, "ko", ms=6)
ax.set_aspect("equal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.legend(fontsize=8, loc="center right")
fig.tight_layout()
fig.savefig("ekf_paths.png", dpi=200)
print("Saved: ekf_paths.png")
