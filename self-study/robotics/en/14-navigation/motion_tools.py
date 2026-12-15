# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/%EC%9D%B4%EB%8F%99%EB%8F%84%EA%B5%AC.py
"""Chapter 14: kinematics of the differential-drive robot. A pose is (x, y, θ) in the map frame (m, m, rad)."""
import numpy as np

WHEEL_RADIUS = 0.05     # m
WHEEL_BASE = 0.26       # m. distance between the two wheels (the same size as the chapter 8 robot)


def wrap_angle(angle):
    """Fold an angle into the range -π <= angle < π."""
    return (np.asarray(angle) + np.pi) % (2 * np.pi) - np.pi


def velocity_from_wheels(omega_left: float, omega_right: float) -> tuple[float, float]:
    """The angular velocities of the two wheels (rad/s) to the body's linear velocity v (m/s) and angular velocity ω (rad/s)."""
    left, right = omega_left * WHEEL_RADIUS, omega_right * WHEEL_RADIUS   # speed at the wheel rim (m/s)
    return (left + right) / 2, (right - left) / WHEEL_BASE


def wheels_from_velocity(v: float, omega: float) -> tuple[float, float]:
    """How fast (rad/s) the two wheels must turn to produce the desired v and ω."""
    return (v - omega * WHEEL_BASE / 2) / WHEEL_RADIUS, (v + omega * WHEEL_BASE / 2) / WHEEL_RADIUS


def unicycle_step(pose, v: float, omega: float, dt: float) -> np.ndarray:
    """The next pose after holding v and ω for dt seconds. While turning, move exactly along the arc."""
    x, y, theta = pose
    if abs(omega) < 1e-9:
        return np.array([x + v * dt * np.cos(theta), y + v * dt * np.sin(theta), theta])
    radius = v / omega
    new_theta = theta + omega * dt
    return np.array([x + radius * (np.sin(new_theta) - np.sin(theta)),
                     y - radius * (np.cos(new_theta) - np.cos(theta)),
                     float(wrap_angle(new_theta))])
