# English rewrite of the class version of src/05-ros2-basics/b10_topic_cli.sh (course repo commit 5503f20)
source /src/book_env.sh
ros2 daemon start                                  # start the helper the command-line tools use, ahead of time
run_bg python3 /src/battery_monitor.py > /tmp/monitor.txt
run_bg ros2 topic pub -r 10 /battery_voltage std_msgs/msg/Float32 "{data: 12.4}" > /dev/null
sleep 2                                            # give them time to find each other

echo "## Nodes running now"; ros2 node list
echo "## Topics and types"; ros2 topic list -t
echo "## One topic in detail"; ros2 topic info /battery_voltage
echo "## Peek at one message"; ros2 topic echo --once /battery_voltage
echo "## How many per second"
timeout -s INT 3 ros2 topic hz /battery_voltage > /tmp/hz.txt          # measure for 3 seconds
awk 'NR == 1 {printf "average %.0fHz\n", $3}' /tmp/hz.txt              # look only at the first line's average, rounded

kill -INT %2 && sleep 0.5                          # stop the 10 Hz publishing
ros2 topic pub --once /battery_voltage std_msgs/msg/Float32 "{data: 11.5}" > /dev/null   # send just once
sleep 0.5
kill -INT %1 && wait
echo "## Last two messages the subscriber node received"; tail -2 /tmp/monitor.txt
