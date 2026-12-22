# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EC%8B%A4%EC%8A%B5%EA%B3%84%ED%9A%8D.py (rewritten from the class version in the course repository at commit 5a0a40f, which differs from the textbook file only in the comment of line 8)
"""Chapter 13 lab: chain RRT -> shortcut -> time parameterization into one pipeline."""
import numpy as np

from lab_scene import GOAL_POSE, JOINT_LIMITS, START_POSE, CollisionChecker
from sampling_planners import RRT, path_length, shortcut
from time_parameterization import stop_and_go_trajectory

V_MAX, A_MAX = 1.0, 2.0          # limits on the norms of the joint velocity and acceleration vectors (rad/s, rad/s²)


def plan(seed: int = 0, margin: float = 0.03):
    """Returns (dict of planning info, time it takes, function time -> pose)."""
    checker = CollisionChecker(margin)
    rng = np.random.default_rng(seed)
    raw, tree, _, iteration = RRT(START_POSE, GOAL_POSE, checker.segment_in_collision, JOINT_LIMITS[:, 0], JOINT_LIMITS[:, 1],
                                  rng, step=0.3, max_iter=8000)
    shortened = shortcut(raw, checker.segment_in_collision, rng)
    total_time, pose = stop_and_go_trajectory(shortened, V_MAX, A_MAX)
    info = {"RRT iterations": iteration, "tree points": len(tree), "RRT vertices": len(raw), "shortcut vertices": len(shortened),
            "path length (rad)": round(path_length(shortened), 3), "collision checks": checker.n_checks}
    return info, total_time, pose
