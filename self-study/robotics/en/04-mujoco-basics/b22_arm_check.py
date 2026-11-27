# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b22_arm_check.py
import mujoco
import numpy as np

from arm_scene import XML, tip_position
from rotation_tools import clean

model = mujoco.MjModel.from_xml_string(XML)
data = mujoco.MjData(model)
print("joints:", [model.joint(i).name for i in range(model.njnt)], "/ nq =", model.nq)
print("actuators:", [model.actuator(i).name for i in range(model.nu)])
shoulder = model.actuator("shoulder")
print("shoulder actuator kp:", shoulder.gainprm[0], "/ kv:", round(-float(shoulder.biasprm[2]), 3))

for shoulder_deg, elbow_deg in [(0, 0), (30, 60), (-45, 90)]:
    data.joint("shoulder").qpos[0] = np.deg2rad(shoulder_deg)
    data.joint("elbow").qpos[0] = np.deg2rad(elbow_deg)
    mujoco.mj_forward(model, data)                       # time stays the same, positions only
    simulated = data.site("tip").xpos[:2] - data.body("base").xpos[:2]
    formula = tip_position(np.deg2rad(shoulder_deg), np.deg2rad(elbow_deg))
    print(f"({shoulder_deg:3d} deg, {elbow_deg:2d} deg) tip: MuJoCo {clean(simulated)}, forward kinematics {clean(formula)}")
