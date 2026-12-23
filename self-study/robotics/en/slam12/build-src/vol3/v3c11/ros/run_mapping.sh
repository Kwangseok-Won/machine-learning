#!/bin/bash
# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/ros/지도그리기.sh (course repository; in the textbook repository since 2026-12-18; the shebang stays on line 1)
# SLAM in 12 periods, period 12: start slam_toolbox and the replay node in the container, and save the map when the run is over
# (/src is the host's v3c11/ros folder)
set -e
source /opt/ros/lyrical/setup.bash
export RCUTILS_CONSOLE_OUTPUT_FORMAT="[{severity}] [{name}]: {message}"
export PYTHONUNBUFFERED=1
PARAMS=${1:-/src/slam_params.yaml}

ros2 launch slam_toolbox online_async_launch.py slam_params_file:=$PARAMS use_sim_time:=true > /src/out/slam_log.txt 2>&1 &
SLAM_PID=$!
python3 /src/replay_node.py /src/out/drive_log.npz          # 54 s of driving + 5 s before and after. At the end it prints map -> odom
ros2 run nav2_map_server map_saver_cli -f /src/out/room_map --ros-args -p use_sim_time:=true > /src/out/map_saver_log.txt 2>&1 \
    || { echo "Saving the map failed. See out/map_saver_log.txt"; tail -5 /src/out/map_saver_log.txt; }
kill -INT $SLAM_PID 2>/dev/null || true
wait $SLAM_PID 2>/dev/null || true
ls /src/out/room_map.* 2>/dev/null
