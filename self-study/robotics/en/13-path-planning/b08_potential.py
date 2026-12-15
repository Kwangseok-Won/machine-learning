# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b08_potential.py
import numpy as np

from pointbot import limit_speed
from potential_field import negative_gradient, potential
from u_wall_scene import GOAL, START, distance_to_wall

PERIOD = 0.01                                         # near the walls the slope is steep, so take small steps
position = START.copy()
for _ in range(6000):                                 # roll down the slope for 60 s
    position = position + limit_speed(negative_gradient(position)) * PERIOD
print(f"Position after 60 s {np.round(position, 3)}, to the goal {np.linalg.norm(GOAL - position):.3f} m, "
      f"to the wall {distance_to_wall(position)[0]:.3f} m")
print(f"Downhill strength at that spot {np.linalg.norm(negative_gradient(position)):.6f}")

# Is that spot really a 'dip'? Compare it with the heights of eight directions on a 1 cm ring around it
ring = [position + 0.01 * np.array([np.cos(a), np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
print(f"Height: at the spot {potential(position):.5f}, lowest on the 1 cm ring {min(potential(p) for p in ring):.5f}")
print("Are all eight ring points higher?", all(potential(p) > potential(position) for p in ring))
print(f"Height: goal {potential(GOAL):.5f}")
