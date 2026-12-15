# English rewrite of the course repository file src/14-navigation/lab21c_sideways.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 21 hands-on run 4, answer: what if the last turn is left out? How to move 0.5 m to the right?

From the chapter folder: uv run python lab21c_sideways.py
"""
import numpy as np

from motion_tools import unicycle_step


def drive(pose, commands, dt=0.05):
    """The end pose after following the (v, ω, seconds) commands in turn."""
    pose = np.array(pose, dtype=float)
    for v, omega, seconds in commands:
        for _ in range(round(seconds / dt)):
            pose = unicycle_step(pose, v, omega, dt)
    return pose


QUARTER_TURN_OMEGA = np.pi / 4          # 90 degrees in 2 s
methods = {"without the last turn": [(0, QUARTER_TURN_OMEGA, 2), (0.25, 0, 2)],
           "0.5 m to the right: turn right, drive, turn left": [(0, -QUARTER_TURN_OMEGA, 2), (0.25, 0, 2), (0, QUARTER_TURN_OMEGA, 2)]}
for name, commands in methods.items():
    x, y, theta = np.round(drive([0, 0, 0], commands), 3) + 0.0
    print(f"{name}: end pose x {x:.3f}, y {y:.3f}, θ {np.rad2deg(theta):.1f} deg")
