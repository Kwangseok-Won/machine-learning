# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b14_to_robot.py
import mujoco
import numpy as np

from color_finder import find_objects
from rotation_tools import clean
from vision_scene import HEAD_FOVY, HEAD_POS_ROBOT, OBJECTS, R_ROBOT_HEAD, capture, make_K, scene_xml, transform

model = mujoco.MjModel.from_xml_string(scene_xml())
data = mujoco.MjData(model)
color, depth = capture(model, data, "head")
K = make_K(HEAD_FOVY)
T_robot_camera = transform(R_ROBOT_HEAD, HEAD_POS_ROBOT)     # camera mounting position and orientation from the design drawing
T_world_robot = transform(np.eye(3), [0, 0, 0.75])           # for checking against the truth: the robot stands at table height

for name, obj in find_objects(color).items():
    u, v = obj["center"]
    Z = np.median(depth[obj["blob"]])                       # median depth of the blob
    point_camera = np.array([(u - K[0, 2]) / K[0, 0] * Z, (v - K[1, 2]) / K[1, 1] * Z, Z, 1.0])
    point_robot = (T_robot_camera @ point_camera)[:3]                 # the transform chain of chapter 2
    truth_robot = (np.linalg.inv(T_world_robot) @ [*OBJECTS[name][0], 1.0])[:3]
    # What the camera sees is the surface: going one radius further along the line of sight gets closer to the center
    sight = (point_robot - HEAD_POS_ROBOT) / np.linalg.norm(point_robot - HEAD_POS_ROBOT)
    corrected = point_robot + OBJECTS[name][1] * sight
    print(f"{name}: estimate {clean(point_robot)} truth {clean(truth_robot)} error {np.linalg.norm(point_robot - truth_robot) * 100:4.1f}cm"
          f" -> after radius correction {np.linalg.norm(corrected - truth_robot) * 100:4.1f}cm")
