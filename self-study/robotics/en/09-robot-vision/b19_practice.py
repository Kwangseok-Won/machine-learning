# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b19_practice.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

from object_locator import estimate_object_positions
from rotation_tools import Rx, Rz
from vision_scene import HEAD_FOVY, HEAD_POS_ROBOT, OBJECTS, R_ROBOT_HEAD, capture, make_K, scene_xml, transform, xyaxes_text

plt.rcParams["axes.unicode_minus"] = False

T_hand_camera = transform(Rz(90) @ Rx(-15), [0.05, 0.0, -0.02])        # the wrist camera mounting calibrated in section 9.7
T_robot_hand = transform(Rx(180) @ Rz(-90), [0.47, 0.0, 0.55])           # hand pose from forward kinematics: above the table, looking down
T_world_robot = transform(np.eye(3), [0, 0, 0.75])
T_world_hand = T_world_robot @ T_robot_hand
hand = (f'<body name="hand" pos="{" ".join(map(str, T_world_hand[:3, 3]))}" '
        f'quat="{" ".join(map(str, Rotation.from_matrix(T_world_hand[:3, :3]).as_quat(scalar_first=True)))}">'
        f'<camera name="wrist" pos="0.05 0 -0.02" xyaxes="{xyaxes_text(T_hand_camera[:3, :3])}" fovy="60"/></body>')
model = mujoco.MjModel.from_xml_string(scene_xml(hand))
data = mujoco.MjData(model)
rng = np.random.default_rng(0)
truth = {name: np.array(p) - [0, 0, 0.75] for name, (p, _, _) in OBJECTS.items()}   # ground truth in the robot frame

cameras = {"head": (transform(R_ROBOT_HEAD, HEAD_POS_ROBOT), make_K(HEAD_FOVY)),
           "wrist": (T_robot_hand @ T_hand_camera, make_K(60))}
estimates, photos = {}, {}
for camera, (T_robot_camera, K) in cameras.items():
    color, depth = capture(model, data, camera)
    depth = depth + rng.normal(0, 0.01 * depth**2)                    # the depth noise toy of section 9.4
    depth[rng.random(depth.shape) < 0.05] = 0.0
    estimates[camera] = estimate_object_positions(color, depth, K, T_robot_camera)
    photos[camera] = color

print("object |        truth (robot frame, m) | head error | wrist error | error of the mean of both")
for name, true_pos in truth.items():
    errors = {k: np.linalg.norm(estimates[k][name] - true_pos) * 100 for k in estimates if name in estimates[k]}
    mean = np.mean([estimates[k][name] for k in estimates if name in estimates[k]], axis=0)
    print(f"{name} | {np.round(true_pos, 3)} | " + " | ".join(f"{errors.get(k, np.nan):6.2f}cm" for k in cameras)
          + f" | {np.linalg.norm(mean - true_pos) * 100:6.2f}cm")

fig, axes = plt.subplots(1, 3, figsize=(11, 3.3), gridspec_kw={"width_ratios": [1.33, 1.33, 1]})
for ax, camera in zip(axes, cameras):
    ax.imshow(photos[camera])
    ax.set_title(f"{camera} camera", fontsize=10)
    ax.axis("off")
colors = {"red": "red", "green": "green", "blue": "blue", "yellow": "goldenrod"}
for name, true_pos in truth.items():
    axes[2].scatter(true_pos[1], true_pos[0], s=160, facecolors="none", edgecolors=colors[name])
    for camera, symbol in [("head", "x"), ("wrist", "+")]:
        axes[2].scatter(estimates[camera][name][1], estimates[camera][name][0], marker=symbol, color=colors[name])
axes[2].set_xlabel("y (m, robot's left is +)")
axes[2].set_ylabel("x (m, robot's front)")
axes[2].invert_xaxis()                                            # as seen looking down from behind the robot
axes[2].set_aspect("equal")
axes[2].set_title("Seen from above: ○ truth × head + wrist", fontsize=9)
fig.tight_layout()
fig.subplots_adjust(top=0.9)
fig.savefig("practice.png", dpi=200)
print("Saved: practice.png")
