# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b02_joint_types.py
import numpy as np

from rotation_tools import Rz, clean


def transform(R: np.ndarray, p) -> np.ndarray:  # noqa: N803
    """Chapter 2's homogeneous transform: rotation R and translation p in one 4x4."""
    T = np.eye(4)  # noqa: N806
    T[:3, :3] = R
    T[:3, 3] = p
    return T


tip_joint = np.array([0.3, 0.0, 0.0, 1.0])     # tip seen from the joint frame (homogeneous coordinates)

print("Revolute joint: rotate about the z axis")
for angle_deg in [0, 45, 90]:
    tip = transform(Rz(angle_deg), [0, 0, 0]) @ tip_joint
    print(f"  {angle_deg:3d} deg -> tip {clean(tip[:3])}, distance to joint {np.linalg.norm(tip[:3]):.2f}m")

print("Prismatic joint: slide along the z axis")
for distance in [0.0, 0.1, 0.2]:
    tip = transform(np.eye(3), [0, 0, distance]) @ tip_joint
    print(f"  {distance:.1f}m -> tip {clean(tip[:3])}")
