# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/%ED%9A%8C%EC%A0%84%EB%8F%84%EA%B5%AC.py
"""Basic 3D rotation matrices and a tidy-print helper."""
import numpy as np


def Rx(angle_deg: float) -> np.ndarray:  # noqa: N802
    """Rotation matrix about the x axis."""
    c, s = np.cos(np.deg2rad(angle_deg)), np.sin(np.deg2rad(angle_deg))
    return np.array([[1, 0, 0],
                     [0, c, -s],
                     [0, s, c]])


def Ry(angle_deg: float) -> np.ndarray:  # noqa: N802
    """Rotation matrix about the y axis."""
    c, s = np.cos(np.deg2rad(angle_deg)), np.sin(np.deg2rad(angle_deg))
    return np.array([[c, 0, s],
                     [0, 1, 0],
                     [-s, 0, c]])


def Rz(angle_deg: float) -> np.ndarray:  # noqa: N802
    """Rotation matrix about the z axis."""
    c, s = np.cos(np.deg2rad(angle_deg)), np.sin(np.deg2rad(angle_deg))
    return np.array([[c, -s, 0],
                     [s, c, 0],
                     [0, 0, 1]])


def clean(array: np.ndarray, decimals: int = 3) -> np.ndarray:
    """For printing: round, and turn -0.0 into 0.0."""
    return np.round(array, decimals) + 0.0
