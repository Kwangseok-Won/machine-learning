# English rewrite of the class version of src/05-ros2-basics/b03_env_check.sh (course repo commit 5503f20)
echo "ROS 2 distribution: $ROS_DISTRO"
python3 --version
python3 -c "import rclpy.utilities as u; print('Middleware (RMW):', u.get_rmw_implementation_identifier())"
ros2 pkg list | wc -l | xargs echo "Installed packages:"
