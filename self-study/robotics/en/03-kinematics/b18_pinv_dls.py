# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b18_pinv_dls.py
import numpy as np

from rotation_tools import clean
from two_link import jacobian2


def damped_inverse(J: np.ndarray, lambda_: float) -> np.ndarray:  # noqa: N803
    """Damped least squares (DLS): J^T (J J^T + lambda^2 I)^-1. With lambda = 0 it equals the pseudo-inverse."""
    return J.T @ np.linalg.inv(J @ J.T + lambda_**2 * np.eye(J.shape[0]))


J = jacobian2(np.deg2rad([0.0, 1.0]))            # arm almost fully stretched (elbow 1 deg)
for name, desired_velocity in [("sideways (y) 0.1m/s", [0.0, 0.1]), ("outward (x) 0.1m/s", [0.1, 0.0])]:
    print(f"desired tip velocity: {name}")
    for method, inverse in [("pseudo-inverse", np.linalg.pinv(J)), ("DLS λ=0.05", damped_inverse(J, 0.05))]:
        qdot = inverse @ np.array(desired_velocity)
        print(f"  {method}: joint velocity {clean(qdot, 2)} rad/s -> actual tip velocity {clean(J @ qdot)}")
