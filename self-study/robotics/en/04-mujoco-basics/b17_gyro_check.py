# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b17_gyro_check.py
import mujoco
import numpy as np

from gyro_data import incremental_quaternion  # the chapter 2 lab function, reused as is
from quaternion_tools import angle_between, quat_multiply

# A long box thrown at a slant in zero gravity: its angular velocity keeps changing as it wobbles
xml = """
<mujoco>
  <option gravity="0 0 0"/>
  <worldbody>
    <body name="box">
      <freejoint/>
      <geom type="box" size="0.2 0.1 0.05" mass="1"/>
      <site name="imu"/>
    </body>
  </worldbody>
  <sensor><gyro name="gyro" site="imu"/></sensor>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
timestep = model.opt.timestep
for when in ["before step", "after step"]:
    data = mujoco.MjData(model)
    data.qvel[3:6] = [0.3, 4.0, 0.5]             # initial angular velocity (rad/s)
    mujoco.mj_forward(model, data)
    q = data.body("box").xquat.copy()            # start from the initial orientation
    for _ in range(5000):                        # 0.002 s x 5000 = 10 s
        before = data.sensor("gyro").data.copy()
        mujoco.mj_step(model, data)
        if when == "before step":
            omega = before
        else:
            mujoco.mj_forward(model, data)       # recompute the sensors for the state after the step
            omega = data.sensor("gyro").data
        q = quat_multiply(q, incremental_quaternion(omega, timestep))   # accumulate with method (c) of chapter 2
    print(f"{when}: orientation accumulated from the gyro vs MuJoCo xquat: {angle_between(q, data.body('box').xquat):.5f} deg")
print("gyro after 10 s:", np.round(data.sensor("gyro").data, 3))
