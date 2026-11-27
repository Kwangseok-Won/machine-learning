# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/tf%EB%8F%84%EA%B5%AC.py
"""Chapter 6 tools: start robot_state_publisher, send joint angles, and ask tf2 for transforms."""
import json
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.time import Time
from scipy.spatial.transform import Rotation
from sensor_msgs.msg import JointState
from tf2_ros import Buffer, TransformListener

HERE = Path(__file__).parent              # the folder that holds this file and the URDF files


@contextmanager
def state_publisher(urdf_text: str):
    """Start a robot_state_publisher node on its own and stop it when the with block ends.
    The URDF text goes in through a parameter file. Passed on the command line with -p, it fails to parse because of the header comment xacro adds."""
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as param_file:
        settings = {"robot_state_publisher": {"ros__parameters": {"robot_description": urdf_text}}}
        json.dump(settings, param_file)                          # JSON is also valid YAML
        param_file.flush()
        command = ["ros2", "run", "robot_state_publisher", "robot_state_publisher",
                   "--ros-args", "--params-file", param_file.name]
        process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            yield process
        finally:
            process.terminate()
            process.wait()


def to_matrix(transform_msg) -> np.ndarray:
    """TransformStamped -> 4x4 homogeneous transform matrix. A ROS quaternion has fields named x, y, z, w."""
    t, q = transform_msg.transform.translation, transform_msg.transform.rotation
    T = np.eye(4)  # noqa: N806
    T[:3, :3] = Rotation.from_quat([q.x, q.y, q.z, q.w]).as_matrix()
    T[:3, 3] = [t.x, t.y, t.z]
    return T


class ArmClient(Node):
    """A node that sends joint angles on /joint_states and takes transforms out of a tf2 buffer."""

    def __init__(self) -> None:
        super().__init__("arm_client")
        self.publisher = self.create_publisher(JointState, "joint_states", 10)
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self, spin_thread=True)   # receiving runs on its own thread
        deadline = time.monotonic() + 10
        while self.publisher.get_subscription_count() == 0:                  # until the receiving side connects
            if time.monotonic() > deadline:
                raise TimeoutError("no node (robot_state_publisher) is receiving joint_states")
            time.sleep(0.05)

    def send_joints(self, names: list[str], angles, check_frames=("base_link", "tip")) -> Time:
        """Publish joint angles (rad) and return the stamp put on the message.
        The first few may be missed while the receiving side is still connecting, so send again until tf2 has the transform for that stamp."""
        while True:
            now = self.get_clock().now()
            msg = JointState(name=list(names), position=[float(angle) for angle in angles])
            msg.header.stamp = now.to_msg()
            self.publisher.publish(msg)
            if self.buffer.can_transform(*check_frames, now, timeout=Duration(seconds=0.2)):
                return now

    def lookup(self, target: str, source: str, stamp: Time | None = None) -> np.ndarray:
        """Ask tf2: the 4x4 transform of the source frame seen from the target frame (T_target_source)."""
        msg = self.buffer.lookup_transform(target, source, stamp or Time(), timeout=Duration(seconds=5))
        return to_matrix(msg)


@contextmanager
def connect():
    """Start rclpy and create one ArmClient node."""
    rclpy.init()
    node = ArmClient()
    try:
        yield node
    finally:
        node.destroy_node()
        rclpy.shutdown()
