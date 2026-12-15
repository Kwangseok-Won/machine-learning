# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/%EC%8A%AC%EB%9E%A8%EC%8B%A4%EC%8A%B5.py
"""Chapter 11 lab: make the edges of the pose graph with scan matching odometry, and find loops."""
import numpy as np

from icp_tools import icp
from pose_tools import compose_pose, matrix_pose, pose_matrix, relative_pose

LOOP_RADIUS = 1.0          # m. If estimated positions are this close, the robot may have come back to the same place
LOOP_GAP = 20              # steps. The scans right before and after are not loops
MATCH_ACCEPT = 0.12        # m. After ICP the mean distance between pairs must be below this to be trusted


def scan_matching_odometry(scans: list, wheel_increments: np.ndarray, start_pose: np.ndarray):
    """Chain the poses by matching neighboring scans with ICP, and keep those relative poses as edges."""
    poses = [start_pose]
    edges = []
    for k, increment in enumerate(wheel_increments):
        T_prev_curr, _ = icp(scans[k + 1], scans[k], pose_matrix(increment))
        rel = matrix_pose(T_prev_curr)
        edges.append((k, k + 1, rel))
        poses.append(compose_pose(poses[-1], rel))
    return np.array(poses), edges


def find_loops(poses: np.ndarray, scans: list) -> list:
    """Make loop edges from pairs of scans that came close again after a long way round, checked with ICP."""
    edges = []
    for now in range(len(poses)):
        candidates = np.arange(0, now - LOOP_GAP)
        if len(candidates) == 0:
            continue
        dist = np.linalg.norm(poses[candidates, :2] - poses[now, :2], axis=1)
        if dist.min() > LOOP_RADIUS:
            continue
        old = int(candidates[dist.argmin()])
        guess = pose_matrix(relative_pose(poses[old], poses[now]))    # a guess from the poses chained so far
        T_old_now, history = icp(scans[now], scans[old], guess)
        if history[-1] < MATCH_ACCEPT:
            edges.append((old, now, matrix_pose(T_old_now)))
    return edges
