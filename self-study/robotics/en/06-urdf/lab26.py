# English rewrite of the course repository file src/06-urdf/lab26.py (instructor lab file, commit cf9b115; not in the textbook repository)
"""Session 26 hands-on run (lab version): the tip of the arm with a different tool_length, and the tip of the two-link arm at (90, -90) degrees.

[Revised] The lab file the original deck uses was missing from the course folder, so it was written anew from the presenter notes.
Run (inside the container): python3 /src/lab26.py
Expected output:
    (1) tool_length 0.05 -> tip [0.478 0.276 0.248], 190 lines
        tool_length 0.12 -> tip [0.508 0.293 0.187], 190 lines
    (2) shoulder 90, elbow -90 -> tip [0.3 0.4 0.05], forearm origin [0. 0.4 0.05]
"""
import subprocess

import numpy as np

from rotation_tools import clean
from tf_tools import HERE, connect, state_publisher

joint_names = [f"joint{i}" for i in range(1, 7)]
pose = np.deg2rad([30, 45, 60, 0, 45, 0])
for length in ["0.05", "0.12"]:
    # Expand with the command-line argument tool_length:=length (xacro:arg)
    urdf = subprocess.run(["xacro", str(HERE / "example_arm.urdf.xacro"), f"tool_length:={length}"],
                          capture_output=True, text=True, check=True).stdout
    with state_publisher(urdf), connect() as arm:
        stamp = arm.send_joints(joint_names, pose)
        tip = arm.lookup("base_link", "tip", stamp)[:3, 3]
    print(f"(1) tool_length {length} -> tip {clean(tip)}, {len(urdf.splitlines())} lines")

with state_publisher((HERE / "two_link_arm.urdf").read_text(encoding="utf-8")), connect() as arm:
    stamp = arm.send_joints(["shoulder", "elbow"], np.deg2rad([90, -90]))
    print("(2) shoulder 90, elbow -90 -> tip", clean(arm.lookup("base_link", "tip", stamp)[:3, 3]),
          ", forearm origin", clean(arm.lookup("base_link", "forearm", stamp)[:3, 3]))
