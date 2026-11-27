# English rewrite of the course repository file src/07-hardware/개정/b05_pwm_plot.py (instructor revision, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
# The revision only picks the Korean font by operating system. This figure has no Korean text, so the font lines are dropped and the code is the same as ../b05_pwm_plot.py.
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

time_ms = np.arange(0, 60, 0.01)                   # for 60ms
fig, axes = plt.subplots(3, 1, figsize=(7, 4.2), sharex=True)
for ax, (angle, width) in zip(axes, [(0, 1.0), (90, 1.5), (180, 2.0)]):
    signal = (time_ms % 20.0) < width              # every 20ms it is on only for 'width'
    ax.plot(time_ms, signal * 5.0, color="tab:blue")
    ax.set_ylim(-0.8, 6.2)
    ax.set_yticks([0, 5])
    ax.set_ylabel("V")
    ax.text(23.0, 3.2, f"width {width}ms → {angle}°", fontsize=9)
axes[-1].set_xlabel("time (ms)")
fig.tight_layout()
fig.savefig("pwm_servo.png", dpi=200)
print("Saved: pwm_servo.png")
