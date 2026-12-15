# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/b08_astar_cost.py
import matplotlib.pyplot as plt
import numpy as np

from drive_scene import make_scene
from map_tools import MAP_ORIGIN, MAP_SIZE, RESOLUTION, a_star, build_costmap, build_occupancy_grid, dist_to_obstacle

plt.rcParams["axes.unicode_minus"] = False

model, _ = make_scene()
occupied = build_occupancy_grid(model)
costmap = build_costmap(occupied)
extent = [MAP_ORIGIN[0], MAP_ORIGIN[0] + MAP_SIZE[0] * RESOLUTION, MAP_ORIGIN[1], MAP_ORIGIN[1] + MAP_SIZE[1] * RESOLUTION]
fig, ax = plt.subplots(figsize=(6.4, 5))
ax.imshow(costmap.T, origin="lower", extent=extent, cmap="Greys", vmax=300)
for goal in [(1.2, 6.5), (8.0, 6.5)]:
    for weight, color in [(0.0, "tab:red"), (3.0, "tab:blue")]:
        path = a_star(costmap, (1.5, 1.5), goal, cost_weight=weight)
        length = np.sum(np.linalg.norm(np.diff(path, axis=0), axis=1))
        clearance = dist_to_obstacle(occupied, path)
        print(f"goal {goal}, cost weight {weight:.0f}: length {length:.2f} m, "
              f"distance to obstacles min {clearance.min():.2f} m, mean {clearance.mean():.2f} m")
        ax.plot(path[:, 0], path[:, 1], color=color, lw=1.8, label=f"cost weight {weight:.0f}" if goal[0] < 2 else None)
    ax.plot(*goal, "k*", ms=12)
ax.plot(1.5, 1.5, "ko", ms=7)
ax.legend(loc="center", fontsize=9)
ax.set(xlabel="x (m)", ylabel="y (m)")
fig.tight_layout()
fig.savefig("astar_cost.png", dpi=200)
print("Saved: astar_cost.png")
