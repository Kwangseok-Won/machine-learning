# English rewrite of the course repository file src/14-navigation/추가/b14_navigate.py (instructor revision, commit 5a0a40f; not in the textbook repository)
# Revised edition: the only change from the original b14_navigate.py is the Korean font line, chosen per operating system. Run it from the chapter folder with uv run python extra\b14_navigate.py.
# The figure of this English rewrite has no Korean text, so the font lines (import platform and font.family) are dropped and the code below is the same as ../b14_navigate.py.
import sys
from pathlib import Path

# Put the chapter folder at position 1 of sys.path so that its modules (motion_tools.py and others) can be imported
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import numpy as np

from drive_scene import make_scene
from map_tools import MAP_ORIGIN, MAP_SIZE, RESOLUTION, build_occupancy_grid
from nav_lab import ObstacleLayer, navigate_to_goal

plt.rcParams["axes.unicode_minus"] = False

destinations = {"A": (8.5, 1.8), "B": (8.5, 6.8), "C": (1.2, 6.5), "D": (1.5, 1.5)}
model, data = make_scene((1.5, 1.5, 0.0))
layer = ObstacleLayer(build_occupancy_grid(model))
logs = {}
print("destination | reached | time | distance driven | min clearance | replans | recoveries | collisions")
for name, goal in destinations.items():
    log = navigate_to_goal(model, data, layer, goal)
    logs[name] = log
    distance = np.sum(np.linalg.norm(np.diff(log["trajectory"][:, :2], axis=0), axis=1))
    print(f"{name} {goal} | {'yes' if log['reached'] else 'no'} | {log['elapsed']:.1f} s | {distance:.2f} m | "
          f"{log['min_clearance']:.2f} m | {log['replans']} | {log['recoveries']} | {log['collisions']}")
print(f"Total: {data.time:.1f} s")

extent = [MAP_ORIGIN[0], MAP_ORIGIN[0] + MAP_SIZE[0] * RESOLUTION, MAP_ORIGIN[1], MAP_ORIGIN[1] + MAP_SIZE[1] * RESOLUTION]
fig, ax = plt.subplots(figsize=(7.5, 6))
ax.imshow((layer.static | layer.seen).T * 1.0 + layer.static.T, origin="lower", extent=extent, cmap="Greys", vmax=2.5)
for (name, log), color in zip(logs.items(), ["tab:blue", "tab:orange", "tab:green", "tab:purple"]):
    ax.plot(*log["paths"][0].T, "--", color=color, lw=1)            # the path planned first
    ax.plot(log["trajectory"][:, 0], log["trajectory"][:, 1], color=color, lw=2, label=f"to {name}")
    ax.annotate(name, destinations[name], xytext=(6, 6), textcoords="offset points", fontsize=13)
    ax.plot(*destinations[name], "k*", ms=12)
ax.legend(loc="center", fontsize=9)
ax.set(xlabel="x (m)", ylabel="y (m)")
fig.tight_layout()
fig.savefig("nav_run.png", dpi=200)
print("Saved: nav_run.png")
