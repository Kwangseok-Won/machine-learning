# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b01_hello.py
import mujoco
import numpy as np

# A 0.5 m pendulum hanging from the ceiling: lift it 90 degrees to the side, then let go
xml = """
<mujoco>
  <worldbody>
    <body pos="0 0 1">
      <joint type="hinge" axis="0 1 0"/>
      <geom type="sphere" pos="0 0 -0.5" size="0.05"/>
    </body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)
data.qpos[0] = np.deg2rad(90)                    # starting angle

for _ in range(6):
    print(f"{data.time:.1f} s: angle {np.rad2deg(data.qpos[0]):6.1f} deg")
    for _ in range(100):                         # one step 0.002 s x 100 = 0.2 s
        mujoco.mj_step(model, data)
