# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b16_nis.py
import numpy as np

from cv_data import MEASUREMENTS, TRUE_POSITION, constant_velocity_model
from kalman_tools import predict, update

H = np.array([[1.0, 0.0]])
print(" setting                 | mean innov. | mean NIS | outside ±2√S | actual RMS | filter's σ")
for label, q, r_value in [("correct (q 0.1, R 0.1²)", 0.1, 0.1**2), ("R too small", 0.1, 0.02**2),
                          ("R too large", 0.1, 0.5**2), ("q too small", 1e-4, 0.1**2)]:
    F, Q = constant_velocity_model(q)
    R = np.array([[r_value]])
    x, P = np.array([MEASUREMENTS[0], 0.0]), np.diag([0.1**2, 1.0])
    innovations, nis_values, estimates = [], [], []
    for z in MEASUREMENTS:
        x, P = predict(x, P, F, Q)
        x, P, innovation, S = update(x, P, np.array([z]), H, R)
        innovations.append(innovation[0])
        nis_values.append(float(innovation @ np.linalg.inv(S) @ innovation))    # size of the innovation measured with S
        estimates.append(x[0])
    innovations, nis_values = np.array(innovations[10:]), np.array(nis_values[10:])
    outside = np.mean(nis_values > 4)                                      # the same as |innovation| > 2√S
    rms = np.sqrt(np.mean((np.array(estimates[10:]) - TRUE_POSITION[10:]) ** 2))
    print(f" {label:23s} |    {innovations.mean():+.3f} m |  {nis_values.mean():7.2f} |       {outside:6.1%} |    {rms:.3f} m | {np.sqrt(P[0, 0]):.3f} m")
