# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b18_tiny_graph.py
import matplotlib.pyplot as plt
import numpy as np

from pose_graph import optimize_graph
from pose_tools import compose_pose

plt.rcParams["axes.unicode_minus"] = False

# One lap of a square with 2 m sides in 8 steps of 1 m: a 90-degree left turn every two steps
true_increments = [np.array([1.0, 0.0, 0.0]), np.array([1.0, 0.0, np.pi / 2])] * 4
measured_increments = [z + [0.0, 0.0, np.deg2rad(3)] for z in true_increments]    # the wheels report 3 degrees more turn every step

true_poses, initial_poses = [np.zeros(3)], [np.zeros(3)]
for true_inc, measured_inc in zip(true_increments, measured_increments):
    true_poses.append(compose_pose(true_poses[-1], true_inc))
    initial_poses.append(compose_pose(initial_poses[-1], measured_inc))
true_poses, initial_poses = np.array(true_poses), np.array(initial_poses)

edges = [(i, i + 1, measured_increments[i]) for i in range(8)]       # 8 odometry edges
edges.append((0, 8, np.zeros(3)))                          # loop closure: "pose 8 is at the same place as pose 0"

optimized_poses = optimize_graph(initial_poses, edges)
for name, poses in [("odometry only     ", initial_poses), ("after optimization", optimized_poses)]:
    error = np.linalg.norm(poses[:, :2] - true_poses[:, :2], axis=1)
    print(f"{name}: pose 8 {np.round(poses[8, :2], 3) + 0.0}, mean pose error {error.mean():.3f} m, largest {error.max():.3f} m")
print("Distance each pose was moved:", np.round(np.linalg.norm(optimized_poses[:, :2] - initial_poses[:, :2], axis=1), 2))

fig, ax = plt.subplots(figsize=(4.6, 4.2))
for poses, style, name in [(true_poses, "k-o", "true poses"), (initial_poses, "--s", "odometry only"), (optimized_poses, "-^", "after optimization")]:
    ax.plot(poses[:, 0], poses[:, 1], style, ms=5, label=name)
ax.plot([initial_poses[8, 0], 0], [initial_poses[8, 1], 0], ":", color="tab:red", label="loop closure edge")
ax.set_aspect("equal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.legend(fontsize=8, loc="center")
fig.tight_layout()
fig.savefig("posegraph_tiny.png", dpi=200)
print("Saved: posegraph_tiny.png")
