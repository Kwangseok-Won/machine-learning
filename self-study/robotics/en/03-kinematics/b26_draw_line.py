# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b26_draw_line.py
import matplotlib.pyplot as plt
import numpy as np

from two_link import forward_kinematics2, inverse_kinematics2, jacobian2

plt.rcParams["axes.unicode_minus"] = False

DT = 0.01                                      # choose joint velocities every 0.01 s
times = np.arange(0, 5, DT)
start, velocity = np.array([0.3, 0.1]), np.array([0.1, 0.0])    # from (0.3, 0.1), 0.1 m/s in the x direction
targets = start + np.outer(times, velocity)                     # near the end x approaches 0.8: out of the arm's reach


def track(lambda_: float) -> tuple[np.ndarray, np.ndarray]:
    """At each instant turn v = desired velocity + 5 x remaining error into joint velocities
    and move (lambda = 0 gives the pseudo-inverse)."""
    q = inverse_kinematics2(start)[0]
    tips, joint_speeds = [], []
    for target in targets:
        v = velocity + 5.0 * (target - forward_kinematics2(q))
        J = jacobian2(q)  # noqa: N806
        qdot = J.T @ np.linalg.solve(J @ J.T + lambda_**2 * np.eye(2), v)
        q = q + qdot * DT
        tips.append(forward_kinematics2(q))
        joint_speeds.append(np.abs(qdot).max())
    return np.array(tips), np.array(joint_speeds)


fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8))
left.plot(*targets.T, "k--", linewidth=1, label="line to draw")
left.add_patch(plt.Circle((0, 0), 0.7, fill=False, color="gray", linestyle=":"))
for name, lambda_ in [("pseudo-inverse", 0.0), ("DLS λ=0.05", 0.05)]:
    tips, speeds = track(lambda_)
    print(f"{name}: fastest joint velocity {speeds.max():7.1f}rad/s, "
          f"farthest distance from the line (y = 0.1) {np.abs(tips[:, 1] - 0.1).max() * 1000:5.1f}mm")
    left.plot(*tips.T, linewidth=1.5, label=name)
    right.plot(times, speeds, label=name)
left.set_xlim(0.2, 0.85)
left.set_ylim(-0.25, 0.3)
left.set_aspect("equal")
left.set_xlabel("x (m)")
left.set_ylabel("y (m)")
left.legend(fontsize=8, loc="lower left")
right.set_yscale("log")
right.set_yticks([0.01, 0.1, 1, 10, 100], ["0.01", "0.1", "1", "10", "100"])     # plain numbers as tick labels
right.minorticks_off()
right.set_xlabel("time (s)")
right.set_ylabel("fastest joint velocity (rad/s)")
right.legend(fontsize=8)
fig.tight_layout()
fig.savefig("draw_line.png", dpi=200)
print("saved: draw_line.png")
