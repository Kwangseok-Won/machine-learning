# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EA%B2%A9%EC%9E%90%EB%8F%84%EA%B5%AC.py (the same file as chapter 11's; this rewrite is ../11-slam/grid_tools.py line for line)
"""Chapter 11: an occupancy grid map updated with log-odds."""
import numpy as np

from pose_tools import pose_matrix, transform_points

RESOLUTION = 0.05            # m. Side of one cell
MAP_ORIGIN = (-0.5, -0.5)    # m. Room coordinates of the grid's lower-left corner
MAP_SIZE = (220, 180)        # cells (x direction, y direction): 11 m x 9 m
OCCUPIED_EVIDENCE = 0.85     # log-odds added to a cell where a ray ended (evidence worth probability 0.7)
FREE_EVIDENCE = -0.4         # log-odds added to a cell a ray passed through (evidence worth probability 0.4)
LOG_ODDS_LIMIT = 5.0         # clipped at ±5 so that the map never becomes too sure


def log_odds(prob):
    return np.log(prob / (1 - prob))


def to_probability(log_odds_value):
    return 1 - 1 / (1 + np.exp(log_odds_value))


class OccupancyGrid:
    def __init__(self) -> None:
        self.values = np.zeros(MAP_SIZE)         # log-odds 0 = probability 0.5 = unknown

    def cell_index(self, points: np.ndarray) -> np.ndarray:
        """Indices (flattened to one line) of the cells holding the points (Nx2) in the room frame. Points outside the map are left out."""
        i, j = np.floor((points - MAP_ORIGIN) / RESOLUTION).astype(int).T
        inside = (i >= 0) & (i < MAP_SIZE[0]) & (j >= 0) & (j < MAP_SIZE[1])
        return np.ravel_multi_index((i[inside], j[inside]), MAP_SIZE)

    def insert_scan(self, pose, scan: np.ndarray) -> None:
        """With a scan (points in the robot frame) measured at the pose, push the cells passed through toward free and the end cells toward occupied."""
        pose = np.asarray(pose, dtype=float)
        endpoints = transform_points(pose_matrix(pose), scan)
        lengths = np.linalg.norm(scan, axis=1)
        # Along every ray, put a point every half cell to find the cells it passed (up to just before the end cell)
        steps = np.arange(0, lengths.max(), RESOLUTION / 2)
        ratios = steps[None, :] / lengths[:, None]
        passed = steps[None, :] < (lengths[:, None] - RESOLUTION)
        samples = pose[:2] + ratios[..., None] * (endpoints - pose[:2])[:, None, :]
        # In one scan the same cell counts only once. Cells where a ray ended are taken out of the free cells
        occupied_cells = np.unique(self.cell_index(endpoints))
        free_cells = np.setdiff1d(self.cell_index(samples[passed]), occupied_cells)
        flat = self.values.reshape(-1)                 # a window that sees the same memory as one dimension
        flat[free_cells] += FREE_EVIDENCE
        flat[occupied_cells] += OCCUPIED_EVIDENCE
        np.clip(self.values, -LOG_ODDS_LIMIT, LOG_ODDS_LIMIT, out=self.values)

    def probability(self) -> np.ndarray:
        return to_probability(self.values)

    def extent(self) -> list[float]:
        """The extent for imshow: matches the plot axes to room coordinates (m)."""
        x0, y0 = MAP_ORIGIN
        return [x0, x0 + MAP_SIZE[0] * RESOLUTION, y0, y0 + MAP_SIZE[1] * RESOLUTION]


def build_map(poses, scans: list) -> OccupancyGrid:
    """Build one map by inserting, at every pose, the scan of that moment."""
    grid = OccupancyGrid()
    for pose, scan in zip(poses, scans):
        grid.insert_scan(pose, scan)
    return grid
