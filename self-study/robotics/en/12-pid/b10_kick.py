# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b10_kick.py
import matplotlib.pyplot as plt
import numpy as np

from pendulum_scene import run
from practical_pid import PracticalPID

plt.rcParams["axes.unicode_minus"] = False


def target(t: float) -> float:
    """Stay at 30 deg, then switch to 60 deg at 1.5 s."""
    return np.deg2rad(30 if t < 1.5 else 60)


fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 4.6), sharex=True)
for derivative_on, name in [("error", "derivative of the error"), ("measurement", "derivative of the measurement")]:
    log = run(PracticalPID(30, 30, 5.7, period=0.01, derivative_on=derivative_on), target, duration=2.5)
    after_change = log["time"] >= 1.5
    print(f"{name}: requested torque at the moment the target changed {log['request'][after_change][0]:6.1f} N·m, "
          f"largest torque the motor actually produced {log['torque'][after_change].max():4.1f} N·m")
    top.plot(log["time"], np.rad2deg(log["angle"]), label=name)
    bottom.plot(log["time"], log["request"], label=name)
top.plot(log["time"], np.rad2deg(log["target"]), color="gray", linestyle="--", linewidth=1, label="target")
top.set_ylim(25, 68)
top.set_ylabel("angle (deg)")
top.legend(fontsize=8, loc="lower right")
bottom.set_ylabel("requested torque (N·m)")
bottom.set_xlabel("time (s)")
bottom.set_xlim(1.3, 2.5)
fig.tight_layout()
fig.savefig("derivative_kick.png", dpi=200)
print("Saved: derivative_kick.png")
