# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b08_constant.py
import numpy as np

rng = np.random.default_rng(0)
true_distance, R = 1.0, 0.02**2          # the wall is 1 m away, distance sensor noise std 0.02 m (variance R)
Q = 0.0                             # neither the wall nor the robot moves

x, P = 0.0, 100.0                   # at first we know nothing: any value + a very large variance
readings = []
print("  n |  Kalman K  |    x    | mean(z) | std of x")
for n in range(1, 101):
    x, P = x, P + Q                         # predict: the value stays, the uncertainty grows by Q
    z = true_distance + rng.normal(0, 0.02)     # measure
    K = P / (P + R)                         # update: how far to move toward the measurement
    x = x + K * (z - x)
    P = (1 - K) * P
    readings.append(z)
    if n in [1, 2, 3, 4, 10, 100]:
        print(f"{n:3d} | {K:10.4f} | {x:.5f} | {np.mean(readings):.5f} | {np.sqrt(P):.4f} m")
