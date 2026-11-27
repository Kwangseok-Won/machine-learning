# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b23_trace_plot_host.py
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

records = np.loadtxt("trace.csv", delimiter=",")          # values the container recorded through tf
q_deg = np.rad2deg(records[:, :3])
origins = records[:, 3:].reshape(len(records), 5, 3)            # the origins of the 5 frames at each step
tips = origins[:, -1]

fig = plt.figure(figsize=(10, 3.8))
ax = fig.add_subplot(1, 3, 1, projection="3d")
for k in range(0, len(records), 12):                        # draw the arm shape at only a few steps
    ax.plot(*origins[k].T, "o-", color="dimgray", alpha=0.5, markersize=2)
ax.plot(*tips.T, color="tab:red", linewidth=2)
ax.set_xlim(0, 0.3)
ax.set_ylim(-0.15, 0.15)
ax.set_zlim(0, 0.3)
ax.set_box_aspect((1, 1, 1))
ax.set_xticks([0, 0.1, 0.2, 0.3])
ax.set_yticks([-0.1, 0, 0.1])
ax.view_init(elev=25, azim=-130)
ax.set_title("Arm and tip trajectory", fontsize=10)

top = fig.add_subplot(1, 3, 2)
top.plot(tips[:, 0], tips[:, 1], color="tab:red")
top.plot(0, 0, "ks")
top.set_aspect("equal")
top.set_xlabel("x (m)")
top.set_ylabel("y (m)")
top.set_title("Tip seen from above (height 0.05 m)", fontsize=10)

joint_ax = fig.add_subplot(1, 3, 3)
for i, name in enumerate(["pan", "lift", "elbow"]):
    joint_ax.plot(q_deg[:, i], label=name)
joint_ax.set_xlabel("step")
joint_ax.set_ylabel("joint angle (deg)")
joint_ax.legend(fontsize=8)
joint_ax.set_title("Published joint angles", fontsize=10)
fig.tight_layout()
fig.savefig("trace.png", dpi=200)
print("Saved: trace.png")
