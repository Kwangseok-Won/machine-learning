# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b02_inflate.py
import matplotlib.pyplot as plt

from grid_tools import RESOLUTION
from map_prep import ROBOT_RADIUS, blocked_cells, inflate, point_to_cell

plt.rcParams["axes.unicode_minus"] = False

blocked = blocked_cells()                                # chapter 11 map: occupied and unknown cells = blocked
passable = inflate(blocked, ROBOT_RADIUS)               # thicken the walls by the robot radius
print(f"Cell side {RESOLUTION} m, {blocked.size} cells in all")
print(f"Free cells {(~blocked).sum()} -> cells that can hold the robot center after inflation {passable.sum()}")
for name, point in [("Gap between the pillar and the bottom wall (5.0, 0.2)", (5.0, 0.2)),
                    ("Wide passage below the island (5.0, 2.0)", (5.0, 2.0))]:
    original = "free" if not blocked[point_to_cell(point)] else "blocked"
    inflated = "passable" if passable[point_to_cell(point)] else "blocked"
    print(f"{name}: original map {original}, inflated map {inflated}")

fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
extent = [-0.5, 10.5, -0.5, 8.5]
for ax, array, title in [(axes[0], blocked, "Chapter 11 map (robot = circle)"), (axes[1], ~passable, "Inflated map (robot = point)")]:
    ax.imshow(array.T, origin="lower", extent=extent, cmap="gray_r", vmin=0, vmax=1.6)
    ax.set(title=title, xlabel="x (m)", ylabel="y (m)")
for point, color in [((5.0, 0.2), "tab:red"), ((5.0, 2.0), "tab:blue")]:
    axes[0].add_patch(plt.Circle(point, ROBOT_RADIUS, fill=False, color=color, linewidth=1.5))
    axes[1].plot(*point, "o", color=color, markersize=4)
fig.tight_layout()
fig.savefig("inflate.png", dpi=200)
print("Saved: inflate.png")
