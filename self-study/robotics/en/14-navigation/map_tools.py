# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/%EC%A7%80%EB%8F%84%EB%8F%84%EA%B5%AC.py
"""Chapter 14: an occupancy grid drawn from the scene's shapes, an inflated costmap, and A* on it."""
import heapq

import mujoco
import numpy as np
from scipy.ndimage import distance_transform_edt

RESOLUTION = 0.05             # m. side of one cell
MAP_ORIGIN = np.array([-0.3, -0.3])  # m. room coordinates of the grid's lower-left corner
MAP_SIZE = (212, 172)         # number of cells (x direction, y direction)
LETHAL_OBSTACLE = 254         # a cell with an obstacle in it
INSCRIBED_INFLATED_OBSTACLE = 253  # a cell where the body touches an obstacle when the robot's center is there


def build_occupancy_grid(model: mujoco.MjModel) -> np.ndarray:
    """Occupancy grid with the group-0 boxes and cylinders attached to the world (body 0) painted into the cells (True = occupied)."""
    i, j = np.meshgrid(np.arange(MAP_SIZE[0]), np.arange(MAP_SIZE[1]), indexing="ij")
    cx, cy = MAP_ORIGIN[0] + (i + 0.5) * RESOLUTION, MAP_ORIGIN[1] + (j + 0.5) * RESOLUTION   # cell centers
    occupied = np.zeros(MAP_SIZE, dtype=bool)
    for g in range(model.ngeom):
        if model.geom_bodyid[g] != 0 or model.geom_group[g] != 0:
            continue
        (px, py, _), (sx, sy, _) = model.geom_pos[g], model.geom_size[g]
        if model.geom_type[g] == mujoco.mjtGeom.mjGEOM_BOX:
            occupied |= (abs(cx - px) <= sx) & (abs(cy - py) <= sy)
        elif model.geom_type[g] == mujoco.mjtGeom.mjGEOM_CYLINDER:
            occupied |= np.hypot(cx - px, cy - py) <= sx
    return occupied


def build_costmap(occupied: np.ndarray, robot_radius: float = 0.2, inflation_radius: float = 0.55,
                  cost_scaling_factor: float = 10.0) -> np.ndarray:
    """The same formula as Nav2's inflation layer: the cost falls off exponentially with the distance from obstacles (0 to 254)."""
    dist = distance_transform_edt(~occupied) * RESOLUTION     # per cell, distance to the nearest occupied cell (m)
    costmap = (INSCRIBED_INFLATED_OBSTACLE - 1) * np.exp(-cost_scaling_factor * (dist - robot_radius))
    costmap[dist > inflation_radius] = 0
    costmap[dist <= robot_radius] = INSCRIBED_INFLATED_OBSTACLE
    costmap[occupied] = LETHAL_OBSTACLE
    return costmap.astype(np.uint8)


def to_cell(point) -> tuple[int, int]:
    i, j = np.floor((np.asarray(point) - MAP_ORIGIN) / RESOLUTION).astype(int)
    return int(i), int(j)


def to_point(cell) -> np.ndarray:
    return MAP_ORIGIN + (np.asarray(cell) + 0.5) * RESOLUTION


def a_star(costmap: np.ndarray, start, goal, cost_weight: float = 3.0) -> np.ndarray | None:
    """Chapter 13's A* on the costmap: one move costs 'distance x (1 + weight x cost/252)'."""
    start, goal = to_cell(start), to_cell(goal)
    neighbors = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    g = {start: 0.0}
    parent = {}
    open_set = [(0.0, start)]
    while open_set:
        _, current = heapq.heappop(open_set)
        if current == goal:
            path = [current]
            while path[-1] in parent:
                path.append(parent[path[-1]])
            return np.array([to_point(cell) for cell in path[::-1]])
        for di, dj in neighbors:
            neighbor = (current[0] + di, current[1] + dj)
            if not (0 <= neighbor[0] < MAP_SIZE[0] and 0 <= neighbor[1] < MAP_SIZE[1]) or costmap[neighbor] >= INSCRIBED_INFLATED_OBSTACLE:
                continue
            new_g = g[current] + np.hypot(di, dj) * (1 + cost_weight * costmap[neighbor] / 252)
            if new_g < g.get(neighbor, np.inf):
                g[neighbor], parent[neighbor] = new_g, current
                heapq.heappush(open_set, (new_g + np.hypot(neighbor[0] - goal[0], neighbor[1] - goal[1]), neighbor))
    return None


def dist_to_obstacle(occupied: np.ndarray, points: np.ndarray) -> np.ndarray:
    """Distance (m) from the points (Nx2) to the edge of the nearest occupied cell."""
    dist_table = distance_transform_edt(~occupied) * RESOLUTION
    i, j = np.clip(np.floor((points - MAP_ORIGIN) / RESOLUTION).astype(int), 0, np.array(MAP_SIZE) - 1).T
    return dist_table[i, j] - RESOLUTION / 2
