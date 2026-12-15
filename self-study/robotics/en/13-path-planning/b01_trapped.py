# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b01_trapped.py
import numpy as np

from u_wall_scene import GOAL, distance_to_wall, run_rules

path = run_rules(n_steps=600)                     # drive for 60 s
closest_to_wall = min(distance_to_wall(p)[0] for p in path)
print(f"Position after 60 s {np.round(path[-1], 3)}, to the goal {np.linalg.norm(GOAL - path[-1]):.3f} m")
print(f"Closest to the wall {closest_to_wall:.3f} m")
last_10s = path[-100:]
print(f"Range covered in the last 10 s: x {np.ptp(last_10s[:, 0]):.3f} m, y {np.ptp(last_10s[:, 1]):.3f} m")
