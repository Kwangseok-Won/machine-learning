# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/%EB%8F%99%EC%A0%81%EC%B0%BD.py
"""Chapter 14: the dynamic window approach (DWA). Roll out the (v, ω) the robot can reach right now for a short time and pick the best."""
import numpy as np

V_MAX, V_MIN = 0.5, 0.0            # m/s. reversing only in recovery behaviors
OMEGA_MAX = 1.5                    # rad/s
V_ACCEL, OMEGA_ACCEL = 1.0, 3.0    # m/s², rad/s²
PERIOD = 0.1                       # s. control period
HORIZON, ROLLOUT_DT = 1.5, 0.1     # s
BODY_RADIUS = 0.2                  # m. body 0.18 m plus a margin of 0.02 m
WEIGHTS = {"goal": 1.0, "clearance": 0.6, "speed": 0.4}


def rollout_candidates(pose, vs: np.ndarray, omegas: np.ndarray) -> np.ndarray:
    """Trajectory of each candidate rolled out over HORIZON seconds. Shape (candidates, steps, 3)."""
    n_steps = round(HORIZON / ROLLOUT_DT)
    trajectories = np.zeros((len(vs), n_steps, 3))
    x, y, theta = (np.full(len(vs), value, dtype=float) for value in pose)
    for k in range(n_steps):
        theta = theta + omegas * ROLLOUT_DT
        x = x + vs * np.cos(theta) * ROLLOUT_DT
        y = y + vs * np.sin(theta) * ROLLOUT_DT
        trajectories[:, k] = np.column_stack([x, y, theta])
    return trajectories


def dwa(pose, current_v: float, current_omega: float, goal_point, obstacle_points: np.ndarray) -> dict:
    """Return the (v, ω) with the highest score and, for plotting, all the candidates."""
    v_range = np.linspace(max(V_MIN, current_v - V_ACCEL * PERIOD), min(V_MAX, current_v + V_ACCEL * PERIOD), 7)
    omega_range = np.linspace(max(-OMEGA_MAX, current_omega - OMEGA_ACCEL * PERIOD), min(OMEGA_MAX, current_omega + OMEGA_ACCEL * PERIOD), 15)
    vs, omegas = (a.ravel() for a in np.meshgrid(v_range, omega_range))
    trajectories = rollout_candidates(pose, vs, omegas)
    nearby = obstacle_points[np.linalg.norm(obstacle_points - pose[:2], axis=1) < 3.0] if len(obstacle_points) else obstacle_points
    if len(nearby):
        gaps = np.linalg.norm(trajectories[:, :, None, :2] - nearby[None, None], axis=3)
        clearance = gaps.min(axis=(1, 2)) - BODY_RADIUS
    else:
        clearance = np.full(len(vs), 3.0)
    # Discard candidates that hit an obstacle or pass it closer than v²/(2 x deceleration) (the faster, the wider the berth)
    feasible = (clearance > 0) & (vs <= np.sqrt(2 * V_ACCEL * np.maximum(clearance, 0)))
    end_dist = np.linalg.norm(trajectories[:, -1, :2] - goal_point, axis=1)
    scores = -WEIGHTS["goal"] * end_dist + WEIGHTS["clearance"] * np.minimum(clearance, 0.5) + WEIGHTS["speed"] * vs
    scores[~feasible] = -np.inf
    best = int(np.argmax(scores))
    return {"v": float(vs[best]) if feasible.any() else 0.0, "omega": float(omegas[best]) if feasible.any() else 0.0,
            "blocked": not feasible.any(), "trajectories": trajectories, "feasible": feasible, "best": best}
