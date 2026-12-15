# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/%EC%82%AC%EB%9E%8C%EB%AA%A8%EB%8D%B8.py
"""Chapter 10: an example model that builds the 3D keypoints of a standing person by forward kinematics (m, rad).

The person stands at the origin and faces +x (body frame: x forward, y left, z up).
"""
import numpy as np

from arm_tools import forward_kinematics
from skeleton_tools import INDEX

UPPER_ARM_LENGTH, FOREARM_LENGTH = 0.30, 0.27      # shoulder to elbow, elbow to wrist (m)

# Fixed points of the trunk and the head. The right side has negative y
FIXED_POINTS = {"nose": [0.10, 0.0, 1.62], "left_eye": [0.08, 0.035, 1.66], "right_eye": [0.08, -0.035, 1.66],
                "left_ear": [0.0, 0.075, 1.63], "right_ear": [0.0, -0.075, 1.63],
                "left_shoulder": [0.0, 0.18, 1.45], "right_shoulder": [0.0, -0.18, 1.45],
                "left_hip": [0.0, 0.10, 0.95], "right_hip": [0.0, -0.10, 0.95],
                "left_knee": [0.02, 0.10, 0.52], "right_knee": [0.02, -0.10, 0.52],
                "left_ankle": [0.0, 0.10, 0.08], "right_ankle": [0.0, -0.10, 0.08]}


def human_arm(side: int) -> list:
    """Arm chain in the format of chapter 3's arm_tools.py. side = +1 for the left arm, -1 for the right arm."""
    return [("shoulder_abduction", [0, 0, 0], [side, 0, 0]),       # raise the arm sideways
            ("shoulder_flexion", [0, 0, 0], [0, -1, 0]),           # raise the arm forward
            ("shoulder_rotation", [0, 0, 0], [0, 0, 1]),           # twist the upper arm about its long axis
            ("elbow", [0, 0, -UPPER_ARM_LENGTH], [0, -1, 0])]      # bend the elbow (forward)


def arm_points(side: int, q) -> tuple[np.ndarray, np.ndarray]:
    """Elbow and wrist positions relative to the shoulder. q = [abduction, flexion, rotation, elbow] (rad)."""
    frames = forward_kinematics(q, arm=human_arm(side), tip=[0, 0, -FOREARM_LENGTH])
    return frames[3][:3, 3], frames[4][:3, 3]


def keypoints_3d(right_arm=(0, 0, 0, 0), left_arm=(0, 0, 0, 0)) -> np.ndarray:
    """17x3 keypoints in COCO order (world coordinates, m)."""
    points = np.zeros((17, 3))
    for name, position in FIXED_POINTS.items():
        points[INDEX[name]] = position
    for side, name, q in [(-1, "right", right_arm), (+1, "left", left_arm)]:
        shoulder = points[INDEX[name + "_shoulder"]]
        elbow, wrist = arm_points(side, q)
        points[INDEX[name + "_elbow"]] = shoulder + elbow
        points[INDEX[name + "_wrist"]] = shoulder + wrist
    return points
