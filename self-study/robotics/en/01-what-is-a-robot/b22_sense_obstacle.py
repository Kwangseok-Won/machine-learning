# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b22_sense_obstacle.py (rewritten from the class version src/01-what-is-a-robot/b22_sense_obstacle.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import numpy as np

from avoidance_tools import sense_obstacle

for measured_xy in [np.array([0.0, 0.0]), np.array([0.5, 0.25]), np.array([0.75, 0.2])]:
    detection = sense_obstacle(measured_xy)
    if detection is None:
        print(f"{measured_xy} -> nothing sensed")
    else:
        distance, outward = detection
        print(f"{measured_xy} -> {distance:.3f} m to the surface, direction from the obstacle toward me {np.round(outward, 3)}")
