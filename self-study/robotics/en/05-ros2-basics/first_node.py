# English rewrite of the class version of src/05-ros2-basics/첫노드.py (course repo commit 5503f20)
"""Section 5.2: the first node, which counts a beat every 0.5 s."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class FirstNode(Node):
    def __init__(self):
        super().__init__("first_node")                      # the name used inside ROS
        self.beat = 0
        self.timer = self.create_timer(0.5, self.count_beat)  # call count_beat every 0.5 s
        self.get_logger().info("Node started")

    def count_beat(self) -> None:
        self.beat += 1
        self.get_logger().info(f"Beat {self.beat}")
        if self.beat == 3:                                   # the book counts only three beats, then stops
            self.get_logger().info("Counted three beats, so stopping")
            rclpy.shutdown()


def main() -> None:
    try:
        with rclpy.init():            # set up ROS 2 communication; clean up when leaving the block
            node = FirstNode()
            rclpy.spin(node)          # wait, calling a callback whenever a timer fires or a message arrives
    except (KeyboardInterrupt, ExternalShutdownException):
        pass                          # treat Ctrl+C or a shutdown request from outside as a normal exit


if __name__ == "__main__":
    main()
