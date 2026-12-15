# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b16_particle_count.py
import numpy as np

from drive_data import drive_log
from grid_tools import build_map
from particle_tools import distance_table, move_particles, particle_weights, resample, scatter_particles

true_poses, wheel_increments, scans = drive_log()
grid = build_map(true_poses, scans)
prob = grid.probability()
dist_table = distance_table(prob)


def global_localization(n_particles: int, seed: int) -> float:
    """Estimate error (m) after 24 steps, starting out without knowing anything."""
    rng = np.random.default_rng(seed)
    particles = scatter_particles(n_particles, prob, rng)
    for k in range(25):
        if k > 0:
            particles = move_particles(particles, wheel_increments[k - 1], rng)
        weights = particle_weights(particles, scans[k][::12], dist_table)
        estimate = np.average(particles[:, :2], weights=weights, axis=0)
        particles = resample(particles, weights, rng)
    return float(np.linalg.norm(estimate - true_poses[24, :2]))


for n_particles in [2000, 5000]:
    errors = [global_localization(n_particles, seed) for seed in range(10)]
    print(f"{n_particles} particles, 10 tries: " + " ".join(f"{e:.2f}" for e in errors))
