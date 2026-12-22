# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EC%A7%80%EB%8F%84%EC%A4%80%EB%B9%84.py
"""Chapter 13: load the occupancy grid map made in chapter 11 and inflate the obstacles by the robot's size."""
import numpy as np
from scipy import ndimage

from drive_data import drive_log
from grid_tools import MAP_ORIGIN, RESOLUTION, build_map

ROBOT_RADIUS = 0.2          # m. The robot of chapter 11's room scene (a cylinder of radius 0.2 m)


def blocked_cells() -> np.ndarray:
    """The 'true poses, 85 scans' map of chapter 11, section 11.4. Occupied and unknown cells (probability 0.5 or more) count as blocked."""
    true_poses, _, scans = drive_log()
    return build_map(true_poses, scans).probability() >= 0.5


def inflate(blocked: np.ndarray, radius: float) -> np.ndarray:
    """Block every cell within radius of a blocked cell. The 'passable' cells left can hold the robot's center."""
    dist_to_wall = ndimage.distance_transform_edt(~blocked) * RESOLUTION     # per cell, the distance to the nearest blocked cell (m)
    return dist_to_wall > radius


def point_to_cell(point) -> tuple[int, int]:
    """Room coordinates (m) -> cell index (i, j)."""
    i, j = np.floor((np.asarray(point) - MAP_ORIGIN) / RESOLUTION).astype(int)
    return int(i), int(j)


def cells_to_points(cells) -> np.ndarray:
    """Cell indices -> room coordinates (m) of the cell centers."""
    return (np.asarray(cells, dtype=float) + 0.5) * RESOLUTION + MAP_ORIGIN
