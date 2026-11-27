# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/urdf%EA%B8%B0%EA%B5%AC%ED%95%99.py
"""Read a URDF and compute forward kinematics: what robot_state_publisher does inside, written in Python."""
import numpy as np
from scipy.spatial.transform import Rotation

from arm_tools import axis_rotation, transform, translation


def origin_transform(origin) -> np.ndarray:
    """A joint's <origin xyz rpy>: roll -> pitch -> yaw about fixed axes, that is Rz(yaw) @ Ry(pitch) @ Rx(roll) (chapter 2, section 2.4)."""
    if origin is None:                                   # no origin written: stays in place
        return np.eye(4)
    xyz = origin.xyz or [0.0, 0.0, 0.0]
    rpy = origin.rpy or [0.0, 0.0, 0.0]
    return transform(Rotation.from_euler("xyz", rpy).as_matrix(), xyz)


def joint_motion(joint, value: float) -> np.ndarray:
    """The motion for a joint value: a revolute joint turns about its axis, a prismatic joint slides along it."""
    axis = np.array(joint.axis if joint.axis is not None else [1.0, 0.0, 0.0])   # the default axis is x
    if joint.type in ("revolute", "continuous"):
        return axis_rotation(axis, value)
    if joint.type == "prismatic":
        return translation(axis * value)
    return np.eye(4)                                     # fixed


def urdf_forward_kinematics(robot, joint_values: dict[str, float], end: str, start: str | None = None) -> np.ndarray:
    """T_start_end, multiplied along the joints from the start link (the root by default) to the end link."""
    start = start or robot.get_root()
    T = np.eye(4)  # noqa: N806
    for name in robot.get_chain(start, end, links=False):    # names of the joints on the way
        joint = robot.joint_map[name]
        T = T @ origin_transform(joint.origin) @ joint_motion(joint, joint_values.get(name, 0.0))  # noqa: N806
    return T
