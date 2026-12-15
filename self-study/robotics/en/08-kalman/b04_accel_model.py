# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b04_accel_model.py
import numpy as np

g = 9.81


def h(pitch: float) -> np.ndarray:
    """Measurement model: the [x, z] (m/s²) that an accelerometer reads while it is still."""
    return np.array([-g * np.sin(pitch), g * np.cos(pitch)])


rng = np.random.default_rng(0)
true_pitch = np.deg2rad(20.0)
accel_noise = 0.5                                       # m/s²
measured = h(true_pitch) + rng.normal(0, accel_noise, (10000, 2))    # z = h(x) + noise
read_pitch = np.arctan2(-measured[:, 0], measured[:, 1])

print("h(20 deg) =", np.round(h(true_pitch), 3))
print(f"Pitch read: mean {np.rad2deg(read_pitch.mean()):.2f} deg, std {np.rad2deg(read_pitch.std()):.2f} deg")
print(f"Rough estimate noise/g = {np.rad2deg(accel_noise / g):.2f} deg")
