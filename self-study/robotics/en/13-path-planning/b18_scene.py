# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b18_scene.py
import mujoco
import numpy as np

from frame_tools import frame_grid
from lab_scene import GOAL_POSE, START_POSE, XML, CollisionChecker

model = mujoco.MjModel.from_xml_string(XML())
data = mujoco.MjData(model)
print("Joint limits (deg):", np.round(np.rad2deg(model.jnt_range)).astype(int).tolist())

checker = CollisionChecker(margin=0.03)
for name, q in [("Start", START_POSE), ("Goal", GOAL_POSE)]:
    print(f"{name} pose {np.rad2deg(q).round().astype(int)} deg: {checker.distance(q) * 1000:.0f} mm between the arm and the pillars")
print("Does the straight line from start to goal in joint space collide?", checker.segment_in_collision(START_POSE, GOAL_POSE))

frames = []
with mujoco.Renderer(model, 240, 320) as renderer:
    for q in [START_POSE, GOAL_POSE]:
        data.qpos[:] = q
        mujoco.mj_forward(model, data)
        for camera in ["overview", "top"]:
            renderer.update_scene(data, camera=camera)
            frames.append(renderer.render())
frame_grid(frames, ["Start pose", "Start pose (top view)", "Goal pose", "Goal pose (top view)"], "arm_scene.png", cols=4)
print("Saved: arm_scene.png")
