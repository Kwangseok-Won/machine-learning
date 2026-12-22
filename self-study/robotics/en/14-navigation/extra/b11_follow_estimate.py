# English rewrite of the course repository file src/14-navigation/추가/b11_follow_estimate.py (instructor revision, commit 5a0a40f; not in the textbook repository)
# Revised edition: the only change from the original b11_follow_estimate.py is the Korean font line, chosen per operating system. Run it from the chapter folder with uv run python extra\b11_follow_estimate.py.
# The figure of this English rewrite has no Korean text, so the font lines (import platform and font.family) are dropped and the code below is the same as ../b11_follow_estimate.py.
import sys
from pathlib import Path

# Put the chapter folder at position 1 of sys.path so that its modules (motion_tools.py and others) can be imported
sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import numpy as np

from tracking_tools import cross_track_errors, follow_path, pure_pursuit
from trial_path import TRIAL_PATH
from wheel_robot import LANDMARK_R, ekf_predict, ekf_update, observe_landmark, wrap_angle

plt.rcParams["axes.unicode_minus"] = False
LANDMARKS = np.array([[1.5, 3.0], [4.5, 3.5], [3.5, -1.0], [8.0, 1.0]])


def make_localizer(source: str, rng: np.random.Generator):
    """Make a function that takes the true pose every 0.1 s and returns the pose to give the controller (true, odometry, EKF)."""
    log = {"estimate": np.zeros(3), "P": np.eye(3) * 1e-4, "prev_true": np.zeros(3), "true_poses": [], "estimates": [], "jumps": [0.0]}

    def localize(true_state: np.ndarray) -> np.ndarray:
        # Odometry: the actual motion plus noise and a bias (0.001 rad) that always counts a little more turn to the left
        distance = np.linalg.norm(true_state[:2] - log["prev_true"][:2]) * (1 + rng.normal(0, 0.03))
        turn = wrap_angle(true_state[2] - log["prev_true"][2]) + 0.001 + rng.normal(0, 0.002)
        log["prev_true"] = true_state.copy()
        estimate, P = ekf_predict(log["estimate"], log["P"], distance, turn)
        if source == "EKF" and len(log["true_poses"]) % 5 == 0:  # measure the landmarks every 0.5 s
            before_update = estimate[:2].copy()
            for landmark in LANDMARKS:
                z = observe_landmark(true_state, landmark) + rng.normal(0, np.sqrt(np.diag(LANDMARK_R)))
                if z[0] < 4.0 and abs(z[1]) < np.deg2rad(60):
                    estimate, P, _, _ = ekf_update(estimate, P, z, landmark, LANDMARK_R)
            log["jumps"].append(np.linalg.norm(estimate[:2] - before_update))  # how far the estimate jumped in one measurement
        log["estimate"], log["P"] = estimate, P
        log["true_poses"].append(true_state)
        log["estimates"].append(estimate)
        return true_state if source == "true pose" else estimate
    return localize, log


fig, ax = plt.subplots(figsize=(9, 4.4))
ax.plot(TRIAL_PATH[:, 0], TRIAL_PATH[:, 1], "k--", lw=1, label="path")
for source, color in [("true pose", "tab:green"), ("odometry only", "tab:red"), ("EKF", "tab:blue")]:
    localize, log = make_localizer(source, np.random.default_rng(0))
    controller = lambda pose, path, idx: pure_pursuit(pose, path, idx, 0.4, v=0.4)
    trajectory = follow_path(TRIAL_PATH, controller, [0, 0, 0], localize=localize)
    error = cross_track_errors(TRIAL_PATH, trajectory)
    estimate_error = np.linalg.norm(np.array(log["true_poses"])[:, :2] - np.array(log["estimates"])[:, :2], axis=1)
    print(f"{source:13s}: actual cross-track error mean {error.mean():.3f} m, max {error.max():.3f} m, "
          f"missed the end point by {np.linalg.norm(trajectory[-1, :2] - TRIAL_PATH[-1]):.3f} m")
    if source != "true pose":
        print(f"               estimate error mean {estimate_error.mean():.3f} m, at the end {estimate_error[-1]:.3f} m"
              + (f", largest jump of the estimate in one measurement {max(log['jumps']):.3f} m" if source == "EKF" else ""))
    ax.plot(trajectory[:, 0], trajectory[:, 1], color=color, lw=1.3, label=f"actual trajectory driven with {source}")
ax.plot(*LANDMARKS.T, "^", color="tab:purple", ms=9, label="landmarks")
ax.set(aspect="equal", xlabel="x (m)", ylabel="y (m)")
ax.legend(fontsize=8, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.2))
fig.tight_layout()
fig.savefig("follow_estimate.png", dpi=200)
print("Saved: follow_estimate.png")
