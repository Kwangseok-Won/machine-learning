# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b15_banana.py
import matplotlib.pyplot as plt
import numpy as np

from wheel_robot import motion_jacobian, move

plt.rcParams["axes.unicode_minus"] = False

# A robot that knows its heading poorly (std 30 degrees) moves 1 m forward
mean = np.zeros(3)
P = np.diag([0.02**2, 0.02**2, np.deg2rad(30) ** 2])

# (1) Draw 5000 points and move each one (the particle filter way). This shows the real distribution
moved_points = np.array([move(p, 1.0, 0.0) for p in np.random.default_rng(0).multivariate_normal(mean, P, 5000)])

# (2) EKF: move the mean as it is, and carry the covariance with the Jacobian
F, _ = motion_jacobian(mean, 1.0, 0.0)
ekf = (move(mean, 1.0, 0.0)[:2], (F @ P @ F.T)[:2, :2])

# (3) The UKF way: move only 7 representative points (sigma points), then measure the mean and covariance again
L = np.linalg.cholesky(3 * P)
sigma_points = np.array([move(mean + sign * L[:, i], 1.0, 0.0) for sign in [1, -1] for i in range(3)])[:, :2]
ukf = (sigma_points.mean(axis=0), np.cov(sigma_points.T, bias=True))     # the case where the centre point has weight 0

fig, ax = plt.subplots(figsize=(6.4, 4))
ax.scatter(moved_points[:, 0], moved_points[:, 1], s=1, color="gray", alpha=0.3, label="5000 points (real distribution)")
print("              | mean x  | x std   | y std")
for label, (m, C), color in [("5000 points", (moved_points[:, :2].mean(axis=0), np.cov(moved_points[:, :2].T)), None),
                             ("EKF", ekf, "tab:blue"), ("sigma points", ukf, "tab:red")]:
    print(f" {label:12s} | {m[0]:.3f} m | {np.sqrt(C[0, 0]):.3f} m | {np.sqrt(C[1, 1]):.3f} m")
    if color:
        vals, vecs = np.linalg.eigh(C)
        angles = np.linspace(0, 2 * np.pi, 100)
        pts = vecs @ (2 * np.sqrt(vals)[:, None] * np.array([np.cos(angles), np.sin(angles)]))
        ax.plot(m[0] + pts[0], m[1] + pts[1], color=color, label=f"{label} (2σ)")
        ax.plot(m[0], m[1], "o", color=color)
ax.plot(sigma_points[:, 0], sigma_points[:, 1], "x", color="tab:red", ms=8, label="moved sigma points")
ax.set_aspect("equal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.02, 1))
fig.tight_layout()
fig.savefig("banana.png", dpi=200)
print("Saved: banana.png")
