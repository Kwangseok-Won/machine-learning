# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/%EC%B9%BC%EB%A7%8C%EB%8F%84%EA%B5%AC.py
"""Chapter 8: predict and update of the linear Kalman filter. The state x is a 1-D array, the rest are matrices."""
import numpy as np


def predict(x: np.ndarray, P: np.ndarray, F: np.ndarray, Q: np.ndarray,
            B: np.ndarray | None = None, u: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Look one step ahead with the motion model. The uncertainty P is carried by F and grows by Q."""
    x = F @ x if B is None else F @ x + B @ u
    P = F @ P @ F.T + Q
    return x, P


def update(x: np.ndarray, P: np.ndarray, z: np.ndarray, H: np.ndarray,
           R: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Correct with the measurement z. Return the corrected state and covariance, the innovation (measured - expected) and its covariance S."""
    innovation = z - H @ x
    S = H @ P @ H.T + R
    K = P @ H.T @ np.linalg.inv(S)          # Kalman gain
    x = x + K @ innovation
    P = (np.eye(len(x)) - K @ H) @ P
    return x, P, innovation, S
