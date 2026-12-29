"""Three checks around a hand-eye calibration, with a known answer. T_a_b: b seen from a."""
import numpy as np

rng = np.random.default_rng(1)


def rotation(axis, degrees: float) -> np.ndarray:
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    S, a = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]), np.radians(degrees)
    return np.eye(3) + np.sin(a) * S + (1 - np.cos(a)) * S @ S


def transform(R: np.ndarray, t) -> np.ndarray:
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R, t
    return T


def rotation_vector(R: np.ndarray) -> np.ndarray:
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / 2
    return v * np.arctan2(np.linalg.norm(v), (np.trace(R) - 1) / 2) / max(np.linalg.norm(v), 1e-12)


def motions(hands: list, markers: list) -> list[tuple]:
    return [(i, j, np.linalg.inv(hands[j]) @ hands[i], markers[j] @ np.linalg.inv(markers[i]))
            for i in range(len(hands)) for j in range(i + 1, len(hands))]


def hand_eye(hands: list, markers: list) -> np.ndarray:
    """The solver of hand_eye.py: X from A X = X B over every pair of poses."""
    pairs = motions(hands, markers)
    alpha = np.array([rotation_vector(A[:3, :3]) for _, _, A, _ in pairs])
    beta = np.array([rotation_vector(B[:3, :3]) for _, _, _, B in pairs])
    U, _, Vt = np.linalg.svd(beta.T @ alpha)
    R_X = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
    lhs = np.vstack([A[:3, :3] - np.eye(3) for _, _, A, _ in pairs])
    rhs = np.concatenate([R_X @ B[:3, 3] - A[:3, 3] for _, _, A, B in pairs])
    return transform(R_X, np.linalg.lstsq(lhs, rhs, rcond=None)[0])


def disturb(T: np.ndarray, degrees: float, metres: float) -> np.ndarray:
    turn = rotation(rng.normal(size=3), rng.normal(0, degrees))
    return T @ transform(turn, rng.normal(0, metres, 3))


def tilted() -> np.ndarray:
    """T_marker_camera, 0.25 to 0.4 m away, tilted by up to 30 degrees about every axis."""
    a, b, c = rng.uniform(-30, 30, 3)
    turn = rotation([1, 0, 0], a) @ rotation([0, 1, 0], b) @ rotation([0, 0, 1], c)
    place = [*rng.uniform(-0.04, 0.04, 2), rng.uniform(0.25, 0.4)]
    return transform(turn, [0, 0, 0]) @ transform(np.diag([1.0, -1, -1]), place)


def difference(X: np.ndarray, truth: np.ndarray) -> str:
    turn = np.degrees(np.linalg.norm(rotation_vector(X[:3, :3].T @ truth[:3, :3])))
    return f"{turn:.2f} deg, {1000 * np.linalg.norm(X[:3, 3] - truth[:3, 3]):.1f} mm"


# T_hand_camera of b17_hand_eye.py
X_TRUE = transform(rotation([0, 0, 1], 90) @ rotation([1, 0, 0], -15), [0.05, 0, -0.02])
T_world_marker = transform(rotation([0, 0, 1], 10), [0.7, -0.3, 0.751])


def measure(count: int) -> tuple[list, list]:
    true = [tilted() for _ in range(count)]
    return ([disturb(T_world_marker @ T @ np.linalg.inv(X_TRUE), 0.05, 0.0002) for T in true],
            [disturb(np.linalg.inv(T), 0.2, 0.001) for T in true])


print("[1] Does every pair turn by the same angle? Pose 4 was taken 3 deg too early.")
hands, markers = measure(8)
late = hands[:4] + [hands[4] @ transform(rotation([0, 1, 0], 3), [0, 0, 0])] + hands[5:]
gaps = [[] for _ in hands]
for i, j, A, B in motions(late, markers):
    turns = [np.linalg.norm(rotation_vector(T[:3, :3])) for T in (A, B)]
    gap = abs(turns[0] - turns[1])
    gaps[i].append(np.degrees(gap))
    gaps[j].append(np.degrees(gap))
print("pose:", " ".join(f"{k:4d}" for k in range(8)))
print("gap: ", " ".join(f"{np.mean(g):4.1f}" for g in gaps), "deg (mean over its pairs)")

print("[2] What the scatter shows, on 10 new poses")
hands, markers = measure(10)
X = hand_eye(hands, markers)
hands, markers = measure(10)
turned = X_TRUE @ transform(rotation([1, 0, 0], 1), [0, 0, 0])
shifted = X_TRUE @ transform(np.eye(3), [0.005, 0, 0])
for name, guess in (("X from 10 poses", X), ("true X turned by 1 deg", turned),
                    ("true X shifted by 5 mm", shifted)):
    places = np.array([(H @ guess @ M)[:3, 3] for H, M in zip(hands, markers, strict=True)])
    off = 1000 * np.linalg.norm(places.mean(axis=0) - T_world_marker[:3, 3])
    spread = np.round(1000 * places.std(axis=0), 1)
    print(f"{name:22s}: scatter {spread} mm, marker {off:.1f} mm from its true place")

print("[3] The camera stands on the table, the marker is in the hand")
T_robot_camera = transform(rotation([0, 1, 0], 180) @ rotation([0, 0, 1], 30), [0.4, 0.1, 0.9])
T_hand_marker = transform(rotation([1, 0, 0], 20), [0.01, 0.02, 0.05])
seen = [np.linalg.inv(tilted()) for _ in range(10)]  # T_camera_marker
hands = [T_robot_camera @ M @ np.linalg.inv(T_hand_marker) for M in seen]  # T_robot_hand
seen = [disturb(M, 0.2, 0.001) for M in seen]
hands = [disturb(H, 0.05, 0.0002) for H in hands]
right = hand_eye([np.linalg.inv(H) for H in hands], seen)
print("with T_hand_robot, the inverse  :", difference(right, T_robot_camera))
print("with T_robot_hand, as in 9.7    :", difference(hand_eye(hands, seen), T_robot_camera))
