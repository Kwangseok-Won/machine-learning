# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/b15_blocked.py
import numpy as np

from drive_scene import make_scene
from map_tools import build_occupancy_grid
from nav_lab import ObstacleLayer, navigate_to_goal

# Block the left door too with a box that is not on the map. Together with the box in the right corridor, every way to destination 'B' is blocked
DOOR_BLOCKER = '<geom type="box" pos="2.6 4 0.3" size="0.45 0.1 0.3" group="1" rgba="0.85 0.2 0.2 1"/>'
model, data = make_scene((1.5, 1.5, 0.0), DOOR_BLOCKER)
layer = ObstacleLayer(build_occupancy_grid(model))
log = navigate_to_goal(model, data, layer, (8.5, 6.8))
for t, event in log["events"]:
    print(f"{t:5.1f} s  {event}")
x, y, _ = log["trajectory"][-1]
print(f"Reached: {'yes' if log['reached'] else 'no'}, stopped at ({x:.2f}, {y:.2f}), collisions {log['collisions']}")
