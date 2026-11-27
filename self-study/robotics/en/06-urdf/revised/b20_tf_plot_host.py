# English rewrite of the course repository file src/06-urdf/개정/b20_tf_plot_host.py (instructor revision, commit cf9b115; not in the textbook repository)
"""[Revised] Windows version: picks the Korean font by operating system. The rest is the same as the original.

In this English rewrite the figure has no Korean text, so the font lines (import platform and font.family) are
dropped, and the code below is the same as ../b20_tf_plot_host.py."""

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

names = ["base_link"] + [f"link{i}" for i in range(1, 7)] + ["tip"]
matrices = np.load("arm6_tf.npy")                     # T_base_frame, received from tf2 in the container

fig = plt.figure(figsize=(9, 4.6))
grid = fig.add_gridspec(1, 2, width_ratios=[1, 1.6])
# Left: the tf tree. An arrow from parent to child, with the joint name and type beside it
tree_ax = fig.add_subplot(grid[0])
for i, name in enumerate(names):
    tree_ax.text(0, -i, name, ha="center", va="center", fontsize=10,
                 bbox=dict(boxstyle="round", fc="lightyellow" if name != "tip" else "lavender"))
    if i > 0:
        tree_ax.annotate("", xy=(0, -i + 0.3), xytext=(0, -i + 0.7), arrowprops=dict(arrowstyle="->"))
        label = "tip_joint (fixed -> /tf_static)" if name == "tip" else f"joint{i} (revolute -> /tf)"
        tree_ax.text(0.12, -i + 0.5, label, va="center", fontsize=8, color="dimgray")
tree_ax.set_xlim(-0.4, 1.3)
tree_ax.set_ylim(-len(names) + 0.4, 0.6)
tree_ax.axis("off")
tree_ax.set_title("tf tree: one parent per frame", fontsize=10)

# Right: the origin and axes of each frame (x red, y green, z blue)
ax = fig.add_subplot(grid[1], projection="3d")
origins = matrices[:, :3, 3]
ax.plot(*origins.T, "-", color="silver", linewidth=4)
for name, T in zip(names, matrices):
    for col, color in zip(range(3), ["tab:red", "tab:green", "tab:blue"]):
        ax.plot(*zip(T[:3, 3], T[:3, 3] + 0.06 * T[:3, col]), color=color, linewidth=1.5)
for name in ["base_link", "link3", "tip"]:
    ax.text(*(matrices[names.index(name)][:3, 3] + [0.02, 0.02, 0.03]), name, fontsize=8)
ax.set_xlim(-0.1, 0.5)
ax.set_ylim(-0.1, 0.5)
ax.set_zlim(0, 0.6)
ax.set_box_aspect((1, 1, 1))
ax.set_xticks([0, 0.2, 0.4])
ax.set_yticks([0, 0.2, 0.4])
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_zlabel("z (m)")
ax.view_init(elev=20, azim=-60)
ax.set_title("Frames received from tf2, (30, 45, 60, 0, 45, 0) deg", fontsize=10)
fig.tight_layout()
fig.savefig("tf_tree.png", dpi=200)
print("Saved: tf_tree.png")
