# English rewrite of the class version of src/05-ros2-basics/b22_practice_gains.sh (course repo commit 5503f20)
# Section 5.11 (session 23): run three times, changing only the judge node's gain to 0.5, 1.5 and 12. Run inside the container
# The paths stay in /src (= the 05-ros2-basics folder on Windows) as path_gain_<gain>.csv -> plot them with b23
source /src/book_env.sh
source /src/make_package.sh
make_package point_robot pointbot.py sensor=sensor_node.py judge=judge_node.py simulator=simulator_node.py
cd /src                                 # so the CSV files appear in /src, not in /tmp
for gain in 0.5 1.5 12.0; do
    echo "## gain $gain"
    ros2 launch /src/point_robot_launch.py gain:=$gain noise:=0.02 slip:=0.2 record:=path_gain_$gain.csv \
        | grep "Last position" | sed 's/^\[simulator-3\] //'
done
