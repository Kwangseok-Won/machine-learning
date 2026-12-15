# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%ED%8F%AC%EC%A6%88%EB%8F%84%EA%B5%AC.py (the same file as chapter 11's; this rewrite is ../11-slam/pose_tools.py line for line)
"""Chapter 11: tools to go between a planar pose (x, y, θ) and a 3x3 homogeneous transform."""
import numpy as np


def wrap_angle(angle):
    """Bring an angle into the range -π to π (so that 359 degrees and -1 degree become the same value)."""
    return (np.asarray(angle) + np.pi) % (2 * np.pi) - np.pi


def pose_matrix(pose) -> np.ndarray:
    """Pose (x, y, θ) to a 3x3 homogeneous transform. Chapter 2's 4x4 reduced to the plane."""
    x, y, angle = pose
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s, x],
                     [s, c, y],
                     [0, 0, 1.0]])


def matrix_pose(T: np.ndarray) -> np.ndarray:
    """3x3 homogeneous transform to a pose (x, y, θ)."""
    return np.array([T[0, 2], T[1, 2], np.arctan2(T[1, 0], T[0, 0])])


def transform_points(T: np.ndarray, points: np.ndarray) -> np.ndarray:
    """Move Nx2 points by T. Given T_room_robot and points in the robot frame, the result is points in the room frame."""
    return points @ T[:2, :2].T + T[:2, 2]


def relative_pose(pose_a, pose_b) -> np.ndarray:
    """Pose b as seen from pose a. Chapter 2's inverse(a) @ b, in the plane."""
    return matrix_pose(np.linalg.inv(pose_matrix(pose_a)) @ pose_matrix(pose_b))


def compose_pose(pose, increment) -> np.ndarray:
    """The next pose after moving from pose by an increment given in the robot's own frame."""
    return matrix_pose(pose_matrix(pose) @ pose_matrix(increment))


def chain_poses(start_pose, increments) -> np.ndarray:
    """Poses ((N+1)x3) made by appending the increments to the start pose one after another. Dead reckoning."""
    poses = [np.asarray(start_pose, dtype=float)]
    for increment in increments:
        poses.append(compose_pose(poses[-1], increment))
    return np.array(poses)
