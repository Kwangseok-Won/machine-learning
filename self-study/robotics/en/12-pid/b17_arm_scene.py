# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b17_arm_scene.py
import mujoco
import numpy as np

from frame_tools import frame_grid
from vertical_arm import scene

model = mujoco.MjModel.from_xml_string(scene())
data = mujoco.MjData(model)
print("Joints:", [model.joint(i).name for i in range(model.njnt)], "/ torque limits:", model.actuator_ctrlrange[:, 1])

# qfrc_bias when the arm is held out level and still, and when the shoulder is turning in that pose
for name, joint_velocity in [("still", [0.0, 0.0]), ("shoulder turning at 3 rad/s", [3.0, 0.0])]:
    data.qpos[:] = np.deg2rad([0, 45])
    data.qvel[:] = joint_velocity
    mujoco.mj_forward(model, data)
    print(f"(0 deg, 45 deg) {name}: qfrc_bias = {np.round(data.qfrc_bias, 3)} N·m")

poses_deg = [(-90, 0), (-30, 60), (20, 40), (45, -45)]
frames = []
with mujoco.Renderer(model, 240, 320) as renderer:
    for pose in poses_deg:
        data.qpos[:] = np.deg2rad(pose)
        data.qvel[:] = 0.0
        mujoco.mj_forward(model, data)
        renderer.update_scene(data, camera="side")
        frames.append(renderer.render())
frame_grid(frames, [f"shoulder {a} deg, elbow {b} deg" for a, b in poses_deg], "arm_poses.png", cols=4)
print("Saved: arm_poses.png")
