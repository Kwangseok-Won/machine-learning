# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b11_prm_rrt.py
import matplotlib.pyplot as plt
import numpy as np

from arm_cspace import Q_MAX, Q_MIN, in_collision, joint_space_map, segment_in_collision
from sampling_planners import PRM, RRT, path_length

plt.rcParams["axes.unicode_minus"] = False

start, goal = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])     # poses A and B of the figure in section 13.1
print(f"Does the straight line collide? {segment_in_collision(start, goal)}, straight distance {np.linalg.norm(goal - start):.3f} rad")

path_prm, points_prm, edges_prm = PRM(start, goal, in_collision, segment_in_collision, Q_MIN, Q_MAX, np.random.default_rng(0))
print(f"PRM : {len(points_prm)} points, {sum(map(len, edges_prm.values())) // 2} edges, path {path_length(path_prm):.3f} rad")
path_rrt, points_rrt, parent_rrt, iteration = RRT(start, goal, segment_in_collision, Q_MIN, Q_MAX, np.random.default_rng(0))
print(f"RRT : {iteration} samples drawn, {len(points_rrt)} tree points, path {path_length(path_rrt):.3f} rad")
path_star, points_star, parent_star, history = RRT(start, goal, segment_in_collision, Q_MIN, Q_MAX, np.random.default_rng(0),
                                                   max_iter=3000, star=True)
print("RRT*: best path " + ", ".join(f"iteration {n}: {history[n - 1]:.3f}" for n in [500, 1000, 2000, 3000]) + " rad")

blocked = joint_space_map()
fig, axes = plt.subplots(1, 3, figsize=(13, 4.4))
for ax, title, path in zip(axes, ["PRM (roadmap)", "RRT", "RRT* (3000 iterations)"], [path_prm, path_rrt, path_star]):
    ax.imshow(blocked.T, origin="lower", extent=[-180, 180, -180, 180], cmap="gray_r", vmin=0, vmax=1.6)
    ax.set(title=f"{title}: {path_length(path):.2f} rad", xlabel="Shoulder (deg)", ylabel="Elbow (deg)")
connections = [(axes[0], points_prm, [(i, j) for i, neighbors in edges_prm.items() for j, _ in neighbors if i < j]),
               (axes[1], points_rrt, [(p, k) for k, p in enumerate(parent_rrt) if p is not None]),
               (axes[2], points_star, [(p, k) for k, p in enumerate(parent_star) if p is not None])]
for ax, points, pairs in connections:                    # the roadmap's edges, the trees' branches
    for i, j in pairs:
        ax.plot(*np.rad2deg(points[[i, j]]).T, color="tab:cyan", linewidth=0.4)
for ax, path in zip(axes, [path_prm, path_rrt, path_star]):
    ax.plot(*np.rad2deg(path).T, color="tab:red", linewidth=2)
    ax.plot(*np.rad2deg(start), "ko")
    ax.plot(*np.rad2deg(goal), "*", color="gold", markeredgecolor="k", markersize=13)
fig.tight_layout()
fig.savefig("sampling.png", dpi=200)
print("Saved: sampling.png")
