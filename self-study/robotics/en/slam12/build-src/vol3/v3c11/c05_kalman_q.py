# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c05_kalman_q.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 5, run it yourself: where does the product distribution go when the trust in two witnesses changes, and how fast does a Kalman filter follow when Q changes?
import numpy as np


def multiply_gaussians(mean1: float, std1: float, mean2: float, std2: float) -> tuple[float, float]:
    """Mean and standard deviation of the product of two normal distributions. The inverse of a variance is how much it is trusted."""
    variance = 1 / (1 / std1**2 + 1 / std2**2)
    return variance * (mean1 / std1**2 + mean2 / std2**2), np.sqrt(variance)


print("1) Gyro guess 10 deg ±4 deg times accelerometer 16 deg ±? deg")
for std2 in [1.0, 3.0, 4.0, 12.0]:                                      # 3.0 is the book's value in b05_gauss_product.py
    mean, std = multiply_gaussians(10.0, 4.0, 16.0, std2)
    print(f"  accelerometer ±{std2:4.1f} deg -> mean {mean:5.2f} deg, std {std:.2f} deg")

print("\n2) Kalman filter on the distance to a wall: from sample 100 on, the wall is 0.2 m closer (the same measurements as b09_q_effect.py)")
R = 0.02**2
truth = np.where(np.arange(200) < 100, 1.0, 0.8)
measurements = truth + np.random.default_rng(0).normal(0, 0.02, 200)
for Q in [0.0, 1e-5, 1e-4]:
    x, P, estimates = 0.0, 100.0, []
    for z in measurements:
        P = P + Q                     # predict: the uncertainty grows by Q
        K = P / (P + R)               # update: the share to move toward the measurement
        x = x + K * (z - x)
        P = (1 - K) * P
        estimates.append(x)
    error = np.abs(np.array(estimates[100:]) - 0.8)
    catch_up = f"{np.argmax(error < 0.01) + 1} steps" if (error < 0.01).any() else "never"
    print(f"  Q {Q:6.0e}: within 1 cm: {catch_up}, 200th estimate {estimates[-1]:.4f} m, steady K {K:.3f}")

print("\n3) With R times 4 (believing the noise is 0.04 m), at Q 1e-4")
x, P = 0.0, 100.0
for z in measurements:
    P = P + 1e-4
    K = P / (P + 4 * R)
    x = x + K * (z - x)
    P = (1 - K) * P
print(f"  steady K {K:.3f}: a larger R trusts the measurements less")
