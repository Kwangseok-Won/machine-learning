"""Table 1 of c10_particle_count.py: where do the runs that end in the wrong place believe the robot to be?

usage: python wrong_places.py        (from a scratch copy of v3c11, or through run_with.py)

Prints the estimated position and heading after 24 steps for every run that is more than 1 m off.
"""

import numpy as np
from drive_data import drive_log
from grid_tools import build_map
from particle_tools import (
    distance_table,
    move_particles,
    particle_weights,
    resample,
    scatter_particles,
)

true_poses, wheel_increments, scans = drive_log()
prob = build_map(true_poses, scans).probability()
dist_table = distance_table(prob)
x, y, angle = true_poses[24]
print(f"true pose after 24 steps: ({x:.2f}, {y:.2f}), {np.rad2deg(angle):.0f} deg; turned by 180 deg about the center "
      f"of the room (5, 4): ({10 - x:.2f}, {8 - y:.2f}), {np.rad2deg(angle) - 180:.0f} deg")
for n_particles in (500, 1000, 2000, 5000):
    for seed in range(10):
        rng = np.random.default_rng(seed)                               # the loop of c10_particle_count.py
        particles = scatter_particles(n_particles, prob, rng)
        for k in range(25):
            if k > 0:
                particles = move_particles(particles, wheel_increments[k - 1], rng)
            weights = particle_weights(particles, scans[k][::12], dist_table)
            estimate = np.average(particles[:, :2], weights=weights, axis=0)
            heading = np.arctan2(np.average(np.sin(particles[:, 2]), weights=weights),
                                 np.average(np.cos(particles[:, 2]), weights=weights))
            spread = np.sqrt(np.average(((particles[:, :2] - estimate) ** 2).sum(axis=1), weights=weights))
            particles = resample(particles, weights, rng)
        error = np.linalg.norm(estimate - true_poses[24, :2])
        if error > 1.0:
            print(f"  {n_particles:4d} particles, seed {seed}: error {error:.2f} m, estimate ({estimate[0]:.2f}, "
                  f"{estimate[1]:.2f}), {np.rad2deg(heading):.0f} deg, particle spread {spread:.2f} m")
