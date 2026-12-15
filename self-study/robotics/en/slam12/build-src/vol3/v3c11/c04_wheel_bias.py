# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c04_wheel_bias.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 4, run it yourself: which spoils the map more, wheel bias or wheel noise?
import numpy as np

import drive_data
from pose_tools import chain_poses, wrap_angle


def measure_errors() -> tuple[float, float, float]:
    true_poses, wheel_increments, _ = drive_data.drive_log()
    wheel_poses = chain_poses(true_poses[0], wheel_increments)
    pos_err = np.linalg.norm(wheel_poses[:, :2] - true_poses[:, :2], axis=1)
    heading_err = np.rad2deg(np.abs(wrap_angle(wheel_poses[:, 2] - true_poses[:, 2])))
    return pos_err[84], heading_err[84], pos_err.max()


print(f"{'bias':>6} | {'noise scale':>11} | {'pos error at step 84':>20} | {'heading':>9} | {'max pos error':>13}")
saved_noise = drive_data.WHEEL_NOISE
for bias, scale in [(0.004, 1), (0.0, 1), (0.008, 1), (0.0, 2), (0.0, 4)]:   # the first row is the book's setting
    drive_data.WHEEL_BIAS = bias                                       # swap in the value without editing the module file
    drive_data.WHEEL_NOISE = (saved_noise[0] * scale, saved_noise[1] * scale)
    pos, heading, peak = measure_errors()
    print(f"{bias:>6} |     {scale:>6}x |           {pos:8.3f} m | {heading:5.1f} deg | {peak:11.3f} m")
drive_data.WHEEL_BIAS = 0.004                                          # restore the original values
drive_data.WHEEL_NOISE = saved_noise
