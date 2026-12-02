# English rewrite of the course repository file src/09-robot-vision/마이코봇URDF.py (class file, commit 1143bf5; not in the textbook repository)
"""The DH table and forward kinematics of the myCobot 280 built in section 6.10 (section 9.10 uses them to compute the tip pose). Only the skeleton, without meshes.

DH table: Elephant Robotics document 'myCobot 280 algorithm', 1.1 DH Parameters of Robotic Arm.
One standard DH row = Rz(theta + offset) . Tz(d) . Tx(a) . Rx(alpha). theta is the joint angle, lengths are in mm.
Joint limits: the MyCobot280 entry of pymycobot 4.0.7 robot_info (degrees).
"""
import numpy as np
from scipy.spatial.transform import Rotation

# (d mm, a mm, alpha rad, offset rad)
DH_TABLE = [
    (131.22, 0.0, np.pi / 2, 0.0),
    (0.0, -110.4, 0.0, -np.pi / 2),
    (0.0, -96.0, 0.0, 0.0),
    (63.4, 0.0, np.pi / 2, -np.pi / 2),
    (75.05, 0.0, -np.pi / 2, np.pi / 2),
    (45.6, 0.0, 0.0, 0.0),
]
LIMITS_DEG = [(-168, 168), (-140, 140), (-150, 150), (-150, 150), (-155, 160), (-180, 180)]


def dh_row(theta: float, d: float, a: float, alpha: float) -> np.ndarray:
    """The 4x4 transform of one standard DH row. Lengths are taken in m."""
    ct, st, ca, sa = np.cos(theta), np.sin(theta), np.cos(alpha), np.sin(alpha)
    return np.array([[ct, -st * ca, st * sa, a * ct],
                     [st, ct * ca, -ct * sa, a * st],
                     [0.0, sa, ca, d],
                     [0.0, 0.0, 0.0, 1.0]])


def dh_forward_kinematics(q: np.ndarray) -> np.ndarray:
    """T_base_tip from the base to the tip (flange 6) for six joint angles (rad)."""
    T = np.eye(4)  # noqa: N806
    for angle, (d, a, alpha, offset) in zip(q, DH_TABLE):
        T = T @ dh_row(angle + offset, d / 1000, a / 1000, alpha)  # noqa: N806
    return T


def next_origin(d: float, a: float, alpha: float, offset: float) -> tuple[list[float], list[float]]:
    """The fixed part from one joint, after it turns, to the next joint, Rz(offset).Tz(d).Tx(a).Rx(alpha), as a URDF origin (xyz, rpy)."""
    T = dh_row(offset, d / 1000, a / 1000, alpha)  # noqa: N806  # with only the offset in theta's place, the row is the fixed part
    rpy = Rotation.from_matrix(T[:3, :3]).as_euler("xyz")      # a URDF rpy is SciPy lowercase "xyz" (section 6.2)
    return [float(v) for v in T[:3, 3]], [float(v) for v in rpy]


def URDF() -> str:  # noqa: N802
    """Joint i turns about its own z axis. The rest of the DH row (offset, d, a, alpha) goes into the next joint's origin."""
    lines = ['<?xml version="1.0"?>', '<robot name="mycobot_280">', '  <link name="base_link"/>']
    parent, xyz, rpy = "base_link", [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    for i, ((d, a, alpha, offset), (lower, upper)) in enumerate(zip(DH_TABLE, LIMITS_DEG), start=1):
        lines += [f'  <link name="link{i}"/>',
                  f'  <joint name="joint{i}" type="revolute">',
                  f'    <parent link="{parent}"/><child link="link{i}"/>',
                  f'    <origin xyz="{" ".join(f"{v:.12g}" for v in xyz)}" rpy="{" ".join(f"{v:.12g}" for v in rpy)}"/>',
                  '    <axis xyz="0 0 1"/>',
                  f'    <limit lower="{np.deg2rad(lower):.12g}" upper="{np.deg2rad(upper):.12g}" effort="1" velocity="2"/>',
                  '  </joint>']
        parent = f"link{i}"
        xyz, rpy = next_origin(d, a, alpha, offset)
    lines += ['  <link name="flange"/>',                         # the mounting face at the end of joint 6. A gripper goes here
              '  <joint name="flange_joint" type="fixed">',
              f'    <parent link="{parent}"/><child link="flange"/>',
              f'    <origin xyz="{" ".join(f"{v:.12g}" for v in xyz)}" rpy="{" ".join(f"{v:.12g}" for v in rpy)}"/>',
              '  </joint>', '</robot>']
    return "\n".join(lines)
