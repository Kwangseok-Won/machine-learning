"""Is there a way from start to goal of the lab with a margin of 60 mm? No: on its way from -70 to 100 deg the shoulder has
to pass the directions of two pillars, and there the end of the upper arm leaves the same 52.6 mm, however the rest is folded.
Prints that bound, then the widest margin with which start and goal stay connected on finer and finer grids of the joint
space (26 neighbors, bisection), then the class RRT with margins between 30 and 60 mm (seed 0).
The grid uses a plane distance written here; it is compared with MuJoCo first."""

import numpy as np
from lab_scene import (
    GOAL_POSE,
    JOINT_LIMITS,
    LINK_LENGTHS,
    PILLARS,
    START_POSE,
    CollisionChecker,
)
from sampling_planners import RRT, path_length
from scipy import ndimage

LINK_RADII = (0.02, 0.018, 0.016)            # m, from the XML of lab_scene.py


def point_to_segment(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    t = np.clip(((p - a) * ab).sum(-1) / (ab * ab).sum(-1), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * ab, axis=-1)


def cross(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]


def clearance(q: np.ndarray) -> np.ndarray:
    """The smallest distance (m) of the ten pairs of CollisionChecker in the plane, for many poses (n, 3)."""
    angles = np.cumsum(q, axis=-1)
    joints = [np.zeros((len(q), 2))]
    for k, length in enumerate(LINK_LENGTHS):
        joints.append(joints[-1] + length * np.stack([np.cos(angles[:, k]), np.sin(angles[:, k])], axis=-1))
    result = np.full(len(q), np.inf)
    for k, radius in enumerate(LINK_RADII):
        for x, y, r in PILLARS:
            result = np.minimum(result, point_to_segment(np.array([x, y]), joints[k], joints[k + 1]) - r - radius)
    a, b, c, d = joints[0], joints[1], joints[2], joints[3]          # upper arm a-b, wrist link c-d
    apart = np.minimum(np.minimum(point_to_segment(a, c, d), point_to_segment(b, c, d)),
                       np.minimum(point_to_segment(c, a, b), point_to_segment(d, a, b)))
    crossing = (cross(b - a, c - a) * cross(b - a, d - a) < 0) & (cross(d - c, a - c) * cross(d - c, b - c) < 0)
    return np.minimum(result, np.where(crossing, 0.0, apart) - LINK_RADII[0] - LINK_RADII[2])


def widest(step_deg: float) -> tuple[int, float]:
    """The number of poses on the grid, and the widest margin (m) that keeps start and goal connected."""
    axes = [np.arange(low, high + 1e-9, step_deg) for low, high in np.rad2deg(JOINT_LIMITS)]
    grid = np.empty(tuple(len(axis) for axis in axes), dtype=np.float32)
    for i, shoulder in enumerate(axes[0]):
        poses = np.stack(np.meshgrid([shoulder], axes[1], axes[2], indexing="ij"), axis=-1).reshape(-1, 3)
        grid[i] = clearance(np.deg2rad(poses)).reshape(grid.shape[1:])
    start, goal = (tuple(round((v - axis[0]) / step_deg) for v, axis in zip(np.rad2deg(q), axes, strict=True)) for q in (START_POSE, GOAL_POSE))
    low, high = 0.0, float(min(grid[start], grid[goal]))
    for _ in range(12):
        middle = (low + high) / 2
        label, _ = ndimage.label(grid >= middle, structure=np.ones((3, 3, 3)))
        if label[start] and label[start] == label[goal]:
            low = middle
        else:
            high = middle
    return grid.size, low


def main() -> None:
    checker, rng = CollisionChecker(0.0), np.random.default_rng(0)
    poses = rng.uniform(JOINT_LIMITS[:, 0], JOINT_LIMITS[:, 1], size=(20000, 3))
    mujoco_distance, plane = np.array([checker.distance(q) for q in poses]), clearance(poses)
    apart = mujoco_distance > 0
    print(f"plane distance against MuJoCo on {len(poses)} random poses: largest difference {np.abs(mujoco_distance - plane)[apart].max():.1e} m "
          f"where the arm is free, the same sign in {(apart == (plane > 0)).sum()}")
    for x, y, r in PILLARS:
        direction = np.rad2deg(np.arctan2(y, x))
        if np.rad2deg(START_POSE[0]) < direction < np.rad2deg(GOAL_POSE[0]):
            print(f"pillar ({x}, {y}) stands at {direction:.1f} deg: a shoulder that points there leaves at most "
                  f"{(np.hypot(x, y) - LINK_LENGTHS[0] - r - LINK_RADII[0]) * 1000:.2f} mm")
    for step in (5.0, 2.5, 1.25, 1.0):
        size, margin = widest(step)
        print(f"grid of {step} deg ({size:,} poses): start and goal stay connected up to a margin of {margin * 1000:.1f} mm", flush=True)
    for margin, most in ((0.03, 8000), (0.04, 8000), (0.05, 8000), (0.052, 8000), (0.055, 8000), (0.06, 8000), (0.06, 30000)):
        checker = CollisionChecker(margin)
        path, tree, _, iterations = RRT(START_POSE, GOAL_POSE, checker.segment_in_collision, JOINT_LIMITS[:, 0], JOINT_LIMITS[:, 1],
                                        np.random.default_rng(0), step=0.3, max_iter=most)
        found = "no path" if path is None else f"a path of {path_length(path):.2f} rad after {iterations}"
        print(f"class RRT, margin {margin * 1000:.0f} mm, at most {most} iterations: {found}, {len(tree)} tree points", flush=True)


if __name__ == "__main__":
    main()
