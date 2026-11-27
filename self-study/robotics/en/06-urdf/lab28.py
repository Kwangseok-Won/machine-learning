# English rewrite of the course repository file src/06-urdf/lab28.py (instructor lab file, commit cf9b115; not in the textbook repository)
"""Session 28 hands-on run (lab version): change the circle radius (first argument) and the xacro arguments (the rest) and record the tip trajectory.

[Revised] The lab file the original deck uses was missing from the course folder, so it was written anew by changing b22_trace.py.
Run (inside the container):
    python3 /src/lab28.py 0.08 upper:=0.25 fore:=0.15
    python3 /src/lab28.py 0.18
Expected output (checked with the same calculation without ROS):
    0.08, upper 0.25 fore 0.15 : max difference from the target circle ~1e-16 m, waist -21.3~21.3 deg
    0.15                       : max difference ~1e-16 m, waist -43.0~43.0 deg, elbow max 154.5 deg (over the 149 deg limit)
    0.18                       : max difference 2.3e-02 m, 16 points off by more than 1 mm, waist -54.9~54.9 deg,
                                 shoulder lift max 97.5 deg, elbow max 161.6 deg
"""
import subprocess
import sys

import numpy as np
from urdf_parser_py.urdf import URDF

from tf_tools import HERE, connect, state_publisher
from urdf_kinematics import urdf_forward_kinematics

radius = float(sys.argv[1]) if len(sys.argv) > 1 else 0.08       # first argument: the circle radius (m)
xacro_args = sys.argv[2:]                                           # the rest: xacro arguments such as upper:=0.25 fore:=0.15
urdf = subprocess.run(["xacro", str(HERE / "three_joint_arm.urdf.xacro"), *xacro_args],
                      capture_output=True, text=True, check=True).stdout
robot = URDF.from_xml_string(urdf)
L1 = robot.joint_map["elbow"].origin.xyz[2]           # upper arm length, read from the URDF
L2 = robot.joint_map["tip_joint"].origin.xyz[2]       # forearm length
SHOULDER_HEIGHT = 0.1                                     # from the floor to the shoulder (lift) axis


def inverse_kinematics(target: np.ndarray) -> np.ndarray:
    """Tip target (x, y, z) -> (pan, lift, elbow). The waist turns to face it; the vertical plane left over uses chapter 3's 2-link formula (section 3.4)."""
    pan = np.arctan2(target[1], target[0])
    horizontal, vertical = np.hypot(target[0], target[1]), target[2] - SHOULDER_HEIGHT
    # This arm measures 0 degrees from straight up (z), so vertical goes where the 2-link formula has x, and horizontal where it has y
    c = (horizontal**2 + vertical**2 - L1**2 - L2**2) / (2 * L1 * L2)
    elbow = np.arccos(np.clip(c, -1, 1))
    lift = np.arctan2(horizontal, vertical) - np.arctan2(L2 * np.sin(elbow), L1 + L2 * np.cos(elbow))
    return np.array([pan, lift, elbow])


# The circle the tip draws: 5 cm above the floor, center (0.22, 0), radius from the first argument, 72 points
phase = np.linspace(0, 2 * np.pi, 73)
targets = np.column_stack([0.22 + radius * np.cos(phase), radius * np.sin(phase), np.full_like(phase, 0.05)])
joint_names = ["pan", "lift", "elbow"]
frame_names = ["base_link", "shoulder_link", "upper_arm", "forearm", "tip"]

records = []
with state_publisher(urdf), connect() as arm:
    for target in targets:
        q = inverse_kinematics(target)
        stamp = arm.send_joints(joint_names, q)                          # publish the joint angles
        origins = [arm.lookup("base_link", name, stamp)[:3, 3] for name in frame_names]   # and check them through tf
        records.append(np.concatenate([q, np.ravel(origins)]))
records = np.array(records)
tip_tf = records[:, -3:]

direct = np.array([urdf_forward_kinematics(robot, dict(zip(joint_names, row[:3])), "tip")[:3, 3] for row in records])
print(f"Upper arm {L1}m, forearm {L2}m / published {len(targets)} points and recorded the tip through tf")
print(f"Max difference between the tf tip and the target circle : {np.abs(tip_tf - targets).max():.1e} m")
print(f"Max difference between the tf tip and URDF FK           : {np.abs(tip_tf - direct).max():.1e} m")
pan_range = np.rad2deg([records[:, 0].min(), records[:, 0].max()]).round(1)
print(f"Range of the waist pan: {pan_range[0]}~{pan_range[1]} deg")
off_target = np.linalg.norm(tip_tf - targets, axis=1) > 1e-3
deg = np.rad2deg(records[:, :3])
print(f"Points off by more than 1 mm: {off_target.sum()} / shoulder lift max {deg[:, 1].max():.1f} deg (limit 90), "
      f"elbow max {deg[:, 2].max():.1f} deg (limit 149), min {deg[:, 2].min():.1f} deg")
filename = f"lab28_{radius}.csv"
np.savetxt(filename, records, delimiter=",", fmt="%.6f",
           header="pan,lift,elbow," + ",".join(f"{name}_{axis}" for name in frame_names for axis in "xyz"))
print("Saved:", filename)
