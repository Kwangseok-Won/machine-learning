# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b11_noise_filter.py
import numpy as np

from pendulum_scene import run
from practical_pid import PracticalPID
from step_metrics import metrics_text, step_metrics

TARGET = np.deg2rad(60)
noise = np.deg2rad(0.5)                      # noise of the angle sensor (standard deviation 0.5 deg)
period = 0.01
print(" alpha | time constant | torque jitter | angle jitter | step response")
for alpha in [1.0, 0.5, 0.2, 0.1, 0.05]:
    log = run(PracticalPID(30, 30, 5.7, period, filter_alpha=alpha), TARGET, duration=4.0, noise=noise)
    late = log["time"] >= 2.0                  # jitter (standard deviation) over the 2 s after it has settled
    time_constant = (1 - alpha) * period / alpha
    print(f"  {alpha:4.2f} |      {time_constant * 1000:5.0f} ms |     {log['request'][late].std():5.2f} N·m |   "
          f"{np.rad2deg(log['angle'][late].std()):6.3f} deg | "
          + metrics_text(step_metrics(log["time"], log["angle"], 0.0, TARGET)))
