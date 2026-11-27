# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b04_fk2_chain.py
import numpy as np

from rotation_tools import Rz, clean

UPPER_ARM, FOREARM = 0.4, 0.3


def transform(R: np.ndarray, p) -> np.ndarray:  # noqa: N803
    T = np.eye(4)  # noqa: N806
    T[:3, :3] = R
    T[:3, 3] = p
    return T


def translation(p) -> np.ndarray:
    return transform(np.eye(3), p)


shoulder_deg, elbow_deg = 30, 45

# For each joint, multiply in "rotate, then move along the x axis by the link length"
T_base_upper_arm = transform(Rz(shoulder_deg), [0, 0, 0])        # upper-arm frame turned by the shoulder joint
T_upper_arm_forearm = translation([UPPER_ARM, 0, 0]) @ transform(Rz(elbow_deg), [0, 0, 0])
T_forearm_tip = translation([FOREARM, 0, 0])
T_base_tip = T_base_upper_arm @ T_upper_arm_forearm @ T_forearm_tip

print("T_base_tip =\n", clean(T_base_tip))
a, ab = np.deg2rad(shoulder_deg), np.deg2rad(shoulder_deg + elbow_deg)
trig_answer = [UPPER_ARM * np.cos(a) + FOREARM * np.cos(ab), UPPER_ARM * np.sin(a) + FOREARM * np.sin(ab)]
print("tip from trigonometry:", clean(np.array(trig_answer)))
x_axis = T_base_tip[:3, 0]
print("tip heading angle:", round(float(np.rad2deg(np.arctan2(x_axis[1], x_axis[0]))), 3), "deg")
