# English rewrite of the course repository file src/13-path-planning/lab20a_margin.py (session 20 lab answer, commit 5a0a40f; not in the textbook repository)
"""Session 20, lab 1 answer: change the planning margin to 0, 30 and 60 mm and compare planning and execution (about 12 s).

lab_planner.plan stops with a TypeError in shortcut when RRT finds no path (path None).
So this file spells out the three lines of plan and reports the case of no path separately.
"""
import numpy as np

from execution_tools import execute
from lab_planner import A_MAX, V_MAX
from lab_scene import GOAL_POSE, JOINT_LIMITS, START_POSE, CollisionChecker
from sampling_planners import RRT, path_length, shortcut
from time_parameterization import stop_and_go_trajectory

for margin, max_iter in [(0.0, 8000), (0.03, 8000), (0.06, 8000)]:
    checker = CollisionChecker(margin)
    rng = np.random.default_rng(0)                    # the same random numbers as plan(seed=0)
    raw, tree, _, iteration = RRT(START_POSE, GOAL_POSE, checker.segment_in_collision, JOINT_LIMITS[:, 0], JOINT_LIMITS[:, 1],
                                  rng, step=0.3, max_iter=max_iter)
    prefix = f"Margin {margin * 1000:2.0f} mm, at most {max_iter} iterations"
    if raw is None:                                     # the original plan stops here
        print(f"{prefix}: no path found within {max_iter} iterations ({len(tree)} tree points)")
        continue
    shortened = shortcut(raw, checker.segment_in_collision, rng)
    total_time, pose = stop_and_go_trajectory(shortened, V_MAX, A_MAX)
    log = execute(pose, duration=total_time + 0.5)
    print(f"{prefix}: RRT iterations {iteration}, path {path_length(shortened):.3f} rad, {total_time:.2f} s / smallest distance during execution "
          f"{log['distance'].min() * 1000:.1f} mm, {int((log['contacts'] > 0).sum())} steps touching a pillar")
