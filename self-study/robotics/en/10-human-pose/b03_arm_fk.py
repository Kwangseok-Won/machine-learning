# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b03_arm_fk.py
import numpy as np

from human_model import arm_points

deg = np.deg2rad
poses = {"at attention": [0, 0, 0, 0],
         "elbow only 90 deg": [0, 0, 0, deg(90)],
         "raised sideways 90 deg": [deg(90), 0, 0, 0],
         "raised forward 90 deg": [0, deg(90), 0, 0],
         "waving pose": [deg(120), 0, deg(-90), deg(60)]}
print("Right arm [abduction, flexion, rotation, elbow] (deg) -> wrist position from the shoulder (m)")
for name, q in poses.items():
    _, wrist = arm_points(-1, q)
    print(f"  {str(np.rad2deg(q).round().astype(int)):16s} -> {np.round(wrist, 3) + 0.0}  {name}")

# Arm raised sideways, elbow bent 90 degrees: where the wrist goes as the upper arm twists
for twist in [-90, 0, 90]:
    elbow, wrist = arm_points(-1, [deg(90), 0, deg(twist), deg(90)])
    print(f"twist {twist:3d} deg -> elbow {np.round(elbow, 3) + 0.0}, wrist {np.round(wrist, 3) + 0.0}")
