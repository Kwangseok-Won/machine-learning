# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/%EB%94%B0%EB%9D%BC%ED%95%98%EA%B8%B0.py (class version: its low_pass docstring says section 10.7 where the textbook file says 10.6)
"""Chapter 10: tools that turn the 3D keypoints of a person's right arm into joint angles of a planar two-link robot arm (chapter 3's two_link.py)."""
import numpy as np

from camera_tools import triangulate
from human_model import FOREARM_LENGTH, UPPER_ARM_LENGTH
from skeleton_tools import INDEX
from two_link import FOREARM, UPPER_ARM, inverse_kinematics2

SCALE = (UPPER_ARM + FOREARM) / (UPPER_ARM_LENGTH + FOREARM_LENGTH)      # robot arm length / human arm length


def plane_coords(point: np.ndarray, shoulder: np.ndarray) -> np.ndarray:
    """2D coordinates in the plane in front of the body (y-z) where the right arm moves. Across = outward (-y), up = +z."""
    d = np.asarray(point) - shoulder
    return np.array([-d[1], d[2]])


def human_arm_angles(shoulder: np.ndarray, elbow: np.ndarray, wrist: np.ndarray) -> np.ndarray:
    """Joint mapping: [shoulder angle, elbow angle] (rad) measured in the plane. The same convention as the robot's joint angles."""
    upper = plane_coords(elbow, shoulder)
    fore = plane_coords(wrist, shoulder) - upper
    shoulder_angle = np.arctan2(upper[1], upper[0])
    elbow_angle = np.arctan2(upper[0] * fore[1] - upper[1] * fore[0], upper @ fore)    # angle turned from the upper arm to the forearm
    return np.array([shoulder_angle, elbow_angle])


def tip_mapping(shoulder: np.ndarray, wrist: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """Tip mapping: scale the wrist position to the robot's size and solve inverse kinematics. Of two answers, the one closer to reference."""
    target = plane_coords(wrist, shoulder) * SCALE
    solutions = inverse_kinematics2(target)
    if not solutions:                                   # out of reach: go only as far as the arm reaches
        target = target / np.linalg.norm(target) * (UPPER_ARM + FOREARM) * 0.999
        solutions = inverse_kinematics2(target)
    return min(solutions, key=lambda q: np.linalg.norm(q - reference))


def reconstruct_right_arm(Ps: list[np.ndarray], pixels: list[np.ndarray]) -> np.ndarray:  # noqa: N803
    """(frames, 17, 2) pixels for each camera -> 3D positions of the right shoulder, elbow and wrist in each frame (frames, 3, 3)."""
    arm_ids = [INDEX["right_shoulder"], INDEX["right_elbow"], INDEX["right_wrist"]]
    return np.array([[triangulate(Ps, [cam_pixels[k, i] for cam_pixels in pixels]) for i in arm_ids]
                     for k in range(len(pixels[0]))])


def low_pass(values: np.ndarray, alpha: float) -> np.ndarray:
    """The first-order low-pass filter of section 10.7, applied to a whole array along its first axis (time)."""
    result = [values[0]]
    for value in values[1:]:
        result.append(result[-1] + alpha * (value - result[-1]))
    return np.array(result)
