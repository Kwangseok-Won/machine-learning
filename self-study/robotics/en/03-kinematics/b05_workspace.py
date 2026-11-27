# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b05_workspace.py
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

UPPER_ARM, FOREARM = 0.4, 0.3


def arm_points(shoulder: np.ndarray, elbow: np.ndarray) -> np.ndarray:
    """Three points (base, elbow, tip). Pass arrays of angles to compute them all at once."""
    elbow_position = UPPER_ARM * np.stack([np.cos(shoulder), np.sin(shoulder)])
    tip_position = elbow_position + FOREARM * np.stack([np.cos(shoulder + elbow), np.sin(shoulder + elbow)])
    return np.stack([np.zeros_like(tip_position), elbow_position, tip_position])


rng = np.random.default_rng(0)
samples = rng.uniform(-np.pi, np.pi, size=(2, 20000))      # angles drawn evenly in joint space
tips = arm_points(samples[0], samples[1])[2]
distance = np.linalg.norm(tips, axis=0)
print(f"no limits: tip distance {distance.min():.3f} ~ {distance.max():.3f}m")

# Joint limits: shoulder 0 to 180 deg, elbow -150 to 150 deg
limited = (samples[0] >= 0) & (np.abs(samples[1]) <= np.deg2rad(150))
print(f"within joint limits: {limited.sum()} samples, tip distance {distance[limited].min():.3f} ~ {distance[limited].max():.3f}m")

fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4.2))
for shoulder_deg, elbow_deg in [(20, 30), (60, -70), (120, 90), (160, 0)]:
    points = arm_points(np.deg2rad(shoulder_deg), np.deg2rad(elbow_deg))
    left.plot(points[:, 0], points[:, 1], "o-", linewidth=3, label=f"({shoulder_deg} deg, {elbow_deg} deg)")
left.set_title("Arm shape for joint angles (shoulder, elbow)")
left.legend(fontsize=8, loc="lower left")
right.scatter(*tips, s=1, color="lightgray", label="no limits")
right.scatter(*tips[:, limited], s=1, color="tab:blue", label="within joint limits")
for radius in [UPPER_ARM - FOREARM, UPPER_ARM + FOREARM]:
    right.add_patch(plt.Circle((0, 0), radius, fill=False, color="k", linestyle="--"))
right.set_title("Where the tip can reach (workspace)")
right.legend(fontsize=8, loc="lower left", markerscale=6)
for ax in (left, right):
    ax.plot(0, 0, "ks")
    ax.set_xlim(-0.8, 0.8)
    ax.set_ylim(-0.8, 0.8)
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
fig.tight_layout()
fig.savefig("workspace2.png", dpi=200)
print("saved: workspace2.png")
