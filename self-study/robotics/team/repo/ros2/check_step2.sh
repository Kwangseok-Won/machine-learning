#!/bin/bash
# Evidence of step 2 of the first three steps in docs/architecture.md: the simulator node runs alone.
#
# A draft written for the learner on 2026-12-01. Edit it.
#
# Usage (inside the ROS 2 container, the repository mounted at /src, about 20 s):
#     bash /src/ros2/check_step2.sh
#
# It builds the package (build_ws.sh), starts the simulator with the launch file in
# free run, without the arm node, looks at it with the ros2 command line and stops
# it. A second node with use_sim_time and a 1 s timer shows that the simulator's
# /clock drives the time of other nodes (the course shows this in b16_sim_time.py).
# The last lines start with PASS or FAIL, and the exit code is 1 when one fails.
# Run it in a fresh container: nodes left over from another run would answer too.

export RCUTILS_CONSOLE_OUTPUT_FORMAT="[{severity}] [{name}]: {message}"
export RCUTILS_LOGGING_USE_STDOUT=1
export PYTHONUNBUFFERED=1
source "$(dirname "${BASH_SOURCE[0]}")/build_ws.sh" || exit 1

# A background job of a script ignores Ctrl+C (SIGINT). This starts a command with
# that undone, so that kill -INT ends it the way Ctrl+C would (the course does the same in chapter 5).
in_background() {
    python3 -c 'import os, signal, sys; signal.signal(signal.SIGINT, signal.SIG_DFL); os.execvp(sys.argv[1], sys.argv[1:])' "$@" &
}

failed=0
verdict() {    # verdict <exit code of a test> <text>
    if [[ $1 -eq 0 ]]; then echo "PASS $2"; else echo "FAIL $2"; failed=1; fi
}

# 1. A node that follows /clock. It starts first, so it sees the clock from 0.
python3 - > /tmp/step2_timer.txt 2>&1 <<'PROBE' &
import time

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter

with rclpy.init():
    probe = Node("timer_probe", parameter_overrides=[Parameter("use_sim_time", value=True)])
    calls = []

    def on_timer() -> None:
        calls.append(probe.get_clock().now().nanoseconds / 1e9)
        print(f"timer: simulated time {calls[-1]:.2f} s")

    probe.create_timer(1.0, on_timer)
    give_up = time.monotonic() + 40
    while len(calls) < 3 and time.monotonic() < give_up:
        rclpy.spin_once(probe, timeout_sec=0.1)
PROBE
probe=$!

# 2. The simulator alone, in free run. It waits 4 s of wall time before its first step.
in_background ros2 launch "$RC_ROOT/ros2/robo_cleaner_launch.py" \
    free_run:=true arm:=false start_wait:=4.0 > /tmp/step2_launch.txt 2>&1
launch=$!
for _ in $(seq 40); do
    ros2 node list 2> /dev/null | grep -qx /simulator && break
    sleep 0.25
done

echo "--- nodes ---"
ros2 node list | tee /tmp/step2_nodes.txt
echo "--- topics ---"
ros2 topic list
echo "--- /joint_states once: the names ---"
names=$(timeout 20 ros2 topic echo --once /joint_states --field name | head -1)
echo "$names"
wait $probe
echo "--- a 1 s timer in a node with use_sim_time ---"
cat /tmp/step2_timer.txt
kill -INT $launch
wait $launch
echo "--- what the simulator logged ---"
grep "^\[simulator-1\] \[" /tmp/step2_launch.txt | head -3

echo "--- checks ---"
grep -qx /simulator /tmp/step2_nodes.txt
verdict $? "the node /simulator is in the node list"
expected="['shoulder_pan', 'shoulder_lift', 'elbow_flex', 'wrist_flex', 'wrist_roll', 'gripper']"
[[ $names == "$expected" ]]
verdict $? "joint_states carries the six joint names"
times=$(sed -n 's/^timer: simulated time \(.*\) s$/\1/p' /tmp/step2_timer.txt | tr '\n' ' ')
[[ $times == "1.00 2.00 3.00 " ]]
verdict $? "the 1 s timer was called at simulated time: $times"
exit $failed
