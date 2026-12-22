# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/%ED%94%BC%ED%95%98%EA%B8%B0%EB%8F%84%EA%B5%AC.py (the course repository keeps this file as src/01-what-is-a-robot/avoidance_tools.py at commit 5a0a40f, the same text except for the module name of the import line)
"""Section 1.8 lab: tools that run the sense, decide and act loop on a plane with one obstacle."""
import numpy as np

from point_robot import MAX_SPEED, limit_speed, measure_position, move

START, GOAL = np.array([0.0, 0.0]), np.array([2.0, 1.0])
OBSTACLE_CENTER, OBSTACLE_RADIUS = np.array([1.0, 0.5]), 0.25    # one round pillar (in the middle of the straight path)
SENSING_RANGE = 0.4         # the sensor notices the obstacle within this distance (m) of its surface
PERIOD, GAIN = 0.1, 1.5


def sense_obstacle(measured_xy: np.ndarray) -> tuple[float, np.ndarray] | None:
    """Sense: within range, (distance to the surface, unit vector from the obstacle toward the robot); otherwise None."""
    diff = measured_xy - OBSTACLE_CENTER
    center_distance = np.linalg.norm(diff)
    surface_distance = center_distance - OBSTACLE_RADIUS
    if surface_distance > SENSING_RANGE:
        return None
    return surface_distance, diff / center_distance


def decide(measured_xy: np.ndarray, detection: tuple[float, np.ndarray] | None,
           repel: bool, sidestep: bool) -> np.ndarray:
    """Decide: pick this period's velocity command with a few rules."""
    velocity = limit_speed(GAIN * (GOAL - measured_xy))                # rule 1: toward the goal (proportional control)
    if detection is None:
        return velocity
    distance, outward = detection
    strength = MAX_SPEED * 2 * (1 - distance / SENSING_RANGE)            # grows from 0 to 1 m/s as it gets closer
    if repel:
        velocity = velocity + strength * outward                            # rule 2: away from the obstacle
    if sidestep:
        tangent = np.array([-outward[1], outward[0]])                  # the outward direction turned left by a right angle
        if np.dot(tangent, GOAL - measured_xy) < 0:
            tangent = -tangent                                     # pick the tangent direction that gets closer to the goal
        velocity = velocity + strength * tangent                            # rule 3: slip past along the edge of the obstacle
    return velocity


def run(repel: bool, sidestep: bool, rng: np.random.Generator | None = None,
        slip: float = 0.0, sensor_noise: float = 0.0, n_steps: int = 150) -> np.ndarray:
    """Go around the loop n_steps times and return the positions passed as an (n_steps+1, 2) array."""
    position, path = START.copy(), [START.copy()]
    for _ in range(n_steps):
        measured_xy = measure_position(position, rng, sensor_noise)              # sense 1: my position
        detection = sense_obstacle(measured_xy)                               # sense 2: the obstacle
        velocity_command = decide(measured_xy, detection, repel, sidestep)         # decide
        position = move(position, velocity_command, PERIOD, rng, slip)   # act
        path.append(position)
    return np.array(path)


def summarize(path: np.ndarray) -> str:
    """One line on whether the path hit the obstacle and whether it reached the goal."""
    closest = (np.linalg.norm(path - OBSTACLE_CENTER, axis=1) - OBSTACLE_RADIUS).min()
    remaining_distance = np.linalg.norm(GOAL - path[-1])
    status = "[X] collision" if closest < 0 else ("[O] arrived" if remaining_distance < 0.05 else "[!] did not get there")
    return f"{status}: closest to the obstacle surface {closest:+.3f} m, to the goal {remaining_distance:.3f} m"
