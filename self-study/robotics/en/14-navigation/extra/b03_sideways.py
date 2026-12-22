# English rewrite of the course repository file src/14-navigation/추가/b03_sideways.py (instructor revision, commit 5a0a40f; not in the textbook repository)
# Revised edition: the only change from the original b03_sideways.py is the Korean font line, chosen per operating system. Run it from the chapter folder with uv run python extra\b03_sideways.py.
# The figure of this English rewrite has no Korean text, so the font lines (import platform and font.family) are dropped and the code below is the same as ../b03_sideways.py.
import sys
from pathlib import Path

# Put the chapter folder at position 1 of sys.path so that its modules (motion_tools.py and others) can be imported
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import numpy as np

from motion_tools import unicycle_step

plt.rcParams["axes.unicode_minus"] = False


def drive(pose, commands, dt=0.05):
    """The poses driven by following the (v, ω, seconds) commands in turn."""
    poses = [np.array(pose, dtype=float)]
    for v, omega, seconds in commands:
        for _ in range(round(seconds / dt)):
            poses.append(unicycle_step(poses[-1], v, omega, dt))
    return np.array(poses)


fig, ax = plt.subplots(figsize=(6, 4.6))
# Move 0.5 m straight to the left: the robot cannot step sideways, so it turns, drives and turns back
QUARTER_TURN_OMEGA = np.pi / 4        # the angular velocity that turns 90 degrees in 2 s
methods = {"turn, drive, turn": [(0, QUARTER_TURN_OMEGA, 2), (0.25, 0, 2), (0, -QUARTER_TURN_OMEGA, 2)],
           "parallel parking (S-curve backward, then forward)": [(-0.25 * QUARTER_TURN_OMEGA, -QUARTER_TURN_OMEGA, 2), (-0.25 * QUARTER_TURN_OMEGA, QUARTER_TURN_OMEGA, 2), (0.25, 0, 2)]}
for name, commands in methods.items():
    trajectory = drive([0, 0, 0], commands)
    ax.plot(trajectory[:, 0], trajectory[:, 1], label=f"{name} ({sum(seconds for *_, seconds in commands)} s)")
    x, y, theta = np.round(trajectory[-1], 3) + 0.0             # + 0.0: turn -0.0 into 0.0
    print(f"{name}: end pose x {x:.3f}, y {y:.3f}, θ {np.rad2deg(theta):.1f} deg")
ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2))
ax.set(aspect="equal", xlabel="x (m)", ylabel="y (m)")
fig.tight_layout()
fig.savefig("sideways.png", dpi=200)
print("Saved: sideways.png")
