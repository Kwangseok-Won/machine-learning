# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%ED%8C%94%EA%B3%B5%EA%B0%84.py
"""Chapter 13: check whether the two-link arm of chapter 3 hits round obstacles on a plane."""
import numpy as np

from two_link import FOREARM, UPPER_ARM

LINK_RADIUS = 0.02                            # m. The thickness (radius) of the arm's links
OBSTACLES = np.array([[0.45, 0.30, 0.10],       # (x, y, radius) m
                      [-0.20, 0.45, 0.10],
                      [0.10, -0.45, 0.12]])
Q_MIN = np.array([-np.pi, -np.pi])            # joint range (rad): shoulder, elbow
Q_MAX = np.array([np.pi, np.pi])


def joint_points(q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Joint angles (...x2) -> elbow and tip positions (...x2). Many poses can be computed at once."""
    q = np.asarray(q, dtype=float)
    elbow = UPPER_ARM * np.stack([np.cos(q[..., 0]), np.sin(q[..., 0])], axis=-1)
    q_sum = q[..., 0] + q[..., 1]
    tip = elbow + FOREARM * np.stack([np.cos(q_sum), np.sin(q_sum)], axis=-1)
    return elbow, tip


def segment_distance(a: np.ndarray, b: np.ndarray, point: np.ndarray) -> np.ndarray:
    """The shortest distance between the segment a-b and a point (...)."""
    ab, ap = b - a, point - a
    t = np.clip(np.sum(ap * ab, axis=-1) / np.maximum(np.sum(ab * ab, axis=-1), 1e-12), 0, 1)
    return np.linalg.norm(ap - t[..., None] * ab, axis=-1)


def clearance(q: np.ndarray) -> np.ndarray:
    """Distance (m) between the arm's surface and the nearest obstacle surface. Below 0 means a collision."""
    elbow, tip = joint_points(q)
    base = np.zeros_like(elbow)
    distances = []
    for x, y, r in OBSTACLES:
        center = np.array([x, y])
        d = np.minimum(segment_distance(base, elbow, center), segment_distance(elbow, tip, center))
        distances.append(d - r - LINK_RADIUS)
    return np.min(distances, axis=0)


def in_collision(q: np.ndarray) -> bool:
    return bool(clearance(q) < 0)


def segment_in_collision(q1: np.ndarray, q2: np.ndarray, resolution: float = 0.02) -> bool:
    """Cut the straight line q1 -> q2 in joint space every resolution (rad); True if any point collides."""
    count = int(np.ceil(np.linalg.norm(q2 - q1) / resolution)) + 1
    t = np.linspace(0, 1, count)[:, None]
    return bool((clearance(q1 + t * (q2 - q1)) < 0).any())


def joint_space_map(step_deg: int = 2) -> np.ndarray:
    """Sweep shoulder and elbow from -180 to 180 deg every step_deg and mark the colliding poses True."""
    angles = np.deg2rad(np.arange(-180, 181, step_deg))
    shoulder, elbow = np.meshgrid(angles, angles, indexing="ij")
    return clearance(np.stack([shoulder, elbow], axis=-1)) < 0
