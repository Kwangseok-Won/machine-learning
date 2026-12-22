"""Where do the random examples part? The class RRT of section 13.4 on the two-link arm, twice for every seed 0 to 19:
with the class's number of check points on a branch, ceil(length / 0.02) + 1, and with 1e-9 taken off before rounding up.

A step is 0.2 rad, so the ratio should be 10 and the number of points 11, but its last digit often lies above 10 and
makes it 12. Prints for every seed what both runs find and every branch on which 11 and 12 points give another answer.
For seed 0 also: how many full steps lie above 10, whether both runs draw the same samples, and the same for RRT*."""

import arm_cspace as arm
import numpy as np
from sampling_planners import RRT, path_length

START, GOAL = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])


class Recorder:
    """A random generator that keeps the poses it draws."""

    def __init__(self, seed: int) -> None:
        self.rng = np.random.default_rng(seed)
        self.samples = []

    def random(self) -> float:
        return self.rng.random()

    def uniform(self, low, high) -> np.ndarray:
        self.samples.append(self.rng.uniform(low, high))
        return self.samples[-1]


def count_points(q1, q2, slack: float) -> int:
    return int(np.ceil(np.linalg.norm(q2 - q1) / 0.02 - slack)) + 1


def smallest_clearance(q1, q2, count: int) -> float:
    return float(arm.clearance(q1 + np.linspace(0, 1, count)[:, None] * (q2 - q1)).min())


def grow(seed: int, slack: float, **options) -> dict:
    """One run of the class RRT. slack = 0 is the class code, 1e-9 the count without the last digit."""
    ratios, differing = [], []

    def segment_in_collision(q1, q2, resolution=0.02) -> bool:
        ratios.append(np.linalg.norm(q2 - q1) / resolution)
        exact, rounded = count_points(q1, q2, 0.0), count_points(q1, q2, 1e-9)
        if exact != rounded:
            a, b = smallest_clearance(q1, q2, exact), smallest_clearance(q1, q2, rounded)
            if (a < 0) != (b < 0):
                differing.append((exact, a, rounded, b, np.rad2deg(q1).round(3), np.rad2deg(q2).round(3)))
        return smallest_clearance(q1, q2, count_points(q1, q2, slack)) < 0

    rng = Recorder(seed)
    path, tree, _, history = RRT(START, GOAL, segment_in_collision, arm.Q_MIN, arm.Q_MAX, rng, **options)
    full = [r for r in ratios if abs(r - 10) < 1e-9]
    return {"length": path_length(path), "tree": len(tree), "history": history, "samples": np.array(rng.samples),
            "full": len(full), "above": sum(r > 10 for r in full), "differing": differing}


def main() -> None:
    for seed in range(20):
        a, b = grow(seed, 0.0), grow(seed, 1e-9)
        print(f"seed {seed:2d}: class count {a['history']} iterations, {a['tree']} points, {a['length']:.3f} rad | "
              f"without the last digit {b['history']}, {b['tree']}, {b['length']:.3f}")
        for exact, clear_a, rounded, clear_b, q1, q2 in a["differing"]:
            print(f"         {exact} points see {clear_a * 1000:+.4f} mm, {rounded} points {clear_b * 1000:+.4f} mm: {q1} -> {q2}")
        if seed == 0:
            n = min(len(a["samples"]), len(b["samples"]))
            print(f"         full steps {a['full']}, ratio above 10 in {a['above']}; the first {n} samples of both runs are equal: "
                  f"{bool((a['samples'][:n] == b['samples'][:n]).all())}")
    a, b = grow(0, 0.0, max_iter=3000, star=True), grow(0, 1e-9, max_iter=3000, star=True)
    print("RRT*, seed 0, 3000 iterations: samples equal", bool((a["samples"] == b["samples"]).all()),
          "| branches with another answer in the class run", len(a["differing"]))
    for name, run in (("class count", a), ("without the last digit", b)):
        print(f"   {name}: best length after 500, 1000, 2000, 3000:", [round(float(run["history"][k - 1]), 3) for k in (500, 1000, 2000, 3000)])


if __name__ == "__main__":
    main()
