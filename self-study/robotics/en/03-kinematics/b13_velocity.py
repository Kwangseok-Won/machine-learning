# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b13_velocity.py
import numpy as np

from rotation_tools import clean
from two_link import forward_kinematics2, jacobian2

q = np.deg2rad([30.0, 45.0])
qdot = np.array([0.5, -0.2])               # shoulder 0.5 rad/s, elbow -0.2 rad/s

tip_velocity = jacobian2(q) @ qdot         # velocity kinematics: v = J qdot
print("tip velocity from J @ qdot     :", clean(tip_velocity, 4), "m/s")

dt = 0.001                                 # actually move for 0.001 s
displacement = forward_kinematics2(q + qdot * dt) - forward_kinematics2(q)
print("velocity measured by moving    :", clean(displacement / dt, 4), "m/s")

# First column: only the shoulder turns at 1 rad/s. The tip moves on a circle around
# the shoulder, so its direction is perpendicular to the radius
first_col, tip = jacobian2(q)[:, 0], forward_kinematics2(q)
print("dot product of first column and tip direction:", round(float(first_col @ tip), 6) + 0.0)
print("length of first column:", round(float(np.linalg.norm(first_col)), 4), "/ shoulder-to-tip distance:", round(float(np.linalg.norm(tip)), 4))
