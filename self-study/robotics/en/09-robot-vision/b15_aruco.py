# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b15_aruco.py
import mujoco
import numpy as np

from aruco_marker import marker_parts, marker_pose, pose_difference
from rotation_tools import clean
from vision_scene import HEAD_FOVY, T_world_camera, capture, make_K, scene_xml, transform

assets, body, files = marker_parts([0.5, -0.3, 0.751], yaw_deg=25)
model = mujoco.MjModel.from_xml_string(scene_xml(body, assets), assets=files)
data = mujoco.MjData(model)
color, _ = capture(model, data, "head")

T_camera_marker = marker_pose(color, make_K(HEAD_FOVY))
marker = data.body("marker")
T_world_marker = transform(marker.xmat.reshape(3, 3), marker.xpos + [0, 0, 0.001])        # the top face of the plate is the marker frame
T_truth = np.linalg.inv(T_world_camera(data, "head")) @ T_world_marker
print("Estimated position (camera frame):", clean(T_camera_marker[:3, 3]))
print("True position (camera frame):", clean(T_truth[:3, 3]))
print("Estimated rotation:\n", clean(T_camera_marker[:3, :3]))
position_error, angle_error = pose_difference(T_camera_marker, T_truth)
print(f"Error: position {position_error:.2f}cm, orientation {angle_error:.2f}deg")
