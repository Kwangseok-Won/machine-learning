# English rewrite of the course repository file src/14-navigation/lab23b_cost_weight.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 23 hands-on run 2, answer: the cost weight for the goal (8.0, 6.5) at 0, 1, 3, 10.

From the chapter folder: uv run python lab23b_cost_weight.py
Whether the path goes through the door (the door of the left partition, x≈2.6) or turns along the lower corridor is read from the smallest x and y the path passes.
"""
import numpy as np

from drive_scene import make_scene
from map_tools import a_star, build_costmap, build_occupancy_grid, dist_to_obstacle

model, _ = make_scene()
occupied = build_occupancy_grid(model)
costmap = build_costmap(occupied)
for weight in [0.0, 1.0, 3.0, 10.0]:
    path = a_star(costmap, (1.5, 1.5), (8.0, 6.5), cost_weight=weight)
    length = np.sum(np.linalg.norm(np.diff(path, axis=0), axis=1))
    clearance = dist_to_obstacle(occupied, path)
    # x where the path crosses y = 4 (the height of the partition and the island): door (≈2.6), left of the island (≈2.5 to 3), right of the island (≈7 to 8)
    k = int(np.argmin(np.abs(path[:, 1] - 4.0)))
    print(f"cost weight {weight:4.1f}: length {length:.2f} m, min clearance {clearance.min():.2f} m, mean {clearance.mean():.2f} m, "
          f"x crossing y=4: {path[k, 0]:.2f} m")
