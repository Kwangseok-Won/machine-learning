# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b17_kidnap.py
import numpy as np

from drive_data import drive_log
from grid_tools import build_map
from particle_tools import distance_table, move_particles, particle_weights, resample, scatter_particles

true_poses, wheel_increments, scans = drive_log()
grid = build_map(true_poses, scans)
prob = grid.probability()
dist_table = distance_table(prob)

# While the robot passes places 0 to 29, someone lifts it up and sets it down at place 60
order = list(range(0, 30)) + list(range(60, 85))
KIDNAP_STEP = 30


def track(new_ratio: float, seed: int) -> list[float]:
    rng = np.random.default_rng(seed)
    # This time the start position is known: gather the particles around the start pose
    particles = true_poses[0] + rng.normal(0, [0.1, 0.1, 0.05], size=(2000, 3))
    errors = []
    for step, k in enumerate(order):
        if step > 0:
            # The wheels do not know the robot was carried off, so at the kidnap step they report one ordinary step as usual
            increment = wheel_increments[0] if step == KIDNAP_STEP else wheel_increments[k - 1]
            particles = move_particles(particles, increment, rng)
        weights = particle_weights(particles, scans[k][::12], dist_table)
        estimate = np.average(particles[:, :2], weights=weights, axis=0)
        errors.append(float(np.linalg.norm(estimate - true_poses[k, :2])))
        particles = resample(particles, weights, rng)
        # Scatter some particles anew over the whole map, to always keep 'maybe it is somewhere else' open
        n_new = int(new_ratio * len(particles))
        if n_new > 0:
            particles[:n_new] = scatter_particles(n_new, prob, rng)
    return errors


for ratio in [0.0, 0.02, 0.05]:
    errors = np.array([track(ratio, seed) for seed in range(10)])     # 10 tries x steps
    print(f"New particles {ratio:.0%}: mean error just before the kidnap {errors[:, KIDNAP_STEP - 1].mean():.2f} m, "
          f"recovered (within 0.3 m) {(errors[:, -1] < 0.3).sum()} times, more than 5 m off {(errors[:, -1] > 5).sum()} times")
