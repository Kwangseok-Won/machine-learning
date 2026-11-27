# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b11_xacro_same.py
import subprocess
from pathlib import Path

import numpy as np
import urdf_parser_py.urdf as urdf_parser

from arm_urdf import URDF
from urdf_kinematics import urdf_forward_kinematics

xacro_text = subprocess.run(["xacro", str(Path(__file__).with_name("example_arm.urdf.xacro"))],
                            capture_output=True, text=True, check=True).stdout
from_xacro = urdf_parser.URDF.from_xml_string(xacro_text)       # made with xacro
from_python = urdf_parser.URDF.from_xml_string(URDF())         # made with Python (arm_urdf.py)

print("Same link names?", [link.name for link in from_xacro.links] == [link.name for link in from_python.links])
for name in ["joint3", "joint6", "tip_joint"]:
    j_xacro, j_python = from_xacro.joint_map[name], from_python.joint_map[name]
    print(f"{name}: position {j_xacro.origin.xyz} == {j_python.origin.xyz}, axis {j_xacro.axis} == {j_python.axis}")
inertia_diff = max(abs(getattr(a.inertial.inertia, k) - getattr(b.inertial.inertia, k))
                   for a, b in zip(from_xacro.links, from_python.links) if a.inertial for k in ["ixx", "iyy", "izz"])
print(f"Max difference of the inertia values: {inertia_diff:.1e}")

q = {f"joint{i + 1}": angle for i, angle in enumerate(np.deg2rad([30, 45, 60, 0, 45, 0]))}
print("Same tip?", np.allclose(urdf_forward_kinematics(from_xacro, q, "tip"), urdf_forward_kinematics(from_python, q, "tip")))
