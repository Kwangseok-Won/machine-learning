"""Planar poses as 3x3 matrices: which side to multiply on, the way back, map to odom."""
import numpy as np


def pose_matrix(x, y, yaw_deg):
    c, s = np.cos(np.deg2rad(yaw_deg)), np.sin(np.deg2rad(yaw_deg))
    return np.array([[c, -s, x], [s, c, y], [0, 0, 1]])


def inverse_transform(T):
    R, p = T[:2, :2], T[:2, 2]
    back = np.eye(3)
    back[:2, :2], back[:2, 2] = R.T, -R.T @ p
    return back


def show(name, T):
    yaw = np.rad2deg(np.arctan2(T[1, 0], T[0, 0]))
    print(f"{name}: ({T[0, 2]:.2f}, {T[1, 2]:.2f}), yaw {yaw:.0f}")


T_world_robot = pose_matrix(3, 1, 90)
forward = pose_matrix(2, 0, 0)
show("robot * step", T_world_robot @ forward)
show("step * robot", forward @ T_world_robot)

T_room_robot = pose_matrix(1.5, 0, 90)
cup_robot = inverse_transform(T_room_robot) @ [2, 1, 1]
print(f"cup seen from the robot: ({cup_robot[0]:.2f}, {cup_robot[1]:.2f})")

T_map_base, T_odom_base = pose_matrix(5, 3, 90), pose_matrix(2, 0, 0)
T_map_odom = T_map_base @ inverse_transform(T_odom_base)
show("map to odom", T_map_odom)
show("one meter later", T_map_odom @ pose_matrix(3, 0, 0))
