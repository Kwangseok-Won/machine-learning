# English rewrite of the class version of src/05-ros2-basics/b05_interface_show.sh (course repo commit 5503f20)
# Section 5.3 (session 20): look at the layout of message types. Run inside the container
source /src/book_env.sh
echo "## std_msgs/msg/Float32 (one float)"
ros2 interface show std_msgs/msg/Float32
echo "## geometry_msgs/msg/Twist (velocity command: x, y, z for both linear and angular)"
ros2 interface show geometry_msgs/msg/Twist
echo "## geometry_msgs/msg/PointStamped (a point with a header)"
ros2 interface show geometry_msgs/msg/PointStamped
echo "## Number of message types installed in this image"
ros2 interface list --only-msgs | grep -c "/msg/"
