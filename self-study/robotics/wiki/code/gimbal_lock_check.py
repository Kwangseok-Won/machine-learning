"""Gimbal lock with the textbook's yaw-pitch-roll order R = Rz(yaw) @ Ry(pitch) @ Rx(roll).

English rewrite of the gimbal-lock snippet in chapter 2.4 (b11_gimbal.py upstream).
Rx, Ry and Rz take degrees, like rotation_tools.py.
"""
import warnings

import numpy as np
from scipy.spatial.transform import Rotation


def Rx(angle_deg: float) -> np.ndarray:
    t = np.radians(angle_deg)
    return np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])


def Ry(angle_deg: float) -> np.ndarray:
    t = np.radians(angle_deg)
    return np.array([[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]])


def Rz(angle_deg: float) -> np.ndarray:
    t = np.radians(angle_deg)
    return np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]])


def attitude(yaw: float, pitch: float, roll: float) -> np.ndarray:
    return Rz(yaw) @ Ry(pitch) @ Rx(roll)


# At pitch exactly 90 degrees, roll and yaw do the same job
a = attitude(0, 90, 30)
b = attitude(-30, 90, 0)
c = attitude(20, 90, 50)
print("yaw 0, roll 30 == yaw -30, roll 0 ?", np.allclose(a, b))
print("yaw 0, roll 30 == yaw 20, roll 50 ?", np.allclose(a, c))

# At pitch 89 degrees the three are different attitudes
print("same at pitch 89 too?", np.allclose(attitude(0, 89, 30), attitude(-30, 89, 0)))

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    read_back = Rotation.from_matrix(a).as_euler("ZYX", degrees=True)
print("read back yaw, pitch, roll:", np.round(read_back, 3) + 0.0)
print("warning:", caught[0].message if caught else "none")
