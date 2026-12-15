# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b07_heuristic.py
import numpy as np

from grid_search import manhattan, octile, path_length, search
from grid_tools import RESOLUTION
from map_prep import ROBOT_RADIUS, blocked_cells, inflate, point_to_cell

passable = inflate(blocked_cells(), ROBOT_RADIUS)
start, goal = point_to_cell((9.0, 7.2)), point_to_cell((1.5, 0.4))           # from the upper right corner to the lower left corner

# Find the 'true' remaining distance to the goal for every cell, and compare the heuristics with it
remaining, _ = search(passable, goal, None, "Dijkstra")      # start from the goal and expand to the end
reachable = np.isfinite(remaining)
cells = np.argwhere(reachable)
for name, heuristic in [("Octile", octile), ("Manhattan", manhattan)]:
    h = np.array([heuristic(tuple(c), goal) for c in cells])
    overestimate = h > remaining[reachable] + 1e-9
    print(f"{name}: of {len(cells)} reachable cells, {overestimate.sum()} are estimated above the true remaining distance"
          f" (largest overestimate {(h - remaining[reachable]).max() * RESOLUTION:.3f} m)")

print("Shortest path length:", round(float(remaining[start] * RESOLUTION), 3), "m")
for name, heuristic, weight in [("A* octile", octile, 1.0), ("A* Manhattan", manhattan, 1.0), ("Weighted A* octile x2", octile, 2.0)]:
    path, expanded = search(passable, start, goal, "A*", heuristic, weight)
    print(f"{name}: path {path_length(path, RESOLUTION):.3f} m, expanded {expanded.sum()}")
