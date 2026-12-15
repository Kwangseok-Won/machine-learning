# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b16_fk_path.py
import matplotlib.pyplot as plt
import numpy as np

from arm_cspace import OBSTACLES, Q_MAX, Q_MIN, clearance, joint_points, segment_in_collision
from sampling_planners import RRT, shortcut
from time_parameterization import safe_spline
from two_link import jacobian2

plt.rcParams["axes.unicode_minus"] = False

start, goal = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])
raw, _, _, _ = RRT(start, goal, segment_in_collision, Q_MIN, Q_MAX, np.random.default_rng(0))
curve, _ = safe_spline(shortcut(raw, segment_in_collision, np.random.default_rng(1)),
                       lambda points: bool((clearance(points) < 0).any()))

elbows, tips = joint_points(curve)                     # chapter 3 forward kinematics: joint path -> tip path
dets = np.array([np.linalg.det(jacobian2(q)) for q in curve])
print(f"Path traced by the tip {np.linalg.norm(np.diff(tips, axis=0), axis=1).sum():.3f} m "
      f"(straight distance between the start and end tips {np.linalg.norm(tips[-1] - tips[0]):.3f} m)")
print(f"Closest the tip comes to the base {np.linalg.norm(tips, axis=1).min():.3f} m")
print(f"Jacobian determinant: smallest {np.abs(dets).min():.4f} (elbow {np.rad2deg(curve[np.abs(dets).argmin(), 1]):.1f} deg)")

fig, ax = plt.subplots(figsize=(5.4, 5))
for x, y, r in OBSTACLES:
    ax.add_patch(plt.Circle((x, y), r, color="dimgray"))
for k in np.linspace(0, len(curve) - 1, 9).astype(int):       # the arm's shape at nine moments along the path
    line = np.array([[0, 0], elbows[k], tips[k]])
    ax.plot(*line.T, "o-", color=plt.cm.viridis(k / len(curve)), linewidth=2, markersize=3)
ax.plot(*tips.T, color="tab:red", linewidth=1.5, label="Tip path")
ax.set(xlim=(-0.8, 0.8), ylim=(-0.6, 0.8), aspect="equal", xlabel="x (m)", ylabel="y (m)")
ax.legend(fontsize=8, loc="lower left")
fig.tight_layout()
fig.savefig("fk_path.png", dpi=200)
print("Saved: fk_path.png")
