# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/%EC%B9%B4%EB%A9%94%EB%9D%BC%EB%8F%84%EA%B5%AC.py
"""Chapter 10: building a pinhole camera, projection, and triangulation (DLT) with two or more cameras."""
import numpy as np


def look_at(position_world, target_world) -> np.ndarray:
    """R_world_camera of a camera placed at a position and looking at a point. Columns = camera axes seen in the world."""
    z = np.asarray(target_world, float) - np.asarray(position_world, float)   # optical frame: z forward
    z /= np.linalg.norm(z)
    x = np.cross(z, [0.0, 0.0, 1.0])                                         # x right
    x /= np.linalg.norm(x)
    return np.column_stack([x, np.cross(z, x), z])                          # y down


def make_camera(position_world, target_world, focal_px: float = 600.0,
                width: int = 640, height: int = 480) -> np.ndarray:
    """3x4 projection matrix P = K [R_camera_world | t] that takes world points to pixels."""
    R_camera_world = look_at(position_world, target_world).T  # noqa: N806
    t = -R_camera_world @ np.asarray(position_world, float)
    K = np.array([[focal_px, 0, (width - 1) / 2],  # noqa: N806  # principal point: the pixel-center convention (chapter 9)
                  [0, focal_px, (height - 1) / 2],
                  [0, 0, 1]])
    return K @ np.column_stack([R_camera_world, t])


def project(P: np.ndarray, points_world: np.ndarray) -> np.ndarray:  # noqa: N803
    """Nx3 world points -> Nx2 pixels. Multiply in homogeneous coordinates, then divide by the depth."""
    homogeneous = np.column_stack([points_world, np.ones(len(points_world))]) @ P.T
    return homogeneous[:, :2] / homogeneous[:, 2:3]


def triangulate(Ps: list[np.ndarray], pixels: list[np.ndarray]) -> np.ndarray:  # noqa: N803
    """3D position of the same point seen as one pixel by each camera. Solved by the direct linear transform (DLT) and SVD."""
    rows = []
    for P, (u, v) in zip(Ps, pixels):  # noqa: N806
        rows.append(u * P[2] - P[0])          # u = (P0.X) / (P2.X) rewritten in the form 0 = ...
        rows.append(v * P[2] - P[1])
    _, _, Vt = np.linalg.svd(np.array(rows))  # noqa: N806
    X = Vt[-1]  # noqa: N806  # the most plausible solution of A X = 0
    return X[:3] / X[3]
