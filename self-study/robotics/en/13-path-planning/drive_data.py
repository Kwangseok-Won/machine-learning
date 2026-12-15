# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EC%A3%BC%ED%96%89%EB%8D%B0%EC%9D%B4%ED%84%B0.py (the same file as chapter 11's; this rewrite is ../11-slam/drive_data.py line for line)
"""Chapter 11: make the drive log of one lap around the island in the middle (true poses, wheel odometry, lidar scans)."""
import numpy as np

from pose_tools import compose_pose
from room_scene import N_RAYS, lidar_scan, make_room, scan_points

START_POSE = np.array([2.75, 1.5, 0.0])     # start below the island, facing +x
STEP = 0.25                                 # m. Distance covered in one step on a straight
TURN_RADIUS = 1.0                           # m. Corners are driven as arcs of radius 1 m
SCAN_NOISE = 0.02                           # m. Lidar range noise
WHEEL_NOISE = (0.01, 0.004)                 # noise per step: distance (m), heading (rad)
WHEEL_BIAS = 0.004                          # rad. Every step the wheels count a little more left turn than there was


def true_increments() -> np.ndarray:
    """Straight 4.5 m -> 90-degree left arc -> straight 3 m -> arc ... for one lap. 84 increments (forward, left, turn) in the robot frame."""
    arc_step = np.pi / 12                                  # each arc in 6 steps of 15 degrees
    arc = [(2 * TURN_RADIUS * np.sin(arc_step / 2), 0.0, arc_step)] * 6
    long_side = [(STEP, 0.0, 0.0)] * 18
    short_side = [(STEP, 0.0, 0.0)] * 12
    increments = []
    for straight in [long_side, short_side, long_side, short_side]:
        increments += straight + arc
    # Split each turn in half, before and after the move along the arc's chord, so that the next heading comes out right
    return np.array([[d * np.cos(a / 2), d * np.sin(a / 2), a] for d, _, a in increments])


def drive_log(seed: int = 0, n_rays: int = N_RAYS):
    """Return (true poses Nx3, wheel increments (N-1)x3, N scan point clouds in the robot frame)."""
    rng = np.random.default_rng(seed)
    model, data = make_room()
    true_poses = [START_POSE]
    for increment in true_increments():
        true_poses.append(compose_pose(true_poses[-1], increment))
    true_poses = np.array(true_poses)

    wheel_increments = []
    for forward, left, turn in true_increments():
        measured_dist = np.hypot(forward, left) + rng.normal(0, WHEEL_NOISE[0])
        measured_turn = turn + WHEEL_BIAS + rng.normal(0, WHEEL_NOISE[1])
        wheel_increments.append([measured_dist * np.cos(measured_turn / 2), measured_dist * np.sin(measured_turn / 2), measured_turn])

    scans = [scan_points(lidar_scan(model, data, pose, rng, SCAN_NOISE, n_rays)) for pose in true_poses]
    return true_poses, np.array(wheel_increments), scans
