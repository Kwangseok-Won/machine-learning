# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b14_launch.sh
# Start the nodes with one launch file. There is no screen, so turn off only RViz (rviz:=false) and check tf
cd "$(dirname "$0")"
ros2 launch ./arm_view.launch.py rviz:=false > /dev/null 2>&1 &
sleep 4
ros2 node list
timeout 3 ros2 run tf2_ros tf2_echo base_link tip 2> /dev/null | grep -m1 "Translation"
kill %1
wait
