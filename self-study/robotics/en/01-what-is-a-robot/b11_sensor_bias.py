# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b11_sensor_bias.py (rewritten from the class version src/01-what-is-a-robot/b11_sensor_bias.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import numpy as np

from point_robot import measure_position, move

GOAL = np.array([2.0, 1.0])
PERIOD, GAIN = 0.1, 1.5
rng = np.random.default_rng(0)

for bias_x in [0.0, 0.05]:
    position = np.array([0.0, 0.0])
    for _ in range(80):
        measured_xy = measure_position(position, rng, 0.02) + np.array([bias_x, 0.0])   # every measurement is off toward x
        position = move(position, GAIN * (GOAL - measured_xy), PERIOD, rng, 0.2)
    print(f"Sensor x bias {bias_x:.2f} m -> stopped at {np.round(position, 3)}, x offset from the goal {position[0] - GOAL[0]:+.3f} m")
