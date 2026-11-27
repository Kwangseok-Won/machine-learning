"""The Mathematica notebook 'Homogeneous Transformation' rewritten in Python.

The notebook multiplies a ROW vector on the left: (x, y, 1) . t. Translation therefore sits in the
bottom row (l, m) and the perspective terms in the right column (p, q). The course textbook uses
column vectors, T @ x, which is the transpose of this layout.
"""
import numpy as np


def cartesian_to_homogeneous(x):
    return np.append(x, 1.0)


def homogeneous_to_cartesian(h):
    return h[:-1] / h[-1]


def perspective_transformation(t, x):
    return homogeneous_to_cartesian(cartesian_to_homogeneous(x) @ t)


x = np.array([3.0, 2.0])
t1 = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 0.5]])   # s = 0.5
t2 = np.array([[1, 0, 0], [0, 1, 0], [1, 0, 1.0]])   # l = 1
t3 = np.array([[1, 0, 1], [0, 1, 0], [0, 0, 1.0]])   # p = 1
print("x =", x)
print("effect of s:", perspective_transformation(t1, x), "(scaled by 1/s = 2)")
print("effect of l:", perspective_transformation(t2, x), "(moved by 1 in x)")
print("effect of p:", perspective_transformation(t3, x), "(divided by 1 + x1 = 4)")

t = np.array([[-1, 0, 0], [1, 1, 0], [0.6, 0.8, 0.5]])
old = np.array([[0, 0], [0, 1], [1, 0.0]])
new = np.array([perspective_transformation(t, p) for p in old])
print("NewPoints =", new.tolist())

# Straight lines stay straight: three points on a line remain collinear after a perspective map.
tp = np.array([[1, 0, 0.3], [0, 1, -0.2], [0, 0, 1.0]])
pts = [np.array([0.2, 0.1]) + k * np.array([1.0, 0.5]) for k in (0.0, 0.7, 1.9)]
a, b, c = [perspective_transformation(tp, p) for p in pts]
cross = (b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]
print("collinear after the map (cross product):", f"{cross:.1e}")
