"""How much longer than the shortest way can the path of the class search() get? Random maps with 10 to 40 % blocked cells.

The path of weighted A* with a consistent heuristic (octile) is at most w times as long as the shortest one. Manhattan
distance drops by 1 on a straight step (cost 1) and by at most 2 on a diagonal one (cost sqrt(2)), so Manhattan / sqrt(2)
is consistent and A* with Manhattan is weighted A* with w = sqrt(2). Prints the worst ratio that was seen.
Then the same with w = 1 and a heuristic that is admissible but not consistent: a random share of the true remaining
distance. The class search() never expands a cell twice, so it can miss the shortest way there."""

import numpy as np
from grid_search import manhattan, octile, path_length, search

CASES = {"octile, w = 1": (octile, 1.0, 1.0), "octile, w = 1.5": (octile, 1.5, 1.5), "octile, w = 2": (octile, 2.0, 2.0),
         "octile, w = 3": (octile, 3.0, 3.0), "octile, w = 5": (octile, 5.0, 5.0), "Manhattan": (manhattan, 1.0, 2**0.5)}


def two_cells(passable: np.ndarray, rng: np.random.Generator) -> tuple[tuple[int, int], tuple[int, int]] | None:
    cells = np.argwhere(passable)
    if len(cells) < 2:
        return None
    start, goal = (tuple(int(v) for v in cells[i]) for i in rng.choice(len(cells), 2, replace=False))
    return start, goal


def without_consistency() -> None:
    maps, longer, worst = 0, 0, 1.0
    for seed in range(3000):
        rng = np.random.default_rng(seed)
        size = int(rng.integers(6, 18))
        passable = rng.random((size, size)) > rng.uniform(0.1, 0.4)
        ends = two_cells(passable, rng)
        shortest = search(passable, *ends, "Dijkstra")[0] if ends else []
        if not shortest:
            continue
        maps += 1
        remaining, _ = search(passable, ends[1], None, "Dijkstra")
        estimate = np.where(np.isfinite(remaining), remaining, 0.0) * rng.random((size, size)) ** 0.3
        path, _ = search(passable, *ends, "A*", lambda cell, _, h=estimate: float(h[cell]), 1.0)
        ratio = path_length(path, 1.0) / path_length(shortest, 1.0)
        longer += ratio > 1 + 1e-9
        worst = max(worst, ratio)
    print(f"admissible but not consistent, w = 1: {longer} of {maps} paths are longer than the shortest one, at most {worst:.4f} times")


def main() -> None:
    worst, maps = dict.fromkeys(CASES, 1.0), 0
    for seed in range(100):
        rng = np.random.default_rng(seed)
        for _ in range(400):
            size = int(rng.integers(8, 26))
            passable = rng.random((size, size)) > rng.uniform(0.1, 0.4)
            ends = two_cells(passable, rng)
            shortest = search(passable, *ends, "Dijkstra")[0] if ends else []
            if not shortest:
                continue                             # start and goal are not connected
            maps += 1
            length = path_length(shortest, 1.0)
            for name, (heuristic, weight, _) in CASES.items():
                path, _ = search(passable, *ends, "A*", heuristic, weight)
                worst[name] = max(worst[name], path_length(path, 1.0) / length)
    print(f"{maps} maps with a way from start to goal")
    for name, (_, _, bound) in CASES.items():
        print(f"{name:16s} longest path {worst[name]:.4f} times the shortest, bound {bound:.4f}")
    without_consistency()


if __name__ == "__main__":
    main()
