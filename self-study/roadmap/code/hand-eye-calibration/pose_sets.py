"""Which robot poses make a good hand-eye calibration? AX = XB with a known answer.

T_a_b is the pose of b seen from a. The answer is X = T_hand_camera of b17_hand_eye.py, and the
solver is the one of hand_eye.py: first the rotation (SVD), then the translation (least squares).
The measurements are made up.
"""
import numpy as np

rng = np.random.default_rng(0)
RUNS = 100


def rotation(axis, degrees: float) -> np.ndarray:
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    S, a = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]), np.radians(degrees)
    return np.eye(3) + np.sin(a) * S + (1 - np.cos(a)) * S @ S


def transform(R: np.ndarray, t) -> np.ndarray:
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R, t
    return T


def rotation_vectors(R: np.ndarray) -> np.ndarray:
    """Axis times angle of many rotations (N x 3 x 3), for angles below 180 degrees."""
    v = np.stack([R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]], 1) / 2
    sine = np.linalg.norm(v, axis=1)
    angle = np.arctan2(sine, (np.trace(R, axis1=1, axis2=2) - 1) / 2)
    return v * (angle / np.maximum(sine, 1e-12))[:, None]


def hand_eye(hands: np.ndarray, markers: np.ndarray) -> np.ndarray:
    """X = T_hand_camera from pairs of T_world_hand and T_camera_marker."""
    i, j = np.triu_indices(len(hands), k=1)
    A = np.linalg.inv(hands[j]) @ hands[i]
    B = markers[j] @ np.linalg.inv(markers[i])
    U, _, Vt = np.linalg.svd(rotation_vectors(B[:, :3, :3]).T @ rotation_vectors(A[:, :3, :3]))
    R_X = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
    lhs = (A[:, :3, :3] - np.eye(3)).reshape(-1, 3)
    rhs = (B[:, :3, 3] @ R_X.T - A[:, :3, 3]).ravel()
    return transform(R_X, np.linalg.lstsq(lhs, rhs, rcond=None)[0])


def disturb(T: np.ndarray, degrees: float, metres: float) -> np.ndarray:
    """Add a measuring error: a small turn about a random axis and a small shift."""
    turn = rotation(rng.normal(size=3), rng.normal(0, degrees))
    return T @ transform(turn, rng.normal(0, metres, 3))


X_TRUE = transform(rotation([0, 0, 1], 90) @ rotation([1, 0, 0], -15), [0.05, 0, -0.02])
T_world_marker = transform(rotation([0, 0, 1], 10), [0.7, -0.3, 0.751])
DOWN = np.diag([1.0, -1, -1])  # the camera looks down at the marker


def poses(count: int, tilt: float, kind: str = "all axes") -> tuple[np.ndarray, np.ndarray]:
    hands, markers = [], []
    for _ in range(count):
        a, b, c = rng.uniform(-tilt, tilt, 3)
        turn = rotation([1, 0, 0], a) @ rotation([0, 1, 0], b) @ rotation([0, 0, 1], c)
        if kind == "one axis":
            turn = rotation([0, 0, 1], c)
        place = [*rng.uniform(-0.04, 0.04, 2), rng.uniform(0.25, 0.4)]  # not always in the middle
        T_marker_camera = transform(turn, [0, 0, 0]) @ transform(DOWN, place)
        T_world_camera = T_world_marker @ T_marker_camera
        # the errors of the arm and of the picture
        hands.append(disturb(T_world_camera @ np.linalg.inv(X_TRUE), 0.05, 0.0002))
        markers.append(disturb(np.linalg.inv(T_marker_camera), 0.2, 0.001))
    return np.array(hands), np.array(markers)


def median_error(*setting) -> str:
    errors = []
    for _ in range(RUNS):
        X = hand_eye(*poses(*setting))
        R = X[:3, :3].T @ X_TRUE[:3, :3]
        turn = np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
        errors.append([turn, 1000 * np.linalg.norm(X[:3, 3] - X_TRUE[:3, 3])])
    turn, shift = np.median(errors, axis=0)
    return f"{turn:7.2f} deg {shift:8.1f} mm"


if __name__ == "__main__":
    print("10 poses, tilted by up to      | median error of X")
    for tilt in (5, 10, 20, 30, 45):
        print(f"  {tilt:2d} deg about every axis      |{median_error(10, tilt)}")
    print("tilted by up to 30 deg, number |")
    for count in (3, 5, 10, 20):
        print(f"  {count:2d} poses                     |{median_error(count, 30)}")
    print("10 poses of a bad kind         |")
    print(f"  only the wrist turns, 45 deg |{median_error(10, 45, 'one axis')}")
    print(f"  only shifts, no turn         |{median_error(10, 0, 'shift only')}")
