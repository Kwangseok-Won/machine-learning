# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c03_square_loop.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 3, run it yourself: move robot-frame points into the room frame, then compose and subtract poses
import numpy as np

from pose_tools import chain_poses, pose_matrix, relative_pose, transform_points

print("1) A robot at (7.6, 6.0) facing 150 deg: the point 4 m in front of it")
point = np.array([[4.003, 0.0]])                                        # the first point of b04_scan_plot.py
for wrong_deg in [0, 1, 5]:
    T_room_robot = pose_matrix([7.6, 6.0, np.deg2rad(150 + wrong_deg)])
    print(f"  heading {wrong_deg} deg off: room frame {np.round(transform_points(T_room_robot, point)[0], 3)}")

print("\n2) Go 1 m and turn left 90 deg, four times (one lap of a square)")
increment = [1.0, 0.0, np.deg2rad(90)]
poses = chain_poses([0.0, 0.0, 0.0], [increment] * 4)
for k, pose in enumerate(np.round(poses, 6) + 0.0):         # so that -0.000 is not printed
    print(f"  pose {k}: x {pose[0]:6.3f}, y {pose[1]:6.3f}, heading {np.rad2deg(pose[2]):7.1f} deg")

print("\n3) If every step counts 1 deg more turn (91 deg)")
poses = chain_poses([0.0, 0.0, 0.0], [[1.0, 0.0, np.deg2rad(91)]] * 4)
print(f"  pose 4: x {poses[4][0]:.3f}, y {poses[4][1]:.3f}, heading {np.rad2deg(poses[4][2]):.1f} deg")

print("\n4) Relative pose: from (1, 1, 0 deg), looking at (2, 2, 90 deg)")
print("  ", np.round(relative_pose([1, 1, 0], [2, 2, np.deg2rad(90)]), 3))
