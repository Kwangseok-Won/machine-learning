"""Probe for the chapter-7 page widget: which control cycles of b21_so101_faults.py fail with seed 7.

Runs the same loop as run() in b21_so101_faults.py (English version) and saves, as JSON, the failed cycle numbers,
the stop time for a 0.1 s watchdog and the true wrist_roll angle
of every cycle, so that the JavaScript model of the widget can be checked against a real run.
"""
import json
import sys

import numpy as np

import feetech as ft
import virtual_arm
from servo_bus import CommError
from trajectory import target_pose

PERIOD = 0.02
IDS = virtual_arm.IDS


def run(limit):
    clock, fake, bus = virtual_arm.make(seed=7)
    virtual_arm.calibrate(bus, fake)
    fake.loss_rate, fake.corrupt_rate, fake.outage = 0.03, 0.02, (2.0, 2.6)
    bus.sync_write(ft.GOAL_POSITION, bus.sync_read(ft.PRESENT_POSITION, IDS))
    for i in IDS:
        bus.write(i, ft.TORQUE_ENABLE, 1)
    last_ok, stopped_at, failed, truths = 0.0, None, [], []
    for k in range(round(6.5 / PERIOD)):
        t = k * PERIOD
        try:
            reading = bus.sync_read(ft.PRESENT_POSITION, IDS)
            last_ok = t
        except CommError:
            reading = None
            failed.append(k)
        if limit is not None and stopped_at is None and t - last_ok >= limit:
            stopped_at = t
        if stopped_at is None:
            bus.sync_write(ft.GOAL_POSITION, virtual_arm.angles_to_ticks(target_pose(t)))
        elif reading is not None:
            bus.sync_write(ft.GOAL_POSITION, reading)
        truths.append(virtual_arm.true_angles(fake))
        clock.advance(PERIOD)
    return failed, stopped_at, np.array(truths), dict(bus.stats)


result = {}
for limit in (None, 0.1):
    failed, stopped_at, truths, stats = run(limit)
    result[str(limit)] = {"failed": failed, "stopped_at": stopped_at, "stats": stats,
                          "wrist_roll": [round(float(x), 4) for x in truths[:, 4]],
                          "truths_last": [round(float(x), 4) for x in truths[-1]]}
json.dump(result, open(sys.argv[1], "w"), indent=1)
print("failed cycles:", result["None"]["failed"], "stats:", result["None"]["stats"], "stop at:", result["0.1"]["stopped_at"])
