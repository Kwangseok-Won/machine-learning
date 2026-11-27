# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/%EC%95%BC%EC%BD%94%EB%B9%84%EC%95%88%EB%8F%84%EA%B5%AC.py
"""Jacobian of a 6-DOF arm (section 3.5). Uses forward kinematics from arm_tools.py."""
import numpy as np

from arm_tools import EXAMPLE_ARM, TIP_POSITION, forward_kinematics


def jacobian(q, arm=EXAMPLE_ARM, tip=TIP_POSITION) -> np.ndarray:
    """6xn Jacobian relative to the base. Top three rows: tip velocity. Bottom three rows: tip angular velocity."""
    frames = forward_kinematics(q, arm, tip)
    p_tip = frames[-1][:3, 3]
    J = np.zeros((6, len(arm)))  # noqa: N806
    for i, (_, _, axis) in enumerate(arm):
        z = frames[i][:3, :3] @ np.asarray(axis, dtype=float)   # joint axis seen from the base
        p = frames[i][:3, 3]                                    # joint position seen from the base
        J[:3, i] = np.cross(z, p_tip - p)     # turning about the axis moves the tip on a circle
        J[3:, i] = z                          # the tip turns about that axis along with it
    return J
