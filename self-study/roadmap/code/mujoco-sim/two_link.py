"""Mass matrix of a two-joint arm with a 1 kg weight at the elbow and one at the tip (no gravity)."""
import numpy as np

L1, L2 = 0.5, 0.5                      # upper arm, forearm (m)
WEIGHTS = [1.0, 1.0]                   # at the elbow, at the tip (kg)


def weight_jacobians(elbow: float) -> list[np.ndarray]:
    """For each weight: joint speeds -> speed of the weight. The shoulder is at 0 degrees."""
    c, s = np.cos(elbow), np.sin(elbow)
    at_elbow = np.array([[0.0, 0.0], [L1, 0.0]])
    at_tip = np.array([[-L2 * s, -L2 * s], [L1 + L2 * c, L2 * c]])
    return [at_elbow, at_tip]


def mass_matrix(elbow: float) -> np.ndarray:
    return sum(m * J.T @ J for m, J in zip(WEIGHTS, weight_jacobians(elbow)))


for degrees in (0, 90):
    M = mass_matrix(np.deg2rad(degrees)).round(6)
    acceleration = np.linalg.solve(M, [1.0, 0.0])      # 1 N m at the shoulder, 0 at the elbow
    print(f"elbow {degrees:2d} deg: M = {M.tolist()}")
    print(f"    shoulder {acceleration[0]:+.1f} rad/s2, elbow {acceleration[1]:+.1f} rad/s2")
