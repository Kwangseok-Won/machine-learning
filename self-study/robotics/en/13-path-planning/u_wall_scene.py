# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EB%94%94%EA%B7%BF%EC%9E%A5%EB%A9%B4.py
"""Chapter 13: a plane where a U-shaped wall blocks the way, and the point robot of chapter 1 that drives by its three rules."""
import numpy as np

from pointbot import MAX_SPEED, limit_speed, move

START, GOAL = np.array([0.0, 1.0]), np.array([3.0, 1.0])
# Walls are rectangles (x_min, x_max, y_min, y_max). A U shape whose opening faces the start (left)
WALLS = np.array([[1.9, 2.0, 0.3, 1.7],      # inner wall (blocks the goal)
                  [1.0, 2.0, 1.6, 1.7],      # top arm of the U
                  [1.0, 2.0, 0.3, 0.4]])     # bottom arm of the U
SENSING_RANGE = 0.4
PERIOD, GAIN = 0.1, 1.5


def distance_to_wall(position: np.ndarray) -> tuple[float, np.ndarray]:
    """Distance to the nearest wall surface, and the unit vector from that wall toward the robot."""
    nearest_points = np.stack([np.clip(position[0], WALLS[:, 0], WALLS[:, 1]),
                               np.clip(position[1], WALLS[:, 2], WALLS[:, 3])], axis=1)
    diff = position - nearest_points
    distances = np.linalg.norm(diff, axis=1)
    i = int(np.argmin(distances))
    return float(distances[i]), diff[i] / max(distances[i], 1e-9)


def decide(position: np.ndarray) -> np.ndarray:
    """Rules 1 to 3 of chapter 1, section 1.8: toward the goal, pushed away from a wall, sideways along the wall."""
    velocity = limit_speed(GAIN * (GOAL - position))
    distance, outward = distance_to_wall(position)
    if distance > SENSING_RANGE:
        return velocity
    strength = MAX_SPEED * 2 * (1 - distance / SENSING_RANGE)
    tangent = np.array([-outward[1], outward[0]])
    if np.dot(tangent, GOAL - position) < 0:
        tangent = -tangent
    return velocity + strength * outward + strength * tangent


def run_rules(n_steps: int = 600) -> np.ndarray:
    """The path driven by the rules for n_steps steps (period 0.1 s)."""
    position, path = START.copy(), [START.copy()]
    for _ in range(n_steps):
        position = move(position, decide(position), PERIOD)
        path.append(position)
    return np.array(path)
