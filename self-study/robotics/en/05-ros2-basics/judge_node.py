# English rewrite of the class version of src/05-ros2-basics/판단노드.py (course repo commit 5503f20)
"""Section 5.11 lab, decide: a node that takes the measured position and sends a velocity command by proportional control."""
import numpy as np
import rclpy
from geometry_msgs.msg import PointStamped, TwistStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class Judge(Node):
    def __init__(self):
        super().__init__("judge")
        self.declare_parameter("gain", 1.5)                 # how many m/s to go per 1 m of distance left
        self.declare_parameter("goal", [2.0, 1.0])          # goal position (m)
        self.publisher = self.create_publisher(TwistStamped, "cmd_vel", 10)
        self.create_subscription(PointStamped, "measured_position", self.decide, 10)

    def decide(self, measured: PointStamped) -> None:
        gain = self.get_parameter("gain").value             # read every time, so a change while running takes effect at once
        goal = np.array(self.get_parameter("goal").value)
        velocity = gain * (goal - np.array([measured.point.x, measured.point.y]))
        command = TwistStamped()
        command.header.stamp = measured.header.stamp        # mark which measurement this command answers
        command.twist.linear.x, command.twist.linear.y = float(velocity[0]), float(velocity[1])
        self.publisher.publish(command)


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(Judge())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
