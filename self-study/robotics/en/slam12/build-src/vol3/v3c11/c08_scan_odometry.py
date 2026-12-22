# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c08_scan_odometry.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 8, run it yourself: with the wheels as the first guess, do far scans match too? What happens to scan-matching odometry with a cheaper lidar?
import numpy as np

from drive_data import drive_log
from icp_tools import icp
from pose_tools import chain_poses, compose_pose, matrix_pose, pose_matrix, relative_pose, wrap_angle


def pose_error(T: np.ndarray, truth: np.ndarray) -> tuple[float, float]:
    diff = matrix_pose(T) - truth
    return float(np.hypot(diff[0], diff[1])), float(np.rad2deg(abs(wrap_angle(diff[2]))))


true_poses, wheel_increments, scans = drive_log()
print("1) Matching scans 6 and 8 to scan 0, by first guess")
for k in [6, 8]:
    truth = relative_pose(true_poses[0], true_poses[k])
    pos_zero, ang_zero = pose_error(icp(scans[k], scans[0])[0], truth)       # as in b10_icp_init.py
    wheel_guess = chain_poses(np.zeros(3), wheel_increments[:k])[-1]       # chain k wheel increments from pose 0
    pos_wheel, ang_wheel = pose_error(icp(scans[k], scans[0], pose_matrix(wheel_guess))[0], truth)
    print(f"  {truth[0]:.2f} m: 'did not move' {pos_zero:.3f} m, {ang_zero:.2f} deg -> wheel guess {pos_wheel:.3f} m, {ang_wheel:.2f} deg")

print("\n2) Scan-matching odometry by the number of rays (the same method as b11_icp_odometry.py)")
for n_rays in [180, 90, 45]:                                            # 180 is the book's value
    true_poses, wheel_increments, scans = drive_log(n_rays=n_rays)
    poses = [true_poses[0]]
    for k, increment in enumerate(wheel_increments):
        T_prev_curr, _ = icp(scans[k + 1], scans[k], pose_matrix(increment))
        poses.append(compose_pose(poses[-1], matrix_pose(T_prev_curr)))
    pos_err = np.linalg.norm(np.array(poses)[:, :2] - true_poses[:, :2], axis=1)
    print(f"  {n_rays:3d} rays: final position error {pos_err[-1]:.3f} m, largest {pos_err.max():.3f} m (step {pos_err.argmax()})")
