# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/%EC%86%90%EB%88%88.py
"""Section 9.7: solve AX = XB for the mounting pose X = T_hand_camera of a camera carried on the hand."""
import numpy as np
from scipy.spatial.transform import Rotation

from vision_scene import transform


def hand_eye_calibrate(hand_poses: list[np.ndarray], marker_poses: list[np.ndarray]) -> np.ndarray:
    """hand_poses are T_world_hand, marker_poses are T_camera_marker. Entries taken at the same moment form a pair."""
    As, Bs = [], []  # noqa: N806
    for i in range(len(hand_poses)):
        for j in range(i + 1, len(hand_poses)):
            As.append(np.linalg.inv(hand_poses[j]) @ hand_poses[i])        # how far the hand moved
            Bs.append(marker_poses[j] @ np.linalg.inv(marker_poses[i]))    # how far the camera moved
    # Rotation: the rotation axes of the two motions are linked by R_X (alpha = R_X beta). The rotation that best overlaps the axes comes from the SVD
    alpha = np.array([Rotation.from_matrix(A[:3, :3]).as_rotvec() for A in As])
    beta = np.array([Rotation.from_matrix(B[:3, :3]).as_rotvec() for B in Bs])
    U, _, Vt = np.linalg.svd(beta.T @ alpha)  # noqa: N806
    sign = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])            # a rotation, not a mirror image
    R_X = Vt.T @ sign @ U.T  # noqa: N806
    # Translation: stack (R_A - I) t_X = R_X t_B - t_A for every pair and solve by least squares
    lhs = np.vstack([A[:3, :3] - np.eye(3) for A in As])
    rhs = np.concatenate([R_X @ B[:3, 3] - A[:3, 3] for A, B in zip(As, Bs)])
    t_X = np.linalg.lstsq(lhs, rhs, rcond=None)[0]  # noqa: N806
    return transform(R_X, t_X)
