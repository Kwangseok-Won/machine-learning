# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b25_draw_heart.py
import matplotlib.pyplot as plt
import numpy as np

from two_link import arm_points, forward_kinematics2, inverse_kinematics2, jacobian2

plt.rcParams["axes.unicode_minus"] = False

# Shape to draw: a heart curve (about 0.26 m wide) placed in front of the arm at (0.4, 0.15)
t = np.linspace(0, 2 * np.pi, 400)
heart = 0.008 * np.stack([16 * np.sin(t)**3,
                          13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)])
path = heart.T + [0.4, 0.15]

q = inverse_kinematics2(path[0])[0]         # start only the first point from the analytic solution (elbow-up answer)
q_history, tip_history = [], []
for target in path:
    for _ in range(3):                      # starting from the previous pose, a few steps are enough
        J = jacobian2(q)
        q = q + J.T @ np.linalg.solve(J @ J.T + 0.01**2 * np.eye(2), target - forward_kinematics2(q))
    q_history.append(q.copy())
    tip_history.append(forward_kinematics2(q))
q_history, tip_history = np.array(q_history), np.array(tip_history)

error = np.linalg.norm(tip_history - path, axis=1)
print(f"{len(path)} path points, largest tip error {error.max():.1e}m")
print(f"shoulder {np.rad2deg(q_history[:, 0]).min():.1f}~{np.rad2deg(q_history[:, 0]).max():.1f} deg, "
      f"elbow {np.rad2deg(q_history[:, 1]).min():.1f}~{np.rad2deg(q_history[:, 1]).max():.1f} deg")

fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [1, 1.3]})
for k in range(0, len(path), 80):
    points = arm_points(q_history[k])
    left.plot(points[:, 0], points[:, 1], "o-", color="gray", alpha=0.5, linewidth=2)
left.plot(*tip_history.T, color="tab:red", linewidth=2, label="line drawn by the tip")
left.plot(0, 0, "ks")
left.set_aspect("equal")
left.set_xlabel("x (m)")
left.set_ylabel("y (m)")
left.legend(fontsize=8, loc="lower right")
right.plot(np.rad2deg(q_history[:, 0]), label="shoulder")
right.plot(np.rad2deg(q_history[:, 1]), label="elbow")
right.set_xlabel("path point index")
right.set_ylabel("joint angle (deg)")
right.legend(fontsize=8)
fig.tight_layout()
fig.savefig("draw_heart.png", dpi=200)
print("saved: draw_heart.png")
