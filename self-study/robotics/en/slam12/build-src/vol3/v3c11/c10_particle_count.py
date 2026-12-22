# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c10_particle_count.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 10, run it yourself: how often does global localization end up in the wrong place as the particle count and the trust in measurements change?
import numpy as np

import particle_tools
from drive_data import drive_log
from grid_tools import build_map
from particle_tools import distance_table, move_particles, particle_weights, resample, scatter_particles

true_poses, wheel_increments, scans = drive_log()
prob = build_map(true_poses, scans).probability()
dist_table = distance_table(prob)


def global_localization(n_particles: int, seed: int) -> float:
    """Same as b16_particle_count.py: the estimate's error (m) after 24 steps, starting with no idea where the robot is."""
    rng = np.random.default_rng(seed)
    particles = scatter_particles(n_particles, prob, rng)
    for k in range(25):
        if k > 0:
            particles = move_particles(particles, wheel_increments[k - 1], rng)
        weights = particle_weights(particles, scans[k][::12], dist_table)
        estimate = np.average(particles[:, :2], weights=weights, axis=0)
        particles = resample(particles, weights, rng)
    return float(np.linalg.norm(estimate - true_poses[24, :2]))


print("1) Changing the number of particles (seeds 0 to 9; more than 1 m off counts as the wrong place)")
for n_particles in [500, 1000, 2000, 5000]:                             # 2000 and 5000 are as in b16
    errors = [global_localization(n_particles, seed) for seed in range(10)]
    print(f"  {n_particles:4d} particles: " + " ".join(f"{e:.2f}" for e in errors)
          + f" -> wrong place {sum(e > 1.0 for e in errors)} times")

print("\n2) Changing MEAS_SIGMA with 2000 particles (swap in the value without editing the module file)")
for sigma in [0.1, 0.3, 1.0]:                                           # 0.3 is the value in particle_tools.py
    particle_tools.MEAS_SIGMA = sigma
    errors = [global_localization(2000, seed) for seed in range(10)]
    print(f"  sigma {sigma} m: wrong place {sum(e > 1.0 for e in errors)} times, "
          f"mean error of the right ones {np.mean([e for e in errors if e <= 1.0]):.3f} m")
particle_tools.MEAS_SIGMA = 0.3                                         # restore the original value
