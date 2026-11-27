# English rewrite of the course repository file src/07-hardware/개정/b21_so101_faults.py (instructor revision, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
# The revision picks the Korean font by operating system and adds the folder above to sys.path. This figure has no Korean text, so the font lines are dropped; the rest is the same as ../b21_so101_faults.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # lets the revised folder find the modules of 07-hardware (feetech and the others)
import matplotlib.pyplot as plt
import numpy as np

import feetech as ft
import virtual_arm
from servo_bus import CommError
from trajectory import target_pose

plt.rcParams["axes.unicode_minus"] = False

PERIOD, WATCHDOG_LIMIT = 0.02, 0.1         # stop when 0.1 s pass without a new measurement
IDS = virtual_arm.IDS


def run(watchdog: bool) -> tuple[np.ndarray, np.ndarray, float | None]:
    clock, fake, bus = virtual_arm.make(seed=7)
    virtual_arm.calibrate(bus, fake)
    # After calibration the cable goes bad: 3% of the replies lost, 2% corrupted, and from 2.0 to 2.6 s the cable is out
    fake.loss_rate, fake.corrupt_rate, fake.outage = 0.03, 0.02, (2.0, 2.6)
    bus.sync_write(ft.GOAL_POSITION, bus.sync_read(ft.PRESENT_POSITION, IDS))
    for i in IDS:
        bus.write(i, ft.TORQUE_ENABLE, 1)
    last_ok, stopped_at, failed_cycles, truths = 0.0, None, 0, []
    for k in range(round(6.5 / PERIOD)):
        t = k * PERIOD
        try:
            reading = bus.sync_read(ft.PRESENT_POSITION, IDS)
            last_ok = t
        except CommError:
            reading = None
            failed_cycles += 1
        if watchdog and stopped_at is None and t - last_ok >= WATCHDOG_LIMIT:
            stopped_at = t                           # the measurement is too old: stop sending new targets
            print(f"  [!] {t:.2f} s: last measurement at {last_ok:.2f} s, limit of {WATCHDOG_LIMIT} s reached, stopped")
        if stopped_at is None:
            bus.sync_write(ft.GOAL_POSITION, virtual_arm.angles_to_ticks(target_pose(t)))
        elif reading is not None:
            bus.sync_write(ft.GOAL_POSITION, reading)       # when the link is back after the stop, hold where it is now
        truths.append(virtual_arm.true_angles(fake))
        clock.advance(PERIOD)
    print(f"  Failed cycles {failed_cycles}, stats {bus.stats}")
    truths = np.array(truths)
    speed = np.abs(np.diff(truths, axis=0)).max(axis=1) / PERIOD   # the speed of the fastest joint in each cycle
    return truths, speed, stopped_at


times = np.arange(round(6.5 / PERIOD)) * PERIOD
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
for watchdog in [False, True]:
    print(f"Watchdog {'on' if watchdog else 'off'}")
    truths, speed, stopped_at = run(watchdog)
    print(f"  Fastest joint speed: before the cut {speed[times[1:] < 2.0].max():.0f} deg per second, "
          f"after the link came back {speed[times[1:] > 2.6].max():.0f} deg per second")
    print(f"  Last wrist_roll {round(truths[-1, 4], 1) + 0.0} deg")
    label = "watchdog on" if watchdog else "watchdog off"
    axes[0].plot(times, truths[:, 4], label=label)
    axes[1].plot(times[1:], speed, label=label)
axes[0].plot(times, [target_pose(t)[4] for t in times], color="gray", linestyle="--", label="trajectory")
axes[0].set_ylabel("wrist_roll angle (°)")
axes[1].set_ylabel("fastest joint speed (°/s)")
for ax in axes:
    ax.axvspan(2.0, 2.6, color="tab:red", alpha=0.15)
    ax.set_xlabel("time (s)")
    ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("so101_watchdog.png", dpi=200)
print("Saved: so101_watchdog.png")
