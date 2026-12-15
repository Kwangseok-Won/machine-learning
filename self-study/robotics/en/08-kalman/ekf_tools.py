# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/%EC%8B%A4%EC%8A%B5%EB%8F%84%EA%B5%AC.py
"""Section 8.8 lab: tools that take a log, run the EKF on it and measure the errors."""
import numpy as np

from wheel_robot import LANDMARK_R, ekf_predict, ekf_update, wrap_angle
from wheel_scene import LANDMARKS


def run_ekf(log: dict, use_landmarks: tuple[int, ...] = (0, 1, 2, 3), q_scale: float = 1.0,
            r_scale: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Predict with the odometry and update with every visible landmark. Return the estimated path and the covariance of every step."""
    x, P = np.zeros(3), np.diag([0.01**2, 0.01**2, np.deg2rad(1.0) ** 2])
    estimates, covariances = [], []
    for (distance, turn), seen in zip(log["odometry"], log["landmarks"]):
        x, P = ekf_predict(x, P, distance, turn, q_scale)
        for i, z in seen:
            if i in use_landmarks:
                x, P, _, _ = ekf_update(x, P, z, LANDMARKS[i], r_scale * LANDMARK_R)
        estimates.append(x)
        covariances.append(P)
    return np.array(estimates), np.array(covariances)


def errors(estimates: np.ndarray, true_path: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Position error (m) and heading error (rad) at every step."""
    return np.linalg.norm(estimates[:, :2] - true_path[:, :2], axis=1), wrap_angle(estimates[:, 2] - true_path[:, 2])
