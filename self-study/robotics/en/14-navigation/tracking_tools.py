# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/%EC%B6%94%EC%A2%85%EB%8F%84%EA%B5%AC.py
"""Chapter 14: path tracking (pure pursuit, Stanley) and a tool to drive a robot whose wheels follow the command late."""
import numpy as np

from motion_tools import unicycle_step, velocity_from_wheels, wheels_from_velocity, wrap_angle


def resample_path(points: np.ndarray, spacing: float = 0.05) -> np.ndarray:
    """Resample a polyline path into points at equal spacing."""
    segments = np.linalg.norm(np.diff(points, axis=0), axis=1)
    cumulative = np.concatenate([[0], np.cumsum(segments)])
    new_cumulative = np.arange(0, cumulative[-1], spacing)
    return np.column_stack([np.interp(new_cumulative, cumulative, points[:, 0]), np.interp(new_cumulative, cumulative, points[:, 1])])


def nearest_index(path: np.ndarray, position, prev: int = 0, window: int = 40) -> int:
    """The nearest path point within the window ahead of the last index (so that it never goes back)."""
    end = min(len(path), prev + window)
    return prev + int(np.argmin(np.linalg.norm(path[prev:end] - position, axis=1)))


def pure_pursuit(pose, path: np.ndarray, idx: int, lookahead: float, v: float) -> tuple[float, float]:
    """Pick the arc through the path point the look-ahead distance ahead and return (v, ω)."""
    dists = np.linalg.norm(path[idx:] - pose[:2], axis=1)
    beyond = np.nonzero(dists >= lookahead)[0]
    goal = path[idx + beyond[0]] if len(beyond) else path[-1]
    dx, dy = goal - pose[:2]
    alpha = wrap_angle(np.arctan2(dy, dx) - pose[2])     # direction of the goal measured from the robot's heading
    curvature = 2 * np.sin(alpha) / max(np.hypot(dx, dy), 1e-6)
    return v, v * curvature


def stanley(pose, path: np.ndarray, idx: int, v: float, k: float = 2.0) -> tuple[float, float]:
    """Reduce the heading error and the cross-track error together. The original formula gives the steering angle of a car's front wheels; here it is used as an angular velocity."""
    i = min(idx, len(path) - 2)
    tangent = path[i + 1] - path[i]
    path_heading = np.arctan2(tangent[1], tangent[0])
    dx, dy = pose[:2] - path[i]
    cross_track_error = np.cos(path_heading) * dy - np.sin(path_heading) * dx      # + when left of the path
    steer = wrap_angle(path_heading - pose[2]) + np.arctan2(-k * cross_track_error, v)
    return v, 2.5 * steer


def follow_path(path: np.ndarray, controller, start_pose, lag: float = 0.15, period: float = 0.1,
                seconds: float = 60.0, omega_limit: float = 2.5, localize=None) -> np.ndarray:
    """Every period call controller(pose, path, idx); the wheels follow the command lag (s) late.
    Given localize(true pose), the controller decides from the pose that function reports instead of the true pose."""
    dt = 0.01
    pose = np.array(start_pose, dtype=float)
    wheels = np.zeros(2)                                 # actual wheel angular velocities (rad/s)
    command = np.zeros(2)
    idx, trajectory = 0, [pose]
    for k in range(round(seconds / dt)):
        if k % round(period / dt) == 0:
            known_pose = localize(pose) if localize else pose
            idx = nearest_index(path, known_pose[:2], idx)
            if idx >= len(path) - 2 and np.linalg.norm(path[-1] - known_pose[:2]) < 0.1:
                break
            v, omega = controller(known_pose, path, idx)
            command = np.array(wheels_from_velocity(v, float(np.clip(omega, -omega_limit, omega_limit))))
        wheels += (command - wheels) * dt / lag              # first-order lag: the wheels follow the command slowly
        pose = unicycle_step(pose, *velocity_from_wheels(*wheels), dt)
        trajectory.append(pose)
    return np.array(trajectory)


def cross_track_errors(path: np.ndarray, trajectory: np.ndarray) -> np.ndarray:
    """Shortest distance (m) from each point of the trajectory to the path."""
    return np.array([np.min(np.linalg.norm(path - p[:2], axis=1)) for p in trajectory])
