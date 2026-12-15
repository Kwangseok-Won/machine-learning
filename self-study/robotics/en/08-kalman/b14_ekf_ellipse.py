# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b14_ekf_ellipse.py
import matplotlib.pyplot as plt
import numpy as np

from wheel_robot import LANDMARK_R, ekf_predict, ekf_update, move, observe_landmark

plt.rcParams["axes.unicode_minus"] = False


def ellipse(ax, mean: np.ndarray, P: np.ndarray, color: str, label: str | None = None) -> None:
    """Draw the 2σ ellipse of the position covariance P[:2, :2]."""
    vals, vecs = np.linalg.eigh(P[:2, :2])
    angles = np.linspace(0, 2 * np.pi, 100)
    pts = vecs @ (2 * np.sqrt(vals)[:, None] * np.array([np.cos(angles), np.sin(angles)]))
    ax.plot(mean[0] + pts[0], mean[1] + pts[1], color=color, label=label)


rng = np.random.default_rng(0)
true_state = np.array([0.0, 0.0, 0.0])
x, P = true_state.copy(), np.diag([0.01**2, 0.01**2, np.deg2rad(1) ** 2])
fig, ax = plt.subplots(figsize=(6, 4))
true_path = [true_state]
for k in range(1, 51):                                # odometry every 0.1 s, for 5 seconds
    distance, turn = 0.06, 0.012
    true_state = move(true_state, distance * rng.normal(1, 0.05), turn + rng.normal(0, 0.004))
    true_path.append(true_state)
    x, P = ekf_predict(x, P, distance, turn)
    if k % 10 == 0:
        ellipse(ax, x, P, "tab:blue", "prediction only (2σ)" if k == 10 else None)
print(f"After 5 s of prediction: position std axes {np.round(np.sqrt(np.linalg.eigvalsh(P[:2, :2])), 3)} m, "
      f"heading std {np.rad2deg(np.sqrt(P[2, 2])):.2f} deg, actual error {np.linalg.norm(x[:2] - true_state[:2]):.3f} m")

landmark = np.array([3.5, 2.0])
z = observe_landmark(true_state, landmark) + rng.normal(0, np.sqrt(np.diag(LANDMARK_R)))
x, P, innovation, _ = ekf_update(x, P, z, landmark, LANDMARK_R)
ellipse(ax, x, P, "tab:red", "after one landmark sighting (2σ)")
print(f"Innovation: range {innovation[0]:+.3f} m, bearing {np.rad2deg(innovation[1]):+.2f} deg")
print(f"After the update:        position std axes {np.round(np.sqrt(np.linalg.eigvalsh(P[:2, :2])), 3)} m, "
      f"heading std {np.rad2deg(np.sqrt(P[2, 2])):.2f} deg, actual error {np.linalg.norm(x[:2] - true_state[:2]):.3f} m")

ax.plot(*np.array(true_path)[:, :2].T, color="black", lw=1, label="true path")
ax.plot(*landmark, "k^", ms=10, label="landmark")
ax.plot([true_state[0], landmark[0]], [true_state[1], landmark[1]], "k:", lw=0.8)
ax.set_aspect("equal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.legend(fontsize=8, loc="upper left")
fig.tight_layout()
fig.savefig("ekf_ellipse.png", dpi=200)
print("Saved: ekf_ellipse.png")
