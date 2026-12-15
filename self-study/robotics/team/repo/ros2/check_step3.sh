#!/bin/bash
# Evidence of step 3 of the first three steps in docs/architecture.md: the simulator and the
# arm node advance in lockstep.
#
# A draft written for the learner on 2026-12-01. Edit it.
#
# Usage (inside the ROS 2 container, the repository mounted at /src, about 40 s):
#     bash /src/ros2/check_step3.sh
#
# Part A. The two nodes hold the ready pose for 50 control periods (1 s of simulated
#   time) while ros2 bag records the topics. The trace the simulator wrote is
#   compared with the trace of scripts/lockstep_replay.py, which does the same in one
#   process without ROS 2. Equal files mean: no command was lost, none was applied
#   twice, and the message timing changed nothing.
# Part B. The simulator runs without a step limit. The arm node is stopped and
#   started again, and /clock is read before and after. While the arm node is down,
#   two commands are published by hand: one with an old stamp, one with the stamp of
#   the current state.
# The last lines start with PASS or FAIL, and the exit code is 1 when one fails.
# Run it in a fresh container: nodes left over from another run would answer too.

export RCUTILS_CONSOLE_OUTPUT_FORMAT="[{severity}] [{name}]: {message}"
export RCUTILS_LOGGING_USE_STDOUT=1
export PYTHONUNBUFFERED=1
source "$(dirname "${BASH_SOURCE[0]}")/build_ws.sh" || exit 1

STEPS=50
launch_file="$RC_ROOT/ros2/robo_cleaner_launch.py"

# A background job of a script ignores Ctrl+C (SIGINT). This starts a command with
# that undone, so that kill -INT ends it the way Ctrl+C would (the course does the same in chapter 5).
in_background() {
    python3 -c 'import os, signal, sys; signal.signal(signal.SIGINT, signal.SIG_DFL); os.execvp(sys.argv[1], sys.argv[1:])' "$@" &
}

failed=0
verdict() {    # verdict <exit code of a test> <text>
    if [[ $1 -eq 0 ]]; then echo "PASS $2"; else echo "FAIL $2"; failed=1; fi
}

clock_now() {  # the simulated time in s, read once from /clock ("none" without a message)
    timeout 10 ros2 topic echo --once /clock --field clock \
        | awk '/^sec:/ {s = $2; seen = 1} /^nanosec:/ {n = $2}
               END {if (seen) printf "%.2f", s + n / 1e9; else printf "none"}'
}

later() {      # later <a> <b>: true when b is a later time than a
    awk -v a="$1" -v b="$2" 'BEGIN {exit !(a != "none" && b != "none" && b > a)}'
}

clock_raw() {  # "<sec> <nanosec>" of the simulated time, read once from /clock
    timeout 10 ros2 topic echo --once /clock --field clock \
        | awk '/^sec:/ {s = $2} /^nanosec:/ {n = $2} END {print s, n}'
}

by_hand() {    # by_hand <sec> <nanosec>: publish one joint_command (ready pose) with this stamp
    timeout 20 ros2 topic pub --once /joint_command sensor_msgs/msg/JointState "{
        header: {stamp: {sec: $1, nanosec: $2}},
        name: [shoulder_pan, shoulder_lift, elbow_flex, wrist_flex, wrist_roll, gripper],
        position: [0.0, -0.22, 0.32, 1.47, 0.0, 1.0]}" > /dev/null
}

echo "=== Part A: $STEPS steps in lockstep, recorded ==="
rm -rf /tmp/step3_bag /tmp/step3_nodes.csv /tmp/step3_core.csv
in_background ros2 bag record -o /tmp/step3_bag \
    --topics /joint_states /joint_command /clock > /tmp/step3_record.txt 2>&1
recorder=$!
for _ in $(seq 40); do
    ros2 node list 2> /dev/null | grep -q rosbag2_recorder && break
    sleep 0.25
done
# start_wait: the recorder needs time to attach to the topics before the first message.
timeout 60 ros2 launch "$launch_file" keyframe:=ready steps:=$STEPS start_wait:=3.0 \
    record:=/tmp/step3_nodes.csv > /tmp/step3_launch.txt 2>&1
kill -INT $recorder
wait $recorder
echo "--- what the nodes logged ---"
grep -E "^\[(simulator-1|arm-2)\] \[" /tmp/step3_launch.txt
echo "--- the same $STEPS steps in one process, without ROS 2 ---"
python3 "$RC_ROOT/scripts/lockstep_replay.py" --keyframe ready --hold ready \
    --steps $STEPS --record /tmp/step3_core.csv 2> /dev/null | tee /tmp/step3_core.txt
echo "--- the recording ---"
ros2 bag info /tmp/step3_bag | grep -E "Storage id|Messages|Topic:" | sed 's/ *| *Serialization.*//'
python3 - /tmp/step3_bag > /tmp/step3_stamps.txt <<'READER'
import sys

import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

reader = rosbag2_py.SequentialReader()
reader.open(rosbag2_py.StorageOptions(uri=sys.argv[1]), rosbag2_py.ConverterOptions("", ""))
kinds = {topic.name: get_message(topic.type) for topic in reader.get_all_topics_and_types()}
stamps = {}
while reader.has_next():
    topic, raw, *_ = reader.read_next_ext()
    message = deserialize_message(raw, kinds[topic])
    stamp = message.clock if topic == "/clock" else message.header.stamp
    stamps.setdefault(topic, []).append(stamp.sec * 10**9 + stamp.nanosec)
