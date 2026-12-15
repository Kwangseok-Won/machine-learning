# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b11_depth_ambiguity.py
import numpy as np

from camera_tools import make_camera, project
from human_model import FOREARM_LENGTH, UPPER_ARM_LENGTH, keypoints_3d
from skeleton_tools import INDEX

deg = np.deg2rad
P = make_camera([3.0, 0.0, 1.3], [0, 0, 1.2])          # one front camera
points = keypoints_3d(right_arm=[deg(120), 0, deg(-90), deg(60)])
shoulder, elbow, wrist = (points[INDEX[name]] for name in ["right_shoulder", "right_elbow", "right_wrist"])


def ray(P: np.ndarray, pixel) -> tuple[np.ndarray, np.ndarray]:  # noqa: N803
    """The 3D half-line that one pixel points along: camera center and unit direction. Found from P = [M | p]."""
    M, p = P[:, :3], P[:, 3]  # noqa: N806
    direction = np.linalg.solve(M, [pixel[0], pixel[1], 1.0])
    return -np.linalg.solve(M, p), direction / np.linalg.norm(direction)


def find_by_length(start: np.ndarray, center: np.ndarray, direction: np.ndarray, length: float) -> list[np.ndarray]:
    """Points on the ray at distance 'length' from the start point. A quadratic equation, so 0 to 2 answers."""
    b = direction @ (center - start)
    disc = b**2 - (np.sum((center - start) ** 2) - length**2)
    if disc < 0:
        return []
    return [center + (-b + sign * np.sqrt(disc)) * direction for sign in (-1, +1)]


# 1) Pushed back or forth along the ray, a point gives the same photo
center, direction = ray(P, project(P, elbow[None])[0])
pushed_elbow = elbow + 0.3 * direction                       # 30 cm farther from the camera
print("Elbow pixel:", np.round(project(P, elbow[None])[0], 2), "-> pushed 30cm away, still", np.round(project(P, pushed_elbow[None])[0], 2))
print(f"Upper arm length then: {np.linalg.norm(pushed_elbow - shoulder):.3f}m (true {UPPER_ARM_LENGTH}m)")

# 2) Knowing the bone length narrows the candidates down to two
candidates = find_by_length(shoulder, center, direction, UPPER_ARM_LENGTH)
for k, candidate in enumerate(candidates):
    _, wrist_direction = ray(P, project(P, wrist[None])[0])
    wrist_candidates = find_by_length(candidate, center, wrist_direction, FOREARM_LENGTH)
    print(f"Elbow candidate {k + 1}: {np.round(candidate, 3) + 0.0}, wrist candidates {len(wrist_candidates)} ->",
          ", ".join(str(np.round(w, 3) + 0.0) for w in wrist_candidates))
print("True elbow:", np.round(elbow, 3) + 0.0, "/ true wrist:", np.round(wrist, 3) + 0.0)
