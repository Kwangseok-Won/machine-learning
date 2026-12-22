# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b02_metrics.py
import matplotlib.pyplot as plt
import numpy as np

from pendulum_scene import run
from pid import PID
from step_metrics import metrics_text, step_metrics

plt.rcParams["axes.unicode_minus"] = False

TARGET = np.deg2rad(60)
log = run(PID(kp=30, ki=30, kd=3, period=0.01), TARGET, duration=2.0)
metrics = step_metrics(log["time"], log["angle"], 0.0, TARGET)
print(metrics_text(metrics))

times, angle_deg = log["time"], np.rad2deg(log["angle"])
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.plot(times, angle_deg, color="tab:blue", label="pendulum angle")
ax.axhline(60, color="gray", linestyle="--", linewidth=1, label="target 60 deg")
ax.axhspan(60 * 0.98, 60 * 1.02, color="tab:green", alpha=0.15, label="±2% band")
for ratio in [0.1, 0.9]:
    t = times[np.argmax(angle_deg >= 60 * ratio)]
    ax.plot(t, 60 * ratio, "ko", markersize=4)
    ax.annotate(f"{ratio:.0%}", (t, 60 * ratio), xytext=(6, -10), textcoords="offset points", fontsize=8)
peak = np.argmax(angle_deg)
ax.annotate(f"overshoot {metrics['overshoot']:.1f}%", (times[peak], angle_deg[peak]), xytext=(20, 0),
            textcoords="offset points", fontsize=9, arrowprops={"arrowstyle": "->"})
ax.axvline(metrics["settle"], color="tab:green", linestyle=":", label=f"settling {metrics['settle']:.2f} s")
ax.set_xlabel("time (s)")
ax.set_ylabel("angle (deg)")
ax.legend(fontsize=8, loc="lower right")
fig.tight_layout()
fig.savefig("step_metrics.png", dpi=200)
print("Saved: step_metrics.png")
