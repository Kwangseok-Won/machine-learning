# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b10_sensor_average.py
import numpy as np

rng = np.random.default_rng(0)
TRUE_DISTANCE = 1.0     # m. The true distance to the wall
NOISE = 0.02            # noise of one reading of the distance sensor (standard deviation, m)

for count in [1, 4, 16, 64]:
    # Read 'count' times and average, do that 1000 times, and measure how much those averages jitter
    readings = TRUE_DISTANCE + rng.normal(0, NOISE, size=(1000, count))
    means = readings.mean(axis=1)
    print(f"Average of {count:2d}: jitter (standard deviation) {means.std():.4f} m")
