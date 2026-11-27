# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b12_jac_fd.py
import numpy as np

from rotation_tools import clean
from two_link import forward_kinematics2, jacobian2


def numerical_jacobian(func, q: np.ndarray, h: float = 1e-6) -> np.ndarray:
    """Move one joint at a time by +-h and measure how much the tip changes (central difference)."""
    cols = []
    for i in range(len(q)):
        dq = np.zeros(len(q))
        dq[i] = h
        cols.append((func(q + dq) - func(q - dq)) / (2 * h))
    return np.column_stack(cols)


q = np.deg2rad([30.0, 45.0])
print("numerical Jacobian:\n", clean(numerical_jacobian(forward_kinematics2, q), 4))
print("formula Jacobian:\n", clean(jacobian2(q), 4))
print("largest difference:", f"{np.abs(numerical_jacobian(forward_kinematics2, q) - jacobian2(q)).max():.1e}")
