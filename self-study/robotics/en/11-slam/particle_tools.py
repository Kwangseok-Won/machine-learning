# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/%EC%9E%85%EC%9E%90%EB%8F%84%EA%B5%AC.py
"""Chapter 11: find the position with a particle filter when the map is known (MCL)."""
import numpy as np
from scipy.ndimage import distance_transform_edt

from grid_tools import MAP_ORIGIN, MAP_SIZE, RESOLUTION
from pose_tools import wrap_angle

MEAS_SIGMA = 0.3             # m. A scan point this far off a wall of the map is taken as common
MOTION_NOISE = (0.03, 0.02)  # noise sprinkled on the particles every step: distance (m), heading (rad)


def distance_table(occupancy: np.ndarray) -> np.ndarray:
    """Distance (m) from every cell to the nearest occupied cell. Computed in advance to see quickly how close scan points lie to the walls."""
    return distance_transform_edt(occupancy < 0.65) * RESOLUTION


def scatter_particles(count: int, occupancy: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Scatter particles (x, y, angle) evenly over the cells that are surely free. For when the position is not known at all."""
    free_cells = np.argwhere(occupancy < 0.2)
    chosen = free_cells[rng.integers(len(free_cells), size=count)]
    xy = MAP_ORIGIN + (chosen + rng.random((count, 2))) * RESOLUTION
    return np.column_stack([xy, rng.uniform(-np.pi, np.pi, count)])


def move_particles(particles: np.ndarray, increment, rng: np.random.Generator) -> np.ndarray:
    """Apply the wheel odometry increment to every particle in the frame of its own heading, and sprinkle noise."""
    n = len(particles)
    forward = increment[0] + rng.normal(0, MOTION_NOISE[0], n)
    left = increment[1] + rng.normal(0, MOTION_NOISE[0], n)
    turn = increment[2] + rng.normal(0, MOTION_NOISE[1], n)
    c, s = np.cos(particles[:, 2]), np.sin(particles[:, 2])
    return np.column_stack([particles[:, 0] + c * forward - s * left,
                            particles[:, 1] + s * forward + c * left,
                            wrap_angle(particles[:, 2] + turn)])


def particle_weights(particles: np.ndarray, scan: np.ndarray, dist_table: np.ndarray) -> np.ndarray:
    """Score every particle by 'if the scan had been measured here, how close would its points lie to the walls'."""
    c, s = np.cos(particles[:, 2])[:, None], np.sin(particles[:, 2])[:, None]
    x = particles[:, 0:1] + c * scan[:, 0] - s * scan[:, 1]       # (particles, points)
    y = particles[:, 1:2] + s * scan[:, 0] + c * scan[:, 1]
    i = np.floor((x - MAP_ORIGIN[0]) / RESOLUTION).astype(int)
    j = np.floor((y - MAP_ORIGIN[1]) / RESOLUTION).astype(int)
    inside = (i >= 0) & (i < MAP_SIZE[0]) & (j >= 0) & (j < MAP_SIZE[1])
    d = np.where(inside, dist_table[np.clip(i, 0, MAP_SIZE[0] - 1), np.clip(j, 0, MAP_SIZE[1] - 1)], 1.0)
    log_score = -0.5 * (np.minimum(d, 0.5) / MEAS_SIGMA) ** 2      # so that one point far off does not spoil everything
    log_score = log_score.sum(axis=1)
    w = np.exp(log_score - log_score.max())
    return w / w.sum()


def resample(particles: np.ndarray, weights: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Draw the particles again in proportion to their weights (systematic resampling: in one go with an evenly spaced comb)."""
    n = len(particles)
    comb = (rng.random() + np.arange(n)) / n
    idx = np.searchsorted(np.cumsum(weights), comb)
    return particles[np.minimum(idx, n - 1)].copy()
