# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b21_limits.py
import numpy as np

from two_link import forward_kinematics2, jacobian2

target = np.array([0.5, 0.3])
Q_MIN = np.deg2rad([-90.0, 0.0])            # shoulder -90 to 90 deg, elbow 0 to 150 deg (an arm that bends one way only)
Q_MAX = np.deg2rad([90.0, 150.0])


def inverse_kinematics(q: np.ndarray, keep_limits: bool) -> np.ndarray:
    for _ in range(50):
        J = jacobian2(q)  # noqa: N806
        q = q + J.T @ np.linalg.solve(J @ J.T + 0.01**2 * np.eye(2), target - forward_kinematics2(q))
        if keep_limits:
            q = np.clip(q, Q_MIN, Q_MAX)        # past a limit, stay pinned at the limit
    return q


for keep_limits in [False, True]:
    q = inverse_kinematics(np.deg2rad([90.0, 10.0]), keep_limits)
    distance = np.linalg.norm(target - forward_kinematics2(q))
    inside = bool(np.all((q >= Q_MIN - 1e-9) & (q <= Q_MAX + 1e-9)))
    print(f"keep limits {keep_limits!s:5s}: shoulder {np.rad2deg(q[0]):6.1f} deg, elbow {np.rad2deg(q[1]):6.1f} deg, "
          f"remaining distance {distance:.1e}m, within limits? {inside}")
