"""b20: how often does a branch get one check point more because of the last digit, and does that ever change an answer?
A step is 0.3 rad and the checks are 0.03 rad apart, so the ratio should again be 10. Runs the class plan of seed 0."""

import numpy as np
from lab_scene import GOAL_POSE, JOINT_LIMITS, START_POSE, CollisionChecker
from sampling_planners import RRT, path_length, shortcut


def main() -> None:
    checker = CollisionChecker(0.03)
    ratios, changed = [], []

    def smallest(q1, q2, count: int) -> float:
        return min(checker.distance(q1 + t * (q2 - q1)) for t in np.linspace(0, 1, count))

    def segment_in_collision(q1, q2, resolution: float = 0.03) -> bool:
        ratio = np.linalg.norm(q2 - q1) / resolution
        exact, rounded = int(np.ceil(ratio)) + 1, int(np.ceil(ratio - 1e-9)) + 1
        answer = smallest(q1, q2, exact) < checker.margin
        if abs(ratio - 10) < 1e-9:
            ratios.append(ratio)
        if exact != rounded and answer != (smallest(q1, q2, rounded) < checker.margin):
            changed.append((q1, q2))
        return answer

    rng = np.random.default_rng(0)
    raw, tree, _, iterations = RRT(START_POSE, GOAL_POSE, segment_in_collision, JOINT_LIMITS[:, 0], JOINT_LIMITS[:, 1], rng, step=0.3, max_iter=8000)
    path = shortcut(raw, segment_in_collision, rng)
    print(f"{iterations} iterations, {len(tree)} tree points, {len(raw)} -> {len(path)} vertices, {path_length(path):.3f} rad")
    print(f"full steps {len(ratios)}, one point more in {sum(r > 10 for r in ratios)}, answers that this point changes {len(changed)}")


if __name__ == "__main__":
    main()
