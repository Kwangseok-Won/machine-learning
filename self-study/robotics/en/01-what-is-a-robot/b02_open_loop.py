# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b02_open_loop.py (rewritten from the class version src/01-what-is-a-robot/b02_open_loop.py at commit 5a0a40f, which differs from the textbook file in the module name of the import line and in the layout of lines 7, 16 and 18)
import numpy as np

from point_robot import MAX_SPEED, move

START = np.array([0.0, 0.0])
GOAL = np.array([2.0, 1.0])
PERIOD = 0.1  # send a command every 0.1 s

# Computed only once before leaving: which direction, and how many commands to send
distance = np.linalg.norm(GOAL - START)
direction = (GOAL - START) / distance
command_count = round(distance / (MAX_SPEED * PERIOD))
print(f"Distance {distance:.3f} m: sending {command_count} commands at top speed will do")

position = START.copy()
for _ in range(command_count):  # send only the planned commands, without sensing
    position = move(position, direction * MAX_SPEED, PERIOD)
print(
    "Arrived at:",
    np.round(position, 3),
    "/ distance left to the goal:",
    round(float(np.linalg.norm(GOAL - position)), 3),
    "m",
)
