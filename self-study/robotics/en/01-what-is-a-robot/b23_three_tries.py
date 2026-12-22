# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b23_three_tries.py (rewritten from the class version src/01-what-is-a-robot/b23_three_tries.py at commit 5a0a40f, which adds the command-line option --obstacle-y to the textbook file and changes the module name of the import line)
import argparse
import math

import avoidance_tools
from avoidance_tools import run, summarize

parser = argparse.ArgumentParser(description="Compare the avoidance rules while moving the obstacle")
parser.add_argument("--obstacle-y", type=float, default=0.5, help="y coordinate of the obstacle center (m)")
args = parser.parse_args()
if not math.isfinite(args.obstacle_y):
    parser.error("obstacle-y must be a finite number")
avoidance_tools.OBSTACLE_CENTER[1] = args.obstacle_y

TRIALS = [("1. Head for the goal only", False, False),
          ("2. Get pushed away from the obstacle", True, False),
          ("3. Get pushed away and turn sideways", True, True)]
for name, repel, sidestep in TRIALS:
    print(name)
    print("  ", summarize(run(repel, sidestep)))
