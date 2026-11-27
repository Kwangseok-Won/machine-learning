# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b14_jac6.py
import numpy as np
from scipy.spatial.transform import Rotation

from arm_tools import forward_kinematics
from jacobian_tools import jacobian
from rotation_tools import clean

q = np.deg2rad([30, 45, 60, 0, 45, 0])
J = jacobian(q)
print("Jacobian shape:", J.shape)
print("waist joint column (tip velocity | angular velocity):", clean(J[:, 0]))

# Numerical Jacobian: how much do tip position and orientation change when one joint turns by +-h?
h = 1e-6
J_num = np.zeros((6, 6))
for i in range(6):
    dq = np.zeros(6)
    dq[i] = h
    T_plus, T_minus = forward_kinematics(q + dq)[-1], forward_kinematics(q - dq)[-1]
    J_num[:3, i] = (T_plus[:3, 3] - T_minus[:3, 3]) / (2 * h)
    R_delta = T_plus[:3, :3] @ T_minus[:3, :3].T                 # how much it turned, relative to the base
    J_num[3:, i] = Rotation.from_matrix(R_delta).as_rotvec() / (2 * h)
print(f"largest difference, position part: {np.abs(J_num[:3] - J[:3]).max():.1e}")
print(f"largest difference, orientation part: {np.abs(J_num[3:] - J[3:]).max():.1e}")
