# English rewrite of the course repository file src/14-navigation/lab25a_margin_weight.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 25 hands-on run 2, answer: what happens to the minimum clearance at the door when DWA's clearance weight grows from 0.6 to 1.5?

From the chapter folder: uv run python lab25a_margin_weight.py   (visits the four destinations twice, tens of seconds)
Changing the dict dynamic_window.WEIGHTS makes the dwa of nav_lab use that value (the same dict object).
"""
import numpy as np

import dynamic_window
from drive_scene import make_scene
from map_tools import build_occupancy_grid
from nav_lab import ObstacleLayer, navigate_to_goal

destinations = {"A": (8.5, 1.8), "B": (8.5, 6.8), "C": (1.2, 6.5), "D": (1.5, 1.5)}
for clearance_weight in [0.6, 1.5]:
    dynamic_window.WEIGHTS["clearance"] = clearance_weight
    model, data = make_scene((1.5, 1.5, 0.0))
    layer = ObstacleLayer(build_occupancy_grid(model))
    parts = []
    for name, goal in destinations.items():
        log = navigate_to_goal(model, data, layer, goal)
        parts.append(f"{name} {'reached' if log['reached'] else 'failed'} {log['elapsed']:.1f} s clearance {log['min_clearance']:.2f} m collisions {log['collisions']}")
    print(f"clearance weight {clearance_weight}: " + " | ".join(parts) + f" | total {data.time:.1f} s")
