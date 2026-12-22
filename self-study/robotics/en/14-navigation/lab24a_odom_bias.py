# English rewrite of the course repository file src/14-navigation/lab24a_odom_bias.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 24 hands-on runs 1 and 2, answer: the bias at 0.003, and the EKF with only the first two landmarks.

From the chapter folder: uv run python lab24a_odom_bias.py
make_localizer of b11_follow_estimate.py now takes the bias and the landmark list as arguments (the rest is the same).
"""
import numpy as np

from tracking_tools import follow_path, pure_pursuit
from trial_path import TRIAL_PATH
from wheel_robot import LANDMARK_R, ekf_predict, ekf_update, observe_landmark, wrap_angle

FOUR_LANDMARKS = np.array([[1.5, 3.0], [4.5, 3.5], [3.5, -1.0], [8.0, 1.0]])


def make_localizer(source, rng, bias=0.001, landmarks=FOUR_LANDMARKS):
    log = {"estimate": np.zeros(3), "P": np.eye(3) * 1e-4, "prev_true": np.zeros(3), "count": 0}

    def localize(true_state):
        distance = np.linalg.norm(true_state[:2] - log["prev_true"][:2]) * (1 + rng.normal(0, 0.03))
        turn = wrap_angle(true_state[2] - log["prev_true"][2]) + bias + rng.normal(0, 0.002)
        log["prev_true"] = true_state.copy()
        estimate, P = ekf_predict(log["estimate"], log["P"], distance, turn)
        if source == "EKF" and log["count"] % 5 == 0:  # every 0.5 s
            for landmark in landmarks:
                z = observe_landmark(true_state, landmark) + rng.normal(0, np.sqrt(np.diag(LANDMARK_R)))
                if z[0] < 4.0 and abs(z[1]) < np.deg2rad(60):
                    estimate, P, _, _ = ekf_update(estimate, P, z, landmark, LANDMARK_R)
        log["estimate"], log["P"] = estimate, P
        log["count"] += 1
        return estimate
    return localize


controller = lambda pose, path, idx: pure_pursuit(pose, path, idx, 0.4, v=0.4)
for name, source, bias, landmarks in [("odometry only, bias 0.001", "odometry", 0.001, FOUR_LANDMARKS),
                                      ("odometry only, bias 0.003", "odometry", 0.003, FOUR_LANDMARKS),
                                      ("EKF four landmarks, bias 0.001", "EKF", 0.001, FOUR_LANDMARKS),
                                      ("EKF four landmarks, bias 0.003", "EKF", 0.003, FOUR_LANDMARKS),
                                      ("EKF first two landmarks, bias 0.001", "EKF", 0.001, FOUR_LANDMARKS[:2])]:
    trajectory = follow_path(TRIAL_PATH, controller, [0, 0, 0], localize=make_localizer(source, np.random.default_rng(0), bias, landmarks))
    print(f"{name:35s}: missed the end point by {np.linalg.norm(trajectory[-1, :2] - TRIAL_PATH[-1]):.3f} m")
