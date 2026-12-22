"""ICP from a bad first guess: is a wrong answer a false valley, or did the class's limit of 60 iterations end the run?

usage: python icp_limit.py        (from a scratch copy of v3c11, or through run_with.py)

The two tables of b10_icp_init.py with more rows, once with max_iter=60 (the default of icp_tools.icp) and once with 1000.
"""

import numpy as np
from drive_data import drive_log
from icp_tools import icp
from pose_tools import matrix_pose, pose_matrix, relative_pose, wrap_angle

true_poses, _, scans = drive_log()


def row(label: str, scan: int, guess) -> None:
    truth = relative_pose(true_poses[0], true_poses[scan])
    cells = []
    for limit in (60, 1000):
        transform, history = icp(scans[scan], scans[0], guess, max_iter=limit)
        dx, dy, angle = matrix_pose(transform) - truth
        cells.append(f"{len(history):4d} iterations, {np.hypot(dx, dy):.3f} m, {np.rad2deg(abs(wrap_angle(angle))):5.2f} deg")
    print(f"  {label}: {cells[0]} | {cells[1]}")


print("max_iter 60 | max_iter 1000 (position error, angle error)")
print("1) From 'did not move', scans farther and farther from scan 0")
for scan in range(1, 11):
    row(f"{0.25 * scan:.2f} m", scan, None)
print("2) Scan 2 (0.50 m away) with a guess that is right except for the heading")
truth = relative_pose(true_poses[0], true_poses[2])
for degrees in (0, 15, 30, 45, 50, 55, 60, 61, 62, 63, 64, 65, 70, 75, 80, 85, 90):
    row(f"{degrees:2d} deg off", 2, pose_matrix(truth + np.array([0, 0, np.deg2rad(degrees)])))
