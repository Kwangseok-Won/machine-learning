# English rewrite of the class version of src/05-ros2-basics/속도제한노드.py (course repo commit 5503f20)
"""Section 5.6: a node that takes its maximum speed as a parameter and checks the value on every change."""
import rclpy
from rcl_interfaces.msg import SetParametersResult
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.parameter import Parameter

SAFETY_LIMIT = 1.0  # m/s. Nobody can set it faster than this


class SpeedLimiter(Node):
    def __init__(self):
        super().__init__("speed_limiter")
        self.add_on_set_parameters_callback(self.validate_parameters)   # attach the check first
        self.declare_parameter("max_speed", 0.5)        # declare: name and default (the default sets the type)
        self.declare_parameter("robot_name", "pointbot")
        max_speed = self.get_parameter("max_speed").value
        name = self.get_parameter("robot_name").value
        self.get_logger().info(f"Starting {name} with a max speed of {max_speed}m/s")

    def validate_parameters(self, params: list[Parameter]) -> SetParametersResult:
        for p in params:
            if p.name == "max_speed" and not 0.0 < p.value <= SAFETY_LIMIT:
                return SetParametersResult(successful=False, reason=f"must be greater than 0 and at most {SAFETY_LIMIT}")
            self.get_logger().info(f"{p.name} = {p.value}")
        return SetParametersResult(successful=True)


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(SpeedLimiter())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == "__main__":
    main()
