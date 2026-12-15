# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b15_mcl_global.py
import matplotlib.pyplot as plt
import numpy as np

from drive_data import drive_log
from grid_tools import build_map
from particle_tools import distance_table, move_particles, particle_weights, resample, scatter_particles

plt.rcParams["axes.unicode_minus"] = False

true_poses, wheel_increments, scans = drive_log()
grid = build_map(true_poses, scans)       # as in section 11.4, we 'know' the map built with the true poses
prob = grid.probability()
dist_table = distance_table(prob)

rng = np.random.default_rng(1)
particles = scatter_particles(2000, prob, rng)             # no idea at all where the robot is
snapshot_steps = [0, 1, 3, 12]
fig, axes = plt.subplots(1, 4, figsize=(13, 3.3))
ax_index = 0
for k in range(25):
    if k > 0:
        particles = move_particles(particles, wheel_increments[k - 1], rng)   # predict: all move by what the wheels measured
    weights = particle_weights(particles, scans[k][::12], dist_table)          # update: score by how close 15 scan points lie to the walls
    estimate = np.average(particles[:, :2], weights=weights, axis=0)
    spread = np.sqrt(np.average(((particles[:, :2] - estimate) ** 2).sum(axis=1), weights=weights))
    if k in snapshot_steps or k == 24:
        error = np.linalg.norm(estimate - true_poses[k, :2])
        print(f"Step {k:2d}: estimate error {error:.3f} m, particle spread {spread:.3f} m, effective particles {1 / np.sum(weights ** 2):6.1f}")
    if k in snapshot_steps:
        ax = axes[ax_index]
        ax.imshow(prob.T, origin="lower", extent=grid.extent(), cmap="gray_r", vmin=0, vmax=1)
        ax.scatter(particles[:, 0], particles[:, 1], s=1, color="tab:orange")
        ax.plot(*true_poses[k, :2], "*", color="tab:blue", ms=12)
        ax.set_title(f"Step {k} (2000 particles)" if k == 0 else f"Step {k}")
        ax.set_xticks([])
        ax.set_yticks([])
        ax_index += 1
    particles = resample(particles, weights, rng)          # high-scoring particles multiply, low-scoring ones vanish
fig.tight_layout()
fig.savefig("mcl.png", dpi=200)
print("Saved: mcl.png")
