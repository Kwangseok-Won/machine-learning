# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b19_practice.py
import matplotlib.pyplot as plt
import numpy as np

from practical_pid import PracticalPID
from vertical_arm import TORQUE_LIMIT, run

plt.rcParams["axes.unicode_minus"] = False

TARGETS = np.deg2rad([[-30, 60], [20, 40], [45, -45], [-60, 30]])    # (shoulder, elbow)
DWELL, PERIOD = 2.0, 0.01


def target(t: float) -> np.ndarray:
    return TARGETS[min(int(t // DWELL), len(TARGETS) - 1)]


def make_controllers(ki_scale: float, kd_scale: float, zone: float = np.inf) -> list[PracticalPID]:
    """PIDs for the shoulder (kp 40) and the elbow (kp 15). The scales switch I and D on and off."""
    return [PracticalPID(40, 40 * ki_scale, 4 * kd_scale, PERIOD, output_limit=TORQUE_LIMIT[0], integral_zone=zone),
            PracticalPID(15, 15 * ki_scale, 1 * kd_scale, PERIOD, output_limit=TORQUE_LIMIT[1], integral_zone=zone)]


def score(log: dict) -> tuple[float, float, float]:
    """Per target: the time when both joints came within ±2 deg and stayed there, and the error when the dwell ends."""
    error_deg = np.rad2deg(np.abs(log["target"] - log["angle"]))
    n = round(DWELL / PERIOD)
    arrivals, end_errors = [], []
    for segment in range(len(TARGETS)):
        chunk = error_deg[segment * n:(segment + 1) * n]
        outside = chunk.max(axis=1) > 2.0
        arrivals.append(np.nan if outside[-1] else (np.flatnonzero(outside)[-1] + 1) * PERIOD if outside.any() else 0.0)
        end_errors.append(chunk[-1])
    end = np.mean(end_errors, axis=0)
    return np.nanmean(arrivals) if not np.isnan(arrivals).all() else np.nan, int(np.isnan(arrivals).sum()), end


cases = {"P only": (dict(ki_scale=0, kd_scale=0), False),
         "PID": (dict(ki_scale=1, kd_scale=1), False),
         "PID + gravity comp": (dict(ki_scale=1, kd_scale=1), True),
         "PID + gravity comp + integral separation": (dict(ki_scale=1, kd_scale=1, zone=np.deg2rad(5)), True)}
fig, axes = plt.subplots(2, 1, figsize=(8, 5), sharex=True)
print("controller                               | payload | mean arrival | missed | end error (shoulder, elbow)")
for name, (settings, comp) in cases.items():
    for payload in [0.0, 0.5]:
        log = run(make_controllers(**settings), target, duration=DWELL * len(TARGETS), gravity_comp=comp, payload=payload)
        mean_arrival, missed, end = score(log)
        arrival_text = "  -   " if np.isnan(mean_arrival) else f"{mean_arrival:.2f} s"
        print(f"{name:40s} | {payload:.1f} kg  | {arrival_text:>12s} | {missed}/4    | {end[0]:5.2f} deg, {end[1]:5.2f} deg")
        if payload == 0.0:
            for j in range(2):
                axes[j].plot(log["time"], np.rad2deg(log["angle"][:, j]), linewidth=1.2, label=name)
for j, joint in enumerate(["shoulder", "elbow"]):
    axes[j].plot(log["time"], np.rad2deg(log["target"][:, j]), color="black", linestyle="--",
                 linewidth=1, label="target")
    axes[j].set_ylabel(f"{joint} angle (deg)")
axes[0].set_ylim(-150, 70)
axes[0].legend(fontsize=7, ncol=3, loc="lower left")
axes[1].set_xlabel("time (s)")
fig.tight_layout()
fig.savefig("arm_pid_compare.png", dpi=200)
print("Saved: arm_pid_compare.png")
