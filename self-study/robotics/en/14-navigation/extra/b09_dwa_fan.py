# English rewrite of the course repository file src/14-navigation/추가/b09_dwa_fan.py (instructor revision, commit 5a0a40f; not in the textbook repository)
# Revised edition: the only change from the original b09_dwa_fan.py is the Korean font line, chosen per operating system. Run it from the chapter folder with uv run python extra\b09_dwa_fan.py.
# The figure of this English rewrite has no Korean text, so the font lines (import platform and font.family) are dropped and the code below is the same as ../b09_dwa_fan.py.
import sys
from pathlib import Path

# Put the chapter folder at position 1 of sys.path so that its modules (motion_tools.py and others) can be imported
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import numpy as np

from dynamic_window import OMEGA_MAX, V_MAX, dwa, rollout_candidates

plt.rcParams["axes.unicode_minus"] = False

# The robot is at the origin facing +x, driving at 0.4 m/s. A pillar of radius 0.25 m 1.1 m ahead, the goal point 2.5 m ahead
angles = np.linspace(0, 2 * np.pi, 40, endpoint=False)
pillar = np.column_stack([1.1 + 0.25 * np.cos(angles), 0.05 + 0.25 * np.sin(angles)])
result = dwa(np.zeros(3), 0.4, 0.0, np.array([2.5, 0.0]), pillar)
feasible = result["feasible"]
print(f"Of the {len(feasible)} candidates in the window, {np.sum(~feasible)} were discarded")
print(f"Chosen command: v {result['v']:.3f} m/s, ω {result['omega']:.3f} rad/s")

fig, ax = plt.subplots(figsize=(7, 4))
# Gray: every velocity the robot could produce if the acceleration limits were ignored. Within 0.1 s only some of them can be reached
vs, omegas = (a.ravel() for a in np.meshgrid(np.linspace(0, V_MAX, 6), np.linspace(-OMEGA_MAX, OMEGA_MAX, 13)))
for traj in rollout_candidates(np.zeros(3), vs, omegas):
    ax.plot(traj[:, 0], traj[:, 1], color="0.8", lw=0.6)
for traj, ok in zip(result["trajectories"], feasible):
    ax.plot(traj[:, 0], traj[:, 1], color="tab:green" if ok else "tab:red", lw=0.8)
best = result["trajectories"][result["best"]]
ax.plot(best[:, 0], best[:, 1], color="tab:blue", lw=2.5, label="chosen trajectory")
ax.fill(pillar[:, 0], pillar[:, 1], color="0.3")
ax.plot(2.5, 0, "k*", ms=12, label="goal point")
ax.plot([], [], color="0.8", label="velocities outside the acceleration limits")
ax.plot([], [], color="tab:red", label="in the window, discarded")
ax.plot([], [], color="tab:green", label="in the window, feasible")
ax.set(aspect="equal", xlim=(-0.6, 2.7), xlabel="x (m)", ylabel="y (m)")
ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1))
fig.tight_layout()
fig.savefig("dwa_fan.png", dpi=200)
print("Saved: dwa_fan.png")
