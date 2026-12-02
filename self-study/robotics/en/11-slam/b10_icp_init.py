# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b10_icp_init.py
import numpy as np

from drive_data import drive_log
from icp_tools import icp
from pose_tools import matrix_pose, pose_matrix, relative_pose, wrap_angle

true_poses, wheel_increments, scans = drive_log()


def pose_error(T: np.ndarray, truth: np.ndarray) -> tuple[float, float]:
    diff = matrix_pose(T) - truth
    return float(np.hypot(diff[0], diff[1])), float(np.rad2deg(abs(wrap_angle(diff[2]))))


print("[First guess 'did not move', as the two scans get farther apart]")
for k in [1, 2, 4, 6, 8]:
    truth = relative_pose(true_poses[0], true_poses[k])
    pos, ang = pose_error(icp(scans[k], scans[0])[0], truth)
    print(f"  {truth[0]:.2f} m apart: position error {pos:.3f} m, angle error {ang:5.2f} deg")

print("[The two scans are 0.5 m apart, and only the heading of the first guess is wrong]")
truth = relative_pose(true_poses[0], true_poses[2])
for wrong_deg in [0, 15, 30, 45, 60, 90]:
    guess = pose_matrix(truth + [0, 0, np.deg2rad(wrong_deg)])
    pos, ang = pose_error(icp(scans[2], scans[0], guess)[0], truth)
    print(f"  guess with the heading {wrong_deg:2d} deg off: position error {pos:.3f} m, angle error {ang:5.2f} deg")
