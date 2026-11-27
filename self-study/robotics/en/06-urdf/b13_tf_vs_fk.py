# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b13_tf_vs_fk.py
import subprocess

import numpy as np
import yaml

from arm_tools import forward_kinematics
from rotation_tools import clean
from tf_tools import HERE, connect, state_publisher

urdf = subprocess.run(["xacro", str(HERE / "example_arm.urdf.xacro")], capture_output=True, text=True, check=True).stdout
joint_names = [f"joint{i}" for i in range(1, 7)]

with state_publisher(urdf), connect() as arm:
    q = np.deg2rad([30, 45, 60, 0, 45, 0])
    stamp = arm.send_joints(joint_names, q)
    T_base_tip = arm.lookup("base_link", "tip", stamp)
    print("Tip according to tf2 :", clean(T_base_tip[:3, 3]))
    print("Tip from chapter 3 FK:", clean(forward_kinematics(q)[-1][:3, 3]))
    print("link3 origin (tf2)   :", clean(arm.lookup("base_link", "link3", stamp)[:3, 3]))

    rng = np.random.default_rng(0)
    max_diff = 0.0
    for _ in range(20):                                   # 20 arbitrary poses
        q = rng.uniform(-np.pi, np.pi, size=6)
        stamp = arm.send_joints(joint_names, q)
        max_diff = max(max_diff, np.abs(arm.lookup("base_link", "tip", stamp) - forward_kinematics(q)[-1]).max())
    print(f"20 poses, max difference between tf2 and chapter 3 FK: {max_diff:.1e}")

    # The frame tree the buffer knows: one parent per frame. Time 0 marks a static transform that came over /tf_static
    tree = yaml.safe_load(arm.buffer.all_frames_as_yaml())
    chain = ["tip"]
    while chain[-1] in tree:
        chain.append(tree[chain[-1]]["parent"])
    print(" -> ".join(f"{name}(static)" if name in tree and tree[name]["most_recent_transform"] == 0 else name
                      for name in reversed(chain)))
