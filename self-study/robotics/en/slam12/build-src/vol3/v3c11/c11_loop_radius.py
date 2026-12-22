# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c11_loop_radius.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 11, run it yourself: what happens to the loop edges and the error when LOOP_RADIUS changes? Where does a false loop do the most harm?
import numpy as np

import slam_lab
from drive_data import drive_log
from pose_graph import optimize_graph

true_poses, wheel_increments, scans = drive_log(n_rays=90)               # the same cheap lidar as b19_optimize.py
icp_poses, odom_edges = slam_lab.scan_matching_odometry(scans, wheel_increments, true_poses[0])


def position_errors(poses: np.ndarray) -> np.ndarray:
    return np.linalg.norm(poses[:, :2] - true_poses[:, :2], axis=1)


print("1) Changing LOOP_RADIUS (swap in the value without editing the module file)")
for radius in [0.5, 1.0, 1.5]:                                           # 1.0 is the value in slam_lab.py
    slam_lab.LOOP_RADIUS = radius
    loop_edges = slam_lab.find_loops(icp_poses, scans)
    pos_err = position_errors(optimize_graph(icp_poses, odom_edges + loop_edges))
    pairs = ", ".join(f"{now}->{old}" for old, now, _ in loop_edges)
    print(f"  radius {radius} m: {len(loop_edges)} loop edges ({pairs}), mean position error {pos_err.mean():.3f} m, largest {pos_err.max():.3f} m")
slam_lab.LOOP_RADIUS = 1.0                                               # restore the original value

print("\n2) A false loop that insists on the place of pose 0, hung on different poses")
loop_edges = slam_lab.find_loops(icp_poses, scans)
for idx in [10, 21, 42, 63]:                                             # 42 is as in b19 (across the island)
    distance = np.linalg.norm(true_poses[idx, :2] - true_poses[0, :2])
    pos_err = position_errors(optimize_graph(icp_poses, odom_edges + loop_edges + [(0, idx, np.zeros(3))]))
    print(f"  pose {idx:2d} (from pose 0 really {distance:.2f} m away): mean position error {pos_err.mean():.3f} m, largest {pos_err.max():.3f} m")
