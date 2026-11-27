# English rewrite of the class version of src/05-ros2-basics/인터페이스패키지.sh (course repo commit 5503f20)
# Section 5.9: create and build an interface package that holds the action type MoveTo
mkdir -p /tmp/ws/src/robot_interfaces/action && cd /tmp/ws/src/robot_interfaces

cat > action/MoveTo.action <<'DEF'
# Goal: where to go
float64 x
float64 y
---
# Result: distance left to the goal when finished (m)
float64 error
---
# Feedback along the way: distance left now (m)
float64 remaining
DEF

cat > CMakeLists.txt <<'DEF'
cmake_minimum_required(VERSION 3.20)
project(robot_interfaces)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME} "action/MoveTo.action")
ament_package()
DEF

cat > package.xml <<'DEF'
<?xml version="1.0"?>
<package format="3">
  <name>robot_interfaces</name>
  <version>0.1.0</version>
  <description>Action types for the point robot</description>
  <maintainer email="reader@example.com">reader</maintainer>
  <license>MIT</license>
  <buildtool_depend>ament_cmake</buildtool_depend>
  <buildtool_depend>rosidl_default_generators</buildtool_depend>
  <exec_depend>rosidl_default_runtime</exec_depend>
  <member_of_group>rosidl_interface_packages</member_of_group>
  <export><build_type>ament_cmake</build_type></export>
</package>
DEF

cd /tmp/ws && colcon build --packages-select robot_interfaces > /tmp/build.txt
source /tmp/ws/install/setup.bash
