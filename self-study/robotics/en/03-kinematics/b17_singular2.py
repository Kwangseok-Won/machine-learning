# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b17_singular2.py
import numpy as np

from two_link import jacobian2

print("elbow     det(J)   cond. number  singular values")
for elbow_deg in [90, 45, 10, 1, 0]:
    J = jacobian2(np.deg2rad([0.0, elbow_deg]))
    singular_values = np.linalg.svd(J, compute_uv=False)
    cond = singular_values[0] / singular_values[1] if singular_values[1] > 1e-12 else np.inf
    print(f"{elbow_deg:4d} deg  {np.linalg.det(J):8.5f}  {cond:9.1f}   {np.round(singular_values, 5) + 0.0}")
