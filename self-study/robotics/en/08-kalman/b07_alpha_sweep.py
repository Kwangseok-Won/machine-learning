# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b07_alpha_sweep.py
import numpy as np

from tilt_plate import DT, accel_pitch, add_sensor_errors, record, rms_deg

log = record()
gyro, accel = add_sensor_errors(log, np.random.default_rng(0))
accel_pitch_values = accel_pitch(accel)
truth = log["true_pitch"]

print(" alpha |  tau (s) |  error RMS | shaking RMS")
for alpha in [0.5, 0.9, 0.98, 0.995, 0.999]:
    pitch, result = accel_pitch_values[0], []
    for w, a in zip(gyro, accel_pitch_values):
        pitch = alpha * (pitch + w * DT) + (1 - alpha) * a
        result.append(pitch)
    error = np.array(result) - truth
    shaking = (log["time"] >= 12) & (log["time"] < 16)
    time_constant = alpha * DT / (1 - alpha)
    print(f" {alpha:.3f} | {time_constant:6.2f} s | {rms_deg(error):6.2f} deg | {rms_deg(error[shaking]):6.2f} deg")
