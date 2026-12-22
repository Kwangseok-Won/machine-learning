# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%ED%91%9C%EB%B3%B8%EA%B3%84%ED%9A%8D.py
"""Chapter 13: sampling-based planning (PRM, RRT, RRT*) and shortcut smoothing. A point of joint space is an array of angles (rad)."""
import heapq

import numpy as np


def path_length(path: np.ndarray) -> float:
    return float(np.linalg.norm(np.diff(path, axis=0), axis=1).sum())


def reconstruct_path(points, parent, end: int) -> np.ndarray:
    """Climb back from the end point along the parents, and make it a path from the start."""
    order = [end]
    while parent[order[-1]] is not None:
        order.append(parent[order[-1]])
    return np.array([points[i] for i in order[::-1]])


def PRM(start, goal, in_collision, segment_in_collision, q_min, q_max, rng, n_samples: int = 300, n_neighbors: int = 10):
    """Roadmap: scatter points in free space, link near points that can be joined without a collision, and run Dijkstra on it.
    Point 0 is the start and point 1 the goal. Returns (path, points, edge lists)."""
    points = [np.asarray(start, float), np.asarray(goal, float)]
    while len(points) < n_samples + 2:
        q = rng.uniform(q_min, q_max)
        if not in_collision(q):
            points.append(q)
    points = np.array(points)
    edges = {i: [] for i in range(len(points))}
    for i, q in enumerate(points):
        distances = np.linalg.norm(points - q, axis=1)
        for j in np.argsort(distances)[1:n_neighbors + 1]:
            if i < j and not segment_in_collision(q, points[j]):
                edges[i].append((int(j), distances[j]))
                edges[int(j)].append((i, distances[j]))
    cost, parent, heap = {0: 0.0}, {0: None}, [(0.0, 0)]
    while heap:
        d, i = heapq.heappop(heap)
        if i == 1:
            break
        for j, length in edges[i]:
            if d + length < cost.get(j, np.inf):
                cost[j], parent[j] = d + length, i
                heapq.heappush(heap, (d + length, j))
    path = reconstruct_path(points, parent, 1) if 1 in parent else None
    return path, points, edges


def RRT(start, goal, segment_in_collision, q_min, q_max, rng, step: float = 0.2, goal_bias: float = 0.1,
        max_iter: int = 5000, star: bool = False, radius: float = 0.5):
    """Rapidly-exploring random tree. With star=True it is RRT*: it runs to the end, choosing each parent and rewiring the neighbors.
    (the path or None, the tree's points, the parent indices, the iteration count or, for RRT*, the best length after each iteration)."""
    goal = np.asarray(goal, float)
    points, parent, cost = [np.asarray(start, float)], [None], [0.0]
    goal_indices, history = [], []
    for iteration in range(1, max_iter + 1):
        # Now and then (a goal_bias share of the draws) take the goal itself, to pull the tree toward the goal
        sample = goal if rng.random() < goal_bias else rng.uniform(q_min, q_max)
        array = np.array(points)
        distances = np.linalg.norm(array - sample, axis=1)
        i = int(np.argmin(distances))                                   # the tree point nearest the sample
        new_point = sample if distances[i] <= step else array[i] + (sample - array[i]) / distances[i] * step
        if not segment_in_collision(array[i], new_point):
            new_distances = np.linalg.norm(array - new_point, axis=1)
            neighbors = np.flatnonzero(new_distances <= radius) if star else []
            # RRT*: of the neighbors, the parent is the one with the smallest 'cost to it + distance to the new point'
            i = min((j for j in neighbors if not segment_in_collision(array[j], new_point)),
                    key=lambda j: cost[j] + new_distances[j], default=i)
            points.append(new_point)
            parent.append(int(i))
            cost.append(cost[i] + new_distances[i])
            new_index = len(points) - 1
            for j in neighbors:          # rewiring: a neighbor that is cheaper by way of the new point changes its parent
                decrease = cost[j] - (cost[new_index] + new_distances[j])
                if decrease > 1e-12 and not segment_in_collision(new_point, array[j]):
                    parent[j] = new_index
                    for k in subtree(parent, int(j)):                     # the whole branch below it gets cheaper
                        cost[k] -= decrease
            if star and np.allclose(new_point, goal):
                goal_indices.append(new_index)
            elif not star and np.linalg.norm(new_point - goal) <= step and not segment_in_collision(new_point, goal):
                points.append(goal)
                parent.append(new_index)
                return reconstruct_path(points, parent, len(points) - 1), np.array(points), parent, iteration
        history.append(min((cost[k] for k in goal_indices), default=np.inf))
    if not goal_indices:
        return None, np.array(points), parent, max_iter
    best = min(goal_indices, key=lambda k: cost[k])
    return reconstruct_path(points, parent, best), np.array(points), parent, history


def subtree(parent: list, root: int) -> list[int]:
    """The indices of the root and of every point below it."""
    result = [root]
    for k in result:
        result.extend(i for i, p in enumerate(parent) if p == k)
    return result


def shortcut(path: np.ndarray, segment_in_collision, rng, attempts: int = 200) -> np.ndarray:
    """Pick two points on the path at random; if joining them straight does not collide, cut out the part between them."""
    path = np.array(path, dtype=float)
    for _ in range(attempts):
        i, j = sorted(rng.choice(len(path), size=2, replace=False))
        if j - i >= 2 and not segment_in_collision(path[i], path[j]):
            path = np.concatenate([path[:i + 1], path[j:]])
    return path
