# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b25_avoid_noisy.py (rewritten from the class version src/01-what-is-a-robot/b25_avoid_noisy.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import numpy as np

from avoidance_tools import GOAL, OBSTACLE_CENTER, OBSTACLE_RADIUS, PERIOD, run

rng = np.random.default_rng(0)
for name, sidestep in [("2. pushed away", False), ("3. pushed away and sideways", True)]:
    for condition, slip in [("noise only", 0.0), ("noise + slip", 0.2)]:
        arrival_times, collisions = [], 0
        for _ in range(20):
            path = run(True, sidestep, rng, slip, sensor_noise=0.02, n_steps=300)
            collisions += bool((np.linalg.norm(path - OBSTACLE_CENTER, axis=1) < OBSTACLE_RADIUS).any())
            reached = np.linalg.norm(path - GOAL, axis=1) < 0.05
            if reached.any():
                arrival_times.append(np.argmax(reached) * PERIOD)       # the first time it came within 5 cm of the goal
        print(f"{name}, {condition}: of 20 runs, arrived {len(arrival_times)}, collided {collisions}, "
              f"time taken {min(arrival_times):.1f} to {max(arrival_times):.1f} s")
