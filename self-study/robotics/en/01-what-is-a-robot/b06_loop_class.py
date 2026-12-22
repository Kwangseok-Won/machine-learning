# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b06_loop_class.py (rewritten from the class version src/01-what-is-a-robot/b06_loop_class.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import numpy as np

from point_robot import measure_position, move


class LoopRobot:
    """A point robot that splits sense, decide and act into three methods."""

    def __init__(self, goal: np.ndarray, rng: np.random.Generator, period: float = 0.1):
        self.position = np.array([0.0, 0.0])        # true position (the robot itself does not know it)
        self.goal, self.rng, self.period = goal, rng, period
        self.ticks = 0

    def sense(self) -> np.ndarray:
        return measure_position(self.position, self.rng, noise=0.02)

    def decide(self, measured_xy: np.ndarray) -> np.ndarray:
        return 1.5 * (self.goal - measured_xy)

    def act(self, velocity_command: np.ndarray) -> None:
        self.position = move(self.position, velocity_command, self.period, self.rng, slip=0.2)

    def tick(self) -> float:
        measured_xy = self.sense()
        self.act(self.decide(measured_xy))
        self.ticks += 1
        return float(np.linalg.norm(self.goal - measured_xy))   # the distance left that the robot 'thinks' it has


robot = LoopRobot(np.array([2.0, 1.0]), np.random.default_rng(0))
while robot.tick() > 0.05:          # until the measured value is within 5 cm
    pass
print(f"Stopped after {robot.ticks} ticks ({robot.ticks * robot.period:.1f} s)")
print(f"Its true position is {np.round(robot.position, 3)}, and the true distance left is {np.linalg.norm(robot.goal - robot.position):.3f} m")
