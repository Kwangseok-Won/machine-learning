# English rewrite of the class version of src/05-ros2-basics/배터리발행.py (course repo commit 5503f20)
"""Section 5.3: a node that publishes the battery voltage every 0.2 s (the voltages are made up for the example)."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float32


class BatteryPublisher(Node):
    def __init__(self):
        super().__init__("battery_publisher")
        self.publisher = self.create_publisher(Float32, "battery_voltage", 10)   # type, topic name, queue depth
        self.sent_count = 0
        self.create_timer(0.2, self.send)

    def send(self) -> None:
        if self.publisher.get_subscription_count() == 0:    # wait while nobody is listening
            return
        msg = Float32()
        msg.data = 12.5 - 0.2 * self.sent_count             # for the example: drops 0.2 V each time
        self.publisher.publish(msg)
        self.get_logger().info(f"Sent: {msg.data:.1f}V")
        self.sent_count += 1
        if self.sent_count == 5:                            # the book sends only five times, then stops
            rclpy.shutdown()


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(BatteryPublisher())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == "__main__":
    main()
