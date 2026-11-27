# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b20_singular6.py
import numpy as np

from jacobian_tools import jacobian

for name, q_deg in [("bent pose", [30, 45, 60, 0, 45, 0]),
                    ("pose with only the wrist straightened", [30, 45, 60, 0, 0, 0]),
                    ("all 0 deg (fully stretched)", [0, 0, 0, 0, 0, 0])]:
    J = jacobian(np.deg2rad(q_deg))
    singular_values = np.linalg.svd(J, compute_uv=False)
    print(f"{name}: rank {np.linalg.matrix_rank(J)}, singular values {np.round(singular_values, 3) + 0.0}")
