# English rewrite of the course repository file src/06-urdf/b24_mycobot_dh.py (class file, commit cf9b115; not in the textbook repository)
import numpy as np
import urdf_parser_py.urdf as urdf_parser

from mycobot_urdf import LIMITS_DEG, URDF, dh_forward_kinematics
from rotation_tools import clean
from urdf_kinematics import urdf_forward_kinematics

text = URDF()
print("Generated URDF:", len(text.splitlines()), "lines")
print("\n".join(text.splitlines()[10:16]))                 # the joint2 part: DH row 1 went into its origin

robot = urdf_parser.URDF.from_xml_string(text)
joint_names = [f"joint{i}" for i in range(1, 7)]
lower, upper = np.deg2rad(np.array(LIMITS_DEG)).T
rng = np.random.default_rng(0)
max_diff = 0.0
for _ in range(1000):                                       # 1000 arbitrary poses inside the limits
    q = rng.uniform(lower, upper)
    T = urdf_forward_kinematics(robot, dict(zip(joint_names, q)), "flange")
    max_diff = max(max_diff, np.abs(T - dh_forward_kinematics(q)).max())
print(f"1000 poses, max difference of the 4x4 matrices from DH and from the URDF: {max_diff:.1e}")

for label, deg in [("all 0 deg", [0, 0, 0, 0, 0, 0]), ("shoulder -90 deg", [0, -90, 0, 0, 0, 0]),
                   ("waist 90 deg", [90, 0, 0, 0, 0, 0])]:
    T = dh_forward_kinematics(np.deg2rad(deg))
    print(f"{label:16s} tip (mm) {clean(T[:3, 3] * 1000, 2)}  tip z axis {clean(T[:3, 2], 3)}")
