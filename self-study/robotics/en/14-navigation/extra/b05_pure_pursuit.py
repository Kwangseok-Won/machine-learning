# English rewrite of the course repository file src/14-navigation/추가/b05_pure_pursuit.py (instructor revision, commit 5a0a40f; not in the textbook repository)
# Revised edition: the only change from the original b05_pure_pursuit.py is the Korean font line, chosen per operating system. Run it from the chapter folder with uv run python extra\b05_pure_pursuit.py.
# The figure of this English rewrite has no Korean text, so the font lines (import platform and font.family) are dropped and the code below is the same as ../b05_pure_pursuit.py.
import sys
from pathlib import Path

# Put the chapter folder at position 1 of sys.path so that its modules (motion_tools.py and others) can be imported
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import numpy as np

from tracking_tools import cross_track_errors, follow_path, pure_pursuit, stanley
from trial_path import TRIAL_PATH

plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(figsize=(9, 3.4))
ax.plot(TRIAL_PATH[:, 0], TRIAL_PATH[:, 1], "k--", lw=1, label="path")
for lookahead in [0.15, 0.3, 0.6, 1.2]:
    controller = lambda pose, path, idx: pure_pursuit(pose, path, idx, lookahead, v=0.4)
    trajectory = follow_path(TRIAL_PATH, controller, [0, 0, 0])
    error = cross_track_errors(TRIAL_PATH, trajectory)
    print(f"look-ahead {lookahead:.2f} m: time {len(trajectory) * 0.01:.1f} s, "
          f"cross-track error mean {error.mean():.3f} m, max {error.max():.3f} m")
    ax.plot(trajectory[:, 0], trajectory[:, 1], lw=1.3, label=f"{lookahead} m")
# For comparison: Stanley, which does not look ahead and uses the heading and cross-track errors at the nearest point
trajectory = follow_path(TRIAL_PATH, lambda pose, path, idx: stanley(pose, path, idx, v=0.4, k=2.0), [0, 0, 0])
error = cross_track_errors(TRIAL_PATH, trajectory)
print(f"Stanley (k=2)    : time {len(trajectory) * 0.01:.1f} s, cross-track error mean {error.mean():.3f} m, max {error.max():.3f} m")
ax.set_aspect("equal")
ax.legend(fontsize=8, ncol=5, loc="lower right")
ax.set(xlabel="x (m)", ylabel="y (m)")
fig.tight_layout()
fig.savefig("pure_pursuit.png", dpi=200)
print("Saved: pure_pursuit.png")
