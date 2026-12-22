"""Start the nodes of robo-cleaner that exist so far: the simulator and the arm.

A draft written for the learner on 2026-12-01. Edit it.

Usage (inside the ROS 2 container, after  source /src/ros2/build_ws.sh):
    ros2 launch /src/ros2/robo_cleaner_launch.py
    ros2 launch /src/ros2/robo_cleaner_launch.py keyframe:=ready steps:=50
    ros2 launch /src/ros2/robo_cleaner_launch.py free_run:=true arm:=false

The pattern is the launch file of the course's point robot (chapter 5): arguments
come in as text, the numbers are turned into typed parameters, and the launch ends
when the simulator ends.

The arguments are in ARGUMENTS below. This prints them with their defaults:
    ros2 launch /src/ros2/robo_cleaner_launch.py --show-args
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, Shutdown
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

# name, default, what it is. The default of hold is the value given to keyframe.
ARGUMENTS = (
    ("scene", "", "scene file. Empty: scenes/desk_v0.xml of the repository"),
    ("period", "0.02", "control period in s"),
    ("keyframe", "standby", "keyframe of the scene where the simulation starts"),
    ("hold", LaunchConfiguration("keyframe"), "keyframe the arm node holds"),
    ("steps", "0", "the simulator stops after this many periods. 0: no limit"),
    ("free_run", "false", "true: the simulator advances alone, takes no command"),
    ("start_wait", "0.0", "wall time in s before the simulator's first message"),
    ("record", "", "file for the trace of the simulator. Empty: none"),
    ("arm", "true", "false: do not start the arm node"),
)


def typed(name: str, kind: type) -> ParameterValue:
    """Pass a launch argument on as a parameter of one type (steps:=50 is an int)."""
    return ParameterValue(LaunchConfiguration(name), value_type=kind)


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription(
        [
            *(
                DeclareLaunchArgument(name, default_value=default, description=what)
                for name, default, what in ARGUMENTS
            ),
            Node(
                package="robo_cleaner_nodes",
                executable="simulator",
                output="screen",
                parameters=[
                    {
                        "scene": typed("scene", str),
                        "period": typed("period", float),
                        "keyframe": typed("keyframe", str),
                        "steps": typed("steps", int),
                        "free_run": typed("free_run", bool),
                        "start_wait": typed("start_wait", float),
                        "record": typed("record", str),
                    }
                ],
                on_exit=Shutdown(),  # when the simulator ends, everything ends
            ),
            Node(
                package="robo_cleaner_nodes",
                executable="arm",
                output="screen",
                parameters=[
                    {
                        "use_sim_time": True,  # this node follows /clock
                        "scene": typed("scene", str),
                        "hold": typed("hold", str),
                    }
                ],
                condition=IfCondition(LaunchConfiguration("arm")),
            ),
        ]
    )
