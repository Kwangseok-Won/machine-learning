# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b16_static_camera.py
import subprocess

import numpy as np

from arm_tools import forward_kinematics, transform
from rotation_tools import Rz, clean
from tf_tools import HERE, connect, state_publisher

urdf = subprocess.run(["xacro", str(HERE / "example_arm.urdf.xacro")], capture_output=True, text=True, check=True).stdout
joint_names = [f"joint{i}" for i in range(1, 7)]
# A camera is screwed on 4 cm beside the wrist (link6): a static transform. The lens (z) points along the tool, mounted turned by 90 degrees
camera_mount = subprocess.Popen(
    ["ros2", "run", "tf2_ros", "static_transform_publisher", "--x", "0.04", "--z", "0.02",
     "--yaw", str(np.pi / 2), "--frame-id", "link6", "--child-frame-id", "camera"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
T_wrist_camera = transform(Rz(90), [0.04, 0.0, 0.02])             # the same mounting as a matrix
cup_camera = np.array([0.02, -0.01, 0.25, 1.0])              # the cup the camera saw (in the camera frame)

with state_publisher(urdf), connect() as arm:
    for q_deg in [[30, 45, 60, 0, 45, 0], [-20, 30, 70, 0, 60, 0]]:
        q = np.deg2rad(q_deg)
        stamp = arm.send_joints(joint_names, q)
        T_base_camera = arm.lookup("base_link", "camera", stamp)          # moving chain + static transform
        direct = forward_kinematics(q)[5] @ T_wrist_camera                  # T_base_wrist @ T_wrist_camera
        print(f"Pose {q_deg}")
        print("  cup in the base frame via tf2     :", clean((T_base_camera @ cup_camera)[:3]))
        print("  cup in the base frame via matrices:", clean((direct @ cup_camera)[:3]))
camera_mount.terminate()
camera_mount.wait()
