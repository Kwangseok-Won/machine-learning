# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b19_ellipse.py
import matplotlib.pyplot as plt
import numpy as np

from two_link import arm_points, jacobian2

plt.rcParams["axes.unicode_minus"] = False

circle = np.stack([np.cos(np.linspace(0, 2 * np.pi, 100)), np.sin(np.linspace(0, 2 * np.pi, 100))])
fig, ax = plt.subplots(figsize=(6.4, 5.2))
for shoulder_deg, elbow_deg in [(60, 100), (25, 60), (-15, 25), (-55, 3)]:
    q = np.deg2rad([shoulder_deg, elbow_deg])
    points = arm_points(q)
    ax.plot(points[:, 0], points[:, 1], "o-", color="dimgray", linewidth=3)
    ellipse = points[2][:, None] + 0.25 * jacobian2(q) @ circle      # tip velocities made by joint velocities of length 1
    line = ax.plot(ellipse[0], ellipse[1], linewidth=1.5)[0]
    ax.fill(ellipse[0], ellipse[1], color=line.get_color(), alpha=0.3)
    ax.text(*(points[2] + [0.04, 0.0]), f"elbow {elbow_deg} deg", fontsize=9)
ax.plot(0, 0, "ks")
ax.set_xlim(-0.4, 1.0)
ax.set_ylim(-0.8, 0.8)
ax.set_aspect("equal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_title("Tip velocities made by joint velocities of size 1 (velocity ellipse)")
fig.tight_layout()
fig.savefig("ellipse.png", dpi=200)
print("saved: ellipse.png")
