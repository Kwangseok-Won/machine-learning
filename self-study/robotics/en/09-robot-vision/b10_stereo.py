# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b10_stereo.py
import mujoco
import numpy as np

from vision_scene import HEAD_FOVY, HEAD_POS_ROBOT, R_ROBOT_HEAD, capture, make_K, scene_xml, xyaxes_text

baseline = 0.06                                   # distance between the two eyes (m)
center = np.array([0, 0, 0.75]) + HEAD_POS_ROBOT   # the robot stands at (0, 0, 0.75) without rotation
right = R_ROBOT_HEAD[:, 0]                         # optical x axis = the image's right direction
eyes = ""
for name, sign in [("left_eye", -0.5), ("right_eye", 0.5)]:
    position = " ".join(f"{x:.6f}" for x in center + sign * baseline * right)
    eyes += f'<camera name="{name}" pos="{position}" xyaxes="{xyaxes_text(R_ROBOT_HEAD)}" fovy="{HEAD_FOVY}"/>\n'

model = mujoco.MjModel.from_xml_string(scene_xml(eyes))
data = mujoco.MjData(model)
f = make_K(HEAD_FOVY)[0, 0]

col_mean = {}
for name in ["left_eye", "right_eye"]:
    color, depth = capture(model, data, name)
    R, G, B = (color[..., i].astype(int) for i in range(3))
    red = (R > 100) & (G < 60) & (B < 60)                 # pixels of the red cup (a simple rule)
    rows, cols = np.nonzero(red)
    col_mean[name] = cols.mean()
    print(f"{name}: {red.sum()} red pixels, center column {cols.mean():.1f}, row {rows.mean():.1f}")
    if name == "left_eye":
        depth_truth = np.median(depth[red])

disparity = col_mean["left_eye"] - col_mean["right_eye"]
print(f"Disparity d = {disparity:.2f}px -> distance Z = f*B/d = {f * baseline / disparity:.3f}m (depth image median {depth_truth:.3f}m)")
for Z in [0.5, 1.0, 2.0, 4.0]:
    d = f * baseline / Z
    print(f"Z = {Z:.1f}m: disparity {d:5.1f}px, distance error if the disparity is 0.5px off {f * baseline / (d - 0.5) - Z:6.3f}m")
