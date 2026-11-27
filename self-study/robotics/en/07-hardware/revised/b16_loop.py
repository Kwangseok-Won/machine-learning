# English rewrite of the course repository file src/07-hardware/개정/b16_loop.py (instructor revision, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
# The revision picks the Korean font by operating system and adds the folder above to sys.path. This figure has no Korean text, so the font lines are dropped; the rest is the same as ../b16_loop.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # lets the revised folder find the modules of 07-hardware (feetech and the others)
import matplotlib.pyplot as plt
import numpy as np

import feetech as ft
from fake_servo import FakeBus, FakeServo, VirtualClock
from servo_bus import ServoBus

plt.rcParams["axes.unicode_minus"] = False

TICKS_PER_DEG = 4096 / 360
PERIOD = 0.02                                     # 50Hz
LIMIT_TICKS = round(5 * TICKS_PER_DEG)            # in one step, lead the present position by 5 degrees at most

clock = VirtualClock()
fake = FakeBus([FakeServo(i, actual_position=2047) for i in (1, 2, 3)], clock)
bus = ServoBus(fake.port_name, baudrate=115_200)
for i in (1, 2, 3):
    bus.write(i, ft.TORQUE_ENABLE, 1)

history = []
for k in range(100):                              # 2 seconds
    t = k * PERIOD
    present = bus.sync_read(ft.PRESENT_POSITION, [1, 2, 3])  # 1) read
    desired_12 = 2047 + round(90 * TICKS_PER_DEG) * (t >= 0.1)          # to 90 degrees in one jump at 0.1 s
    limited = present[2] + np.clip(desired_12 - present[2], -LIMIT_TICKS, LIMIT_TICKS)
    desired_3 = 2047 + round(30 * TICKS_PER_DEG * np.sin(2 * np.pi * 1.0 * t))  # +-30 degrees at 1Hz
    bus.sync_write(ft.GOAL_POSITION, {1: desired_12, 2: int(limited), 3: desired_3})   # 2) send
    history.append([t, desired_12, present[1], present[2], desired_3, present[3]])
    clock.advance(PERIOD)                         # 3) wait for the next beat

history = np.array(history, dtype=float)
history[:, 1:] = (history[:, 1:] - 2047) / TICKS_PER_DEG        # ticks -> degrees
times = history[:, 0]
for label, col in [("all at once", 2), ("5 deg limit", 3)]:
    arrival = times[np.argmax(history[:, col] >= 89)]
    peak_speed = np.max(np.diff(history[:, col])) / PERIOD
    print(f"{label}: reaches 89 deg {arrival - 0.1:.2f} s later, fastest {peak_speed:.0f} deg per second")
# Fitting the readings of the last second to A sin(omega t - phi) gives the lag phi/omega and the amplitude A
omega = 2 * np.pi * 1.0
late = times >= 1.0
a_sin, a_cos = np.linalg.lstsq(np.c_[np.sin(omega * times[late]), np.cos(omega * times[late])], history[late, 5], rcond=None)[0]
print(f"1Hz sine: amplitude {np.hypot(a_sin, a_cos):.1f} deg (target 30 deg), {np.arctan2(-a_cos, a_sin) / omega * 1000:.0f}ms behind the target")

fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
axes[0].step(times, history[:, 1], where="post", color="gray", linestyle="--", label="desired angle")
axes[0].plot(times, history[:, 2], ".-", markersize=3, label="sent all at once")
axes[0].plot(times, history[:, 3], ".-", markersize=3, label="limited to 5° per step")
axes[1].plot(times, history[:, 4], color="gray", linestyle="--", label="target")
axes[1].plot(times, history[:, 5], ".-", markersize=3, label="position read")
for ax, title in zip(axes, ["90° step", "1Hz sine"]):
    ax.set_title(title)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("angle (°)")
    ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("servo_loop.png", dpi=200)
print("Saved: servo_loop.png")
