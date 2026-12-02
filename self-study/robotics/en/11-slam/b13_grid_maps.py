# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b13_grid_maps.py
import matplotlib.pyplot as plt

from drive_data import drive_log
from grid_tools import build_map
from pose_tools import chain_poses

plt.rcParams["axes.unicode_minus"] = False

true_poses, wheel_increments, scans = drive_log()
wheel_poses = chain_poses(true_poses[0], wheel_increments)

fig, axes = plt.subplots(1, 3, figsize=(13, 3.9))
for ax, poses, count, title in [(axes[0], true_poses, 1, "1 scan"),
                                (axes[1], true_poses, 85, "True poses, 85 scans (mapping)"),
                                (axes[2], wheel_poses, 85, "Wheel odometry, 85 scans")]:
    grid = build_map(poses[:count], scans[:count])
    prob = grid.probability()
    ax.imshow(prob.T, origin="lower", extent=grid.extent(), cmap="gray_r", vmin=0, vmax=1)
    ax.set_title(title)
    ax.set_xticks([])
    ax.set_yticks([])
    print(f"{title:30s}: occupied side {(prob > 0.5).sum():5d}, free side {(prob < 0.5).sum():5d}, "
          f"unknown {(prob == 0.5).sum():5d} (of {prob.size} cells)")
fig.tight_layout()
fig.savefig("grid_maps.png", dpi=200)
print("Saved: grid_maps.png")
