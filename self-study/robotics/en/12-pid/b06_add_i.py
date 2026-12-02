# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b06_add_i.py
import matplotlib.pyplot as plt
import numpy as np

from pendulum_scene import run
from pid import PID
from step_metrics import metrics_text, step_metrics

plt.rcParams["axes.unicode_minus"] = False

TARGET = np.deg2rad(60)
fig, ax = plt.subplots(figsize=(7, 3.4))
for ki in [0, 10, 30, 100]:
    log = run(PID(kp=30, ki=ki, kd=5.7, period=0.01), TARGET, duration=4.0)
    print(f"ki={ki:3d}: " + metrics_text(step_metrics(log["time"], log["angle"], 0.0, TARGET)))
    ax.plot(log["time"], np.rad2deg(log["angle"]), label=f"ki={ki}")
ax.axhline(60, color="gray", linestyle="--", linewidth=1)
ax.set_xlabel("time (s)")
ax.set_ylabel("angle (deg)")
ax.legend(fontsize=8, ncol=4, loc="lower right")
fig.tight_layout()
fig.savefig("add_i.png", dpi=200)
print("Saved: add_i.png")
