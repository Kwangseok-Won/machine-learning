"""ECE 470 lecture 5: SE(3) inverse, frame displacement order, and the car twist example.

Column vectors, radians. Same notation as Modern Robotics: T_sb is frame {b} seen from {s}.
"""
import numpy as np


def skew(w):
    return np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0.0]])


def make_T(R, p):
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R, p
    return T


def inv_T(T):
    R, p = T[:3, :3], T[:3, 3]
    return make_T(R.T, -R.T @ p)


def adjoint(T):
    R, p = T[:3, :3], T[:3, 3]
    Ad = np.zeros((6, 6))
    Ad[:3, :3], Ad[3:, 3:], Ad[3:, :3] = R, R, skew(p) @ R
    return Ad


def rot_z(t):
    c, s = np.cos(t), np.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


np.set_printoptions(suppress=True)
# Displacing a frame: omega = (0, 0, 1), theta = 90 deg, p = (0, 2, 0)
T_sb = make_T(rot_z(np.pi / 2), [1.0, 0.0, 0.0])  # an example start pose (not given in the slide)
Rot = make_T(rot_z(np.pi / 2), np.zeros(3))
Trans = make_T(np.eye(3), [0.0, 2.0, 0.0])
print("left  (in {s}):  Trans Rot T_sb origin =", np.round((Trans @ Rot @ T_sb)[:3, 3], 3) + 0.0)
print("right (in {b}):  T_sb Trans Rot origin =", np.round((T_sb @ Trans @ Rot)[:3, 3], 3) + 0.0)
print("T(R, p) == Trans(p) Rot(R):", np.allclose(make_T(rot_z(np.pi / 2), [0, 2, 0]), Trans @ Rot))
print("T^-1 T == I:", np.allclose(inv_T(T_sb @ Trans @ Rot) @ (T_sb @ Trans @ Rot), np.eye(4)))

# Car example: pure rotation at 2 rad/s about a vertical axis through r
T_sb = np.array([[-1, 0, 0, 4], [0, 1, 0, 0.4], [0, 0, -1, 0], [0, 0, 0, 1.0]])
r_s, r_b = np.array([2.0, -1.0, 0.0]), np.array([2.0, -1.4, 0.0])
w_s, w_b = np.array([0.0, 0.0, 2.0]), np.array([0.0, 0.0, -2.0])
v_s, v_b = np.cross(w_s, -r_s), np.cross(w_b, -r_b)
print("\nv_s =", v_s, " v_b =", v_b)
print("r_s == T_sb r_b:", np.allclose(T_sb @ np.r_[r_b, 1], np.r_[r_s, 1]))
print("w_s == R_sb w_b:", np.allclose(T_sb[:3, :3] @ w_b, w_s))
V_s, V_b = np.r_[w_s, v_s], np.r_[w_b, v_b]
print("V_s == Ad_Tsb V_b:", np.allclose(adjoint(T_sb) @ V_b, V_s))
bracket = lambda V: np.block([[skew(V[:3]), V[3:, None]], [np.zeros((1, 4))]])
print("[V_s] == T [V_b] T^-1:", np.allclose(bracket(V_s), T_sb @ bracket(V_b) @ inv_T(T_sb)))
