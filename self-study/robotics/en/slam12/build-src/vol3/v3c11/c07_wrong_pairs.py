# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c07_wrong_pairs.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 7, run it yourself: does the answer collapse when only a few pairs are wrong? How many iterations does ICP need as two scans get farther apart?
import numpy as np

from drive_data import drive_log
from icp_tools import best_fit_transform, icp
from pose_tools import matrix_pose, pose_matrix, relative_pose, transform_points, wrap_angle

print("1) By the share of wrong pairs among 50 points (true transform x 0.4 m, y -0.2 m, 25 deg)")
rng = np.random.default_rng(0)
target = rng.uniform(-3, 3, size=(50, 2))                               # the same scene as b07_best_fit.py
source = transform_points(np.linalg.inv(pose_matrix([0.4, -0.2, np.deg2rad(25)])), target)
source = source + rng.normal(0, 0.02, source.shape)
for n_wrong in [0, 5, 15, 50]:
    idx = np.arange(50)
    idx[:n_wrong] = np.random.default_rng(1).permutation(idx[:n_wrong])   # shuffle only the first few pairs
    x, y, angle = matrix_pose(best_fit_transform(source, target[idx]))
    print(f"  {n_wrong:2d} wrong pairs: x {x:6.3f} m, y {y:6.3f} m, angle {np.rad2deg(angle):6.2f} deg")

print("\n2) Starting from 'did not move' and matching to scan 0 (pair_limit 0.5 m)")
true_poses, _, scans = drive_log()
for k in [1, 2, 3, 4]:
    truth = relative_pose(true_poses[0], true_poses[k])
    T, history = icp(scans[k], scans[0])
    diff = matrix_pose(T) - truth
    print(f"  {truth[0]:.2f} m apart: {len(history):2d} iterations, position error {np.hypot(*diff[:2]):.3f} m, "
          f"angle error {np.rad2deg(abs(wrap_angle(diff[2]))):.2f} deg, final mean distance {history[-1]:.3f} m")
