# English rewrite of the course repository file src/14-navigation/추가/b04_go_to_goal.py (instructor revision, commit 5a0a40f; not in the textbook repository)
# Revised edition: the only change from the original b04_go_to_goal.py is the Korean font line, chosen per operating system. Run it from the chapter folder with uv run python extra\b04_go_to_goal.py.
# The figure of this English rewrite has no Korean text, so the font lines (import platform and font.family) are dropped and the code below is the same as ../b04_go_to_goal.py.
import sys
from pathlib import Path

# Put the chapter folder at position 1 of sys.path so that its modules (motion_tools.py and others) can be imported
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import numpy as np

from motion_tools import unicycle_step, wrap_angle

plt.rcParams["axes.unicode_minus"] = False
V_MAX, OMEGA_MAX = 0.5, 1.5          # m/s, rad/s


def go_to_point(pose, goal, method: str, k_dist=1.0, k_heading=2.0) -> tuple[float, float]:
    """Choose (v, ω) from the distance error and the heading error alone. It amounts to using only the P of chapter 12's PID."""
    dx, dy = goal - pose[:2]
    distance = np.hypot(dx, dy)
    heading_err = wrap_angle(np.arctan2(dy, dx) - pose[2])
    v = k_dist * distance
    if method == "slow by heading":
        v *= max(0.0, np.cos(heading_err))          # slow down when the goal is to the side or behind
    elif method == "turn first":
        v *= abs(heading_err) < 0.2                 # stand still until the heading is within about 11 degrees
    return min(v, V_MAX), float(np.clip(k_heading * heading_err, -OMEGA_MAX, OMEGA_MAX))


goals = np.array([[2.0, 0.5], [-1.0, 1.0], [0.3, -1.2]])
fig, axes = plt.subplots(1, 3, figsize=(10, 3.6), sharey=True)
for ax, method in zip(axes, ["just go", "slow by heading", "turn first"]):
    results = []
    for goal in goals:
        pose, trajectory = np.zeros(3), [np.zeros(3)]
        while np.linalg.norm(goal - pose[:2]) > 0.05 and len(trajectory) < 2000:
            pose = unicycle_step(pose, *go_to_point(pose, goal, method), 0.01)
            trajectory.append(pose)
        trajectory = np.array(trajectory)
        length = np.sum(np.linalg.norm(np.diff(trajectory[:, :2], axis=0), axis=1))
        results.append(f"{len(trajectory) * 0.01:.1f} s/{length:.2f} m")
        ax.plot(trajectory[:, 0], trajectory[:, 1])
        ax.plot(*goal, "k*", ms=10)
    print(f"{method:15s}:", ", ".join(results))
    ax.set(title=method, aspect="equal", xlabel="x (m)")
axes[0].set_ylabel("y (m)")
fig.tight_layout()
fig.savefig("go_to_goal.png", dpi=200)
print("Saved: go_to_goal.png")
