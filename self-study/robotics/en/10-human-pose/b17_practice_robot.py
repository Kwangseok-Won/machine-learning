# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b17_practice_robot.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from human_scene import human_xml
from retarget_tools import human_arm_angles, low_pass, reconstruct_right_arm
from robot_arm_scene import XML
from wave_data import CAMERAS, FPS, TIMES, measured_pixels, true_keypoints

plt.rcParams["axes.unicode_minus"] = False

# The same flow as the previous block: pixels -> triangulation -> joint angles -> filter only the shoulder
measured_q = np.array([human_arm_angles(*arm) for arm in reconstruct_right_arm(CAMERAS, measured_pixels(noise_px=2.0))])
target_q = np.column_stack([low_pass(measured_q[:, 0], 0.5), measured_q[:, 1]])

model = mujoco.MjModel.from_xml_string(XML)
data = mujoco.MjData(model)
data.qpos[:2] = target_q[0]                       # start from the first pose
actual_q, images = [], []
SNAP_FRAMES = [15, 30, 45, 60]
with mujoco.Renderer(model, 240, 320) as renderer:
    for k in range(len(TIMES)):
        data.ctrl[:] = target_q[k]                 # send a new target at 30 Hz
        data.qpos[2:4] = target_q[k]               # the see-through arm shows the target pose as it is
        while data.time < (k + 1) / FPS:
            mujoco.mj_step(model, data)
        actual_q.append(data.qpos[:2].copy())
        if k in SNAP_FRAMES:
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera="front")
            images.append(renderer.render())
actual_q = np.array(actual_q)

diff = np.rad2deg(actual_q - target_q)
print("RMS error of the robot following the target (deg), shoulder and elbow:", np.sqrt(np.mean(diff**2, axis=0)).round(2))
print("Largest gap (deg):", np.abs(diff).max(axis=0).round(2))

# Film the person at the same moments from behind (seen from behind, the person's right arm is on the right of the image)
truth = true_keypoints()
fig, axes = plt.subplots(2, 4, figsize=(9, 3.9))
for j, (image, k) in enumerate(zip(images, SNAP_FRAMES)):
    scene = mujoco.MjModel.from_xml_string(human_xml(truth[k], [-2.6, 0, 1.3], [0, -1, 0], [0, 0, 1], 45))
    state = mujoco.MjData(scene)
    mujoco.mj_forward(scene, state)
    with mujoco.Renderer(scene, 240, 320) as renderer:
        renderer.update_scene(state, camera="cam")
        axes[0, j].imshow(renderer.render())
    axes[1, j].imshow(image)
    axes[0, j].set_title(f"{TIMES[k]:.1f} s", fontsize=10)
for ax in axes.ravel():
    ax.axis("off")
fig.tight_layout()
fig.savefig("practice_robot.png", dpi=200)
print("Saved: practice_robot.png")
