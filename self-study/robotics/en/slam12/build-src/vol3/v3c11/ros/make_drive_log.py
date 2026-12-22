# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/ros/주행기록_만들기.py (course repository; in the textbook repository since 2026-12-18)
"""SLAM in 12 periods, period 12: make the drive log (ros/out/drive_log.npz) for replaying chapter 11's lap of the room in ROS 2.

Run on the host from the v3c11 folder: uv run --project ../../../examples/vol3 python ros/make_drive_log.py
- Each step of chapter 11's drive_data.py (0.25 m or a 15-degree arc) is split into five substeps (0.1 s each, 10 Hz).
  This feeds slam_toolbox the way a real robot does, with the lidar and the wheels arriving at 10 Hz.
- After one lap (84 steps) the robot drives 24 more steps (the first straight and the first corner), so that it sees the places it passed first once more (loop candidates).
- The wheel noise is divided by √5 and the bias by 5, so that over a whole step they have the same size as in drive_data.py.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))     # use the modules of v3c11
from drive_data import SCAN_NOISE, START_POSE, WHEEL_BIAS, WHEEL_NOISE, true_increments   # noqa: E402
from pose_tools import compose_pose, matrix_pose, pose_matrix, relative_pose   # noqa: E402
from room_scene import N_RAYS, lidar_scan, make_room          # noqa: E402

SUBSTEPS = 5             # each step as five substeps of 0.1 s
DT = 0.1                 # s
EXTRA_STEPS = 24         # steps driven after one lap
START_TIME = 1.0         # s. The simulated clock starts at a nonzero value


def make_log(seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    increments = np.vstack([true_increments(), true_increments()[:EXTRA_STEPS]])
    model, data = make_room()
    true_pose = np.array(START_POSE, dtype=float)
    wheel_pose = np.zeros(3)                     # the odom frame is (0, 0, 0) at the start
    true_poses, wheel_poses, ranges = [], [], []
    for forward, left, turn in increments:
        sub_dist = np.hypot(forward, left) / SUBSTEPS
        sub_turn = turn / SUBSTEPS
        for _ in range(SUBSTEPS):
            true_pose = compose_pose(true_pose, [sub_dist * np.cos(sub_turn / 2), sub_dist * np.sin(sub_turn / 2), sub_turn])
            measured_dist = sub_dist + rng.normal(0, WHEEL_NOISE[0] / np.sqrt(SUBSTEPS))
            measured_turn = sub_turn + WHEEL_BIAS / SUBSTEPS + rng.normal(0, WHEEL_NOISE[1] / np.sqrt(SUBSTEPS))
            wheel_pose = compose_pose(wheel_pose, [measured_dist * np.cos(measured_turn / 2), measured_dist * np.sin(measured_turn / 2), measured_turn])
            true_poses.append(true_pose)
            wheel_poses.append(wheel_pose)
            ranges.append(lidar_scan(model, data, true_pose, rng, SCAN_NOISE, N_RAYS))
    true_poses, wheel_poses = np.array(true_poses), np.array(wheel_poses)
    # The ideal map -> odom: the difference, at the last moment, between the true pose relative to the start and the wheel pose
    true_end = relative_pose(START_POSE, true_poses[-1])
    ideal_map_odom = matrix_pose(pose_matrix(true_end) @ np.linalg.inv(pose_matrix(wheel_poses[-1])))
    return dict(times=START_TIME + DT * np.arange(1, len(true_poses) + 1), ranges=np.array(ranges),
                wheel_poses=wheel_poses, true_poses=true_poses, start_pose=np.array(START_POSE), ideal_map_odom=ideal_map_odom)


if __name__ == "__main__":
    log = make_log()
    OUT_DIR = Path(__file__).resolve().parent / "out"
    OUT_DIR.mkdir(exist_ok=True)
    # Saved with short English keys, which the Python in the container reads as they are
    np.savez(OUT_DIR / "drive_log.npz", t=log["times"], ranges=log["ranges"], odom=log["wheel_poses"],
             truth=log["true_poses"], start=log["start_pose"], ideal_map_odom=log["ideal_map_odom"])
    wheel_end_err = np.linalg.norm(relative_pose(log["start_pose"], log["true_poses"][-1])[:2] - log["wheel_poses"][-1, :2])
    print(f"{len(log['times'])} scans, {log['times'][-1] - START_TIME:.1f} s of driving, {N_RAYS} rays")
    print(f"Wheel odometry final position error: {wheel_end_err:.3f} m")
    print("Ideal map -> odom (x, y, yaw):", np.round(log["ideal_map_odom"][:2], 3), f"{np.rad2deg(log['ideal_map_odom'][2]):.1f} deg")
    print("Saved: ros/out/drive_log.npz")
