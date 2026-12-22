# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b24_avoid_plot.py (rewritten from the class version src/01-what-is-a-robot/b24_avoid_plot.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import matplotlib.pyplot as plt

from avoidance_tools import GOAL, OBSTACLE_CENTER, OBSTACLE_RADIUS, SENSING_RANGE, START, run

plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(figsize=(7, 4.2))
ax.add_patch(plt.Circle(OBSTACLE_CENTER, OBSTACLE_RADIUS, color="dimgray", label="obstacle"))
ax.add_patch(plt.Circle(OBSTACLE_CENTER, OBSTACLE_RADIUS + SENSING_RANGE, fill=False,
                        linestyle=":", color="gray", label="sensing range"))
for name, repel, sidestep, color in [("1. goal only", False, False, "tab:red"),
                                     ("2. pushed away", True, False, "tab:orange"),
                                     ("3. pushed away and sideways", True, True, "tab:blue")]:
    path = run(repel, sidestep)
    ax.plot(path[:, 0], path[:, 1], "o-", markersize=2, color=color, label=name)
ax.scatter(*START, s=40, color="black", zorder=5)
ax.scatter(*GOAL, marker="*", s=250, color="gold", edgecolors="black", zorder=5, label="goal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_xlim(-0.2, 2.3)
ax.set_ylim(-0.3, 1.4)
ax.set_aspect("equal")
ax.legend(loc="upper left", fontsize=8)
fig.tight_layout()
fig.savefig("avoid.png", dpi=200)
print("Saved: avoid.png")
