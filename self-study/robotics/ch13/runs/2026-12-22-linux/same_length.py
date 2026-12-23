"""Do Dijkstra and A* find the same way in b05 and b07, or only one of the same length?"""

import numpy as np
from grid_search import path_length, search
from grid_tools import RESOLUTION
from map_prep import ROBOT_RADIUS, blocked_cells, inflate, point_to_cell


def main() -> None:
    passable = inflate(blocked_cells(), ROBOT_RADIUS)
    for name, start, goal in (("b05", (6.0, 1.7), (3.7, 6.7)), ("b07", (9.0, 7.2), (1.5, 0.4))):
        cells = [np.array(search(passable, point_to_cell(start), point_to_cell(goal), method)[0]) for method in ("Dijkstra", "A*")]
        lengths = [round(path_length(c, RESOLUTION), 6) for c in cells]
        print(f"{name}: Dijkstra {len(cells[0]) - 1} steps, {lengths[0]} m; A* {len(cells[1]) - 1} steps, {lengths[1]} m; "
              f"cells that differ {int((cells[0] != cells[1]).any(axis=1).sum())} of {len(cells[0])}")


if __name__ == "__main__":
    main()
