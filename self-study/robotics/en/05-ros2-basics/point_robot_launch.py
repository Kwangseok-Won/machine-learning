# English rewrite of the class version of src/05-ros2-basics/점로봇_launch.py (course repo commit 5503f20)
"""Section 5.11 lab: start the sensor, judge and simulator nodes at once."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def float_arg(name: str) -> ParameterValue:
    """Pass text from the command line on as a float parameter (written as an integer, like gain:=2, it still becomes 2.0)."""
    return ParameterValue(LaunchConfiguration(name), value_type=float)


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription([
        DeclareLaunchArgument("gain", default_value="1.5"),       # change it like ros2 launch ... gain:=4.0
        DeclareLaunchArgument("noise", default_value="0.0"),
        DeclareLaunchArgument("slip", default_value="0.0"),
        DeclareLaunchArgument("record", default_value=""),
        DeclareLaunchArgument("start_wait", default_value="0.0"),  # wait before the first step (s). Used when recording
        Node(package="point_robot", executable="sensor", output="screen",
             parameters=[{"noise": float_arg("noise")}]),
        Node(package="point_robot", executable="judge", output="screen",
             parameters=[{"gain": float_arg("gain")}]),
        Node(package="point_robot", executable="simulator", output="screen",
             parameters=[{"slip": float_arg("slip"),
                         "record": LaunchConfiguration("record"),
                         "start_wait": float_arg("start_wait")}],
             on_exit=Shutdown()),                                  # when the simulator ends, end everything
    ])
