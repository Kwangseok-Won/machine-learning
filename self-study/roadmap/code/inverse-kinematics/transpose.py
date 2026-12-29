"""Inverse kinematics with the transposed Jacobian on the arm of section 3.6."""
import numpy as np

UPPER, FORE = 0.4, 0.3
TARGET = np.array([0.5, 0.3])


def tip(q):
    a, b = q[0], q[0] + q[1]
    return np.array([UPPER * np.cos(a) + FORE * np.cos(b), UPPER * np.sin(a) + FORE * np.sin(b)])


def jacobian(q):
    x, y = tip(q)
    return np.array([[-y, -FORE * np.sin(q[0] + q[1])], [x, FORE * np.cos(q[0] + q[1])]])


def solve(step, limit=2000):
    """Repeat until 1 mm is left. Returns the distances (mm), one per step."""
    q, distances = np.deg2rad([0.0, 30.0]), []
    for _ in range(limit):
        e = TARGET - tip(q)
        distances.append(1000 * np.linalg.norm(e))
        if distances[-1] < 1:
            break
        q = q + step(jacobian(q), e)
    return distances


def fixed_gain(alpha):
    return lambda J, e: alpha * J.T @ e


def best_gain(J, e):
    push = J @ J.T @ e                          # where the tip would go with a gain of 1
    return (e @ push) / (push @ push) * J.T @ e


def damped(J, e):
    return J.T @ np.linalg.solve(J @ J.T + 0.05**2 * np.eye(2), e)


for name, step in [("gain 0.5", fixed_gain(0.5)), ("gain 3", fixed_gain(3)), ("gain 8", fixed_gain(8)),
                   ("best gain each step", best_gain), ("damped, lambda 0.05", damped)]:
    d = solve(step)
    end = f"{len(d) - 1} steps" if d[-1] < 1 else f"not there after {len(d)} steps"
    print(f"{name:20s} distance (mm) {' '.join(f'{v:6.1f}' for v in d[:4])} ... {end}")
