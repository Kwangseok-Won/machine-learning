# English rewrite of the class version of src/05-ros2-basics/센서노드.py (course repo commit 5503f20)
"""Section 5.11 lab, sense: a position sensor node that takes the true position and sends out a noisy measurement."""
import numpy as np
import rclpy
from geometry_msgs.msg import PointStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time

from point_robot.pointbot import measure_position


class PositionSensor(Node):
    def __init__(self):
        super().__init__("position_sensor")
        self.noise = self.declare_parameter("noise", 0.0).value       # m
        self.seed = self.declare_parameter("seed", 1).value
        self.publisher = self.create_publisher(PointStamped, "measured_position", 10)
        self.create_subscription(PointStamped, "true_position", self.measure, 10)

    def measure(self, true_msg: PointStamped) -> None:
        # Seed the random numbers with the time stamp, so a measurement at the same time gives the same noise however often it is redone
        rng = np.random.default_rng([self.seed, Time.from_msg(true_msg.header.stamp).nanoseconds])
        measured_xy = measure_position(np.array([true_msg.point.x, true_msg.point.y]), rng, self.noise)
        measured = PointStamped()
        measured.header = true_msg.header                             # keep when, and in which frame, it was measured
        measured.point.x, measured.point.y = float(measured_xy[0]), float(measured_xy[1])
        self.publisher.publish(measured)


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(PositionSensor())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
