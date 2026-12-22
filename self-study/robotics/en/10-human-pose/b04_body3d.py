# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b04_body3d.py
import matplotlib.pyplot as plt
import numpy as np

from human_model import keypoints_3d
from skeleton_tools import BONES, INDEX, bone_color

plt.rcParams["axes.unicode_minus"] = False

deg = np.deg2rad
poses = {"at attention": keypoints_3d(),
         "waving": keypoints_3d(right_arm=[deg(120), 0, deg(-90), deg(60)], left_arm=[deg(10), 0, 0, deg(20)])}
fig = plt.figure(figsize=(7, 4.2))
for k, (title, points) in enumerate(poses.items()):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d")
    for a, b in BONES:
        line = points[[INDEX[a], INDEX[b]]]
        ax.plot(line[:, 0], line[:, 1], line[:, 2], color=bone_color(a, b), linewidth=2.5)
    ax.scatter(points[:, 0], points[:, 1], points[:, 2], color="black", s=8)
    # Remove the floor ticks and keep only the height (m)
    ax.set(title=title, xlim=(-0.5, 0.5), ylim=(-0.5, 0.5), zlim=(0, 1.9), xticks=[], yticks=[])
    ax.set_box_aspect((1, 1, 1.9))
    ax.view_init(elev=12, azim=30)
fig.tight_layout()
fig.savefig("body3d.png", dpi=200)
print("Saved: body3d.png")
print("Waving, right wrist (m):", np.round(poses["waving"][INDEX["right_wrist"]], 3) + 0.0)
