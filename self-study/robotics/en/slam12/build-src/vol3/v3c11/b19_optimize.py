# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b19_optimize.py
import numpy as np

from drive_data import drive_log
from pose_graph import optimize_graph
from pose_tools import relative_pose, wrap_angle
from slam_lab import find_loops, scan_matching_odometry

true_poses, wheel_increments, scans = drive_log(n_rays=90)   # a cheap lidar at 4-degree spacing
icp_poses, odom_edges = scan_matching_odometry(scans, wheel_increments, true_poses[0])
loop_edges = find_loops(icp_poses, scans)
print("Pose 84 by scan matching odometry (relative to pose 0):", np.round(relative_pose(icp_poses[0], icp_poses[84]), 3) + 0.0)
print("There are", len(odom_edges), "odometry edges and", len(loop_edges), "loop edges")
for old, now, measured in loop_edges:
    truth = relative_pose(true_poses[old], true_poses[now])
    print(f"  pose {now} -> pose {old}: ICP {np.round(measured[:2], 2) + 0.0}, truth {np.round(truth[:2], 2) + 0.0}")
optimized_poses = optimize_graph(icp_poses, odom_edges + loop_edges)

# One wrong loop on purpose: insist that place 42, across the island, is place 0
false_edge = (0, 42, np.zeros(3))
broken_poses = optimize_graph(icp_poses, odom_edges + loop_edges + [false_edge])


def report(name: str, poses: np.ndarray) -> None:
    pos_err = np.linalg.norm(poses[:, :2] - true_poses[:, :2], axis=1)
    heading_err = np.rad2deg(np.abs(wrap_angle(poses[:, 2] - true_poses[:, 2])))
    print(f"{name:22s}: mean position error {pos_err.mean():.3f} m, largest {pos_err.max():.3f} m, largest heading error {heading_err.max():.2f} deg")


report("scan matching odometry", icp_poses)
report("after loop closure", optimized_poses)
report("with a false loop", broken_poses)
