# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/%ED%8F%AC%EC%A6%88%EA%B7%B8%EB%9E%98%ED%94%84.py
"""Chapter 11: a tool that straightens out a pose graph with least squares."""
import numpy as np
from scipy.optimize import least_squares

from pose_tools import wrap_angle


def relative_poses(poses: np.ndarray, i: np.ndarray, j: np.ndarray) -> np.ndarray:
    """For many edges at once: (x, y, angle) of poses[j] as seen from poses[i]."""
    delta = poses[j, :2] - poses[i, :2]
    c, s = np.cos(poses[i, 2]), np.sin(poses[i, 2])
    return np.column_stack([c * delta[:, 0] + s * delta[:, 1],      # rotated into the heading of i (R^T @ delta)
                            -s * delta[:, 0] + c * delta[:, 1],
                            wrap_angle(poses[j, 2] - poses[i, 2])])


def optimize_graph(initial_poses: np.ndarray, edges: list, pos_sigma: float = 0.05,
                   angle_sigma: float = 0.02) -> np.ndarray:
    """The poses that best satisfy the edges (i, j, measured relative pose). Pose 0 does not move."""
    i = np.array([e[0] for e in edges])
    j = np.array([e[1] for e in edges])
    measured = np.array([e[2] for e in edges])
    weight = np.array([1 / pos_sigma, 1 / pos_sigma, 1 / angle_sigma])

    def residuals(x: np.ndarray) -> np.ndarray:
        poses = np.vstack([initial_poses[:1], x.reshape(-1, 3)])
        diff = relative_poses(poses, i, j) - measured
        diff[:, 2] = wrap_angle(diff[:, 2])                          # 359 degrees apart is 1 degree apart
        return (diff * weight).ravel()

    result = least_squares(residuals, initial_poses[1:].ravel())
    return np.vstack([initial_poses[:1], result.x.reshape(-1, 3)])
