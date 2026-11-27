# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b03_fk2_trig.py
import numpy as np

UPPER_ARM, FOREARM = 0.4, 0.3          # link lengths (m)


def forward_kinematics2(shoulder: float, elbow: float) -> tuple[np.ndarray, np.ndarray]:
    """Two-link planar arm. Joint angles (rad) -> (elbow position, tip position)."""
    elbow_position = UPPER_ARM * np.array([np.cos(shoulder), np.sin(shoulder)])
    tip_position = elbow_position + FOREARM * np.array([np.cos(shoulder + elbow), np.sin(shoulder + elbow)])
    return elbow_position, tip_position


for shoulder_deg, elbow_deg in [(0, 0), (90, 0), (30, 45), (0, 90), (0, 180)]:
    elbow_position, tip_position = forward_kinematics2(np.deg2rad(shoulder_deg), np.deg2rad(elbow_deg))
    print(f"shoulder {shoulder_deg:3d} deg, elbow {elbow_deg:3d} deg -> "
          f"elbow {np.round(elbow_position, 3) + 0.0}, tip {np.round(tip_position, 3) + 0.0}")
