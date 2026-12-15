# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b03_cspace_arm.py
import matplotlib.pyplot as plt
import numpy as np

from arm_cspace import OBSTACLES, clearance, joint_points, joint_space_map

plt.rcParams["axes.unicode_minus"] = False

blocked = joint_space_map(step_deg=1)                # check 361 x 361 poses one by one
print(f"Of the {blocked.size} joint-space cells, {blocked.mean() * 100:.1f}% are obstacles")

fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.8))
for x, y, r in OBSTACLES:
    left.add_patch(plt.Circle((x, y), r, color="dimgray"))
poses = {"A": (-20, 40), "B": (85, 30), "C": (40, 0), "D": (110, -60)}
for (name, (a, b)), color in zip(poses.items(), ["tab:blue", "tab:green", "tab:red", "tab:purple"]):
    q = np.deg2rad([a, b])
    print(f"Pose {name} (shoulder {a:4d} deg, elbow {b:4d} deg): " + ("collision" if clearance(q) < 0 else f"clearance {clearance(q):.3f} m"))
    line = np.vstack([[0, 0], *joint_points(q)])                 # base, elbow, tip
    left.plot(*line.T, "o-", color=color, linewidth=3, markersize=4)
    left.annotate(name, line[2], textcoords="offset points", xytext=(5, 5), color=color, fontsize=12)
    right.plot(a, b, "o", color=color, markersize=7)
    right.annotate(name, (a, b), textcoords="offset points", xytext=(6, 4), color=color, fontsize=12)
left.set(xlim=(-0.8, 0.8), ylim=(-0.8, 0.8), aspect="equal", title="Task space: arm and obstacles",
         xlabel="x (m)", ylabel="y (m)")
right.imshow(blocked.T, origin="lower", extent=[-180, 180, -180, 180], cmap="gray_r", vmin=0, vmax=1.6)
right.set(title="Joint space: gray = colliding poses", xlabel="Shoulder angle (deg)", ylabel="Elbow angle (deg)")
fig.tight_layout()
fig.savefig("cspace_arm.png", dpi=200)
print("Saved: cspace_arm.png")
