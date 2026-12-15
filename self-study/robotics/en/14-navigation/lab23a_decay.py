# English rewrite of the course repository file src/14-navigation/lab23a_decay.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 23 hands-on run 1, answer: the decay (cost_scaling_factor) at 5, 10, 20.

From the chapter folder: uv run python lab23a_decay.py
"""
import numpy as np

from drive_scene import make_scene
from map_tools import MAP_ORIGIN, RESOLUTION, build_costmap, build_occupancy_grid

model, _ = make_scene()
occupied = build_occupancy_grid(model)
j = int((2.5 - MAP_ORIGIN[1]) / RESOLUTION)  # the same line as b07, y = 2.5 m
wall_end = np.nonzero(occupied[:40, j])[0].max()
print("From the wall (m) :", [round(k * RESOLUTION, 2) for k in range(0, 14, 2)])
for cost_scaling_factor in [5.0, 10.0, 20.0]:
    costmap = build_costmap(occupied, cost_scaling_factor=cost_scaling_factor)
    print(f"cost at decay {cost_scaling_factor:4.1f}:", [int(costmap[wall_end + k, j]) for k in range(0, 14, 2)])
