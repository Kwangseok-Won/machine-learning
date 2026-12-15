# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b09_navfn.py
import matplotlib.pyplot as plt
import numpy as np

from grid_search import passable_neighbors, search
from pointbot import limit_speed
from potential_field import negative_gradient, potential
from u_wall_scene import GOAL, START, WALLS, distance_to_wall, run_rules

plt.rcParams["axes.unicode_minus"] = False

# Put the U-wall scene on a 5 cm grid and block the cells within 0.15 m of a wall (a margin for the point robot)
RESOLUTION, ORIGIN = 0.05, np.array([-0.5, -0.5])
X, Y = np.meshgrid(ORIGIN[0] + (np.arange(80) + 0.5) * RESOLUTION, ORIGIN[1] + (np.arange(60) + 0.5) * RESOLUTION,
                   indexing="ij")
passable = np.vectorize(lambda x, y: distance_to_wall(np.array([x, y]))[0] > 0.15)(X, Y)


def point_to_cell(point) -> tuple[int, int]:
    return tuple(int(v) for v in np.floor((np.asarray(point) - ORIGIN) / RESOLUTION))


remaining, _ = search(passable, point_to_cell(GOAL), None, "Dijkstra")       # the 'remaining distance', expanded from the goal until no cell is left, is the new height
current, path = point_to_cell(START), [point_to_cell(START)]
while remaining[current] > 0:                                  # step down to the neighbor with the smallest remaining distance
    current = min((next_cell for next_cell, _ in passable_neighbors(passable, current)), key=lambda c: remaining[c])
    path.append(current)
path_points = ORIGIN + (np.array(path) + 0.5) * RESOLUTION
print(f"Following the distance field down: reached the goal cell in {len(path) - 1} steps, "
      f"length {np.linalg.norm(np.diff(path_points, axis=0), axis=1).sum():.3f} m")
print(f"'Remaining distance' of the start cell {remaining[point_to_cell(START)] * RESOLUTION:.3f} m")

position, potential_path = START.copy(), [START.copy()]
for _ in range(6000):
    position = position + limit_speed(negative_gradient(position)) * 0.01
    potential_path.append(position)
potential_path, rule_path = np.array(potential_path), run_rules()

fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
heights = np.vectorize(lambda x, y: potential(np.array([x, y])))(X, Y)
left.contour(X, Y, np.minimum(heights, 4), levels=25, cmap="viridis", linewidths=0.7)
left.plot(*rule_path.T, color="tab:orange", label="Chapter 1 rules")
left.plot(*potential_path.T, "--", color="tab:red", label="Potential descent")
left.set_title("Potential field: trapped in a dip")
right.imshow(np.where(passable, remaining * RESOLUTION, np.nan).T, origin="lower", extent=[-0.5, 3.5, -0.5, 2.5])
right.plot(*path_points.T, color="white", linewidth=2, label="Distance-field descent")
right.set_title("Distance field from the goal: downhill from anywhere")
for ax in (left, right):
    for x0, x1, y0, y1 in WALLS:
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, color="dimgray"))
    ax.plot(*START, "ko")
    ax.plot(*GOAL, "*", color="gold", markeredgecolor="k", markersize=14)
    ax.set_xlim(-0.5, 3.5)
    ax.set_ylim(-0.5, 2.5)
    ax.set_aspect("equal")
    ax.legend(fontsize=8, loc="lower left")
fig.tight_layout()
fig.savefig("potential.png", dpi=200)
print("Saved: potential.png")
