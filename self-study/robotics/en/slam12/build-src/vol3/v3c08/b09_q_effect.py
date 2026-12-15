# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b09_q_effect.py
import numpy as np

R = 0.02**2
truth = np.where(np.arange(200) < 100, 1.0, 0.8)     # from sample 100 on (counting from 0) the wall is 0.2 m closer
measurements = truth + np.random.default_rng(0).normal(0, 0.02, 200)

print("    Q     |  within 1 cm | jitter 40  | steady K")
for Q in [0.0, 1e-6, 1e-5, 1e-4, 1e-3]:
    x, P, estimates = 0.0, 100.0, []
    for z in measurements:
        P = P + Q
        K = P / (P + R)
        x = x + K * (z - x)
        P = (1 - K) * P
        estimates.append(x)
    error = np.abs(np.array(estimates[100:]) - 0.8)
    if (error < 0.01).any():
        catch_up = f"{np.argmax(error < 0.01) + 1:3d} steps"         # measurements after the move until within 1 cm
        jitter = f"{np.std(estimates[160:]) * 1000:5.1f} mm"        # spread (std) of the last 40 estimates
    else:
        catch_up, jitter = "never", "-"
    print(f" {Q:8.0e} | {catch_up:>12s} | {jitter:>10s} | {K:.3f}")
