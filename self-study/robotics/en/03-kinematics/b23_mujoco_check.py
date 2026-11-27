# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b23_mujoco_check.py
import mujoco
import numpy as np

from arm_model import MJCF
from arm_tools import forward_kinematics
from jacobian_tools import jacobian

model = mujoco.MjModel.from_xml_string(MJCF())
data = mujoco.MjData(model)
print("number of joints (nq):", model.nq, "/ number of velocities (nv):", model.nv)

rng = np.random.default_rng(0)
position_diffs, orientation_diffs, jacobian_diffs = [], [], []
for _ in range(100):                                  # compare at 100 random joint angles
    q = rng.uniform(-np.pi, np.pi, size=6)
    data.qpos[:] = q
    mujoco.mj_forward(model, data)                    # computation that includes forward kinematics
    T = forward_kinematics(q)[-1]
    position_diffs.append(np.abs(data.site("tip").xpos - T[:3, 3]).max())
    orientation_diffs.append(np.abs(data.site("tip").xmat.reshape(3, 3) - T[:3, :3]).max())

    jacp, jacr = np.zeros((3, model.nv)), np.zeros((3, model.nv))
    mujoco.mj_jacSite(model, data, jacp, jacr, data.site("tip").id)
    jacobian_diffs.append(np.abs(np.vstack([jacp, jacr]) - jacobian(q)).max())

print(f"largest tip position difference    : {max(position_diffs):.1e} m")
print(f"largest tip orientation difference : {max(orientation_diffs):.1e}")
print(f"largest Jacobian difference        : {max(jacobian_diffs):.1e}")
