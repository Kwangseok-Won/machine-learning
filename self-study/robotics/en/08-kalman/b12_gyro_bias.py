# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b12_gyro_bias.py
import matplotlib.pyplot as plt
import numpy as np

from kalman_tools import predict, update
from tilt_plate import DT, accel_pitch, add_sensor_errors, record, rms_deg

plt.rcParams["axes.unicode_minus"] = False

log = record()
gyro, accel = add_sensor_errors(log, np.random.default_rng(0))
accel_pitch_values = accel_pitch(accel)
truth, times = log["true_pitch"], log["time"]

# State x = [pitch, gyro bias]. Input u = the gyro value. pitch += (gyro - bias) * DT
F = np.array([[1.0, -DT], [0.0, 1.0]])
B = np.array([[DT], [0.0]])
Q = np.diag([(0.01 * DT) ** 2, (0.0002) ** 2])    # how much the gyro noise piles up, how slowly the bias changes
H = np.array([[1.0, 0.0]])                            # the accelerometer measures the pitch only
R = np.array([[(0.5 / 9.81) ** 2]])                   # section 8.1: accelerometer noise 0.5 m/s² is about pitch noise 0.05 rad

x, P = np.array([accel_pitch_values[0], 0.0]), np.diag([0.1**2, 0.05**2])
estimates, bias_std = [], []
for w, a in zip(gyro, accel_pitch_values):
    x, P = predict(x, P, F, Q, B, np.array([w]))
    K = P @ H.T / (H @ P @ H.T + R)
    x, P, _, _ = update(x, P, np.array([a]), H, R)
    estimates.append(x)
    bias_std.append(np.sqrt(P[1, 1]))
estimates = np.array(estimates)

# For comparison: the complementary filter of section 8.2 (alpha 0.98)
pitch, comp = accel_pitch_values[0], []
for w, a in zip(gyro, accel_pitch_values):
    pitch = 0.98 * (pitch + w * DT) + 0.02 * a
    comp.append(pitch)
comp = np.array(comp)

late = times >= 5                                       # leave out the first 5 seconds
for label, values in [("complementary filter", comp), ("Kalman (with bias)", estimates[:, 0])]:
    error = values - truth
    print(f"{label:20s}: error RMS {rms_deg(error[late]):.2f} deg, mean error {np.rad2deg(error[late].mean()):+.2f} deg")
print(f"Estimated bias: {estimates[-1, 1]:.4f} rad/s (true value 0.0200), std {bias_std[-1]:.4f}")
print(f"Kalman gain at the end: pitch {K[0, 0]:.4f}, bias {K[1, 0]:.4f}")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
axes[0].plot(times, np.rad2deg(comp - truth), color="tab:blue", lw=0.8, label="complementary filter")
axes[0].plot(times, np.rad2deg(estimates[:, 0] - truth), color="tab:red", lw=0.8, label="Kalman (with bias)")
axes[0].set_ylim(-5, 5)
axes[0].set_ylabel("pitch error (deg)")
axes[1].plot(times, estimates[:, 1], color="tab:red", label="estimated bias")
axes[1].fill_between(times, estimates[:, 1] - 2 * np.array(bias_std), estimates[:, 1] + 2 * np.array(bias_std),
                     color="tab:red", alpha=0.15, label="±2σ")
axes[1].axhline(0.02, color="black", ls="--", label="true bias 0.02")
axes[1].set_ylabel("gyro bias (rad/s)")
for ax in axes:
    ax.set_xlabel("time (s)")
    ax.legend(fontsize=8, loc="lower right")
fig.tight_layout()
fig.savefig("gyro_bias_kf.png", dpi=200)
print("Saved: gyro_bias_kf.png")
