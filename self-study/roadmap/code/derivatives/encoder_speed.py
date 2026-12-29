"""Speed from an encoder with 4096 steps per turn, on a joint that turns at exactly 10 deg/s."""
import numpy as np

STEP = 360 / 4096  # degrees per encoder step
TRUE_SPEED = 10.0  # deg/s


def read_encoder(times: np.ndarray) -> np.ndarray:
    """Angle that the encoder reports: only full steps count."""
    return np.floor((TRUE_SPEED * times + 0.04) / STEP) * STEP


for rate in (10, 100, 1000):
    angle = read_encoder(np.arange(0, 2, 1 / rate))
    speed = np.diff(angle) * rate
    print(f"{rate:4d} Hz: {speed.min():4.1f} to {speed.max():4.1f} deg/s, one step is {STEP * rate:.1f} deg/s")

angle = read_encoder(np.arange(0, 2, 1 / 1000))
speed = np.diff(angle) * 1000
mean20 = np.convolve(speed, np.ones(20) / 20, mode="valid")
over20 = (angle[20:] - angle[:-20]) / 0.020
print(f"1000 Hz, mean of 20 speeds: between {mean20.min():.1f} and {mean20.max():.1f} deg/s")
print(f"same as one difference over 20 ms: {np.allclose(mean20, over20)}")
