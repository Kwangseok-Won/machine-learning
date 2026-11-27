# English rewrite of the class version of src/05-ros2-basics/b14_param_cli.sh (course repo commit 5503f20)
source /src/book_env.sh
ros2 daemon start > /dev/null
run_bg python3 /src/speed_limiter.py --ros-args -p max_speed:=0.3 > /tmp/node.txt   # give a value at start
sleep 2

echo "## Parameter list"; ros2 param list /speed_limiter
echo "## Read"; ros2 param get /speed_limiter max_speed
echo "## Change"; ros2 param set /speed_limiter max_speed 0.8
echo "## Too large"; ros2 param set /speed_limiter max_speed 5.0 2>&1
echo "## Wrong type"; ros2 param set /speed_limiter max_speed fast 2>&1
echo "## Current values to a file"; ros2 param dump /speed_limiter > /tmp/params.yaml && cat /tmp/params.yaml

kill -INT %1 && wait
echo "## Node log"; cat /tmp/node.txt
echo "## Too large from the start"
python3 /src/speed_limiter.py --ros-args -p max_speed:=2.0 2>&1 | tail -1
