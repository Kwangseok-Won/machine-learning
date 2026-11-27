# English rewrite of the class version of src/05-ros2-basics/로그노드.py (course repo commit 5503f20)
"""Section 5.12: a node that logs a falling battery voltage at four log levels."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

START_VOLTAGE = 12.6      # V. A fully charged battery
DROP_PER_READING = 0.08   # V. How much it drops at each reading (much faster than in reality)
WARN_VOLTAGE = 11.8       # V. Below this the robot must go and charge
CRITICAL_VOLTAGE = 11.2   # V. Below this it shuts off soon
READINGS = 20
WARN_INTERVAL = 0.5       # s. Do not log the same warning more often than this


class BatteryLogger(Node):
    def __init__(self):
        super().__init__("battery_logger")
        self.count = 0
        self.create_timer(0.2, self.measure)

    def measure(self) -> None:
        voltage = round(START_VOLTAGE - DROP_PER_READING * self.count, 2)
        logger = self.get_logger()
        logger.info("Battery monitoring started", once=True)           # logged only the first time
        logger.debug(f"reading {self.count}: {voltage:.2f}V")          # at every reading
        if voltage < CRITICAL_VOLTAGE:
            logger.error(f"{voltage:.2f}V, shutting off soon. Must stop at once")
        elif voltage < WARN_VOLTAGE:
            logger.warning(f"{voltage:.2f}V, needs charging",
                           throttle_duration_sec=WARN_INTERVAL)        # at most once per 0.5 s
        self.count += 1
        if self.count == READINGS:
            rclpy.shutdown()


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(BatteryLogger())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == "__main__":
    main()
