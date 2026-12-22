# English rewrite of the course repository file src/14-navigation/추가/b07_costmap.py (instructor revision, commit 5a0a40f; not in the textbook repository)
# Revised edition: the only change from the original b07_costmap.py is the Korean font line, chosen per operating system. Run it from the chapter folder with uv run python extra\b07_costmap.py.
# The figure of this English rewrite has no Korean text, so the font lines (import platform and font.family) are dropped and the code below is the same as ../b07_costmap.py.
import sys
from pathlib import Path

# Put the chapter folder at position 1 of sys.path so that its modules (motion_tools.py and others) can be imported
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import numpy as np

from drive_scene import make_scene
from map_tools import INSCRIBED_INFLATED_OBSTACLE, LETHAL_OBSTACLE, MAP_ORIGIN, MAP_SIZE, RESOLUTION, build_costmap, build_occupancy_grid

plt.rcParams["axes.unicode_minus"] = False

model, _ = make_scene()
occupied = build_occupancy_grid(model)
costmap = build_costmap(occupied)
print("Map size:", MAP_SIZE, "cells /", RESOLUTION, "m spacing")
print(f"lethal (254) {np.sum(costmap == LETHAL_OBSTACLE)} cells, inscribed (253) {np.sum(costmap == INSCRIBED_INFLATED_OBSTACLE)} cells, "
      f"inflated (1 to 252) {np.sum((costmap > 0) & (costmap < INSCRIBED_INFLATED_OBSTACLE))} cells, free (0) {np.sum(costmap == 0)} cells")
# On the row y = 2.5 m, read the cost every second cell from the last occupied cell of the left wall into the room
j = int((2.5 - MAP_ORIGIN[1]) / RESOLUTION)
wall_end = np.nonzero(occupied[:40, j])[0].max()
print("Distance from the wall cell (m):", [round(k * RESOLUTION, 2) for k in range(0, 14, 2)])
print("Cost                           :", [int(costmap[wall_end + k, j]) for k in range(0, 14, 2)])

extent = [MAP_ORIGIN[0], MAP_ORIGIN[0] + MAP_SIZE[0] * RESOLUTION, MAP_ORIGIN[1], MAP_ORIGIN[1] + MAP_SIZE[1] * RESOLUTION]
fig, ax = plt.subplots(figsize=(6.4, 4.4))
im = ax.imshow(costmap.T, origin="lower", extent=extent, cmap="magma_r")
fig.colorbar(im, ax=ax, shrink=0.8, label="cost")
ax.set(title="Costmap (robot radius 0.2 m, inflation 0.55 m)", xlabel="x (m)", ylabel="y (m)")
fig.tight_layout()
fig.savefig("costmap.png", dpi=200)
print("Saved: costmap.png")
