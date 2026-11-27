# English rewrite of the class version of src/05-ros2-basics/b20_launch.sh (course repo commit 5503f20)
# Section 5.10 (session 23): start the battery nodes of two robots at once with launch. Run inside the container
source /src/book_env.sh
source /src/make_package.sh
make_package battery_demo battery_publisher=battery_publisher.py battery_monitor=battery_monitor.py
run_bg ros2 launch /src/battery_launch.py > /tmp/launch.txt 2>&1
sleep 3                                 # time for the nodes to start and exchange messages
echo "## Nodes"
ros2 node list
echo "## Topics"
ros2 topic list | grep battery
kill -INT %1 && wait                    # Ctrl+C to launch: it passes it on to the nodes it started, one by one
echo "## launch output (the order mixes on every run, so group it by node)"
grep "^\[battery" /tmp/launch.txt | sort -s -k1,1
