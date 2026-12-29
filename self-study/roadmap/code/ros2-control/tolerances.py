"""The ros2_control loop in miniature: read, update, write. One joint, four runs."""
import math

RATE = 100    # update_rate, Hz
POINTS = [(0.0, 0.0, 0.0), (1.0, 0.5, 0.3), (2.0, 0.6, 0.0)]    # time s, position rad, speed rad/s
END = POINTS[-1][0]


def target(t):
    """The cubic between the two points around t. After the last point: the last position."""
    if t >= END:
        return POINTS[-1][1]
    i = max(k for k, point in enumerate(POINTS) if point[0] <= t)
    (t0, p0, v0), (t1, p1, v1) = POINTS[i], POINTS[i + 1]
    span, s = t1 - t0, t - t0
    c2 = (3 * (p1 - p0) - (2 * v0 + v1) * span) / span**2
    c3 = (2 * (p0 - p1) + (v0 + v1) * span) / span**3
    return p0 + v0 * s + c2 * s**2 + c3 * s**3


class Mock:
    """mock_components/GenericSystem: the command of the last write comes back as the state."""

    def __init__(self):
        self.state, self.command = 0.0, 0.0

    def read(self):
        self.state = self.command
        return self.state

    def write(self, command):
        self.command = command


class Servo:
    """The fake servo of this chapter: it follows with a time constant of 0.05 s. It can meet a wall."""

    def __init__(self, wall=math.inf):
        self.state, self.wall = 0.0, wall

    def read(self):
        return self.state

    def write(self, command):
        for _ in range(1000 // RATE):    # steps of 1 ms until the next read
            self.state = min(self.state + (command - self.state) * 0.001 / 0.05, self.wall)


def run(hardware, path=0.0, goal=0.0, goal_time=10.0):
    """The checks of the joint_trajectory_controller. A tolerance of 0 means: do not check."""
    largest, cycle = 0.0, 0
    while True:
        t = cycle / RATE
        error = target(t) - hardware.read()    # read
        largest = max(largest, abs(error))
        if t < END and path > 0 and abs(error) > path:    # update: first the checks
            return "PATH_TOLERANCE_VIOLATED", t, error, largest
        if t >= END:
            if goal == 0 or abs(error) <= goal:
                return "SUCCESSFUL", t, error, largest
            if t - END > goal_time:
                return "GOAL_TOLERANCE_VIOLATED", t, error, largest
        hardware.write(target(t + 1 / RATE))    # write: the target of the next cycle
        cycle += 1


set_by_hand = {"path": 0.05, "goal": 0.01, "goal_time": 0.5}
runs = [
    ("mock, tolerances set", Mock(), set_by_hand),
    ("servo, tolerances set", Servo(), set_by_hand),
    ("servo at a wall, defaults", Servo(wall=0.4), {}),
    ("servo at a wall, tolerances set", Servo(wall=0.4), set_by_hand),
]
print(f"{'':32}{'result':25}{'time':>6}{'error then':>12}{'largest':>9}")
for name, hardware, tolerances in runs:
    result, t, error, largest = run(hardware, **tolerances)
    print(f"{name:32}{result:25}{t:5.2f}s{error:9.3f}rad{largest:9.3f}")
