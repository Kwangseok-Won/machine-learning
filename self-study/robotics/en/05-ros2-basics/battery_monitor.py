# English rewrite of the class version of src/05-ros2-basics/배터리구독.py (course repo commit 5503f20)
"""Section 5.3: a node that subscribes to the battery voltage and warns when it is low."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float32

WARN_VOLTAGE = 12.0       # V. Below this the robot must go and charge


class BatteryMonitor(Node):
    def __init__(self):
        super().__init__("battery_monitor")
        self.create_subscription(Float32, "battery_voltage", self.on_voltage, 10)

    def on_voltage(self, msg: Float32) -> None:       # called each time a message arrives
        if msg.data < WARN_VOLTAGE:
            self.get_logger().warning(f"Received: {msg.data:.1f}V, needs charging")
        else:
            self.get_logger().info(f"Received: {msg.data:.1f}V")


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(BatteryMonitor())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == "__main__":
    main()
