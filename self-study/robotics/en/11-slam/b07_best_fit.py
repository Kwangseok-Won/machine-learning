# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b07_best_fit.py
import numpy as np

from icp_tools import best_fit_transform
from pose_tools import matrix_pose, pose_matrix, transform_points

rng = np.random.default_rng(0)
target = rng.uniform(-3, 3, size=(50, 2))                # 50 points scattered at random
T_target_source = pose_matrix([0.4, -0.2, np.deg2rad(25)])     # true transform: 0.4 m, -0.2 m, 25 degrees
source = transform_points(np.linalg.inv(T_target_source), target)   # the same points written again in the source frame
source = source + rng.normal(0, 0.02, source.shape)      # noise from measuring

# When the pairs are known (the same index is the same point), the answer comes out in one step
T = best_fit_transform(source, target)
x, y, angle = matrix_pose(T)
print(f"Found transform : x {x:.3f} m, y {y:.3f} m, angle {np.rad2deg(angle):.2f} deg")
print("Mean distance after overlaying:", round(float(np.linalg.norm(transform_points(T, source) - target, axis=1).mean()), 4), "m")

# What if the pairs are shuffled? The same calculation gives a wrong answer
shuffled = rng.permutation(50)
x, y, angle = matrix_pose(best_fit_transform(source, target[shuffled]))
print(f"With wrong pairs: x {x:.3f} m, y {y:.3f} m, angle {np.rad2deg(angle):.2f} deg")
