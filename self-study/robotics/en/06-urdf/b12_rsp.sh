# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b12_rsp.sh
# Start robot_state_publisher and joint_state_publisher with two_link_arm.urdf and look inside
cd "$(dirname "$0")"
ros2 run robot_state_publisher robot_state_publisher \
    --ros-args -p robot_description:="$(cat two_link_arm.urdf)" > /dev/null 2>&1 &
ros2 run joint_state_publisher joint_state_publisher \
    --ros-args -p zeros.shoulder:=0.5236 -p zeros.elbow:=0.7854 > /dev/null 2>&1 &
sleep 3                                       # time for the nodes to start and find each other
echo "--- nodes ---";  ros2 node list
echo "--- topics ---";  ros2 topic list
echo "--- /joint_states once ---"
ros2 topic echo --once /joint_states --field name
ros2 topic echo --once /joint_states --field position
echo "--- tf2_echo base_link tip ---"
timeout 3 ros2 run tf2_ros tf2_echo base_link tip 2> /dev/null | grep -m1 -A8 "Translation"
kill %1 %2
