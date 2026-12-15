# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b12_rrt_seeds.py
import numpy as np

from arm_cspace import Q_MAX, Q_MIN, segment_in_collision
from sampling_planners import RRT, path_length

start, goal = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])
iterations, lengths, n_below = [], [], 0
for seed in range(20):
    path, _, _, iteration = RRT(start, goal, segment_in_collision, Q_MIN, Q_MAX, np.random.default_rng(seed))
    iterations.append(iteration)
    lengths.append(path_length(path))
    n_below += bool((path[:, 1] < 0).any())          # a path that folds the elbow the other way (negative) and goes around
print(f"20 seeds: all found, samples drawn {min(iterations)} to {max(iterations)}")
print(f"Path length {min(lengths):.2f} to {max(lengths):.2f} rad (mean {np.mean(lengths):.2f})")
print(f"Paths that fold the elbow to the negative side and go around below the obstacle: {n_below}")
print("Same path again with the same seed?",
      np.array_equal(RRT(start, goal, segment_in_collision, Q_MIN, Q_MAX, np.random.default_rng(3))[0],
                     RRT(start, goal, segment_in_collision, Q_MIN, Q_MAX, np.random.default_rng(3))[0]))
