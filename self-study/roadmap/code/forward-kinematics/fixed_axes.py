"""Forward kinematics with every joint axis noted once, in the base frame, with all joints at 0."""
import numpy as np

# (name, a point on the axis (m), direction of the axis), read off the arm standing straight up
AXES = [
    ("waist", [0, 0, 0.10], [0, 0, 1]),
    ("shoulder", [0, 0, 0.20], [0, 1, 0]),
    ("elbow", [0, 0, 0.50], [0, 1, 0]),
    ("wrist1", [0, 0, 0.75], [0, 0, 1]),
    ("wrist2", [0, 0, 0.80], [0, 1, 0]),
    ("wrist3", [0, 0, 0.85], [0, 0, 1]),
]
TIP_AT_ZERO = np.eye(4)
TIP_AT_ZERO[:3, 3] = [0, 0, 0.90]


def turn_about(point, axis, angle):
    """4x4 transform that turns space by angle (rad) about the line through point along axis."""
    k, point = np.array(axis, dtype=float), np.array(point, dtype=float)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    T = np.eye(4)
    T[:3, :3] = np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K
    T[:3, 3] = point - T[:3, :3] @ point      # the points of the line stay where they are
    return T


def forward_kinematics(angles):
    T = TIP_AT_ZERO
    for (_, point, axis), angle in reversed(list(zip(AXES, angles))):
        T = turn_about(point, axis, angle) @ T      # from the tip side to the base side
    return T


angles_deg = [30, 45, 60, 0, 45, 0]
T = forward_kinematics(np.deg2rad(angles_deg))
print("joint angles (deg):", angles_deg)
print("tip position (m):", T[:3, 3].round(3))
print("tip z axis:", T[:3, 2].round(3))
