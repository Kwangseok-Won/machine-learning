# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b08_synth_detect.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from camera_tools import look_at, make_camera, project
from human_model import keypoints_3d
from human_scene import human_xml
from pose_model import find_poses, load_model, pick_device
from skeleton_tools import draw_skeleton

plt.rcParams["axes.unicode_minus"] = False

deg = np.deg2rad
points = keypoints_3d(right_arm=[deg(120), 0, deg(-90), deg(60)], left_arm=[deg(10), 0, 0, deg(20)])
focal_px, width, height = 600.0, 640, 480
fovy_deg = np.rad2deg(2 * np.arctan(height / 2 / focal_px))     # MuJoCo takes the vertical field of view (fovy)

device = pick_device()
model = load_model(device)
fig, axes = plt.subplots(1, 3, figsize=(9, 2.6))
for ax, (name, position) in zip(axes, {"front": [3, 0, 1.2], "front right": [2.5, -1.5, 1.3],
                                      "front left": [2.2, 1.5, 1.0]}.items()):
    R_world_camera = look_at(position, [0, 0, 0.9])
    # The MuJoCo camera uses x right and y up, so the y (down) of the optical frame is passed flipped
    scene = mujoco.MjModel.from_xml_string(human_xml(points, position, R_world_camera[:, 0], -R_world_camera[:, 1], fovy_deg))
    state = mujoco.MjData(scene)
    mujoco.mj_forward(scene, state)
    with mujoco.Renderer(scene, height, width) as renderer:
        renderer.update_scene(state, camera="cam")
        image = renderer.render()
    result = find_poses(model, image, device)
    best = result["scores"].max() if len(result["scores"]) else 0.0
    print(f"{name}: person candidates {len(result['scores'])}, highest person score {best:.3f}")
    ax.imshow(image)
    draw_skeleton(ax, project(make_camera(position, [0, 0, 0.9], focal_px, width, height), points), linewidth=1.5)
    ax.set_title(name)
    ax.axis("off")
fig.tight_layout()
fig.savefig("synth_person.png", dpi=200)
print("Saved: synth_person.png")
