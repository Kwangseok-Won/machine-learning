# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b15_env_check.py
import platform
import sys

import matplotlib
import mujoco
import numpy as np
import scipy

print("OS         :", platform.system())
print("Python     :", sys.version.split()[0])
for name, module in [("NumPy", np), ("SciPy", scipy), ("matplotlib", matplotlib), ("MuJoCo", mujoco)]:
    print(f"{name:11s}:", module.__version__)

# Also check that it can draw without a window (render one empty scene at 64x64)
model = mujoco.MjModel.from_xml_string("<mujoco><worldbody/></mujoco>")
with mujoco.Renderer(model, 64, 64) as renderer:
    renderer.update_scene(mujoco.MjData(model))
    print("Render test:", renderer.render().shape)
