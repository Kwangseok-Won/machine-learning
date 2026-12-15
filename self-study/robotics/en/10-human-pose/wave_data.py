# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/%EC%86%90%ED%9D%94%EB%93%A4%EA%B8%B0%EB%8D%B0%EC%9D%B4%ED%84%B0.py
"""Chapter 10 hands-on: true 3D keypoints of a person waving a hand, and noisy pixels measured by two cameras (example data)."""
import numpy as np

from camera_tools import make_camera, project
from human_model import keypoints_3d

FPS = 30
TIMES = np.arange(0, 4, 1 / FPS)          # 4 s, 120 frames
CAMERAS = [make_camera([3.0, 1.2, 1.3], [0, 0, 1.2]),     # in front of the person, to the left
           make_camera([3.0, -1.2, 1.3], [0, 0, 1.2])]    # in front of the person, to the right


def right_arm_angles(t: float) -> list[float]:
    """[abduction, flexion, rotation, elbow] (rad). The elbow waves at 1.5 Hz and the shoulder slowly rises and falls."""
    return [np.deg2rad(120 + 8 * np.sin(2 * np.pi * 0.5 * t)), 0.0, np.deg2rad(-90),
            np.deg2rad(60 + 35 * np.sin(2 * np.pi * 1.5 * t))]


def true_keypoints() -> np.ndarray:
    """17x3 keypoints for every frame. Shape (120, 17, 3)."""
    return np.array([keypoints_3d(right_arm=right_arm_angles(t), left_arm=[np.deg2rad(10), 0, 0, np.deg2rad(20)])
                     for t in TIMES])


def measured_pixels(noise_px: float = 2.0, seed: int = 0) -> list[np.ndarray]:
    """(120, 17, 2) pixels for each camera. Normally distributed noise imitates the jitter of the detector."""
    rng = np.random.default_rng(seed)
    truth = true_keypoints()
    return [np.array([project(P, points) for points in truth]) + rng.normal(0, noise_px, (len(TIMES), 17, 2))
            for P in CAMERAS]
