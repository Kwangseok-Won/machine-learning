# English rewrite of the class version of src/05-ros2-basics/녹화보기.py (course repo commit 5503f20)
"""Section 5.12: read a ros2 bag recording folder with rosbag2_py.

python3 bag_view.py logs <bag>              show the /rosout logs in the recording
python3 bag_view.py compare <bag1> <bag2>   compare the /cmd_vel of two recordings, pairing messages with the same stamp
"""
import sys

import numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

LEVEL_NAMES = {10: "DEBUG", 20: "INFO", 30: "WARN", 40: "ERROR", 50: "FATAL"}


def read_bag(folder: str):
    """Yield (topic, message) one at a time, in recorded order."""
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=folder), rosbag2_py.ConverterOptions("", ""))
    types = {t.name: get_message(t.type) for t in reader.get_all_topics_and_types()}
    while reader.has_next():
        topic, data, *_ = reader.read_next_ext()       # the other two are the receive time and the send time
        yield topic, deserialize_message(data, types[topic])


def show_logs(folder: str) -> None:
    for topic, msg in read_bag(folder):
        if topic == "/rosout" and not msg.name.startswith("rosbag2"):   # leave out the recorder's own notices
            print(f"[{LEVEL_NAMES[msg.level]}] [{msg.name}] {msg.msg}")


def commands(folder: str) -> dict[int, np.ndarray]:
    """Stamp (ns) -> velocity command (x, y)."""
    return {msg.header.stamp.sec * 10**9 + msg.header.stamp.nanosec:
            np.array([msg.twist.linear.x, msg.twist.linear.y])
            for topic, msg in read_bag(folder) if topic == "/cmd_vel"}


def compare(folder1: str, folder2: str) -> None:
    first, again = commands(folder1), commands(folder2)
    pairs = sorted(first.keys() & again.keys())
    max_diff = max(np.abs(first[t] - again[t]).max() for t in pairs)
    print(f"commands {len(first)} / {len(again)}, same stamp {len(pairs)} pairs, largest difference {max_diff:.3f}m/s")
    for t in pairs[-3:]:                                         # near the goal, the last three steps
        print(f"  {t / 1e9:.1f} s  first {np.round(first[t], 3)}  again {np.round(again[t], 3)}")


if __name__ == "__main__":
    show_logs(sys.argv[2]) if sys.argv[1] == "logs" else compare(sys.argv[2], sys.argv[3])
