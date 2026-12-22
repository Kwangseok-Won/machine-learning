# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b05_odom_map.py
import matplotlib.pyplot as plt
import numpy as np

from drive_data import drive_log
from plot_tools import draw_room
from pose_tools import chain_poses, pose_matrix, transform_points, wrap_angle
from room_scene import make_room

true_poses, wheel_increments, scans = drive_log()
print("Poses:", len(true_poses), "/ first wheel increment (forward, left, turn):", np.round(wheel_increments[0], 4))
wheel_poses = chain_poses(true_poses[0], wheel_increments)     # chain the measured increments one after another (dead reckoning)

pos_err = np.linalg.norm(wheel_poses[:, :2] - true_poses[:, :2], axis=1)
heading_err = np.rad2deg(np.abs(wrap_angle(wheel_poses[:, 2] - true_poses[:, 2])))
for k in [21, 42, 63, 84]:
    print(f"After {k:2d} steps: position error {pos_err[k]:.3f} m, heading error {heading_err[k]:.1f} deg")

model = make_room()[0]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
for ax, poses, title in [(axes[0], true_poses, "Point map stacked with the true poses"),
                         (axes[1], wheel_poses, "Point map stacked with wheel odometry")]:
    draw_room(ax, model, color="0.88")
    # Move each scan into the room frame with 'the pose of its own moment' and overlay them all in one picture
    point_map = np.vstack([transform_points(pose_matrix(pose), scan) for pose, scan in zip(poses, scans)])
    ax.scatter(point_map[:, 0], point_map[:, 1], s=0.3, color="tab:red")
    ax.plot(poses[:, 0], poses[:, 1], "-", color="tab:blue", lw=1)
    ax.set_title(title)
    ax.set_xlim(-1.5, 11)
    ax.set_ylim(-1.5, 9.5)
fig.tight_layout()
fig.savefig("odom_map.png", dpi=200)
print("Saved: odom_map.png")
