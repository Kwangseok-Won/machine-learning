# Build the ROS 2 package of the robo-cleaner nodes in /tmp/ws. Run inside the container.
#
# A draft written for the learner on 2026-12-01. Edit it.
#
# Usage (the repository is mounted at /src):
#     source /src/ros2/build_ws.sh
# Source it, do not run it: it adds the built package and the core to this shell.
#
# What it does, the way the package script of the course does it (chapter 5, section 5.8):
#   - creates the ament_python package robo_cleaner_nodes in /tmp/ws/src
#   - copies ros2/nodes/*_node.py into it and writes setup.py with one entry per file:
#     simulator_node.py becomes the executable "simulator"
#   - runs colcon build and sources the result
#   - puts src/ of the repository on PYTHONPATH, so that the nodes import the same
#     core (robo_cleaner) that the tests on the PC import. The core is not copied.
# /tmp/ws is gone when the container stops (--rm): source this file in every new
# container. After a change in ros2/nodes, source it again. A change in the core
# needs no build. The build record is /tmp/build_ws.txt.
#
# This file must keep LF line ends (.gitattributes): bash in the container does not
# read a script with CRLF line ends.

RC_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
_rc_pkg=robo_cleaner_nodes
_rc_here=$PWD

mkdir -p /tmp/ws/src && cd /tmp/ws/src
if [[ ! -d $_rc_pkg ]]; then                       # the second time in one container: keep the package
    ros2 pkg create "$_rc_pkg" --build-type ament_python \
        --dependencies rclpy sensor_msgs rosgraph_msgs > /tmp/build_ws.txt 2>&1
fi
_rc_entries=""
for _rc_file in "$RC_ROOT"/ros2/nodes/*_node.py; do
    cp "$_rc_file" "$_rc_pkg/$_rc_pkg/"
    _rc_module=$(basename "$_rc_file" .py)         # simulator_node
    _rc_entries+="            '${_rc_module%_node} = $_rc_pkg.$_rc_module:main',"$'\n'
done
cat > "$_rc_pkg/setup.py" <<SETUP
from setuptools import find_packages, setup

setup(
    name='$_rc_pkg',
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/$_rc_pkg']),
        ('share/$_rc_pkg', ['package.xml']),
    ],
    install_requires=['setuptools'],
    entry_points={
        'console_scripts': [
$_rc_entries        ],
    },
)
SETUP
cd /tmp/ws && colcon build --packages-select "$_rc_pkg" >> /tmp/build_ws.txt 2>&1
_rc_status=$?
if [[ $_rc_status -eq 0 ]]; then
    source /tmp/ws/install/setup.bash              # the new package, in this shell
    if [[ ":$PYTHONPATH:" != *":$RC_ROOT/src:"* ]]; then
        export PYTHONPATH="$RC_ROOT/src:$PYTHONPATH"   # the core, not copied
    fi
else
    echo "FAIL colcon build of $_rc_pkg: see /tmp/build_ws.txt"
fi
cd "$_rc_here"
unset _rc_pkg _rc_here _rc_entries _rc_file _rc_module
return $_rc_status 2>/dev/null || exit $_rc_status
