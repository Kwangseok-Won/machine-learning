# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/%EA%B6%A4%EC%A0%81.py (class version: its docstring says section 7.13 where the textbook file says 7.12)
"""Section 7.13 hands-on: the joint angles (degrees) the arm should have at time t (seconds)."""
import numpy as np

REST_POSE = np.array([0, -95, 90, 70, 0, 0], dtype=float)
READY_POSE = np.array([30, -20, 30, 50, 0, 40], dtype=float)


def _smooth(u: float) -> float:
    """An S-shaped curve from 0 to 1 that is slow at the start and at the end."""
    u = min(max(u, 0.0), 1.0)
    return (1 - np.cos(np.pi * u)) / 2


def target_pose(t: float) -> np.ndarray:
    if t < 1.5:                                    # rest pose -> ready pose
        return REST_POSE + (READY_POSE - REST_POSE) * _smooth(t / 1.5)
    if t < 4.5:                                    # wave the hand by turning the wrist
        pose = READY_POSE.copy()
        pose[4] = 45 * np.sin(2 * np.pi * (t - 1.5) / 2.0)
        return pose
    return READY_POSE + (REST_POSE - READY_POSE) * _smooth((t - 4.5) / 1.5)
