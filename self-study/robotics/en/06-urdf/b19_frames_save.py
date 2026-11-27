# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b19_frames_save.py
import subprocess

import numpy as np

from tf_tools import HERE, connect, state_publisher

urdf = subprocess.run(["xacro", str(HERE / "example_arm.urdf.xacro")], capture_output=True, text=True, check=True).stdout
joint_names = [f"joint{i}" for i in range(1, 7)]
frame_names = ["base_link"] + [f"link{i}" for i in range(1, 7)] + ["tip"]

with state_publisher(urdf), connect() as arm:
    stamp = arm.send_joints(joint_names, np.deg2rad([30, 45, 60, 0, 45, 0]))
    matrices = np.array([arm.lookup("base_link", name, stamp) for name in frame_names])   # T_base_frame
np.save("arm6_tf.npy", matrices)                      # (8, 4, 4): the 4x4 transforms of 8 frames
print("Frames:", frame_names)
print("Saved: arm6_tf.npy", matrices.shape)
