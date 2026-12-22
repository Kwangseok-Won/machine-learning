# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b21_watchdog.py (rewritten from the class version src/01-what-is-a-robot/b21_watchdog.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import numpy as np

from point_robot import move

GOAL = np.array([1.0, 0.0])
PERIOD, GAIN = 0.1, 1.5
WATCHDOG_LIMIT = 0.3                       # stop when this much time (s) passes without a new measurement
SENSOR_OUTAGE = (1.0, 2.5)                 # no sensor values arrive during this time (say a cable came loose)

for watchdog_on in [False, True]:
    position = np.array([0.0, 0.0])
    last_measurement, last_time = position.copy(), 0.0
    stop_count, farthest = 0, 0.0
    for step in range(50):
        t = step * PERIOD
        if not (SENSOR_OUTAGE[0] <= t < SENSOR_OUTAGE[1]):
            last_measurement, last_time = position.copy(), t          # a new measurement arrived
        if watchdog_on and t - last_time > WATCHDOG_LIMIT:
            velocity_command = np.zeros(2)                          # the measurement is too old: stop
            stop_count += 1
        else:
            velocity_command = GAIN * (GOAL - last_measurement)           # decide with the latest measurement it has
        position = move(position, velocity_command, PERIOD)
        farthest = max(farthest, position[0])
    print(f"Watchdog {'on' if watchdog_on else 'off'}: farthest x {farthest:.3f} m, "
          f"stopped for {stop_count} periods, last position x {position[0]:.3f} m")
