# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/%ED%8C%94%EB%B3%B4%EA%B8%B0.launch.py
"""Launch file that puts the example arm on screen: xacro -> robot_state_publisher, joint_state_publisher in place of joint sliders, RViz."""
from pathlib import Path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

XACRO_FILE = Path(__file__).with_name("example_arm.urdf.xacro")


def generate_launch_description() -> LaunchDescription:
    # The text that running xacro prints becomes the parameter value as it is (pinned down as a string)
    description = ParameterValue(Command(["xacro ", str(XACRO_FILE)]), value_type=str)
    return LaunchDescription([
        DeclareLaunchArgument("rviz", default_value="true"),
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": description}]),
        Node(package="joint_state_publisher", executable="joint_state_publisher",
             parameters=[{"zeros.joint2": 0.7854, "zeros.joint3": 1.0472}]),
        Node(package="rviz2", executable="rviz2", condition=IfCondition(LaunchConfiguration("rviz"))),
    ])
