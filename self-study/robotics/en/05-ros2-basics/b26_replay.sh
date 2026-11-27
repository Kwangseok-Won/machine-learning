# English rewrite of the class version of src/05-ros2-basics/b26_replay.sh (course repo commit 5503f20)
source /src/book_env.sh
bash /src/b25_record.sh > /dev/null           # make the section 5.12 recording again (/tmp/bag_run)
source /tmp/ws/install/setup.bash
for gain in 1.5 12.0; do
    echo "## Only the judge node again, on the recorded measurements: gain $gain"
    # Start only the judge node, without the simulator and sensor nodes, and record the commands it sends
    run_bg ros2 run point_robot judge --ros-args -p gain:=$gain > /dev/null 2>&1
    run_bg ros2 bag record -o /tmp/replay_$gain --topics /cmd_vel > /dev/null 2>&1
    until ros2 topic info /cmd_vel 2>/dev/null | grep -q "Subscription count: 1"; do sleep 0.5; done
    ros2 bag play /tmp/bag_run --topics /measured_position --delay 1 > /dev/null 2>&1
    sleep 1
    kill -INT $(jobs -p) && wait
    python3 /src/bag_view.py compare /tmp/bag_run /tmp/replay_$gain
done
