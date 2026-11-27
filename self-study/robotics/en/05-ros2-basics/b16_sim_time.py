# English rewrite of the class version of src/05-ros2-basics/b16_sim_time.py (course repo commit 5503f20)
"""Section 5.7: /clock and use_sim_time. Checks a timer that runs on simulation time."""
import rclpy
from rclpy.executors import SingleThreadedExecutor      # imported explicitly
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.time import Time
from rosgraph_msgs.msg import Clock

with rclpy.init():
    # A stand-in for a simulator: announces 'the simulation time now' on the /clock topic
    clock_node = Node("fake_simulator")
    clock_publisher = clock_node.create_publisher(Clock, "/clock", 10)

    # A node with use_sim_time on: uses /clock as its clock instead of the wall clock
    control_node = Node("controller", parameter_overrides=[Parameter("use_sim_time", value=True)])
    control_node.create_timer(
        1.0, lambda: print(f"timer: simulation time {control_node.get_clock().now().nanoseconds / 1e9:.1f} s"))

    executor = SingleThreadedExecutor()
    executor.add_node(clock_node)
    executor.add_node(control_node)
    for _ in range(20):                                  # time for the two nodes to find each other (about 1 s)
        executor.spin_once(timeout_sec=0.05)
    for step in range(1, 36):                            # let simulation time run in 0.1 s steps up to 3.5 s
        clock_publisher.publish(Clock(clock=Time(nanoseconds=step * 100_000_000).to_msg()))
        for _ in range(3):
            executor.spin_once(timeout_sec=0.01)
    print("Control node time:", control_node.get_clock().now().nanoseconds / 1e9, "s")
    print("Clock node time:", clock_node.get_clock().now().nanoseconds / 1e9 > 1e9, "(wall clock: seconds since 1970)")
