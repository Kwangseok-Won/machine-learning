"""How far the mean point of a scan moves while the robot drives chapter 11's lap (needs MuJoCo, NumPy and SciPy).

    MPLBACKEND=Agg python check/lidar-slam_run.py > check/lidar-slam_runs.txt        not run by the tests

slam_toolbox measures the distance to an old scan between the mean points of the two scans (use_scan_barycenter).
The lesson lidar-slam uses the place of the robot in its stead. This compares the two for the 85 scans of the lap.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "robotics" / "en" / "11-slam"))
from drive_data import drive_log  # noqa: E402
from pose_tools import pose_matrix, transform_points  # noqa: E402

true_poses, _, scans = drive_log()
robot = true_poses[:, :2]
mean = np.array([transform_points(pose_matrix(p), s).mean(axis=0) for p, s in zip(true_poses, scans)])
for name, place in (("robot", robot), ("mean point", mean)):
    way = np.linalg.norm(np.diff(place, axis=0), axis=1).sum()
    near = np.linalg.norm(place - place[-1], axis=1) < 3
    print(f"{name:10s}: way {way:4.1f} m, {near.sum()} of 85 places within 3 m of the last one")
