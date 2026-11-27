# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/%EC%9E%90%EC%9D%B4%EB%A1%9C%EB%8D%B0%EC%9D%B4%ED%84%B0.py
"""Section 2.11 lab: a gyro (angular velocity) signal made up for the examples, and its true orientation."""
import numpy as np

from quaternion_tools import quat_multiply

PERIOD = 0.01                         # 100 Hz: 100 measurements per second
TIMES = np.arange(0, 10, PERIOD)      # 1000 measurements over 10 seconds


def angular_velocity(t: float) -> np.ndarray:
    """Angular velocity (rad/s) in body coordinates. A motion made up for the examples, not real sensor values."""
    return np.array([0.8 * np.sin(1.3 * t),
                     0.6 * np.cos(0.9 * t),
                     0.5 + 0.3 * np.sin(0.5 * t)])


def incremental_quaternion(omega: np.ndarray, dt: float) -> np.ndarray:
    """Rotation after turning at angular velocity omega for dt seconds. Rotation vector = angular velocity x time."""
    rotation_vector = omega * dt
    angle = np.linalg.norm(rotation_vector)
    if angle < 1e-12:
        return np.array([1.0, 0.0, 0.0, 0.0])
    return np.concatenate([[np.cos(angle / 2)], np.sin(angle / 2) * rotation_vector / angle])


def true_orientation(subdivisions: int = 100) -> np.ndarray:
    """Reference orientation integrated with each period cut into `subdivisions` small pieces. 1001 entries including the start."""
    q = np.array([1.0, 0.0, 0.0, 0.0])
    result = [q]
    small_dt = PERIOD / subdivisions
    for t in TIMES:
        for i in range(subdivisions):
            q = quat_multiply(q, incremental_quaternion(angular_velocity(t + (i + 0.5) * small_dt), small_dt))
        result.append(q)
    return np.array(result)
