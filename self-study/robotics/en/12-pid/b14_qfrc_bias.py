# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b14_qfrc_bias.py
import mujoco
import numpy as np

from pendulum_scene import XML

model = mujoco.MjModel.from_xml_string(XML)
data = mujoco.MjData(model)
for angle_deg in [0, 30, 60, 90, 150]:
    data.qpos[0], data.qvel[0] = np.deg2rad(angle_deg), 0.0
    mujoco.mj_forward(model, data)                            # only compute the forces at the current pose
    formula = 9.81 * (1.0 * 0.5 + 0.01 * 0.25) * np.sin(np.deg2rad(angle_deg))   # gravity_torque of the introduction
    print(f"{angle_deg:3d} deg: qfrc_bias {data.qfrc_bias[0]:6.3f} N·m, formula {formula:6.3f} N·m")

# if the motor pushes with exactly qfrc_bias, does the pendulum float where it is?
data.qpos[0], data.qvel[0] = np.deg2rad(60), 0.0
for _ in range(2000):                                         # 2 s
    mujoco.mj_forward(model, data)
    data.ctrl[0] = data.qfrc_bias[0]
    mujoco.mj_step(model, data)
print(f"Angle after applying only qfrc_bias for 2 s: {np.rad2deg(data.qpos[0]):.4f} deg")
