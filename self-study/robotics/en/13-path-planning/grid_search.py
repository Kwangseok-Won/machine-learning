# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EA%B2%A9%EC%9E%90%ED%83%90%EC%83%89.py
"""Chapter 13: BFS, Dijkstra and A* on an occupancy grid. A cell is (i, j); passable[i, j] True means the cell can be entered."""
import heapq

import numpy as np

# Eight-way neighbors: (cell step i, cell step j, cost). A diagonal is √2 times a cell side
NEIGHBORS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
             (1, 1, 2**0.5), (1, -1, 2**0.5), (-1, 1, 2**0.5), (-1, -1, 2**0.5)]


def octile(a, b) -> float:
    """The shortest eight-way cell distance with no obstacles: go diagonally as far as you can, and the rest straight."""
    di, dj = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(di, dj) + (2**0.5 - 1) * min(di, dj)


def manhattan(a, b) -> float:
    """The distance going only horizontally and vertically. On a map that allows diagonals it overestimates."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def passable_neighbors(passable: np.ndarray, cell):
    """Neighbors inside the map that are not blocked. A diagonal needs both side cells open (no corner cutting)."""
    i, j = cell
    for di, dj, cost in NEIGHBORS:
        a, b = i + di, j + dj
        if 0 <= a < passable.shape[0] and 0 <= b < passable.shape[1] and passable[a, b] \
                and passable[i + di, j] and passable[i, j + dj]:
            yield (a, b), cost


def search(passable: np.ndarray, start, goal, method: str = "A*", heuristic=octile, weight: float = 1.0):
    """(list of path cells, array marking the expanded cells). With goal None it expands to the end and returns (cost array, expanded cells).
    BFS counts every step as 1. Dijkstra pops by the true cost, A* by cost + weight x heuristic."""
    cost = np.full(passable.shape, np.inf)          # g: the cheapest cost from the start to the cell found so far
    cost[start] = 0.0
    expanded = np.zeros(passable.shape, dtype=bool)
    parent, heap = {start: None}, [(0.0, start)]
    while heap:
        _, cell = heapq.heappop(heap)
        if expanded[cell]:
            continue                            # a cell already expanded by a cheaper way
        expanded[cell] = True
        if cell == goal:
            path = [goal]
            while parent[path[-1]] is not None:
                path.append(parent[path[-1]])
            return path[::-1], expanded
        for next_cell, step_cost in passable_neighbors(passable, cell):
            new_cost = cost[cell] + (1.0 if method == "BFS" else step_cost)
            if new_cost < cost[next_cell]:
                cost[next_cell], parent[next_cell] = new_cost, cell
                h = heuristic(next_cell, goal) if method == "A*" else 0.0
                heapq.heappush(heap, (new_cost + weight * h, next_cell))
    return (cost, expanded) if goal is None else ([], expanded)


def path_length(path, resolution: float) -> float:
    """Length (m) of a cell path."""
    return float(np.linalg.norm(np.diff(np.array(path, dtype=float), axis=0), axis=1).sum() * resolution)
