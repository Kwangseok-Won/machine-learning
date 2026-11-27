# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b16_ik6.py
import numpy as np
from scipy.spatial.transform import Rotation

from arm_tools import forward_kinematics
from jacobian_tools import jacobian

# Target pose: take the tip position and orientation at some joint angles and use them as the target
q_true_deg = np.array([30, 45, 60, 0, 45, 0])
T_target = forward_kinematics(np.deg2rad(q_true_deg))[-1]


def pose_error(T_current: np.ndarray) -> np.ndarray:  # noqa: N803
    """[3 position errors (m), 3 orientation errors (rotation vector, rad)]. Both relative to the base."""
    position = T_target[:3, 3] - T_current[:3, 3]
    orientation = Rotation.from_matrix(T_target[:3, :3] @ T_current[:3, :3].T).as_rotvec()
    return np.concatenate([position, orientation])


def inverse_kinematics(max_step: float | None, lambda_: float, verbose: bool = False) -> np.ndarray:
    q = np.deg2rad([0.0, 20.0, 20.0, 10.0, 20.0, 10.0])       # an arbitrary starting pose
    for iteration in range(100):
        e = pose_error(forward_kinematics(q)[-1])
        done = np.linalg.norm(e) < 1e-8
        if verbose and (iteration % 4 == 0 or done):
            print(f"  iteration {iteration:2d}: position error {np.linalg.norm(e[:3]) * 1000:8.3f}mm, "
                  f"orientation error {np.rad2deg(np.linalg.norm(e[3:])):7.3f} deg")
        if done:
            break
        if max_step is not None and np.linalg.norm(e) > max_step:
            e = e * max_step / np.linalg.norm(e)                 # do not go too far in one step
        J = jacobian(q)  # noqa: N806
        q = q + J.T @ np.linalg.solve(J @ J.T + lambda_**2 * np.eye(6), e)   # one damped least-squares step
    return q


print("(a) no step limit, λ = 0.01")
q = inverse_kinematics(None, 0.01)
print("  joint angles found (deg):", np.round(np.rad2deg(q), 1) + 0.0)
print("  wrapped to -180~180 deg:", np.round(np.rad2deg((q + np.pi) % (2 * np.pi) - np.pi), 1) + 0.0)
e = pose_error(forward_kinematics(q)[-1])
print(f"  remaining error: position {np.linalg.norm(e[:3]) * 1000:.6f}mm, orientation {np.rad2deg(np.linalg.norm(e[3:])):.6f} deg")
print("(b) step limited to 0.2, λ = 0.05")
q = inverse_kinematics(0.2, 0.05, verbose=True)
print("  joint angles found (deg):", np.round(np.rad2deg(q), 1) + 0.0)
