# English rewrite of the class version of src/05-ros2-basics/배터리_launch.py (course repo commit 5503f20)
"""Section 5.10: a launch file that starts the battery nodes of two robots at once."""
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    nodes = []
    for robot in ["robot1", "robot2"]:               # start two copies of the same nodes, changing only the namespace
        nodes.append(Node(package="battery_demo", executable="battery_monitor", namespace=robot, output="screen"))
        nodes.append(Node(package="battery_demo", executable="battery_publisher", namespace=robot, output="screen"))
    return LaunchDescription(nodes)
