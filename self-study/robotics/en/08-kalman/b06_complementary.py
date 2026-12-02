# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b06_complementary.py
import matplotlib.pyplot as plt
import numpy as np

from tilt_plate import DT, accel_pitch, add_sensor_errors, record, rms_deg

plt.rcParams["axes.unicode_minus"] = False


def complementary_filter(gyro: np.ndarray, accel_pitch_values: np.ndarray, alpha: float) -> np.ndarray:
    """Predict one step with the gyro, then pull (1 - alpha) of the way toward the accelerometer."""
    pitch = accel_pitch_values[0]                       # take the first value from the accelerometer
    result = []
    for w, a in zip(gyro, accel_pitch_values):
        pitch = alpha * (pitch + w * DT) + (1 - alpha) * a
        result.append(pitch)
    return np.array(result)


log = record()
gyro, accel = add_sensor_errors(log, np.random.default_rng(0))
truth, times = log["true_pitch"], log["time"]
estimates = {
    "gyro only": np.cumsum(gyro) * DT,
    "accelerometer only": accel_pitch(accel),
    "complementary (alpha 0.98)": complementary_filter(gyro, accel_pitch(accel), 0.98),
}
for label, estimate in estimates.items():
    print(f"{label:26s}: error RMS {rms_deg(estimate - truth):5.2f} deg, largest {np.rad2deg(np.abs(estimate - truth).max()):5.2f} deg")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), gridspec_kw={"width_ratios": [2, 1]})
for ax, (start, end) in zip(axes, [(0, 30), (11, 17)]):
    window = (times >= start) & (times <= end)
    ax.plot(times[window], np.rad2deg(truth[window]), color="black", lw=2, label="true value")
    for (label, estimate), color in zip(estimates.items(), ["tab:orange", "tab:blue", "tab:red"]):
        ax.plot(times[window], np.rad2deg(estimate[window]), color=color, lw=0.8 if label == "accelerometer only" else 1.4, label=label)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("pitch (deg)")
axes[0].legend(fontsize=8, loc="upper left")
axes[1].set_title("12-16 s: the plate shakes fast", fontsize=10)
fig.tight_layout()
fig.savefig("complementary.png", dpi=200)
print("Saved: complementary.png")
