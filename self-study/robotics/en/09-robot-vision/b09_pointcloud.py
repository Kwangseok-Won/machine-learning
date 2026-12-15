# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b09_pointcloud.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from vision_scene import HEAD_FOVY, T_world_camera, capture, make_K, scene_xml

plt.rcParams["axes.unicode_minus"] = False


def point_cloud(depth: np.ndarray, K: np.ndarray) -> np.ndarray:  # noqa: N803
    """Back-project every pixel of a depth image at once. Returns (height, width, 3) camera optical coordinates."""
    v, u = np.indices(depth.shape)
    X = (u - K[0, 2]) / K[0, 0] * depth  # noqa: N806
    Y = (v - K[1, 2]) / K[1, 1] * depth  # noqa: N806
    return np.stack([X, Y, depth], axis=-1)


model = mujoco.MjModel.from_xml_string(scene_xml())
data = mujoco.MjData(model)
color, depth = capture(model, data, "head")
points_camera = point_cloud(depth, make_K(HEAD_FOVY))
T = T_world_camera(data, "head")
points_world = points_camera.reshape(-1, 3) @ T[:3, :3].T + T[:3, 3]      # apply T to every point at once
colors = color.reshape(-1, 3) / 255
near = depth.ravel() < 3                                       # leave out the sky (where there is nothing)
print("Number of points:", near.sum())

on_table = near & (np.abs(points_world[:, 0] - 0.55) < 0.3) & (np.abs(points_world[:, 1]) < 0.4)
heights = points_world[on_table, 2]
print(f"Heights of the points in the table area: median {np.median(heights):.4f}m, highest point {heights.max():.3f}m")

in_box = near & np.all((points_world > [0.1, -0.5, 0.6]) & (points_world < [1.0, 0.5, 0.95]), axis=1)
picked = np.flatnonzero(in_box)[::5]                             # only one in five, so the figure stays light
fig = plt.figure(figsize=(6, 4.5))
ax = fig.add_subplot(projection="3d")
ax.scatter(*points_world[picked].T, c=colors[picked], s=0.5)
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_zlabel("z (m)")
ax.set_box_aspect((0.9, 1.0, 0.35))
ax.view_init(elev=30, azim=-150)
fig.tight_layout()
fig.savefig("pointcloud.png", dpi=200)
print("Saved: pointcloud.png")
