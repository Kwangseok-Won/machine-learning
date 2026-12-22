"""Why does safe_spline() of b13 give up on this computer? The path of seed 0, its shortcut and six rounds of midpoints,
measured much finer than segment_in_collision() does."""

from itertools import pairwise

import arm_cspace as arm
import numpy as np
from sampling_planners import RRT, shortcut
from time_parameterization import spline

START, GOAL = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])


def finest(polyline: np.ndarray, step: float = 1e-4) -> list[tuple[float, list[float]]]:
    """For every segment the smallest clearance (mm) on points `step` rad apart, and the pose (deg) where it is."""
    result = []
    for a, b in pairwise(polyline):
        t = np.linspace(0, 1, int(np.linalg.norm(b - a) / step) + 2)[:, None]
        poses = a + t * (b - a)
        clear = arm.clearance(poses)
        k = int(clear.argmin())
        result.append((float(clear[k]) * 1000, np.rad2deg(poses[k]).round(1).tolist()))
    return result


def with_midpoints(points: np.ndarray) -> np.ndarray:
    more = np.empty((2 * len(points) - 1, 2))
    more[0::2], more[1::2] = points, (points[:-1] + points[1:]) / 2
    return more


def without_last_digit(q1, q2, resolution: float = 0.02) -> bool:
    count = int(np.ceil(np.linalg.norm(q2 - q1) / resolution - 1e-9)) + 1
    return bool((arm.clearance(q1 + np.linspace(0, 1, count)[:, None] * (q2 - q1)) < 0).any())


def main() -> None:
    for name, blocked in (("class code", arm.segment_in_collision), ("count without the last digit", without_last_digit)):
        raw = RRT(START, GOAL, blocked, arm.Q_MIN, arm.Q_MAX, np.random.default_rng(0))[0]
        points = shortcut(raw, blocked, np.random.default_rng(1))
        elbow = np.rad2deg(raw[:, 1])
        print(f"{name}: {len(raw)} -> {len(points)} vertices, elbow {elbow.min():.1f} to {elbow.max():.1f} deg, vertices {np.rad2deg(points).round(1).tolist()}")
        for k, (clear, pose) in enumerate(finest(points)):
            print(f"   segment {k}: smallest clearance {clear:.3f} mm at {pose}")
        for rounds in range(8):
            print(f"   {rounds} rounds, {len(points)} points: the spline's smallest clearance {arm.clearance(spline(points)).min() * 1000:+.4f} mm "
                  f"on the class's 2000 points, {arm.clearance(spline(points, 200000)).min() * 1000:+.4f} mm on 200000")
            points = with_midpoints(points)


if __name__ == "__main__":
    main()
