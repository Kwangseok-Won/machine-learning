# English rewrite of the course repository file src/14-navigation/추가/b10_dwa_vs_pp.py (instructor revision, commit 5a0a40f; not in the textbook repository)
# Revised edition: the only change from the original b10_dwa_vs_pp.py is the Korean font line, chosen per operating system. Run it from the chapter folder with uv run python extra\b10_dwa_vs_pp.py.
# The figure of this English rewrite has no Korean text, so the font lines (import platform and font.family) are dropped and the code below is the same as ../b10_dwa_vs_pp.py.
import sys
from pathlib import Path

# Put the chapter folder at position 1 of sys.path so that its modules (motion_tools.py and others) can be imported
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import numpy as np

from dynamic_window import BODY_RADIUS, dwa
from motion_tools import unicycle_step
from tracking_tools import nearest_index, pure_pursuit, resample_path

plt.rcParams["axes.unicode_minus"] = False

path = resample_path(np.array([[0.0, 0.0], [7.0, 0.0]]))  # the straight path found on the map
angles = np.linspace(0, 2 * np.pi, 24, endpoint=False)
ring = np.column_stack([np.cos(angles), np.sin(angles)])


def obstacles_at(t: float, pass_time: float) -> list[tuple[np.ndarray, float]]:
    """(center, radius): a box on the path (not on the map) and a person who crosses the path back and forth at x = 5 m."""
    person_y = 1.5 * np.sin(0.5 / 1.5 * (t - pass_time))  # crosses the middle of the path at 0.5 m/s
    return [(np.array([2.5, 0.1]), 0.3), (np.array([5.0, person_y]), 0.2)]


def run(method: str, pass_time: float):
    pose, v, omega, idx = np.zeros(3), 0.0, 0.0, 0
    trajectory, closest = [pose], (np.inf, 0.0)  # (smallest clearance, robot speed at that time)
    for k in range(4000):
        t = k * 0.01
        obstacles = obstacles_at(t, pass_time)
        clearance = min(np.linalg.norm(pose[:2] - c) - r for c, r in obstacles) - BODY_RADIUS
        closest = min(closest, (clearance, v))
        if np.linalg.norm(pose[:2] - path[-1]) < 0.1:
            break
        if k % 10 == 0:
            idx = nearest_index(path, pose[:2], idx)
            if method == "pure pursuit only":
                v, omega = pure_pursuit(pose, path, idx, 1.0, v=0.4)
            else:
                points = np.vstack([c + r * ring for c, r in obstacles])  # obstacle outlines seen by the lidar
                result = dwa(pose, v, omega, path[min(idx + 20, len(path) - 1)], points)  # toward the path point 1 m ahead
                v, omega = result["v"], result["omega"]
        pose = unicycle_step(pose, v, omega, 0.01)
        trajectory.append(pose)
    return np.array(trajectory), t, closest


# Run 11 times, moving the time the person crosses the middle of the path from 8 s to 18 s in steps of 1 s
fig, ax = plt.subplots(figsize=(8, 3))
for method, color in [("pure pursuit only", "tab:red"), ("DWA", "tab:blue")]:
    results = [run(method, pass_time) for pass_time in np.arange(8.0, 18.5, 1.0)]
    collisions = [(clearance, v) for _, _, (clearance, v) in results if clearance < 0]
    print(f"{method:17s}: of 11 runs {len(collisions)} collided, time "
          f"{min(r[1] for r in results):.1f} to {max(r[1] for r in results):.1f} s, "
          f"clearance at the deepest overlap {min(collisions)[0]:+.3f} m, robot speed at that moment {min(collisions)[1]:.2f} m/s")
    trajectory = results[2][0]  # draw the run in which the person crossed at 10 s
    ax.plot(trajectory[:, 0], trajectory[:, 1], color=color, label=method)
ax.add_patch(plt.Circle((2.5, 0.1), 0.3, color="0.3"))
ax.plot([5, 5], [-1.5, 1.5], "k:", lw=1, label="person's crossing line")
ax.plot(path[:, 0], path[:, 1], "k--", lw=0.8, label="global path")
ax.set(aspect="equal", xlabel="x (m)")
ax.legend(fontsize=8, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout()
fig.savefig("dwa_vs_pp.png", dpi=200)
print("Saved: dwa_vs_pp.png")
