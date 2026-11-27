# English rewrite of the course repository file src/07-hardware/개정/b20_so101_move.py (instructor revision, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
# The revision picks the Korean font by operating system and adds the folder above to sys.path. This figure has no Korean text, so the font lines are dropped; the rest is the same as ../b20_so101_move.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # lets the revised folder find the modules of 07-hardware (feetech and the others)
import matplotlib.pyplot as plt
import numpy as np

import feetech as ft
import virtual_arm
from trajectory import target_pose

plt.rcParams["axes.unicode_minus"] = False

clock, fake, bus = virtual_arm.make()
virtual_arm.calibrate(bus, fake)
IDS = virtual_arm.IDS
bus.sync_write(ft.GOAL_POSITION, bus.sync_read(ft.PRESENT_POSITION, IDS))   # before the torque goes on, goal = present position
for i in IDS:
    bus.write(i, ft.TORQUE_ENABLE, 1)

PERIOD = 0.02
times, targets, readings, truths = [], [], [], []
for k in range(round(6.5 / PERIOD)):
    t = k * PERIOD
    reading = virtual_arm.ticks_to_angles(bus.sync_read(ft.PRESENT_POSITION, IDS))
    target = target_pose(t)
    bus.sync_write(ft.GOAL_POSITION, virtual_arm.angles_to_ticks(target))
    times.append(t), targets.append(target), readings.append(reading), truths.append(virtual_arm.true_angles(fake))
    clock.advance(PERIOD)

times, targets, readings, truths = map(np.array, (times, targets, readings, truths))
print(f"Ran {len(times)} cycles without a failure. Stats: {bus.stats}")
print(f"Largest difference between the angles read and the true angles: {np.abs(readings - truths).max():.3f} deg")
tracking_error = np.abs(readings[1:] - targets[:-1]).max(axis=0)
for name, error in zip(virtual_arm.JOINT_NAMES, tracking_error):
    print(f"  {name:14s} largest difference from the target of one cycle before {error:5.1f} deg")
print("Last pose (deg):", np.round(readings[-1], 1) + 0.0)

fig, axes = plt.subplots(2, 3, figsize=(10, 5), sharex=True)
for j, ax in enumerate(axes.flat):
    ax.plot(times, targets[:, j], color="gray", linestyle="--", label="target")
    ax.plot(times, readings[:, j], color="tab:blue", label="angle read")
    ax.set_title(f"ID {virtual_arm.IDS[j]} {virtual_arm.JOINT_NAMES[j]}", fontsize=10)
for ax in axes[1]:
    ax.set_xlabel("time (s)")
for ax in axes[:, 0]:
    ax.set_ylabel("angle (°)")
axes[0, 0].legend(fontsize=8)
fig.tight_layout()
fig.savefig("so101_wave.png", dpi=200)
print("Saved: so101_wave.png")
