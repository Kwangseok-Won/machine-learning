# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b01_two_sensors.py
import numpy as np

from tilt_plate import DT, accel_pitch, add_sensor_errors, record

log = record()
gyro, accel = add_sensor_errors(log, np.random.default_rng(0))

gyro_pitch = np.cumsum(gyro) * DT          # chapter 2 way: pile up the angular rate (in 1D a sum is enough)
accel_pitch_values = accel_pitch(accel)              # chapter 7 way: read the direction of gravity
truth = log["true_pitch"]

print("  time | true pitch |  summed gyro | accelerometer")
for seconds in [1, 5, 13, 20, 30]:
    i = round(seconds / DT) - 1
    print(f"{seconds:4d} s | {np.rad2deg(truth[i]):6.1f} deg | {np.rad2deg(gyro_pitch[i]):8.1f} deg | {np.rad2deg(accel_pitch_values[i]):6.1f} deg")
