# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b05_rpy_check.py
import subprocess

import numpy as np
from scipy.spatial.transform import Rotation

from tf_tools import connect, state_publisher

roll, pitch, yaw = np.deg2rad([10, 20, 30])      # the same values as chapter 2, section 2.4
# A URDF with a single fixed joint that has only an origin rpy
urdf = f"""<robot name="rpy_test">
  <link name="base_link"/><link name="tip"/>
  <joint name="j" type="fixed"><parent link="base_link"/><child link="tip"/>
    <origin xyz="0 0 0" rpy="{roll} {pitch} {yaw}"/></joint>
</robot>"""
# Give the same three numbers to the command-line tool static_transform_publisher as well
static_pub = subprocess.Popen(
    ["ros2", "run", "tf2_ros", "static_transform_publisher", "--roll", str(roll), "--pitch", str(pitch),
     "--yaw", str(yaw), "--frame-id", "base_link", "--child-frame-id", "camera"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
with state_publisher(urdf), connect() as arm:
    R_urdf = arm.lookup("base_link", "tip")[:3, :3]
    R_cli = arm.lookup("base_link", "camera")[:3, :3]
static_pub.terminate()
static_pub.wait()

candidates = {"Rz(yaw) @ Ry(pitch) @ Rx(roll)": Rotation.from_euler("z", yaw).as_matrix()
              @ Rotation.from_euler("y", pitch).as_matrix() @ Rotation.from_euler("x", roll).as_matrix(),
              "scipy lowercase 'xyz' (fixed axes)": Rotation.from_euler("xyz", [roll, pitch, yaw]).as_matrix(),
              "scipy uppercase 'XYZ' (moving axes)": Rotation.from_euler("XYZ", [roll, pitch, yaw]).as_matrix()}
for name, R in candidates.items():
    print(f"{name:35s}: URDF {np.allclose(R_urdf, R)!s:5s} / static_transform_publisher {np.allclose(R_cli, R)}")
