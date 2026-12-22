# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b14_delay.py
import numpy as np

GOAL, GAIN, PERIOD = 1.0, 4.0, 0.02      # the 0.02 s period that was the gentlest in the previous experiment
for delay in [0.0, 0.1, 0.2, 0.3, 0.4]:
    delay_ticks = round(delay / PERIOD)          # how many ticks late the measurement arrives
    x, history = 0.0, [0.0]
    for _ in range(round(6.0 / PERIOD)):         # for 6 s
        measured_x = history[max(len(history) - 1 - delay_ticks, 0)]   # it receives now the position from that much earlier
        x = x + GAIN * (GOAL - measured_x) * PERIOD
        history.append(x)
    history = np.array(history)
    print(f"Measurement {delay:.1f} s late: max overshoot {max(history.max() - GOAL, 0):.3f} m, "
          f"swing width over the last 1 s {np.ptp(history[-50:]):.3f} m")
