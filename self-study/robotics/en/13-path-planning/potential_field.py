# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%ED%8D%BC%ED%85%90%EC%85%9C.py
"""Chapter 13: the potential field of the U-wall scene. The goal pulls and the walls push."""
import numpy as np

from u_wall_scene import GOAL, distance_to_wall

ATTRACTIVE_GAIN = 1.0        # how strongly the goal pulls
REPULSIVE_GAIN = 0.02        # how strongly the walls push
REPULSIVE_RANGE = 0.4        # m. A wall farther than this does not push (the sensing range of chapter 1)


def potential(position: np.ndarray) -> float:
    """Height (energy): higher the farther from the goal and the closer to a wall."""
    U = 0.5 * ATTRACTIVE_GAIN * np.sum((position - GOAL) ** 2)
    d, _ = distance_to_wall(position)
    if d < REPULSIVE_RANGE:
        U += 0.5 * REPULSIVE_GAIN * (1 / max(d, 1e-3) - 1 / REPULSIVE_RANGE) ** 2
    return U


def negative_gradient(position: np.ndarray) -> np.ndarray:
    """-∇U: the direction in which the height falls fastest, and how steeply."""
    force = ATTRACTIVE_GAIN * (GOAL - position)
    d, outward = distance_to_wall(position)
    if d < REPULSIVE_RANGE:
        d = max(d, 1e-3)
        force = force + REPULSIVE_GAIN * (1 / d - 1 / REPULSIVE_RANGE) / d**2 * outward
    return force
