# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b16_aruco_distance.py
import mujoco
import numpy as np

from aruco_marker import SIDE_LENGTH, marker_parts, marker_pose, pose_difference
from vision_scene import T_world_camera, capture, look_at, make_K, transform, xyaxes_text

assets, body, files = marker_parts([0, 0, 0.001])
K = make_K(60)
print(" dist | size (px) | pos error | ang error")
for distance in [0.3, 0.6, 0.9, 1.2, 1.5]:
    position = distance * np.array([np.sin(np.deg2rad(30)), 0, np.cos(np.deg2rad(30))])   # at a 30-degree slant
    xml = f"""<mujoco><visual><global offwidth="640" offheight="480"/></visual>
      <asset>{assets}</asset><worldbody><light pos="0 0 2" dir="0 0 -1"/>
      <camera name="eye" pos="{' '.join(map(str, position))}" xyaxes="{xyaxes_text(look_at(position, [0, 0, 0]))}" fovy="60"/>
      {body}</worldbody></mujoco>"""
    model = mujoco.MjModel.from_xml_string(xml, assets=files)
    data = mujoco.MjData(model)
    color, _ = capture(model, data, "eye")
    T_estimate = marker_pose(color, K)
    T_truth = np.linalg.inv(T_world_camera(data, "eye")) @ transform(np.eye(3), [0, 0, 0.002])   # top face of the marker
    position_error, angle_error = pose_difference(T_estimate, T_truth)
    print(f"{distance:4.1f}m | {SIDE_LENGTH * K[0, 0] / distance:6.1f}px | {position_error:6.2f}cm | {angle_error:6.2f}deg")
