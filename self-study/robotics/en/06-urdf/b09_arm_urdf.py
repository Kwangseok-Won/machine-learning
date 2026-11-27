# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b09_arm_urdf.py
import numpy as np
import urdf_parser_py.urdf as urdf_parser

from arm_tools import forward_kinematics
from arm_urdf import URDF
from rotation_tools import clean
from urdf_kinematics import urdf_forward_kinematics

text = URDF()
print("Generated URDF:", len(text.splitlines()), "lines")
print("\n".join(text.splitlines()[8:14]))                  # only the joint1 part

robot = urdf_parser.URDF.from_xml_string(text)
print("Chain:", robot.get_chain("base_link", "tip", links=False))

q = np.deg2rad([30, 45, 60, 0, 45, 0])                 # the pose of chapter 3, section 3.3
values = {f"joint{i + 1}": angle for i, angle in enumerate(q)}
print("Tip computed from the URDF :", clean(urdf_forward_kinematics(robot, values, "tip")[:3, 3]))
print("Tip from chapter 3's FK    :", clean(forward_kinematics(q)[-1][:3, 3]))

rng = np.random.default_rng(0)
max_diff = 0.0
for _ in range(100):                                       # compare on 100 arbitrary poses
    q = rng.uniform(-np.pi, np.pi, size=6)
    T = urdf_forward_kinematics(robot, {f"joint{i + 1}": angle for i, angle in enumerate(q)}, "tip")
    max_diff = max(max_diff, np.abs(T - forward_kinematics(q)[-1]).max())
print(f"100 poses, max difference of the 4x4 matrices: {max_diff:.1e}")
