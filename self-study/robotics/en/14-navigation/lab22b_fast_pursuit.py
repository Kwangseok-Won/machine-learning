# English rewrite of the course repository file src/14-navigation/lab22b_fast_pursuit.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 22 hands-on run 2, answer: twice as fast with v = 0.8. Look-ahead 0.3, 0.6, 1.2 m.

From the chapter folder: uv run python lab22b_fast_pursuit.py
"""
from tracking_tools import cross_track_errors, follow_path, pure_pursuit
from trial_path import TRIAL_PATH

for v in [0.4, 0.8]:
    for lookahead in [0.3, 0.6, 1.2]:
        controller = lambda pose, path, idx, d=lookahead, v=v: pure_pursuit(pose, path, idx, d, v=v)
        trajectory = follow_path(TRIAL_PATH, controller, [0, 0, 0])
        error = cross_track_errors(TRIAL_PATH, trajectory)
        print(f"v {v} m/s, look-ahead {lookahead:.1f} m: {len(trajectory) * 0.01:.1f} s, "
              f"cross-track error mean {error.mean():.3f} m, max {error.max():.3f} m")
