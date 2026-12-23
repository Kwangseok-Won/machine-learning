"""Do the trends that the page shows with seed 0 hold for other seeds? The class RRT with steps of 0.1, 0.2 and 0.4 rad and
the class PRM with 300, 100 and 30 samples, seeds 0 to 19 each, on the two-link arm."""

import arm_cspace as arm
import numpy as np
from sampling_planners import PRM, RRT, path_length

START, GOAL = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])


def main() -> None:
    for step in (0.1, 0.2, 0.4):
        runs = [RRT(START, GOAL, arm.segment_in_collision, arm.Q_MIN, arm.Q_MAX, np.random.default_rng(seed), step=step) for seed in range(20)]
        print(f"RRT, step {step}: found {sum(r[0] is not None for r in runs)} of 20, on average {np.mean([r[3] for r in runs]):.0f} iterations, "
              f"{np.mean([len(r[1]) for r in runs]):.0f} tree points, {np.mean([path_length(r[0]) for r in runs]):.2f} rad")
    for samples in (300, 100, 30):
        paths = [PRM(START, GOAL, arm.in_collision, arm.segment_in_collision, arm.Q_MIN, arm.Q_MAX, np.random.default_rng(seed), n_samples=samples)[0]
                 for seed in range(20)]
        lengths = [path_length(p) for p in paths if p is not None]
        print(f"PRM, {samples} samples: found {len(lengths)} of 20, on average {np.mean(lengths):.2f} rad ({min(lengths):.2f} to {max(lengths):.2f})")


if __name__ == "__main__":
    main()
