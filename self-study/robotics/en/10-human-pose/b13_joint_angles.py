# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b13_joint_angles.py
import numpy as np

from camera_tools import make_camera, project
from human_model import keypoints_3d
from skeleton_tools import INDEX


def angle_between_deg(a: np.ndarray, center: np.ndarray, b: np.ndarray) -> float:
    """Angle (deg) between the two vectors from center toward a and toward b. The same formula in 2D and in 3D."""
    u, v = a - center, b - center
    cosine = u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
    return float(np.rad2deg(np.arccos(np.clip(cosine, -1, 1))))


deg = np.deg2rad
poses = {"waving (elbow 60 deg)": [deg(120), 0, deg(-90), deg(60)],
         "arm reaching forward, elbow 90 deg": [deg(10), deg(70), 0, deg(90)]}
cameras = {"front": [3.0, 0.0, 1.3], "right 45 deg": [2.1, -2.1, 1.3], "above": [0.3, 0.0, 4.0]}
for name, q in poses.items():
    points = keypoints_3d(right_arm=q)
    arm_ids = [INDEX["right_shoulder"], INDEX["right_elbow"], INDEX["right_wrist"]]
    true_deg = angle_between_deg(*points[arm_ids])
    parts = [f"3D {true_deg:5.1f} deg"]
    for camera_name, position in cameras.items():
        pixels = project(make_camera(position, [0, 0, 1.3]), points[arm_ids])
        parts.append(f"{camera_name} {angle_between_deg(*pixels):5.1f} deg")
    print(f"{name}\n   " + " / ".join(parts))
