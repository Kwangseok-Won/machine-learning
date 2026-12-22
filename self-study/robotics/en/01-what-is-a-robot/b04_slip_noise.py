# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b04_slip_noise.py (rewritten from the class version src/01-what-is-a-robot/b04_slip_noise.py at commit 5a0a40f, which adds the command-line options --slip and --noise to the textbook file and changes the module name of the import line)
import argparse

import numpy as np

from point_robot import MAX_SPEED, measure_position, move

START, GOAL = np.array([0.0, 0.0]), np.array([2.0, 1.0])
PERIOD, GAIN = 0.1, 1.5
parser = argparse.ArgumentParser(description="Compare the errors of the open loop and the closed loop")
parser.add_argument("--slip", type=float, default=0.2, help="slip ratio (0 to 1)")
parser.add_argument("--noise", type=float, default=0.02, help="standard deviation of the position sensor noise (m)")
args = parser.parse_args()
if not 0 <= args.slip <= 1 or not np.isfinite(args.noise) or args.noise < 0:
    parser.error("slip must be between 0 and 1, and noise must be a finite number of 0 or more")
SLIP, SENSOR_NOISE = args.slip, args.noise


def open_loop(rng: np.random.Generator) -> np.ndarray:
    direction = (GOAL - START) / np.linalg.norm(GOAL - START)
    position = START.copy()
    for _ in range(round(np.linalg.norm(GOAL - START) / (MAX_SPEED * PERIOD))):
        position = move(position, direction * MAX_SPEED, PERIOD, rng, SLIP)
    return position


def closed_loop(rng: np.random.Generator) -> np.ndarray:
    position = START.copy()
    for _ in range(80):
        measured_xy = measure_position(position, rng, SENSOR_NOISE)
        position = move(position, GAIN * (GOAL - measured_xy), PERIOD, rng, SLIP)
    return position


rng = np.random.default_rng(0)
for name, method in [("open loop", open_loop), ("closed loop", closed_loop)]:
    errors = np.array([np.linalg.norm(GOAL - method(rng)) for _ in range(20)])   # repeat 20 times
    print(f"{name}: distance left to the goal, mean {errors.mean():.3f} m, largest {errors.max():.3f} m")
