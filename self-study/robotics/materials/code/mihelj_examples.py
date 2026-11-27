"""Recompute every numeric example of Mihelj et al., Robotics (Springer 2019), chapter 2.

Column vectors, angles in degrees at the call site (converted inside), post-multiplication for moves
expressed in the current (moving) frame.
"""
import numpy as np


def trans(a, b, c):
    T = np.eye(4)
    T[:3, 3] = [a, b, c]
    return T


def rot(axis, deg):
    t = np.deg2rad(deg)
    c, s = np.cos(t), np.sin(t)
    R = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]],
         "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
         "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
    T = np.eye(4)
    T[:3, :3] = R
    return T


def show(name, M):
    print(name)
    print(np.round(M, 3) + 0.0)


np.set_printoptions(suppress=True)
# (2.4) translate 1i + 2j + 3k by 2i - 5j + 4k
print("(2.4) v =", trans(2, -5, 4) @ np.array([1, 2, 3, 1.0]))
# rotate u = 14i + 6j by 90 deg about z
print("Rot(z,90) u =", np.round(rot("z", 90) @ np.array([14, 6, 0, 1.0]), 3) + 0.0)
# (2.11) pose of a frame
H = trans(8, -6, 14) @ rot("y", 90) @ rot("z", 90)
show("(2.11) H = Trans(8,-6,14) Rot(y,90) Rot(z,90)", H)
# (2.17) displacement D and (2.18) final pose
D = rot("z", 90) @ trans(-1, 3, -3) @ rot("y", 90)
show("(2.17) D = Rot(z,90) Trans(-1,3,-3) Rot(y,90)", D)
H0 = np.array([[1, 0, 0, 2], [0, 0, -1, -1], [0, 1, 0, 2], [0, 0, 0, 1.0]])
show("(2.18) H3 = H D", H0 @ D)
# (2.19)-(2.23) mechanical assembly
H01 = np.array([[0, 0, 1, 0], [-1, 0, 0, 6], [0, -1, 0, 11], [0, 0, 0, 1.0]])
H12 = np.array([[1, 0, 0, 11], [0, 0, 1, -1], [0, -1, 0, 8], [0, 0, 0, 1.0]])
H23 = np.array([[1, 0, 0, 3], [0, -1, 0, 1], [0, 0, -1, 6], [0, 0, 0, 1.0]])
show("(2.23) 0H3 = 0H1 1H2 2H3", H01 @ H12 @ H23)
# (2.24) SCARA: 0H3 = (0H1 D1)(1H2 D2)(2H3 D3), checked against the closed form at one pose
l1, l2, l3, t1, t2, d3 = 1.0, 0.6, 0.4, 30.0, 45.0, 0.25
T = (trans(0, 0, l1) @ rot("z", t1)) @ (trans(0, l2, 0) @ rot("z", t2)) @ (trans(0, l3, 0) @ trans(0, 0, -d3))
r1, r12 = np.deg2rad(t1), np.deg2rad(t1 + t2)
closed = np.array([[np.cos(r12), -np.sin(r12), 0, -l3 * np.sin(r12) - l2 * np.sin(r1)],
                   [np.sin(r12), np.cos(r12), 0, l3 * np.cos(r12) + l2 * np.cos(r1)],
                   [0, 0, 1, l1 - d3], [0, 0, 0, 1]])
show(f"SCARA 0H3 at theta=({t1:.0f}, {t2:.0f}) deg, d3={d3}", T)
print("matches the book's closed form:", np.allclose(T, closed))
