# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b07_fk6.py
import numpy as np

from arm_tools import EXAMPLE_ARM, forward_kinematics
from rotation_tools import clean

q_zero = np.zeros(6)
T_base_tip = forward_kinematics(q_zero)[-1]
print("all joints at 0 deg -> tip position:", clean(T_base_tip[:3, 3]))

q_deg = np.array([30, 45, 60, 0, 45, 0])           # values for people to read are in degrees
frames = forward_kinematics(np.deg2rad(q_deg))
for (name, _, _), T in zip(EXAMPLE_ARM, frames):
    print(f"{name} joint position:", clean(T[:3, 3]))
T_base_tip = frames[-1]
print("tip position:", clean(T_base_tip[:3, 3]))
print("tip z axis (direction the tool points):", clean(T_base_tip[:3, 2]))
