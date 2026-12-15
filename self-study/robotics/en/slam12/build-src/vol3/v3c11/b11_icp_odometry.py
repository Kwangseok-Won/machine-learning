# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b11_icp_odometry.py
import matplotlib.pyplot as plt
import numpy as np

from drive_data import drive_log
from icp_tools import icp
from plot_tools import draw_room
from pose_tools import compose_pose, matrix_pose, pose_matrix
from room_scene import make_room

true_poses, wheel_increments, scans = drive_log()
wheel_poses = [true_poses[0]]
icp_poses = [true_poses[0]]
for k, increment in enumerate(wheel_increments):
    wheel_poses.append(compose_pose(wheel_poses[-1], increment))
    # Give the increment the wheels measured as the first guess, and correct it by matching the scans
    T_prev_curr, _ = icp(scans[k + 1], scans[k], pose_matrix(increment))
    icp_poses.append(compose_pose(icp_poses[-1], matrix_pose(T_prev_curr)))
wheel_poses, icp_poses = np.array(wheel_poses), np.array(icp_poses)

for name, poses in [("wheel odometry", wheel_poses), ("scan matching odometry", icp_poses)]:
    error = np.linalg.norm(poses[:, :2] - true_poses[:, :2], axis=1)
    print(f"{name:22s}: end position error {error[-1]:.3f} m, largest {error.max():.3f} m (step {error.argmax()})")

fig, ax = plt.subplots(figsize=(6, 4.8))
draw_room(ax, make_room()[0])
ax.plot(true_poses[:, 0], true_poses[:, 1], "k-", label="true path")
ax.plot(wheel_poses[:, 0], wheel_poses[:, 1], "--", color="tab:orange", label="wheel odometry")
ax.plot(icp_poses[:, 0], icp_poses[:, 1], "-", color="tab:blue", label="scan matching odometry")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.legend(loc="upper right", fontsize=9)
fig.tight_layout()
fig.savefig("icp_traj.png", dpi=200)
print("Saved: icp_traj.png")
