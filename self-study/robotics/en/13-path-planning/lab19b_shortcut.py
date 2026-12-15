# English rewrite of the course repository file src/13-path-planning/lab19b_shortcut.py (session 19 lab answer, commit 5a0a40f; not in the textbook repository)
"""Session 19, labs 2 and 3 answer: try shortcuts 0, 10, 50 and 200 times on the RRT path (seed 0), and compare the times of the stop-and-go trajectories."""
import numpy as np

from arm_cspace import Q_MAX, Q_MIN, segment_in_collision
from sampling_planners import RRT, path_length, shortcut
from time_parameterization import stop_and_go_trajectory

start, goal = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])
raw = RRT(start, goal, segment_in_collision, Q_MIN, Q_MAX, np.random.default_rng(0))[0]
for attempts in [0, 10, 50, 200]:
    shortened = shortcut(raw, segment_in_collision, np.random.default_rng(1), attempts=attempts)
    total_time, _ = stop_and_go_trajectory(shortened, 1.0, 2.0)          # stop at every waypoint: 1 rad/s, 2 rad/s²
    print(f"{attempts:3d} shortcut attempts: {len(shortened):2d} vertices, length {path_length(shortened):.3f} rad, time taken {total_time:.3f} s")
