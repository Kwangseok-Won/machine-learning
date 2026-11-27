# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b08_arm_plot.py
import matplotlib.pyplot as plt
import numpy as np

from arm_tools import forward_kinematics

plt.rcParams["axes.unicode_minus"] = False

fig = plt.figure(figsize=(9, 4.4))
for index, q_deg in enumerate([[0, 0, 0, 0, 0, 0], [30, 45, 60, 0, 45, 0]]):
    ax = fig.add_subplot(1, 2, index + 1, projection="3d")
    frames = forward_kinematics(np.deg2rad(q_deg))
    points = np.array([[0, 0, 0]] + [T[:3, 3] for T in frames])     # base -> joints -> tip
    ax.plot(*points.T, "o-", color="dimgray", linewidth=3, markersize=4)
    for T in [np.eye(4), frames[-1]]:                              # base and tip frames
        for col, color in zip(range(3), ["tab:red", "tab:green", "tab:blue"]):
            ax.plot(*zip(T[:3, 3], T[:3, 3] + 0.12 * T[:3, col]), color=color, linewidth=2)
    ax.set_title(f"joint angles (deg): {q_deg}", fontsize=10)
    ax.set_xlim(-0.3, 0.6)
    ax.set_ylim(-0.3, 0.6)
    ax.set_zlim(0, 0.9)
    ax.set_box_aspect((1, 1, 1))
    ax.set_xticks([-0.2, 0.2, 0.6])
    ax.set_yticks([-0.2, 0.2, 0.6])
    ax.set_zticks([0, 0.3, 0.6, 0.9])
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_zlabel("z (m)")
    ax.view_init(elev=20, azim=-60)
fig.tight_layout()
fig.savefig("arm6.png", dpi=200)
print("saved: arm6.png")
