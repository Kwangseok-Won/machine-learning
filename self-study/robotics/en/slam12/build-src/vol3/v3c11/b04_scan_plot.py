# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b04_scan_plot.py
import matplotlib.pyplot as plt
import numpy as np

from plot_tools import draw_room
from pose_tools import pose_matrix, transform_points
from room_scene import lidar_scan, make_room, scan_points

model, data = make_room()
rng = np.random.default_rng(0)
pose = np.array([7.6, 6.0, np.deg2rad(150)])     # a robot at the upper right, looking to the upper left (150 degrees)
points_robot = scan_points(lidar_scan(model, data, pose, rng, 0.02))
T_room_robot = pose_matrix(pose)
points_room = transform_points(T_room_robot, points_robot)          # the inner names (robot) meet
print("First point in the robot frame:", np.round(points_robot[0], 3), "-> in the room frame:", np.round(points_room[0], 3))

fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(10, 4.6))
ax_left.scatter(points_robot[:, 0], points_robot[:, 1], s=4, color="tab:red")
ax_left.arrow(0, 0, 0.6, 0, width=0.06, color="tab:green")      # the robot's front (+x)
ax_left.set_title("Robot frame (robot at the origin, front is +x)")
ax_left.set_aspect("equal")
ax_left.grid(alpha=0.3)
draw_room(ax_right, model)
ax_right.scatter(points_room[:, 0], points_room[:, 1], s=4, color="tab:red")
ax_right.arrow(pose[0], pose[1], 0.6 * np.cos(pose[2]), 0.6 * np.sin(pose[2]), width=0.06, color="tab:green")
ax_right.set_title("Room frame (gray: the real room)")
for ax in (ax_left, ax_right):
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
fig.tight_layout()
fig.savefig("scan.png", dpi=200)
print("Saved: scan.png")
