"""Two side computations that the chapter-11 notes cite in the part on the SLAM supplement class (periods 4 and 7).

usage: python probes.py <scratch copy of R/en/slam12/build-src/vol3/v3c11>

The folder is a scratch copy, because the class code is never run in place. Needs numpy, scipy and mujoco.
1) Period 7 (c07_wrong_pairs.py): the 50 pairs of its first table, all shuffled with seeds 0 to 199. How often does a
   full shuffle give an angle near the true 25 degrees?
2) Period 4 (c04_wheel_bias.py): the heading error at step 84 without bias and with the wheel noise scaled 1, 2 and
   4 times, printed without rounding to one decimal.
"""

import sys

import numpy as np

sys.path.insert(0, sys.argv[1])

import drive_data
from icp_tools import best_fit_transform
from pose_tools import (
    chain_poses,
    matrix_pose,
    pose_matrix,
    transform_points,
    wrap_angle,
)

TRUE_ANGLE = 25.0


def shuffled_pairs() -> None:
    rng = np.random.default_rng(0)
    target = rng.uniform(-3, 3, size=(50, 2))                               # the scene of c07_wrong_pairs.py
    source = transform_points(np.linalg.inv(pose_matrix([0.4, -0.2, np.deg2rad(TRUE_ANGLE)])), target)
    source = source + rng.normal(0, 0.02, source.shape)
    angles = []
    for seed in range(200):
        idx = np.random.default_rng(seed).permutation(50)
        angles.append(np.rad2deg(matrix_pose(best_fit_transform(source, target[idx]))[2]))
    angles = np.array(angles)
    near = int((np.abs(angles - TRUE_ANGLE) <= 10).sum())
    print("1) c07: all 50 pairs shuffled, seeds 0 to 199")
    print(f"  angle from {angles.min():.1f} to {angles.max():.1f} deg")
    print(f"  within 10 deg of {TRUE_ANGLE:.0f} deg: {near} of {len(angles)} ({near / len(angles):.1%})")
    print(f"  seed 0: {angles[0]:.2f} deg, seed 1 (the seed of c07): {angles[1]:.2f} deg")


def noise_scales() -> None:
    print("2) c04: heading error at step 84, bias 0, wheel noise scaled")
    saved_bias, saved_noise = drive_data.WHEEL_BIAS, drive_data.WHEEL_NOISE
    drive_data.WHEEL_BIAS = 0.0
    for scale in (1, 2, 4):
        drive_data.WHEEL_NOISE = (saved_noise[0] * scale, saved_noise[1] * scale)
        true_poses, wheel_increments, _ = drive_data.drive_log()
        wheel_poses = chain_poses(true_poses[0], wheel_increments)
        heading = np.rad2deg(np.abs(wrap_angle(wheel_poses[84, 2] - true_poses[84, 2])))
        position = np.linalg.norm(wheel_poses[84, :2] - true_poses[84, :2])
        print(f"  noise x{scale}: heading {heading:.3f} deg, position {position:.3f} m")
    drive_data.WHEEL_BIAS, drive_data.WHEEL_NOISE = saved_bias, saved_noise


if __name__ == "__main__":
    shuffled_pairs()
    noise_scales()
