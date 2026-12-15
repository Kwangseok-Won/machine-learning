# English rewrite of the course repository file src/14-navigation/lab24b_progress_radius.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 24 hands-on run 3, answer: the radius of the progress checker at 0.5, 0.3, 0.2 m.

From the chapter folder: uv run python lab24b_progress_radius.py
"""
from checker_tools import ProgressChecker

for radius in [0.5, 0.3, 0.2]:
    checker = ProgressChecker(required_movement_radius=radius)
    for k in range(400):
        t = k * 0.1
        x = 0.1 * min(t, 3.0) + 0.01 * max(t - 3.0, 0.0)  # the same robot as b12
        if checker.is_stuck((x, 0.0), t):
            print(f"radius {radius} m: 'stuck' at {t:.1f} s (position x {x:.2f} m, baseline x {checker.baseline_position[0]:.2f} m, baseline time {checker.baseline_time:.1f} s)")
            break
