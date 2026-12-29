"""Covariance of five measurements, and draws from a normal distribution that has the same covariance."""
import numpy as np

# x and y of five measurements, minus their means (m)
errors = np.array([[2, 1], [-2, -1], [1, 2], [-1, -2], [0, 0]], dtype=float)
cov = errors.T @ errors / len(errors)
std = np.sqrt(np.diag(cov))
print("covariance / 5:", cov.tolist())
print("np.cov       :", np.cov(errors.T).tolist(), "<- divides by 4")
print(f"correlation  : {cov[0, 1] / (std[0] * std[1]):.2f}")

for name, u in [("x axis", [1, 0]), ("up right", [1, 1]), ("up left", [-1, 1])]:
    u = np.array(u) / np.linalg.norm(u)
    print(f"{name:8s} variance {u @ cov @ u:.2f}, std {np.sqrt(u @ cov @ u):.2f} m")
print("eigenvalues  :", np.linalg.eigvalsh(cov).round(2).tolist())

rng = np.random.default_rng(0)
L = np.linalg.cholesky(cov)  # L @ L.T == cov
for count in (20, 200, 20_000):
    draws = rng.normal(size=(count, 2)) @ L.T  # one row is L @ e
    c = np.cov(draws.T)
    print(f"{count:6d} draws: var x {c[0, 0]:.2f}, var y {c[1, 1]:.2f}, cov {c[0, 1]:.2f}")

distance2 = np.sum(draws * np.linalg.solve(cov, draws.T).T, axis=1)  # Mahalanobis distance squared
for k in (1, 2, 3):
    ellipse = np.mean(distance2 <= k * k)
    alone = np.mean(np.abs(draws[:, 0]) <= k * std[0])
    print(f"inside the {k} sigma ellipse: {ellipse:.1%}, x alone: {alone:.1%}")
