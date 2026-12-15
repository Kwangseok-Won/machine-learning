"""The arm node, first version: holds one pose in lockstep with the simulator.

A draft written for the learner on 2026-12-01. Edit it.

It runs only inside the ROS 2 container, built by ros2/build_ws.sh. This first
version has no action server, no inverse kinematics and no limit checks yet
(docs/architecture.md, the first three steps). It proves the lockstep: for every
joint_states message it publishes one joint_command with the same stamp, so the
simulator advances exactly one control period per answer. The pattern is the
controller node of the course's point robot (chapter 5, section 5.11), which copies
the stamp of the measurement into its command.

Subscribes  joint_states    sensor_msgs/msg/JointState    six joints, stamped
Publishes   joint_command   sensor_msgs/msg/JointState    six target angles (rad)

Parameters
    scene   scene file. Empty: scenes/desk_v0.xml of the repository
    hold    the keyframe whose commanded angles this node keeps sending (standby)

The node reads the scene file once to look up that keyframe. It never advances a
simulation: only the simulator node calls mj_step.
"""

from pathlib import Path

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import JointState

from robo_cleaner.simulation import JOINT_NAMES, keyframe_command


class Arm(Node):
    def __init__(self) -> None:
        super().__init__("arm")
        scene = self.declare_parameter("scene", "").value
        hold = self.declare_parameter("hold", "standby").value
        self.target = keyframe_command(hold, Path(scene) if scene else None)
        self.publisher = self.create_publisher(JointState, "joint_command", 10)
        self.create_subscription(JointState, "joint_states", self.on_state, 10)
        self.get_logger().info(f"holding {hold}: {list(self.target)}")

    def on_state(self, state: JointState) -> None:
        command = JointState()
        command.header.stamp = state.header.stamp  # which state this command answers
        command.name = list(JOINT_NAMES)
        command.position = list(self.target)
        self.publisher.publish(command)


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(Arm())
    except KeyboardInterrupt, ExternalShutdownException:
        pass


if __name__ == "__main__":
    main()
