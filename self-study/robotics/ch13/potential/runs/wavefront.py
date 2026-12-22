"""The distance field of b09_navfn.py against the potential: local minima and cost.

Run with the chapter 13 code (the class folder or its English rewrite):
    python -X utf8 wavefront.py --code <folder>
The grid is b09's: 5 cm cells from (-0.5, -0.5), 80 x 60, cells within 0.15 m of a wall
blocked. "Dijkstra" is b09's field (diagonal step sqrt 2). "BFS" counts steps, as the
wavefront planner of Modern Robotics Figure 10.11 does. The potential is sampled at the
cell centres to count its grid minima.
"""
import time

import class_code
import numpy as np

cc = class_code.load(class_code.code_folder_from_args())
scene, field, grid = cc.u_wall_scene, cc.potential_field, cc.grid_search

RESOLUTION, ORIGIN = 0.05, np.array([-0.5, -0.5])
X, Y = np.meshgrid(ORIGIN[0] + (np.arange(80) + 0.5) * RESOLUTION,
                   ORIGIN[1] + (np.arange(60) + 0.5) * RESOLUTION, indexing="ij")
passable = np.vectorize(lambda x, y: scene.distance_to_wall(np.array([x, y]))[0] > 0.15)(X, Y)


def cell(point):
    return tuple(int(v) for v in np.floor((np.asarray(point) - ORIGIN) / RESOLUTION))


def descend(values, start):
    current, path = start, [start]
    while values[current] > 0:
        current = min((nxt for nxt, _ in grid.passable_neighbors(passable, current)),
                      key=lambda c: values[c])
        path.append(current)
        if len(path) > 10000:
            raise RuntimeError("no way down")
    points = ORIGIN + (np.array(path) + 0.5) * RESOLUTION
    return len(path) - 1, float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum())


def minima(values):
    """Passable cells (not the goal) with no passable neighbour that is strictly lower."""
    found = []
    for i in range(values.shape[0]):
        for j in range(values.shape[1]):
            if not passable[i, j] or not np.isfinite(values[i, j]) or values[i, j] == 0:
                continue
            if all(values[n] >= values[i, j] for n, _ in grid.passable_neighbors(passable, (i, j))):
                found.append((i, j))
    return found


goal, start = cell(scene.GOAL), cell(scene.START)
print(f"code: {cc.kind} ({cc.folder.name})")
print(f"grid 80 x 60 = 4800 cells, passable {int(passable.sum())}, goal cell {goal}, start cell {start}")

for method in (cc.dijkstra, "BFS"):
    t0 = time.perf_counter()
    values, expanded = grid.search(passable, goal, None, method)
    ms = (time.perf_counter() - t0) * 1000
    reach = np.isfinite(values) & passable
    steps, length = descend(values, start)
    bad = minima(values)
    print(f"\n{'Dijkstra' if method == cc.dijkstra else 'BFS'} from the goal: expanded "
          f"{int(expanded.sum())} cells (reachable {int(reach.sum())}) in {ms:.0f} ms on this PC")
    print(f" start value {values[start]:.3f} cells = {values[start] * RESOLUTION:.3f} m"
          if method == cc.dijkstra else f" start value {values[start]:.0f} steps")
    print(f" downhill from the start: {steps} steps, {length:.3f} m")
    print(f" cells other than the goal without a lower neighbour: {len(bad)}")

heights = np.vectorize(lambda x, y: field.potential(np.array([x, y])))(X, Y)
heights[~passable] = np.inf
bad = []
for i in range(80):
    for j in range(60):
        if not passable[i, j]:
            continue
        lower = [n for n, _ in grid.passable_neighbors(passable, (i, j)) if heights[n] < heights[i, j]]
        if not lower:
            bad.append((i, j))
print("\npotential sampled at the passable cell centres: cells with no lower passable neighbour")
for i, j in bad:
    centre = ORIGIN + (np.array([i, j]) + 0.5) * RESOLUTION
    print(f" cell {(i, j)} centre {centre.round(3)}: U = {heights[i, j]:.5f}")

print("\ncost of a new goal: Dijkstra again from (2.5, 2.2)")
t0 = time.perf_counter()
values2, expanded2 = grid.search(passable, cell([2.5, 2.2]), None, cc.dijkstra)
print(f" expanded {int(expanded2.sum())} cells in {(time.perf_counter() - t0) * 1000:.0f} ms; "
      f"start value now {values2[start] * RESOLUTION:.3f} m")
print("the potential needs, per step, the distance to the 3 wall rectangles and one formula")
