# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/%EC%BF%BC%ED%84%B0%EB%8B%88%EC%96%B8%EB%8F%84%EA%B5%AC.py
"""A small set of tools for quaternions in [w, x, y, z] order (real part first)."""
import numpy as np


def axis_angle_quaternion(axis, angle_deg: float) -> np.ndarray:
    """Unit quaternion that rotates by angle_deg about axis."""
    k = np.asarray(axis, dtype=float)
    k = k / np.linalg.norm(k)
    half_angle = np.deg2rad(angle_deg) / 2
    return np.concatenate([[np.cos(half_angle)], np.sin(half_angle) * k])


def quat_multiply(q1: np.ndarray, q2: np.ndarray) -> np.ndarray:
    """Hamilton product. quat_multiply(q1, q2) equals rotating by q2 first, then by q1."""
    w1, x1, y1, z1 = q1
    w2, x2, y2, z2 = q2
    return np.array([
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
    ])


def conjugate(q: np.ndarray) -> np.ndarray:
    """Flip the sign of the imaginary part. For a unit quaternion this is the opposite rotation."""
    return np.array([q[0], -q[1], -q[2], -q[3]])


def rotate_vector(q: np.ndarray, v) -> np.ndarray:
    """Rotate the 3D vector v by q: q * (0, v) * conjugate(q)."""
    pure = np.concatenate([[0.0], np.asarray(v, dtype=float)])
    return quat_multiply(quat_multiply(q, pure), conjugate(q))[1:]


def angle_between(q1: np.ndarray, q2: np.ndarray) -> float:
    """How many degrees apart two orientations are. q and -q are the same orientation, so use the absolute dot product."""
    dot = abs(float(np.dot(q1, q2)))
    return float(np.rad2deg(2 * np.arccos(min(dot, 1.0))))


def normalize(q: np.ndarray) -> np.ndarray:
    """Scale to length 1."""
    return q / np.linalg.norm(q)
