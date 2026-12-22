# English rewrite of the course repository file src/14-navigation/lab22a_behind_goal.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 22 hands-on run 1, answer: compare the three methods with a single goal almost straight behind, (-1.0, -0.2).

From the chapter folder: uv run python lab22a_behind_goal.py
go_to_point is copied as it is from b04_go_to_goal.py (only the plotting part was left out).
"""
import numpy as np

from motion_tools import unicycle_step, wrap_angle

V_MAX, OMEGA_MAX = 0.5, 1.5


def go_to_point(pose, goal, method: str, k_dist=1.0, k_heading=2.0):
    dx, dy = goal - pose[:2]
    distance = np.hypot(dx, dy)
    heading_err = wrap_angle(np.arctan2(dy, dx) - pose[2])
    v = k_dist * distance
    if method == "slow by heading":
        v *= max(0.0, np.cos(heading_err))
    elif method == "turn first":
        v *= abs(heading_err) < 0.2
    return min(v, V_MAX), float(np.clip(k_heading * heading_err, -OMEGA_MAX, OMEGA_MAX))


goal = np.array([-1.0, -0.2])
for method in ["just go", "slow by heading", "turn first"]:
    pose, trajectory = np.zeros(3), [np.zeros(3)]
    while np.linalg.norm(goal - pose[:2]) > 0.05 and len(trajectory) < 2000:
        pose = unicycle_step(pose, *go_to_point(pose, goal, method), 0.01)
        trajectory.append(pose)
    trajectory = np.array(trajectory)
    length = np.sum(np.linalg.norm(np.diff(trajectory[:, :2], axis=0), axis=1))
    print(f"{method:15s}: {len(trajectory) * 0.01:.1f} s / {length:.2f} m")
