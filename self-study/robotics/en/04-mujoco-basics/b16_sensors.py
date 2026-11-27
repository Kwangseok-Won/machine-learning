# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b16_sensors.py
import mujoco
import numpy as np

xml = """
<mujoco>
  <worldbody>
    <geom type="plane" size="2 2 0.1"/>
    <body name="box" pos="0 0 0.4">
      <freejoint/>
      <geom type="box" size="0.1 0.1 0.05" mass="1"/>
      <site name="imu" pos="0 0 0"/>
      <site name="bottom" pos="0 0 -0.05" type="box" size="0.1 0.1 0.01"/>
    </body>
    <body name="arm" pos="1 0 1">
      <joint name="shoulder" type="hinge" axis="0 1 0"/>
      <geom type="capsule" fromto="0 0 0 0.4 0 0" size="0.02" mass="0.5"/>
    </body>
  </worldbody>
  <sensor>
    <accelerometer name="accel" site="imu"/>
    <gyro          name="gyro" site="imu"/>
    <touch         name="touch"   site="bottom"/>
    <framepos      name="box_pos" objtype="body" objname="box"/>
    <jointpos      name="shoulder_angle" joint="shoulder"/>
    <jointvel      name="shoulder_vel" joint="shoulder"/>
  </sensor>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)
print("sensors:", model.nsensor, "/ sensordata length:", model.nsensordata)
print("slots per sensor:", model.sensor_dim, "/ start index:", model.sensor_adr)


def read_sensor(name: str) -> np.ndarray:
    return np.round(data.sensor(name).data, 2) + 0.0


for t_end in [0.1, 1.0]:
    while data.time < t_end - 1e-9:
        mujoco.mj_step(model, data)
    print(f"--- {t_end} s ---")
    for name in ["accel", "gyro", "touch", "box_pos", "shoulder_angle", "shoulder_vel"]:
        print(f"{name}: {read_sensor(name)}")
