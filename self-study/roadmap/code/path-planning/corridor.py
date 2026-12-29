"""The same corner with five costmaps: how far from the walls does the cheapest path run?"""
import heapq
import math

import numpy as np
from scipy.ndimage import distance_transform_edt

CELL, ROBOT_RADIUS = 0.05, 0.22           # m, as in Nav2's example settings
SIZE, WIDTH = 120, 40                     # a 6 m x 6 m map with an L-shaped corridor 2 m wide
START, GOAL = (97, 20), (20, 97)          # (row, column): up the left arm, then right along the top arm

wall = np.ones((SIZE, SIZE), bool)
wall[1:-1, 1:1 + WIDTH] = False           # left arm
wall[1:1 + WIDTH, 1:-1] = False           # top arm
distance = distance_transform_edt(~wall) * CELL       # m to the nearest wall cell


def costmap(inflation_radius, scaling):
    """Nav2's inflation layer: 254 wall, 253 the body would touch, then an exponential, 0 outside the radius."""
    cost = np.where(distance <= inflation_radius, 252 * np.exp(-scaling * (distance - ROBOT_RADIUS)), 0).astype(int)
    cost[distance <= ROBOT_RADIUS] = 253
    cost[wall] = 254
    return cost


def cheapest(cost):
    """Dijkstra over eight neighbors. Entering a cell costs its NavFn price, 50 + 0.8 * cost, times the step length."""
    price, best, parent, heap = (50 + 0.8 * cost).astype(int), {START: 0.0}, {}, [(0.0, START)]
    while heap:
        total, cell = heapq.heappop(heap)
        if cell == GOAL:
            break
        if total > best[cell]:
            continue
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            near = cell[0] + dr, cell[1] + dc
            if cost[near] >= 253:
                continue
            new = total + float(price[near]) * math.hypot(dr, dc)
            if new < best.get(near, math.inf):
                best[near], parent[near] = new, cell
                heapq.heappush(heap, (new, near))
    path = [GOAL]
    while path[-1] != START:
        path.append(parent[path[-1]])
    return path[::-1]


if __name__ == "__main__":
    print("setting                     length   nearest wall   average to the wall")
    for name, radius, scaling in (("no cost outside the body", 0.0, 1.0), ("plugin default 0.55, 10", 0.55, 10.0),
                                  ("example file 0.70, 3", 0.70, 3.0), ("wide 1.00, 3", 1.00, 3.0),
                                  ("wide but steep 1.00, 10", 1.00, 10.0)):
        path = cheapest(costmap(radius, scaling))
        length = CELL * sum(math.dist(a, b) for a, b in zip(path, path[1:]))
        gaps = [distance[cell] for cell in path]
        print(f"{name:26} {length:5.2f} m {min(gaps):11.2f} m {np.mean(gaps):17.2f} m")
