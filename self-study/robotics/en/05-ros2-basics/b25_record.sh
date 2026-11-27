# English rewrite of the class version of src/05-ros2-basics/b25_record.sh (course repo commit 5503f20)
source /src/book_env.sh
source /src/make_package.sh
make_package point_robot pointbot.py sensor=sensor_node.py judge=judge_node.py simulator=simulator_node.py
# Start the recorder first, check that it is up, then run the point robot once (the recorder does not start if the folder already exists)
# The point robot finishes its 80 steps in an instant, so start_wait holds it 2 s until the recorder has attached to all four topics
rm -rf /tmp/bag_run
run_bg ros2 bag record -o /tmp/bag_run --topics /true_position /measured_position /cmd_vel /rosout > /dev/null 2>&1
until ros2 node list 2>/dev/null | grep -q rosbag2_recorder; do sleep 0.5; done
ros2 launch /src/point_robot_launch.py noise:=0.02 slip:=0.2 start_wait:=2.0 > /dev/null
kill -INT %1 && wait                          # Ctrl+C to the recorder closes the file and ends it
echo "## Recording info"
ros2 bag info /tmp/bag_run | grep -E "Storage id|Messages|Topic:" | sed 's/ *| *Serialization.*//'
echo "## Logs in the recording"
python3 /src/bag_view.py logs /tmp/bag_run
