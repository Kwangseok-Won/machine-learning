# English rewrite of the course repository file src/06-urdf/lab24.py (instructor lab file, commit cf9b115; not in the textbook repository)
"""Session 24 hands-on run (lab version): what happens if the elbow's <axis> is deleted? Which rotation is rpy (90, 0, 90) degrees?

[Revised] The lab file the original deck uses was missing from the course folder, so it was written anew from the presenter notes.
Run (inside the container, with the 06-urdf folder as /src):
    python3 /src/lab24.py
Expected output (the same as the real run in the notes):
    (1) check_urdf passes, elbow.axis = None, tip [0.424 0.49 0.05] -> [0.606 0.35 0.05]
    (2) lowercase xyz True, uppercase XYZ False, the tip's x axis [0. 1. 0.], z axis [1. 0. 0.]
"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation
from urdf_parser_py.urdf import URDF

from rotation_tools import clean
from tf_tools import HERE, connect, state_publisher
from urdf_kinematics import urdf_forward_kinematics

# ---------------------------------------------------------------- (1) leaving out the axis
original_text = (HERE / "two_link_arm.urdf").read_text(encoding="utf-8")
# Delete only the <axis> line of the elbow joint (the shoulder's axis stays)
head, tail = original_text.split('<joint name="elbow"', 1)
tail = tail.replace('    <axis xyz="0 0 1"/>\n', "", 1)
no_axis_text = head + '<joint name="elbow"' + tail

with tempfile.TemporaryDirectory() as folder:                      # check_urdf reads only files
    path = Path(folder) / "no_axis.urdf"
    path.write_text(no_axis_text, encoding="utf-8")
    result = subprocess.run(["check_urdf", str(path)], capture_output=True, text=True)
    print("(1) check_urdf:", "passed" if result.returncode == 0 else "rejected",
          "/", next(line for line in result.stdout.splitlines() if "Parsed" in line or "Error" in line))

angles = {"shoulder": np.deg2rad(30), "elbow": np.deg2rad(45)}          # shoulder 30 degrees, elbow 45 degrees
original = URDF.from_xml_string(original_text)
no_axis = URDF.from_xml_string(no_axis_text)
print("    elbow.axis =", no_axis.joint_map["elbow"].axis)                # None -> it turns about the default x axis
print("    original tip    :", clean(urdf_forward_kinematics(original, angles, "tip")[:3, 3]))
print("    tip without axis:", clean(urdf_forward_kinematics(no_axis, angles, "tip")[:3, 3]))

# ---------------------------------------------------------------- (2) rpy (90, 0, 90) degrees
roll, pitch, yaw = np.deg2rad([90, 0, 90])
urdf = f"""<robot name="rpy_test">
  <link name="base_link"/><link name="tip"/>
  <joint name="j" type="fixed"><parent link="base_link"/><child link="tip"/>
    <origin xyz="0 0 0" rpy="{roll} {pitch} {yaw}"/></joint>
</robot>"""
with state_publisher(urdf), connect() as arm:
    R = arm.lookup("base_link", "tip")[:3, :3]                         # the rotation tf2 computed
print("(2) same as lowercase xyz?:", np.allclose(R, Rotation.from_euler("xyz", [roll, pitch, yaw]).as_matrix()))
print("    same as uppercase XYZ?:", np.allclose(R, Rotation.from_euler("XYZ", [roll, pitch, yaw]).as_matrix()))
print("    the tip's x axis", clean(R[:, 0]), " z axis", clean(R[:, 2]))      # columns of the rotation matrix = directions of the child's axes
