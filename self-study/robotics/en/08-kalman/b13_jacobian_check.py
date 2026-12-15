# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b13_jacobian_check.py
import numpy as np

from wheel_robot import landmark_jacobian, motion_jacobian, move, observe_landmark


def numerical_jacobian(func, state: np.ndarray, h: float = 1e-6) -> np.ndarray:
    """Move one entry at a time by ±h, as in chapter 3, section 3.5 (central difference)."""
    columns = []
    for i in range(len(state)):
        d = np.zeros(len(state))
        d[i] = h
        columns.append((func(state + d) - func(state - d)) / (2 * h))
    return np.column_stack(columns)


state = np.array([1.0, 2.0, np.deg2rad(30)])
distance, turn = 0.2, np.deg2rad(10)
landmark = np.array([3.0, 1.0])

F, _ = motion_jacobian(state, distance, turn)
F_num = numerical_jacobian(lambda s: move(s, distance, turn), state)
H = landmark_jacobian(state, landmark)
H_num = numerical_jacobian(lambda s: observe_landmark(s, landmark), state)
print("F by formula:\n", np.round(F, 4) + 0.0)
print("Largest difference between F by formula and numeric F:", f"{np.abs(F - F_num).max():.1e}")
print("H by formula:\n", np.round(H, 4) + 0.0)
print("Largest difference between H by formula and numeric H:", f"{np.abs(H - H_num).max():.1e}")
