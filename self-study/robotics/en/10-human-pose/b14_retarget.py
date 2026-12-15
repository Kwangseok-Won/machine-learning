# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b14_retarget.py
import numpy as np

from human_model import keypoints_3d
from retarget_tools import SCALE, human_arm_angles, plane_coords, tip_mapping
from skeleton_tools import INDEX
from two_link import arm_points

deg = np.deg2rad
print(f"Robot arm 0.7m / human arm 0.57m = scale {SCALE:.3f}")
for elbow_deg in [25, 60, 95]:
    points = keypoints_3d(right_arm=[deg(120), 0, deg(-90), deg(elbow_deg)])
    shoulder, elbow, wrist = (points[INDEX[name]] for name in ["right_shoulder", "right_elbow", "right_wrist"])
    joint_map = human_arm_angles(shoulder, elbow, wrist)
    tip_q = tip_mapping(shoulder, wrist, joint_map)
    target = plane_coords(wrist, shoulder) * SCALE
    print(f"Human elbow {elbow_deg} deg, hand target {np.round(target, 3)}")
    for name, q in [("joint mapping", joint_map), ("tip mapping", tip_q)]:
        robot_hand = arm_points(q)[2]
        print(f"   {name}: joints {np.rad2deg(q).round(1) + 0.0} deg -> robot hand {np.round(robot_hand, 3) + 0.0}, "
              f"{np.linalg.norm(robot_hand - target) * 1000:4.1f}mm from the target")
