# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b04_p_only.py
import matplotlib.pyplot as plt
import numpy as np

from pendulum_scene import run
from pid import PID

plt.rcParams["axes.unicode_minus"] = False

TARGET = np.deg2rad(60)
fig, ax = plt.subplots(figsize=(7, 3.4))
for kp in [5, 15, 30]:
    log = run(PID(kp, 0, 0, period=0.01), TARGET, duration=4.0)
    angle_deg = np.rad2deg(log["angle"])
    first, last = angle_deg[:100], angle_deg[-100:]           # the first second and the last second
    print(f"kp={kp:2d}: first 1 s {first.min() + 0.0:5.1f} to {first.max():5.1f} deg, last 1 s {last.min():5.1f} to {last.max():5.1f} deg,"
          f" center of the swing {(last.min() + last.max()) / 2:4.1f} deg")
    ax.plot(log["time"], angle_deg, label=f"kp={kp}")
ax.axhline(60, color="gray", linestyle="--", linewidth=1)
ax.set_xlabel("time (s)")
ax.set_ylabel("angle (deg)")
ax.set_ylim(-100, 240)
ax.legend(fontsize=8, ncol=3, loc="upper left")
fig.tight_layout()
fig.savefig("p_only.png", dpi=200)
print("Saved: p_only.png")
