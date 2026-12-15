# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EC%8B%9C%EA%B0%84%EB%A7%A4%EA%B8%B0%EA%B8%B0.py
"""Chapter 13: join the waypoints with a spline, and assign times with a trapezoidal velocity profile that keeps the velocity and acceleration limits."""
import numpy as np
from scipy.interpolate import CubicSpline


def trapezoidal_profile(distance: float, v_max: float, a_max: float):
    """Cover the distance as stop -> accelerate -> cruise -> decelerate -> stop. (time it takes, function time -> distance covered).
    If the distance is too short to reach v_max, there is no cruise phase and the profile becomes a triangle."""
    accel_time = v_max / a_max
    if distance < v_max * accel_time:                   # acceleration and deceleration alone use up the distance (triangle)
        accel_time = np.sqrt(distance / a_max)
        v_max = a_max * accel_time
    cruise_time = (distance - v_max * accel_time) / v_max
    total_time = 2 * accel_time + cruise_time

    def distance_at(t):
        t = np.clip(t, 0, total_time)
        t_remaining = total_time - t
        return np.where(t < accel_time, 0.5 * a_max * t**2,
                        np.where(t_remaining < accel_time, distance - 0.5 * a_max * t_remaining**2,
                                 0.5 * a_max * accel_time**2 + v_max * (t - accel_time)))
    return total_time, distance_at


def spline(waypoints: np.ndarray, count: int = 2000) -> np.ndarray:
    """Sample `count` dense points on a smooth curve (cubic spline) that passes through every waypoint.
    The parameter is the accumulated distance between the waypoints; at both ends the curve starts and stops with slope 0."""
    cumulative = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(waypoints, axis=0), axis=1))])
    curve = CubicSpline(cumulative, waypoints, bc_type="clamped")
    return curve(np.linspace(0, cumulative[-1], count))


def safe_spline(waypoints: np.ndarray, collides, max_rounds: int = 6) -> tuple[np.ndarray, int]:
    """If the spline cuts into an obstacle, put a midpoint between every two waypoints so that it keeps closer to the polyline.
    collides(points) is True if any of the points collides. Returns (curve, how many rounds of midpoints were put in)."""
    for rounds in range(max_rounds + 1):
        curve = spline(waypoints)
        if not collides(curve):
            return curve, rounds
        midpoints = (waypoints[:-1] + waypoints[1:]) / 2
        interleaved = np.empty((len(waypoints) + len(midpoints), waypoints.shape[1]))
        interleaved[0::2], interleaved[1::2] = waypoints, midpoints
        waypoints = interleaved
    raise RuntimeError("Could not find a safe spline. Use the polyline as it is")


def stop_and_go_trajectory(waypoints: np.ndarray, v_max: float, a_max: float):
    """One trapezoid for each segment of the polyline: stop at every waypoint, then go on. (time it takes, function time -> pose)."""
    segments = [(a, b, *trapezoidal_profile(np.linalg.norm(b - a), v_max, a_max)) for a, b in zip(waypoints[:-1], waypoints[1:])]
    start_times = np.concatenate([[0], np.cumsum([segment[2] for segment in segments])])

    def pose(t: float) -> np.ndarray:
        k = min(int(np.searchsorted(start_times, t, side="right")) - 1, len(segments) - 1)
        a, b, _, distance_at = segments[max(k, 0)]
        ratio = distance_at(t - start_times[max(k, 0)]) / max(np.linalg.norm(b - a), 1e-12)
        return a + ratio * (b - a)
    return float(start_times[-1]), pose
