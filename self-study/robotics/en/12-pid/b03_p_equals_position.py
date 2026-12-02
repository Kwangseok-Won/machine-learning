# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b03_p_equals_position.py
import mujoco
import numpy as np

from pendulum_scene import XML, run
from pid import PID

TARGET = np.deg2rad(60)
# call our P controller at every simulation step (0.001 s) and practically remove the torque limit
ours = run(PID(kp=20, ki=0, kd=0, period=0.001), TARGET, duration=3.0, period=0.001, torque_limit=1e6)

# fit the same pendulum with the position actuator of chapter 4 (kp=20)
xml = XML.replace('<motor name="motor" joint="pivot" ctrlrange="-50 50"/>',
                  '<position name="motor" joint="pivot" kp="20"/>')
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)
data.ctrl[0] = TARGET
position_actuator = []
for _ in range(3000):
    position_actuator.append(data.qpos[0])
    mujoco.mj_step(model, data)

diff = np.abs(np.array(position_actuator) - ours["angle"]).max()
print(f"Largest difference between the two pendulum angles over 3 s: {np.rad2deg(diff):.1e} deg")
print(f"Angle range: {np.rad2deg(ours['angle'].min()) + 0.0:.1f} deg to {np.rad2deg(ours['angle'].max()):.1f} deg")
