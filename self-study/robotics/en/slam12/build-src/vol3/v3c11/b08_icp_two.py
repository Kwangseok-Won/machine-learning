# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b08_icp_two.py
import matplotlib.pyplot as plt
import numpy as np

from drive_data import drive_log
from icp_tools import icp
from pose_tools import matrix_pose, relative_pose, transform_points

plt.rcParams["axes.unicode_minus"] = False

true_poses, wheel_increments, scans = drive_log()
target, source = scans[0], scans[3]                    # the 'previous' and the 'current' scan, 0.75 m apart
print("True relative pose:", np.round(relative_pose(true_poses[0], true_poses[3]), 3) + 0.0)

T, history = icp(source, target)                       # first guess: the robot did not move (identity matrix)
for k in [0, 5, 10, 15, 20, len(history) - 1]:
    print(f"Iteration {k + 1:2d}: mean distance between pairs {history[k]:.4f} m")
x, y, angle = matrix_pose(T)
print(f"ICP found: x {x:.3f} m, y {y:.3f} m, angle {np.rad2deg(angle):.2f} deg")

fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1, 1, 0.8]})
for ax, points, title in [(axes[0], source, "Before matching"), (axes[1], transform_points(T, source), f"After {len(history)} ICP iterations")]:
    ax.scatter(target[:, 0], target[:, 1], s=5, color="tab:blue", label="previous scan (target)")
    ax.scatter(points[:, 0], points[:, 1], s=5, color="tab:red", label="current scan")
    ax.set_title(title)
    ax.set_aspect("equal")
axes[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2, fontsize=8)
axes[2].plot(range(1, len(history) + 1), history, "o-", ms=3)
axes[2].set_xlabel("iteration")
axes[2].set_ylabel("mean distance between pairs (m)")
fig.tight_layout()
fig.savefig("icp.png", dpi=200)
print("Saved: icp.png")
