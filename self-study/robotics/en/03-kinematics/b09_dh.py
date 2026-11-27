# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b09_dh.py
import numpy as np

from rotation_tools import Rx, Rz, clean


def transform(R: np.ndarray, p) -> np.ndarray:  # noqa: N803
    T = np.eye(4)  # noqa: N806
    T[:3, :3] = R
    T[:3, 3] = p
    return T


def DH(theta_deg: float, d: float, a: float, alpha_deg: float) -> np.ndarray:  # noqa: N802
    """One row of the DH convention: rotate theta about z and rise d, then move a along x and rotate alpha."""
    return (transform(Rz(theta_deg), [0, 0, d]) @ transform(Rx(alpha_deg), [a, 0, 0]))


# DH table of the two-link planar arm: (theta, d, a, alpha)
shoulder_deg, elbow_deg = 30, 45
dh_table = [(shoulder_deg, 0.0, 0.4, 0.0),
            (elbow_deg, 0.0, 0.3, 0.0)]
T = np.eye(4)
for row in dh_table:
    T = T @ DH(*row)
print("tip position from DH:", clean(T[:3, 3]))
