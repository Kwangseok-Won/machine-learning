# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b05_grid_search.py
import matplotlib.pyplot as plt
import numpy as np

from grid_search import manhattan, octile, path_length, search
from grid_tools import RESOLUTION
from map_prep import ROBOT_RADIUS, blocked_cells, cells_to_points, inflate, point_to_cell

plt.rcParams["axes.unicode_minus"] = False

blocked = blocked_cells()
passable = inflate(blocked, ROBOT_RADIUS)
start, goal = point_to_cell((6.0, 1.7)), point_to_cell((3.7, 6.7))              # from below the island to above it
methods = [("BFS (counts steps only)", "BFS", octile, 1.0), ("Dijkstra", "Dijkstra", octile, 1.0),
           ("A* (octile heuristic)", "A*", octile, 1.0), ("A* (Manhattan heuristic)", "A*", manhattan, 1.0),
           ("Weighted A* (octile x 2)", "A*", octile, 2.0)]
results = {}
print("   Length   Steps Expanded  Method")
for name, method, heuristic, weight in methods:
    results[name] = search(passable, start, goal, method, heuristic, weight)
    path, expanded = results[name]
    print(f"{path_length(path, RESOLUTION):7.3f} m {len(path) - 1:7d} {expanded.sum():8d}  {name}")

fig, axes = plt.subplots(1, 3, figsize=(13, 3.9))
background = np.where(blocked, 0.75, np.where(~passable, 0.35, 0.0))         # wall / inflated border / free cell
for ax, name in zip(axes, ["Dijkstra", "A* (octile heuristic)", "Weighted A* (octile x 2)"]):
    path, expanded = results[name]
    ax.imshow(background.T, origin="lower", extent=[-0.5, 10.5, -0.5, 8.5], cmap="gray_r", vmin=0, vmax=1)
    ax.imshow(np.ma.masked_where(~expanded, expanded).T, origin="lower", extent=[-0.5, 10.5, -0.5, 8.5],
              cmap="autumn", alpha=0.45, vmin=0, vmax=1)            # paint the expanded cells yellow
    ax.plot(*cells_to_points(path).T, color="tab:blue", linewidth=2)
    ax.plot(*cells_to_points([start])[0], "ko", markersize=5)
    ax.plot(*cells_to_points([goal])[0], "k*", markersize=11)
    ax.set(title=f"{name.split(' (')[0]}: expanded {expanded.sum()}", xticks=[], yticks=[])
fig.tight_layout()
fig.savefig("grid_search.png", dpi=200)
print("Saved: grid_search.png")
