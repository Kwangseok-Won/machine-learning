# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c02/b20_frames_plot.py
import matplotlib.pyplot as plt
import numpy as np

from rotation_tools import Ry, Rz

plt.rcParams["axes.unicode_minus"] = False


def transform(R: np.ndarray, p) -> np.ndarray:  # noqa: N803
    T = np.eye(4)  # noqa: N806
    T[:3, :3] = R
    T[:3, 3] = p
    return T


R_body_camera = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]])
T_room_robot = transform(Rz(90), [1.5, 0.0, 0.0])
T_room_camera = T_room_robot @ transform(Ry(30) @ R_body_camera, [0.1, 0.0, 0.5])
cup_room = T_room_camera @ np.array([0.5, -0.017, 1.029, 1.0])

fig = plt.figure(figsize=(6, 5))
ax = fig.add_subplot(projection="3d")
for name, T, length in [("room", np.eye(4), 0.5), ("robot", T_room_robot, 0.35), ("camera", T_room_camera, 0.25)]:
    origin = T[:3, 3]
    for col, color in zip(range(3), ["tab:red", "tab:green", "tab:blue"]):   # x red, y green, z blue
        end = origin + length * T[:3, col]
        ax.plot(*zip(origin, end), color=color, linewidth=2)
    ax.text(*(origin + [0.06, 0.06, 0.04]), name)
ax.scatter(*cup_room[:3], color="black", s=40)
ax.text(*(cup_room[:3] + [0.05, 0, 0.05]), "cup")
ax.plot(*zip(T_room_camera[:3, 3], cup_room[:3]), "k--", linewidth=1)
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.set_zlabel("z (m)")
ax.set_xlim(0, 2.2)
ax.set_ylim(-0.4, 1.4)
ax.set_zlim(0, 1.0)
ax.set_box_aspect((2.2, 1.8, 1.0))
ax.view_init(elev=25, azim=-60)
fig.tight_layout()
fig.savefig("frames.png", dpi=200)
print("saved: frames.png")
