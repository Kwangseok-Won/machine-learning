# English rewrite of the course repository file src/14-navigation/lab25b_max_recovery.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 25 hands-on run 3, answer: with max_recoveries changed to 1 in b15, after how many seconds does the robot give up?

From the chapter folder: uv run python lab25b_max_recovery.py
"""
from drive_scene import make_scene
from map_tools import build_occupancy_grid
from nav_lab import ObstacleLayer, navigate_to_goal

DOOR_BLOCKER = '<geom type="box" pos="2.6 4 0.3" size="0.45 0.1 0.3" group="1" rgba="0.85 0.2 0.2 1"/>'
for max_recoveries in [3, 1]:
    model, data = make_scene((1.5, 1.5, 0.0), DOOR_BLOCKER)
    layer = ObstacleLayer(build_occupancy_grid(model))
    log = navigate_to_goal(model, data, layer, (8.5, 6.8), max_recoveries=max_recoveries)
    gave_up = [t for t, event in log["events"] if event == "gave up"]
    x, y, _ = log["trajectory"][-1]
    print(f"max_recoveries {max_recoveries}: recoveries {log['recoveries']}, gave up at {gave_up[0]:.1f} s, stopped at ({x:.2f}, {y:.2f})")
