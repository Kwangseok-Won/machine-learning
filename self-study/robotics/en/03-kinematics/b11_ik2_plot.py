# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b11_ik2_plot.py
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

UPPER_ARM, FOREARM = 0.4, 0.3
target = np.array([0.5, 0.3])

# The two solutions that inverse_kinematics2 gave earlier (deg)
fig, ax = plt.subplots(figsize=(5, 4.2))
for (shoulder_deg, elbow_deg), color in [((59.5, -68.0), "tab:blue"), ((2.5, 68.0), "tab:orange")]:
    a, b = np.deg2rad(shoulder_deg), np.deg2rad(elbow_deg)
    elbow_position = UPPER_ARM * np.array([np.cos(a), np.sin(a)])
    tip_position = elbow_position + FOREARM * np.array([np.cos(a + b), np.sin(a + b)])
    points = np.array([[0, 0], elbow_position, tip_position])
    ax.plot(points[:, 0], points[:, 1], "o-", color=color, linewidth=3, label=f"shoulder {shoulder_deg} deg, elbow {elbow_deg} deg")
ax.plot(*target, "k*", markersize=14, label="target (0.5, 0.3)")
ax.plot(0.8, 0.2, "rx", markersize=10, label="unreachable target (0.8, 0.2)")
for radius in [UPPER_ARM - FOREARM, UPPER_ARM + FOREARM]:
    ax.add_patch(plt.Circle((0, 0), radius, fill=False, color="gray", linestyle="--"))
ax.plot(0, 0, "ks")
ax.set_xlim(-0.2, 0.9)
ax.set_ylim(-0.3, 0.75)
ax.set_aspect("equal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.legend(fontsize=8, loc="lower right")
fig.tight_layout()
fig.savefig("ik2_two.png", dpi=200)
print("saved: ik2_two.png")
