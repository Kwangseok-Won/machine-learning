# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b20_slam_maps.py
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import distance_transform_edt

from drive_data import drive_log
from grid_tools import RESOLUTION, build_map
from pose_graph import optimize_graph
from pose_tools import chain_poses
from slam_lab import find_loops, scan_matching_odometry

plt.rcParams["axes.unicode_minus"] = False

true_poses, wheel_increments, scans = drive_log(n_rays=90)
wheel_poses = chain_poses(true_poses[0], wheel_increments)
icp_poses, odom_edges = scan_matching_odometry(scans, wheel_increments, true_poses[0])
optimized_poses = optimize_graph(icp_poses, odom_edges + find_loops(icp_poses, scans))


true_occupied = build_map(true_poses, scans).probability() > 0.65
fig, axes = plt.subplots(1, 3, figsize=(13, 3.9))
for ax, poses, title in [(axes[0], wheel_poses, "Wheel odometry"),
                         (axes[1], icp_poses, "Scan matching (before loop closure)"),
                         (axes[2], optimized_poses, "After loop closure")]:
    grid = build_map(poses, scans)
    prob = grid.probability()
    ax.imshow(prob.T, origin="lower", extent=grid.extent(), cmap="gray_r", vmin=0, vmax=1)
    ax.plot(true_poses[:, 0], true_poses[:, 1], "-", color="tab:green", lw=1)
    ax.plot(poses[:, 0], poses[:, 1], "-", color="tab:red", lw=1)
    ax.set_title(title)
    ax.set_xticks([])
    ax.set_yticks([])
    # For every wall cell of the true map: is the nearest wall cell of this map within 10 cm?
    dist_to_wall = distance_transform_edt(~(prob > 0.65)) * RESOLUTION
    hit_rate = (dist_to_wall[true_occupied] <= 0.1).mean()
    print(f"{title:35s}: {hit_rate:.1%} of the true map's wall cells were drawn within 10 cm")
fig.tight_layout()
fig.savefig("slam_maps.png", dpi=200)
print("Saved: slam_maps.png")
