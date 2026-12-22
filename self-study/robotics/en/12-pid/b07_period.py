# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b07_period.py
import numpy as np

from pendulum_scene import run
from pid import PID
from step_metrics import metrics_text, step_metrics

TARGET = np.deg2rad(60)
J, kd = 0.2515, 5.7
for period in [0.002, 0.01, 0.02, 0.04, 0.06, 0.08]:
    log = run(PID(kp=30, ki=30, kd=kd, period=period), TARGET, duration=4.0, period=period)
    print(f"period {period:.3f} s ({1 / period:4.0f} Hz, kd*period/J = {kd * period / J:.2f}): "
          + metrics_text(step_metrics(log["time"], log["angle"], 0.0, TARGET)))
