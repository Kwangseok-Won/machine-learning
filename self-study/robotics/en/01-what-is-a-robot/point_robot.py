# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/%EC%A0%90%EB%A1%9C%EB%B4%87.py (the course repository keeps this file as src/01-what-is-a-robot/point_robot.py, the same text at commit 5a0a40f; chapter 5's ../05-ros2-basics/pointbot.py is this rewrite line for line)
"""Chapter 1's point robot: a point on a plane that moves on velocity commands. Position in m, time in s."""
import numpy as np

MAX_SPEED = 0.5        # m/s. The fastest speed the motor can give


def limit_speed(velocity: np.ndarray, max_speed: float = MAX_SPEED) -> np.ndarray:
    """If the velocity vector is longer than the maximum, keep the direction and shrink only the length."""
    magnitude = np.linalg.norm(velocity)
    if magnitude > max_speed:
        return velocity * (max_speed / magnitude)
    return velocity


def move(position: np.ndarray, velocity_command: np.ndarray, period: float,
         rng: np.random.Generator | None = None, slip: float = 0.0) -> np.ndarray:
    """The 'true' position after following the velocity command for one period (act).

    With slip, the wheels spin in place so the robot goes less than commanded, and it drifts a little to the left of its heading.
    """
    step = limit_speed(velocity_command) * period
    if rng is not None and slip > 0:
        travel_ratio = rng.uniform(1 - slip, 1.0)        # goes only 80-100% of the command (when slip is 0.2)
        side_ratio = rng.normal(slip / 2, slip / 2)      # drifts to the left on average
        left = np.array([-step[1], step[0]])             # the heading turned left by a right angle
        step = travel_ratio * step + side_ratio * left
    return position + step


def measure_position(position: np.ndarray, rng: np.random.Generator | None = None,
                     noise: float = 0.0) -> np.ndarray:
    """The position measured by a sensor (sense). With noise, every measurement is a little off."""
    if rng is None or noise == 0:
        return position.copy()
    return position + rng.normal(0, noise, size=2)
