"""Standard DH (MEAM 520 slides, SHV, course textbook) vs modified DH (Modern Robotics App. C, Craig).

Standard:  A_i     = Rot(z, theta_i) Trans(z, d_i) Trans(x, a_i) Rot(x, alpha_i)
Modified:  T_{i-1,i} = Rot(x, alpha_{i-1}) Trans(x, a_{i-1}) Trans(z, d_i) Rot(z, theta_i)
Angles are in radians inside the functions; tables are written in degrees and converted once.
"""
import numpy as np


def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.0]])


def rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def trans(x=0.0, y=0.0, z=0.0):
    T = np.eye(4)
    T[:3, 3] = [x, y, z]
    return T


def dh_standard(theta, d, a, alpha):
    """One row (theta_i, d_i, a_i, alpha_i): rotate/rise along z_{i-1}, then move/twist along x_i."""
    return rot_z(theta) @ trans(z=d) @ trans(x=a) @ rot_x(alpha)


def dh_modified(alpha_prev, a_prev, d, theta):
    """One row (alpha_{i-1}, a_{i-1}, d_i, theta_i): twist/move along x_{i-1}, then rise/rotate along z_i."""
    return rot_x(alpha_prev) @ trans(x=a_prev) @ trans(z=d) @ rot_z(theta)


def chain(rows, one_row):
    T = np.eye(4)
    for row in rows:
        T = T @ one_row(*row)
    return T


def tidy(M):
    return np.round(M, 3) + 0.0


np.set_printoptions(suppress=True)
L1, L2 = 0.4, 0.3                       # course textbook 2-link arm (m)
q1, q2 = np.deg2rad([30.0, 45.0])

# Standard DH: link i carries its own length a_i.
std_rows = [(q1, 0.0, L1, 0.0), (q2, 0.0, L2, 0.0)]
# Modified DH: frame {i} sits on joint i, so a link length appears one row later.
# A third row with theta = 0 places the tip frame {3} at the end of link 2.
mod_rows = [(0.0, 0.0, 0.0, q1), (0.0, L1, 0.0, q2), (0.0, L2, 0.0, 0.0)]

T_std = chain(std_rows, dh_standard)
T_mod = chain(mod_rows, dh_modified)
print("2-link arm, joints (30, 45) deg")
print("standard DH tip:", tidy(T_std[:3, 3]))
print("modified DH tip:", tidy(T_mod[:3, 3]))
print("same pose:", np.allclose(T_std, T_mod))
print("standard frame {1} origin:", tidy(dh_standard(*std_rows[0])[:3, 3]), "(at the elbow)")
print("modified frame {1} origin:", tidy(dh_modified(*mod_rows[0])[:3, 3]), "(at the shoulder)")

# MEAM 520 slides: RPP cylindrical robot, T^0_3 = A1(q1) A2(q2) A3(q3)
theta1, d2, d3, l1 = np.deg2rad(30.0), 0.5, 0.2, 1.0
rpp_rows = [(theta1, l1, 0.0, 0.0), (0.0, d2, 0.0, -np.pi / 2), (0.0, d3, 0.0, 0.0)]
T03 = chain(rpp_rows, dh_standard)
c1, s1 = np.cos(theta1), np.sin(theta1)
slide = np.array([[c1, 0, -s1, -d3 * s1], [s1, 0, c1, d3 * c1], [0, -1, 0, d2 + l1], [0, 0, 0, 1]])
print("\nRPP robot, theta1 = 30 deg, d2 = 0.5, d3 = 0.2, l1 = 1.0")
print(tidy(T03))
print("matches the slide's closed form:", np.allclose(T03, slide))

# The slide's A_i written out entry by entry (page 15)
th, d, a, al = 0.7, 0.1, 0.25, -0.4
ct, st, ca, sa = np.cos(th), np.sin(th), np.cos(al), np.sin(al)
A_closed = np.array([[ct, -st * ca, st * sa, a * ct], [st, ct * ca, -ct * sa, a * st], [0, sa, ca, d], [0, 0, 0, 1]])
print("\nA_i product equals the slide's matrix:", np.allclose(dh_standard(th, d, a, al), A_closed))
