# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b03_closed_loop.py (rewritten from the class version src/01-what-is-a-robot/b03_closed_loop.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import numpy as np

from point_robot import measure_position, move

GOAL = np.array([2.0, 1.0])
PERIOD = 0.1
GAIN = 1.5                  # go at 1.5 m/s for every 1 m of distance left (proportional control)

position = np.array([0.0, 0.0])
for step in range(80):                                             # for 8 s
    measured_xy = measure_position(position)                 # 1) sense: where am I now
    velocity_command = GAIN * (GOAL - measured_xy)           # 2) decide: go in proportion to what is left
    position = move(position, velocity_command, PERIOD)            # 3) act: move for one period
    if step % 10 == 9:
        print(f"{(step + 1) * PERIOD:3.1f} s: position {np.round(position, 3)}, distance left {np.linalg.norm(GOAL - position):.3f} m")
