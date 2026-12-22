# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/%ED%8C%94%EB%8F%84%EA%B5%AC.py (the same file as chapter 3's; this rewrite is ../03-kinematics/arm_tools.py line for line)
"""Chapter 3 kinematics tools: chapter 2's transform and inverse transform,
plus joint rotations and forward kinematics."""
import numpy as np


def transform(R: np.ndarray, p) -> np.ndarray:  # noqa: N803
    """Pack rotation R and translation p into one 4x4 homogeneous transform (chapter 2, section 2.8)."""
    T = np.eye(4)  # noqa: N806
    T[:3, :3] = R
    T[:3, 3] = p
    return T


def inverse_transform(T: np.ndarray) -> np.ndarray:  # noqa: N803
    """The transform in the opposite direction. Rotation: transpose. Translation: -R^T p (chapter 2, section 2.8)."""
    R, p = T[:3, :3], T[:3, 3]  # noqa: N806
    return transform(R.T, -R.T @ p)


def translation(p) -> np.ndarray:
    """A transform that moves by p without rotating."""
    return transform(np.eye(3), p)


def axis_rotation(axis, angle: float) -> np.ndarray:
    """A transform that rotates by angle (rad) about a unit axis. Rodrigues' formula, chapter 2, section 2.5."""
    k = np.asarray(axis, dtype=float)
    K = np.array([[0, -k[2], k[1]],  # noqa: N806
                  [k[2], 0, -k[0]],
                  [-k[1], k[0], 0]])
    R = np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * (K @ K)  # noqa: N806
    return transform(R, [0.0, 0.0, 0.0])


# 6-DOF example arm. One entry per joint: (name, fixed position relative to the previous joint (m), rotation axis)
EXAMPLE_ARM = [
    ("waist", [0, 0, 0.10], [0, 0, 1]),
    ("shoulder", [0, 0, 0.10], [0, 1, 0]),
    ("elbow", [0, 0, 0.30], [0, 1, 0]),
    ("wrist1", [0, 0, 0.25], [0, 0, 1]),
    ("wrist2", [0, 0, 0.05], [0, 1, 0]),
    ("wrist3", [0, 0, 0.05], [0, 0, 1]),
]
TIP_POSITION = [0, 0, 0.05]             # tip (tool end) relative to the last joint


def forward_kinematics(q, arm=EXAMPLE_ARM, tip=TIP_POSITION) -> list[np.ndarray]:
    """List of frames relative to the base: [T_base_joint1, ..., T_base_jointn, T_base_tip]."""
    T = np.eye(4)  # noqa: N806
    frames = []
    for (_, position, axis), angle in zip(arm, q):
        T = T @ translation(position) @ axis_rotation(axis, angle)  # noqa: N806  # fixed transform x joint rotation
        frames.append(T)
    frames.append(T @ translation(tip))
    return frames
