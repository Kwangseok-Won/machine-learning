# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b05_paths_plot.py (rewritten from the class version src/01-what-is-a-robot/b05_paths_plot.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import matplotlib.pyplot as plt
import numpy as np

from point_robot import MAX_SPEED, measure_position, move

plt.rcParams["axes.unicode_minus"] = False

START, GOAL = np.array([0.0, 0.0]), np.array([2.0, 1.0])
PERIOD, GAIN, SLIP, SENSOR_NOISE = 0.1, 1.5, 0.2, 0.02
rng = np.random.default_rng(1)

# Open loop: send only the planned commands and collect the places it passes
direction = (GOAL - START) / np.linalg.norm(GOAL - START)
open_path = [START]
for _ in range(45):
    open_path.append(move(open_path[-1], direction * MAX_SPEED, PERIOD, rng, SLIP))

# Closed loop: measure and correct every time, and collect the places it passes and the measured values
closed_path, measurements = [START], []
for _ in range(80):
    measurements.append(measure_position(closed_path[-1], rng, SENSOR_NOISE))
    closed_path.append(move(closed_path[-1], GAIN * (GOAL - measurements[-1]), PERIOD, rng, SLIP))

open_path, closed_path, measurements = np.array(open_path), np.array(closed_path), np.array(measurements)
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(*zip(START, GOAL), color="lightgray", linestyle="--", label="straight line")
ax.plot(open_path[:, 0], open_path[:, 1], "o-", markersize=2.5, color="tab:red", label="open loop")
ax.plot(closed_path[:, 0], closed_path[:, 1], "o-", markersize=2.5, color="tab:blue", label="closed loop")
ax.scatter(measurements[:, 0], measurements[:, 1], s=6, color="tab:cyan", alpha=0.6, label="positions measured in the closed loop")
ax.scatter(*GOAL, marker="*", s=250, color="gold", edgecolors="black", zorder=5, label="goal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_aspect("equal")
ax.legend(loc="upper left", fontsize=8)
fig.tight_layout()
fig.savefig("open_closed.png", dpi=200)
print("Open loop end:", np.round(open_path[-1], 3), "/ closed loop end:", np.round(closed_path[-1], 3))
print("Saved: open_closed.png")