for topic in ("/joint_states", "/joint_command", "/clock"):
    seen = stamps.get(topic, [])
    span = f", stamps {min(seen) / 1e9:.2f} to {max(seen) / 1e9:.2f} s" if seen else ""
    print(f"{topic}: {len(seen)} messages, {len(set(seen))} different stamps{span}")
# The simulator applies the answer to every state but the last: after the last
# step it stops. The arm node answers that last state too, and nobody takes it.
states = sorted(set(stamps.get("/joint_states", [])))
commands = set(stamps.get("/joint_command", []))
answered = sum(1 for stamp in states[:-1] if stamp in commands)
print(f"states before the last: {len(states[:-1])}, answered by a command: {answered}")
READER
cat /tmp/step3_stamps.txt

echo "=== Part B: the clock stops with the arm node ==="
in_background ros2 launch "$launch_file" keyframe:=ready arm:=false > /tmp/step3_sim.txt 2>&1
simulator=$!
arm_node=(ros2 run robo_cleaner_nodes arm --ros-args -p hold:=ready -p use_sim_time:=true)
in_background "${arm_node[@]}" > /tmp/step3_arm.txt 2>&1
arm=$!
sleep 4
running_1=$(clock_now); wall_1=$(date +%s%N)
sleep 1
running_2=$(clock_now); wall_2=$(date +%s%N)
kill -INT $arm
wait $arm
sleep 1
stopped_1=$(clock_now)
sleep 2
stopped_2=$(clock_now)
# By hand, while the arm node is down: a command with an old stamp, then one with
# the stamp of the current state. Only the second may advance the simulation.
read -r sec nanosec <<< "$(clock_raw)"
by_hand 0 0
after_old=$(clock_now)
by_hand "$sec" "$nanosec"
after_current=$(clock_now)
in_background "${arm_node[@]}" >> /tmp/step3_arm.txt 2>&1
arm=$!
sleep 4
again=$(clock_now)
kill -INT $arm $simulator
wait $arm $simulator
echo "both nodes up:                  clock $running_1 s, then $running_2 s"
echo "arm node stopped:               clock $stopped_1 s, 2 s later $stopped_2 s"
echo "one command stamped 0.00 s:     clock $after_old s"
echo "one command stamped $stopped_2 s:  clock $after_current s"
echo "arm node up again:              clock $again s"
awk -v a="$running_1" -v b="$running_2" -v w1="$wall_1" -v w2="$wall_2" 'BEGIN {
    if (a != "none" && b != "none" && w2 > w1)
        printf "speed: %.1f s of simulated time per second of wall time\n", (b - a) / ((w2 - w1) / 1e9)}'
echo "--- what the simulator logged about dropped commands ---"
grep "dropped a joint_command" /tmp/step3_sim.txt | sed 's/^\[simulator-1\] //'

echo "--- checks ---"
grep -q "\[simulator\]: $STEPS steps done, 0 commands dropped" /tmp/step3_launch.txt
verdict $? "the simulator did $STEPS steps and dropped no command"
cmp -s /tmp/step3_nodes.csv /tmp/step3_core.csv
verdict $? "joint angles of the two nodes equal the single process run: $(($(wc -l < /tmp/step3_nodes.csv) - 1)) rows, every digit"
node_end=$(grep -o "1.00 s: gripper frame (.*)" /tmp/step3_launch.txt | grep -o "(.*)")
core_end=$(grep "^gripper frame at the end" /tmp/step3_core.txt | grep -o "(.*)")
[[ -n $node_end && $node_end == "$core_end" ]]
verdict $? "gripper frame after $STEPS steps: nodes $node_end, single process $core_end"
grep -q "^PASS gripper frame moved" /tmp/step3_core.txt
verdict $? "$(grep "gripper frame moved" /tmp/step3_core.txt | sed 's/^[A-Z]* //') in 1 s, limit 1 mm"
grep -q "^/joint_states: .* $((STEPS + 1)) different stamps" /tmp/step3_stamps.txt
verdict $? "the recording has $((STEPS + 1)) different joint_states stamps (the start and $STEPS steps)"
grep -qx "states before the last: $STEPS, answered by a command: $STEPS" /tmp/step3_stamps.txt
verdict $? "the recording has a joint_command with the stamp of each of the $STEPS states that were stepped from"
later "$running_1" "$running_2"
verdict $? "the clock runs while both nodes are up"
[[ $stopped_1 != "none" && $stopped_1 == "$stopped_2" ]]
verdict $? "the clock stands still while the arm node is down"
[[ $after_old == "$stopped_2" ]] && grep -q "dropped a joint_command stamped 0.00 s" /tmp/step3_sim.txt
verdict $? "a command with an old stamp is dropped: the clock stays at $after_old s"
awk -v a="$stopped_2" -v b="$after_current" 'BEGIN {exit !(a != "none" && b != "none" && int((b - a) * 100 + 0.5) == 2)}'
verdict $? "a command with the current stamp advances one control period: $stopped_2 s to $after_current s"
later "$after_current" "$again"
verdict $? "the clock goes on when the arm node is back"
exit $failed
