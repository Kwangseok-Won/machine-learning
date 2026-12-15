# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/%EB%B0%94%ED%80%B4%EB%A1%9C%EB%B4%87.py
"""Chapter 8: EKF parts for a robot with two wheels. The state is [x, y, θ] in the map frame (m, m, rad)."""
import numpy as np


def wrap_angle(angle: float | np.ndarray) -> float | np.ndarray:
    """Fold an angle into the range -π <= angle < π."""
    return (angle + np.pi) % (2 * np.pi) - np.pi


def move(state: np.ndarray, distance: float, turn: float) -> np.ndarray:
    """Motion model f: move by the distance (m) and the turn (rad) that the odometry reported."""
    x, y, theta = state
    mid_heading = theta + turn / 2                       # assume the robot moved along the heading halfway through the turn
    return np.array([x + distance * np.cos(mid_heading), y + distance * np.sin(mid_heading), wrap_angle(theta + turn)])


def motion_jacobian(state: np.ndarray, distance: float, turn: float) -> tuple[np.ndarray, np.ndarray]:
    """F = ∂f/∂state, V = ∂f/∂[distance, turn]."""
    mid_heading = state[2] + turn / 2
    c, s = np.cos(mid_heading), np.sin(mid_heading)
    F = np.array([[1, 0, -distance * s],
                  [0, 1, distance * c],
                  [0, 0, 1]])
    V = np.array([[c, -distance * s / 2],
                  [s, distance * c / 2],
                  [0, 1]])
    return F, V


def motion_noise(state: np.ndarray, distance: float, turn: float) -> np.ndarray:
    """Carry the odometry noise (5% of the distance; 5% of the turn + 0.05 rad per metre) into the state space as Q."""
    M = np.diag([(0.05 * abs(distance) + 1e-4) ** 2, (0.05 * abs(turn) + 0.05 * abs(distance)) ** 2])
    _, V = motion_jacobian(state, distance, turn)
    return V @ M @ V.T


def observe_landmark(state: np.ndarray, landmark: np.ndarray) -> np.ndarray:
    """Measurement model h: [range (m), bearing (rad)] of the landmark as seen from the robot."""
    dx, dy = landmark[0] - state[0], landmark[1] - state[1]
    return np.array([np.hypot(dx, dy), wrap_angle(np.arctan2(dy, dx) - state[2])])


def landmark_jacobian(state: np.ndarray, landmark: np.ndarray) -> np.ndarray:
    """H = ∂h/∂state."""
    dx, dy = landmark[0] - state[0], landmark[1] - state[1]
    q = dx**2 + dy**2
    r = np.sqrt(q)
    return np.array([[-dx / r, -dy / r, 0],
                     [dy / q, -dx / q, -1]])


def ekf_predict(x: np.ndarray, P: np.ndarray, distance: float, turn: float,
                q_scale: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    F, _ = motion_jacobian(x, distance, turn)
    return move(x, distance, turn), F @ P @ F.T + q_scale * motion_noise(x, distance, turn)


def ekf_update(x: np.ndarray, P: np.ndarray, z: np.ndarray, landmark: np.ndarray,
               R: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    H = landmark_jacobian(x, landmark)
    innovation = z - observe_landmark(x, landmark)
    innovation[1] = wrap_angle(innovation[1])              # the bearing difference must be folded into -π..π too
    S = H @ P @ H.T + R
    K = P @ H.T @ np.linalg.inv(S)
    x = x + K @ innovation
    x[2] = wrap_angle(x[2])
    P = (np.eye(3) - K @ H) @ P
    return x, P, innovation, S


LANDMARK_R = np.diag([0.05**2, np.deg2rad(2.0) ** 2])     # range noise 0.05 m, bearing noise 2 degrees
