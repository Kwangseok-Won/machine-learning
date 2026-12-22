# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b13_period.py (rewritten from the class version src/01-what-is-a-robot/b13_period.py at commit 5a0a40f, which adds the command-line option --gain to the textbook file)
import argparse

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

GOAL = 1.0          # go to 1 m ahead on a straight line (1-D point robot)
parser = argparse.ArgumentParser(description="1-D proportional control model with no latency and no speed limit")
parser.add_argument("--gain", type=float, default=4.0, help="proportional gain (1/s)")
args = parser.parse_args()
if not np.isfinite(args.gain) or args.gain <= 0:
    parser.error("gain must be a positive finite number")
GAIN = args.gain
END_TIME = 4.0

fig, ax = plt.subplots(figsize=(7, 3.4))
for period in [0.02, 0.2, 0.4, 0.6]:
    x, history = 0.0, [0.0]
    for _ in range(round(END_TIME / period)):
        speed = GAIN * (GOAL - x)            # decide once per period
        x = x + speed * period               # go at the same speed until the next decision
        history.append(x)
    history = np.array(history)
    print(f"Period {period:.2f} s (corrects {GAIN * period:.2f} of the error each time): "
          f"max overshoot {max(history.max() - GOAL, 0):.3f} m, final error {abs(GOAL - history[-1]):.3f} m")
    ax.plot(np.arange(len(history)) * period, history, "o-", markersize=3, label=f"period {period} s")
ax.axhline(GOAL, color="gray", linestyle="--", linewidth=1)
ax.set_xlabel("time (s)")
ax.set_ylabel("position (m)")
ax.set_ylim(-1.5, 3.5)
ax.legend(fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig("control_period.png", dpi=200)
print("Saved: control_period.png")
