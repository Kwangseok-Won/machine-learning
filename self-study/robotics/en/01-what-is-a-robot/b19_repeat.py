# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b19_repeat.py (rewritten from the class version src/01-what-is-a-robot/b19_repeat.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import time

import mujoco
import numpy as np

from box_scene import BOX_XML

model = mujoco.MjModel.from_xml_string(BOX_XML)


def throw_once(lateral_speed: float) -> np.ndarray:
    """Drop the box while pushing it sideways, and return its position 3 seconds later."""
    data = mujoco.MjData(model)                  # start again from the initial state every time
    data.qvel[0] = lateral_speed                       # velocity of the free joint: the first three are the x, y, z directions
    while data.time < 3.0:
        mujoco.mj_step(model, data)
    return data.qpos[:3].copy()


wall_clock_start = time.perf_counter()
first = throw_once(1.0)
second = throw_once(1.0)
elapsed = time.perf_counter() - wall_clock_start
print("First run, position after 3 s:", np.round(first, 3))
print("Exactly the same as the second run?", np.array_equal(first, second))
print("Did 6 s of simulation finish within 1 s of real time?", elapsed < 1.0)

for lateral_speed in [0.5, 1.5, 2.0]:                  # trying again with only the conditions changed costs nothing too
    print(f"Side speed {lateral_speed} m/s -> x after 3 s {throw_once(lateral_speed)[0]:.3f} m")
