# English rewrite of the class version of src/05-ros2-basics/b15_executor.py (course repo commit 5503f20)
import time

import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import MultiThreadedExecutor, SingleThreadedExecutor
from rclpy.node import Node


class OneBodyRobot(Node):
    """A motor loop (every 0.01 s) and slow camera processing (every 0.5 s, 0.2 s each time) in one node."""

    def __init__(self, split_groups: bool):
        super().__init__("one_body_robot")
        motor_group = MutuallyExclusiveCallbackGroup() if split_groups else None
        camera_group = MutuallyExclusiveCallbackGroup() if split_groups else None
        self.motor_times = []
        self.create_timer(0.01, self.motor, callback_group=motor_group)
        self.create_timer(0.5, self.camera, callback_group=camera_group)

    def motor(self) -> None:
        self.motor_times.append(time.monotonic())

    def camera(self) -> None:
        time.sleep(0.2)                     # finding the object in the photo takes 0.2 s


def measure(executor, split_groups: bool) -> None:
    node = OneBodyRobot(split_groups)
    executor.add_node(node)
    end_time = time.monotonic() + 2.0
    while time.monotonic() < end_time:      # run for 2 s
        executor.spin_once(timeout_sec=0.01)
    executor.remove_node(node)
    gaps = [b - a for a, b in zip(node.motor_times, node.motor_times[1:])]
    print(f"{type(executor).__name__:22s}: longest gap in the motor loop {max(gaps):.1f} s")
    node.destroy_node()


with rclpy.init():
    measure(SingleThreadedExecutor(), split_groups=False)
    measure(MultiThreadedExecutor(num_threads=2), split_groups=True)
