# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b18_tf_mistakes.py
import json
import subprocess
import tempfile

import numpy as np
from rclpy.duration import Duration
from rclpy.time import Time
from tf2_ros import TransformException

from tf_tools import HERE, connect, state_publisher

# Mistake 1: an inertial written on the root link -> robot_state_publisher leaves a warning
urdf6 = subprocess.run(["xacro", str(HERE / "example_arm.urdf.xacro")], capture_output=True, text=True, check=True).stdout
with tempfile.NamedTemporaryFile("w", suffix=".yaml") as param_file:
    json.dump({"robot_state_publisher": {"ros__parameters": {"robot_description": urdf6}}}, param_file)
    param_file.flush()
    result = subprocess.run(["timeout", "2", "ros2", "run", "robot_state_publisher", "robot_state_publisher",
                             "--ros-args", "--params-file", param_file.name], capture_output=True, text=True)
warning = next(line for line in result.stderr.splitlines() if "kdl_parser" in line)
print("Mistake 1:", warning.split("]: ", 1)[1].split(".")[0])

# Mistake 2: one joint left out of joint_states -> the frames below it do not appear in tf
with state_publisher((HERE / "two_link_arm.urdf").read_text()), connect() as arm:
    stamp = arm.send_joints(["shoulder"], [0.5], check_frames=("base_link", "upper_arm"))    # elbow left out
    print("Mistake 2: up to upper_arm it works ->", bool(arm.buffer.can_transform("base_link", "upper_arm", stamp)))
    try:
        arm.buffer.lookup_transform("base_link", "tip", Time(), timeout=Duration(seconds=1))
    except TransformException as error:          # the common parent of the tf2 lookup errors
        print("           tip ->", type(error).__name__)
        print("          ", str(error).split(" because ")[1].split(".")[0])
