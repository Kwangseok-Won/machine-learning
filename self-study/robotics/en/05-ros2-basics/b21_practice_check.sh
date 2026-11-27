# English rewrite of the class version of src/05-ros2-basics/b21_practice_check.sh (course repo commit 5503f20)
# Section 5.11 (session 23): does the point robot split into three nodes give the same answer as on day 1? Run inside the container
# No noise or slip, gain 1.5, period 0.1 s, 80 steps
source /src/book_env.sh
source /src/make_package.sh
make_package point_robot pointbot.py sensor=sensor_node.py judge=judge_node.py simulator=simulator_node.py
cd /src
ros2 launch /src/point_robot_launch.py | grep "^\[simulator" | sed 's/^\[simulator-3\] //'
