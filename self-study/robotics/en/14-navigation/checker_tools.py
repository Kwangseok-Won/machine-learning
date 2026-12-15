# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/%EA%B0%90%EC%8B%9C%EB%8F%84%EA%B5%AC.py
"""Chapter 14: goal check and progress check. The values follow the defaults in the Nav2 documentation (0.25 m, 0.5 m/10 s)."""
import numpy as np


def is_goal_reached(pose, goal, xy_goal_tolerance: float = 0.25) -> bool:
    """Reached when within xy_goal_tolerance (m) of the goal position. The destinations of this chapter ignore the heading."""
    return bool(np.hypot(goal[0] - pose[0], goal[1] - pose[1]) <= xy_goal_tolerance)


class ProgressChecker:
    """Report 'stuck' when the robot has not moved even the radius (m) away from the baseline within movement_time_allowance seconds."""

    def __init__(self, required_movement_radius: float = 0.5, movement_time_allowance: float = 10.0) -> None:
        self.required_movement_radius, self.movement_time_allowance = required_movement_radius, movement_time_allowance
        self.baseline_position, self.baseline_time = None, 0.0

    def reset_baseline(self, position, t: float) -> None:
        self.baseline_position, self.baseline_time = np.array(position[:2], dtype=float), t

    def is_stuck(self, position, t: float) -> bool:
        if self.baseline_position is None or np.linalg.norm(np.asarray(position[:2]) - self.baseline_position) > self.required_movement_radius:
            self.reset_baseline(position, t)  # moved far enough: move the baseline to now
            return False
        return t - self.baseline_time > self.movement_time_allowance
