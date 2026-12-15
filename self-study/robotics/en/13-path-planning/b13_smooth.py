# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b13_smooth.py
import matplotlib.pyplot as plt
import numpy as np

from arm_cspace import Q_MAX, Q_MIN, clearance, joint_space_map, segment_in_collision
from sampling_planners import RRT, path_length, shortcut
from time_parameterization import safe_spline, spline

plt.rcParams["axes.unicode_minus"] = False

start, goal = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])
raw, _, _, _ = RRT(start, goal, segment_in_collision, Q_MIN, Q_MAX, np.random.default_rng(0))
shortened = shortcut(raw, segment_in_collision, np.random.default_rng(1))
curve = spline(shortened)
safe_curve, rounds = safe_spline(shortened, lambda points: bool((clearance(points) < 0).any()))
print(f"RRT as is: {len(raw)} vertices, length {path_length(raw):.3f} rad")
print(f"After shortcuts: {len(shortened)} vertices, length {path_length(shortened):.3f} rad")
for name, path in [("Spline", curve), ("Safe spline", safe_curve)]:
    print(f"{name}: length {path_length(path):.3f} rad, smallest clearance {clearance(path).min() * 1000:.1f} mm")
print(f"Safe after {rounds} rounds of midpoints: {len(shortened)} waypoints -> {(len(shortened) - 1) * 2**rounds + 1}")

fig, ax = plt.subplots(figsize=(5.6, 4.6))
ax.imshow(joint_space_map().T, origin="lower", extent=[-180, 180, -180, 180], cmap="gray_r", vmin=0, vmax=1.6)
ax.plot(*np.rad2deg(raw).T, color="tab:cyan", linewidth=1, label="RRT as is")
ax.plot(*np.rad2deg(shortened).T, "o--", color="tab:orange", markersize=4, label="After shortcuts")
ax.plot(*np.rad2deg(curve).T, ":", color="tab:purple", linewidth=2, label="Spline (cuts in)")
ax.plot(*np.rad2deg(safe_curve).T, color="tab:red", linewidth=2, label="Safe spline")
ax.set(xlim=(-60, 120), ylim=(-20, 180), xlabel="Shoulder (deg)", ylabel="Elbow (deg)")
ax.legend(fontsize=8, loc="lower right")
fig.tight_layout()
fig.savefig("smooth.png", dpi=200)
print("Saved: smooth.png")
