# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/%EC%A0%95%ED%95%A9%EB%8F%84%EA%B5%AC.py
"""Chapter 11: match two scans with point-to-point ICP."""
import numpy as np
from scipy.spatial import KDTree

from pose_tools import transform_points


def best_fit_transform(source: np.ndarray, target: np.ndarray) -> np.ndarray:
    """For two paired point clouds (Nx2), find with SVD the rotation and translation (3x3) that best overlay source on target."""
    source_center, target_center = source.mean(axis=0), target.mean(axis=0)
    H = (source - source_center).T @ (target - target_center)          # 2x2 covariance
    U, _, Vt = np.linalg.svd(H)
    D = np.diag([1.0, np.sign(np.linalg.det(Vt.T @ U.T))])  # rule out the mirrored answer (determinant -1)
    R = Vt.T @ D @ U.T
    T = np.eye(3)
    T[:2, :2] = R
    T[:2, 2] = target_center - R @ source_center
    return T


def icp(source: np.ndarray, target: np.ndarray, init_T: np.ndarray | None = None,
        max_iter: int = 60, pair_limit: float = 0.5, tol: float = 1e-6):
    """Return the transform T (3x3) that fits the source points onto the target points, and the mean pair distance of every iteration.

    If the source is the 'current' scan and the target the 'previous' scan, T is T_prev_curr.
    """
    tree = KDTree(target)
    T = np.eye(3) if init_T is None else init_T.copy()
    history = []
    for _ in range(max_iter):
        moved = transform_points(T, source)
        dist, idx = tree.query(moved)                     # 1) take the nearest point as the pair
        good = dist < pair_limit                          # 2) drop pairs that are too far apart
        history.append(float(np.minimum(dist, pair_limit).mean()))   # far pairs count as the limit in the mean
        delta = best_fit_transform(moved[good], target[idx[good]])   # 3) the transform that best overlays the pairs
        T = delta @ T                                     # 4) accumulate, then back to 1)
        if np.abs(delta - np.eye(3)).max() < tol:
            break
    return T, history
