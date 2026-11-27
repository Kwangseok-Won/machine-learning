# English rewrite of the class version of src/05-ros2-basics/모터서버.py (course repo commit 5503f20)
"""Section 5.5: a node that offers a service to turn the motor on and off."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import SetBool


class MotorDriver(Node):
    def __init__(self):
        super().__init__("motor_driver")
        self.enabled = False
        self.create_service(SetBool, "enable_motor", self.handle_request)   # type, service name, callback

    def handle_request(self, request: SetBool.Request, response: SetBool.Response) -> SetBool.Response:
        if request.data == self.enabled:              # refuse when it is already in that state
            response.success = False
            response.message = "already on" if self.enabled else "already off"
        else:
            self.enabled = request.data
            response.success = True
            response.message = "motor turned on" if self.enabled else "motor turned off"
        self.get_logger().info(f"request {request.data} -> {response.message}")
        return response


def main() -> None:
    try:
        with rclpy.init():
            rclpy.spin(MotorDriver())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == "__main__":
    main()
