"""Quaternions [w, x, y, z]: joining two turns, turning a vector, and halfway between two turns."""
import numpy as np


def axis_angle_quaternion(axis, angle_deg):
    half = np.deg2rad(angle_deg) / 2
    axis = np.array(axis) / np.linalg.norm(axis)
    return np.array([np.cos(half), *(np.sin(half) * axis)])


def quat_multiply(q1, q2):
    w1, v1, w2, v2 = q1[0], q1[1:], q2[0], q2[1:]
    return np.array([w1 * w2 - v1 @ v2, *(w1 * v2 + w2 * v1 + np.cross(v1, v2))])


def rotate_vector(q, v):
    conjugate = q * [1, -1, -1, -1]
    return quat_multiply(quat_multiply(q, np.array([0, *v])), conjugate)[1:]


def slerp(q0, q1, t):
    if q0 @ q1 < 0:  # -q1 is the same turn, on the near side
        q1 = -q1
    omega = np.arccos(q0 @ q1)
    return (np.sin((1 - t) * omega) * q0 + np.sin(t * omega) * q1) / np.sin(omega)


np.set_printoptions(precision=3, suppress=True)
start = np.array([1.0, 0, 0, 0])
q_z, q_x = axis_angle_quaternion([0, 0, 1], 90), axis_angle_quaternion([1, 0, 0], 90)
print("x first, then z:", quat_multiply(q_z, q_x) + 0)
print("120 deg about (1, 1, 1):", axis_angle_quaternion([1, 1, 1], 120))
print("z first, then x:", quat_multiply(q_x, q_z) + 0)
print("front after the 90 deg turn about z:", rotate_vector(q_z, [1, 0, 0]) + 0)
print("halfway:", slerp(start, q_z, 0.5), "/ 45 deg about z:", axis_angle_quaternion([0, 0, 1], 45))
print("halfway to -q:", slerp(start, -q_z, 0.5))
