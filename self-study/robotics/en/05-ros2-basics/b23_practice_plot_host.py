# English rewrite of the class version of src/05-ros2-basics/b23_practice_plot_host.py (course repo commit 5503f20)
"""Section 5.11 (session 23): plot the CSV files the container left, in the uv environment on Windows (or macOS).

The class version picks a Korean font by operating system; the English version has no Korean text, so those lines are left out.
Run: in the 05-ros2-basics folder that holds the three CSV files (path_gain_*.csv)
      uv run python b23_practice_plot_host.py
"""
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False          # keep the same minus sign as the class version

GOAL = np.array([2.0, 1.0])
PERIOD = 0.1
fig, (left, right) = plt.subplots(1, 2, figsize=(9.5, 3.8))
for gain, color in [("0.5", "tab:green"), ("1.5", "tab:blue"), ("12.0", "tab:red")]:
    path = np.loadtxt(f"path_gain_{gain}.csv", delimiter=",", skiprows=1)    # the first line holds the column names x,y
    distance = np.linalg.norm(path - GOAL, axis=1)                          # distance to the goal at every step
    t = np.arange(len(path)) * PERIOD
    left.plot(path[:, 0], path[:, 1], "o-", markersize=2, color=color, label=f"gain {gain}")
    right.plot(t, distance, color=color, label=f"gain {gain}")
    print(f"gain {gain:>4s}: distance left after 8 s {distance[-1]:.3f}m, last 2 s average {distance[-20:].mean():.3f}m, "
          f"farthest {distance[-20:].max():.3f}m")
left.scatter(*GOAL, marker="*", s=250, color="gold", edgecolors="black", zorder=5, label="goal")
left.set_xlim(1.7, 2.1)                              # zoom in on the area near the goal
left.set_ylim(0.85, 1.1)
left.set_xlabel("x (m)")
left.set_ylabel("y (m)")
left.set_aspect("equal")
left.set_title("Path near the goal")
left.legend(loc="lower right", fontsize=8)
right.set_ylim(0, 0.5)
right.set_xlabel("time (s)")
right.set_ylabel("distance left to the goal (m)")
right.set_title("Distance left")
right.legend(fontsize=8)
fig.tight_layout()
fig.savefig("ros_point_robot.png", dpi=200)
print("Saved: ros_point_robot.png")
