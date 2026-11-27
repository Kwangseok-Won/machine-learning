# English rewrite of the class version of src/05-ros2-basics/시뮬레이터노드.py (course repo commit 5503f20)
"""Section 5.11 lab, act: a simulator node that takes velocity commands and moves the point robot one step at a time."""
import time

import numpy as np
import rclpy
from geometry_msgs.msg import PointStamped, TwistStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time

from point_robot.pointbot import move


class Simulator(Node):
    def __init__(self):
        super().__init__("simulator")
        self.period = self.declare_parameter("period", 0.1).value         # simulation time of one step (s)
        self.num_steps = self.declare_parameter("steps", 80).value
        self.slip = self.declare_parameter("slip", 0.0).value
        self.record_file = self.declare_parameter("record", "").value     # name of the CSV file that keeps the path
        self.start_wait = self.declare_parameter("start_wait", 0.0).value  # extra time to wait before the first step (s)
        self.created_at = time.monotonic()
        self.step, self.position = 0, np.array([0.0, 0.0])
        self.path = [self.position]
        self.publisher = self.create_publisher(PointStamped, "true_position", 10)
        self.create_subscription(TwistStamped, "cmd_vel", self.on_command, 10)
        self.last_step = -1
        self.create_timer(0.5, self.republish_if_stalled)

    def now_ns(self) -> int:
        return round(self.step * self.period * 1e9)                     # simulation time (ns)

    def publish_position(self) -> None:
        msg = PointStamped()
        msg.header.stamp = Time(nanoseconds=self.now_ns()).to_msg()
        msg.header.frame_id = "world"
        msg.point.x, msg.point.y = float(self.position[0]), float(self.position[1])
        self.publisher.publish(msg)

    def republish_if_stalled(self) -> None:
        # If a message got lost, as when first connecting, and not one step was made in 0.5 s, announce the current position again
        if time.monotonic() - self.created_at < self.start_wait:
            return                                                      # give nodes such as a recorder time to attach to the topic
        if self.step == self.last_step:
            self.publish_position()
        self.last_step = self.step

    def on_command(self, command: TwistStamped) -> None:
        if Time.from_msg(command.header.stamp).nanoseconds != self.now_ns():
            return                                                      # drop commands meant for an earlier step
        rng = np.random.default_rng([7, self.step])                     # slip fixed for each step
        velocity = np.array([command.twist.linear.x, command.twist.linear.y])
        self.position = move(self.position, velocity, self.period, rng, self.slip)
        self.step += 1
        self.path.append(self.position)
        if self.step % 10 == 0:
            self.get_logger().info(f"{self.step * self.period:.1f} s: position {np.round(self.position, 3)}")
        if self.step < self.num_steps:
            self.publish_position()
        else:
            self.finish()

    def finish(self) -> None:
        if self.record_file:
            np.savetxt(self.record_file, np.array(self.path), delimiter=",", header="x,y", comments="")
        self.get_logger().info(f"{self.step} steps done. Last position {np.round(self.position, 3)}")
        rclpy.shutdown()


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(Simulator())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
