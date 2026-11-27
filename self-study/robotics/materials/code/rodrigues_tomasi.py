"""Tomasi's rotation-vector notes: Rodrigues' formula and its inverse (Table 1), checked numerically.

Tomasi:          R = I cos(theta) + (1 - cos(theta)) u u^T + [u]x sin(theta)
Course textbook: R = I + sin(theta) K + (1 - cos(theta)) K^2,   K = [u]x
Both are the same matrix because K^2 = u u^T - I for a unit vector u.
"""
import numpy as np


def skew(u):
    return np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0.0]])


def rodrigues(r):
    theta = np.linalg.norm(r)
    if theta == 0:
        return np.eye(3)
    u = r / theta
    return np.eye(3) * np.cos(theta) + (1 - np.cos(theta)) * np.outer(u, u) + skew(u) * np.sin(theta)


def half_sphere(r):
    """S_1/2: flip a norm-pi vector onto the half-open hemisphere so the answer is unique."""
    if np.isclose(np.linalg.norm(r), np.pi) and (
            (np.isclose(r[0], 0) and np.isclose(r[1], 0) and r[2] < 0)
            or (np.isclose(r[0], 0) and r[1] < 0) or r[0] < 0):
        return -r
    return r


def inverse_rodrigues(R, eps=1e-12):
    A = (R - R.T) / 2
    rho = np.array([A[2, 1], A[0, 2], A[1, 0]])
    s, c = np.linalg.norm(rho), (np.trace(R) - 1) / 2
    if s < eps and np.isclose(c, 1):
        return np.zeros(3)
    if s < eps and np.isclose(c, -1):
        M = R + np.eye(3)
        v = M[:, np.argmax(np.linalg.norm(M, axis=0))]
        return half_sphere(v / np.linalg.norm(v) * np.pi)
    return rho / s * np.arctan2(s, c)


np.set_printoptions(suppress=True)
rng = np.random.default_rng(0)
worst = 0.0
for _ in range(1000):
    u = rng.normal(size=3)
    u /= np.linalg.norm(u)
    r = u * rng.uniform(0, np.pi * 0.999)
    R = rodrigues(r)
    K = skew(u)
    textbook = np.eye(3) + np.sin(np.linalg.norm(r)) * K + (1 - np.cos(np.linalg.norm(r))) * K @ K
    worst = max(worst, np.abs(R - textbook).max(), np.abs(inverse_rodrigues(R) - r).max())
print("1000 random vectors: largest difference (Tomasi vs textbook form, and round trip) =", f"{worst:.1e}")
R = rodrigues(np.array([0.0, 0.0, np.pi / 2]))
print("r = (0, 0, pi/2):\n", np.round(R, 3) + 0.0)
print("trace(R) = 2 cos(theta) + 1:", np.isclose(np.trace(R), 2 * np.cos(np.pi / 2) + 1))
r_pi = inverse_rodrigues(rodrigues(np.array([0.0, -np.pi, 0.0])))
print("180 deg about -y comes back as", np.round(r_pi, 4) + 0.0, "(the same rotation, sign chosen by S_1/2)")
