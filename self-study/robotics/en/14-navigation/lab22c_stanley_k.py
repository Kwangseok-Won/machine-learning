# English rewrite of the course repository file src/14-navigation/lab22c_stanley_k.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 22 hands-on run 3, answer: Stanley's k at 0.5, 2, 5.

From the chapter folder: uv run python lab22c_stanley_k.py
"""
from tracking_tools import cross_track_errors, follow_path, stanley
from trial_path import TRIAL_PATH

for k in [0.5, 2.0, 5.0]:
    trajectory = follow_path(TRIAL_PATH, lambda pose, path, idx, k=k: stanley(pose, path, idx, v=0.4, k=k), [0, 0, 0])
    error = cross_track_errors(TRIAL_PATH, trajectory)
    print(f"Stanley k={k:3.1f}: {len(trajectory) * 0.01:.1f} s, cross-track error mean {error.mean():.3f} m, max {error.max():.3f} m")
