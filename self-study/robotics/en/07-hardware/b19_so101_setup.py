# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/b19_so101_setup.py
import feetech as ft
import virtual_arm

clock, fake, bus = virtual_arm.make()

# 1) Find the IDs: ping IDs 1 to 12 and see which servos answer
found = [i for i in range(1, 13) if bus.ping(i)]
print("IDs that answered:", found)
print("Model numbers:", {i: bus.read(i, ft.MODEL_NUMBER) for i in found})

# 2) Calibrate, then read back the values written in the servos to check them
virtual_arm.calibrate(bus, fake)
print(f"{'joint':14s} ID   offset   min   max now(deg)")
now_deg = virtual_arm.ticks_to_angles(bus.sync_read(ft.PRESENT_POSITION, virtual_arm.IDS))
for j, (name, i) in enumerate(zip(virtual_arm.JOINT_NAMES, virtual_arm.IDS)):
    offset, lo, hi = (bus.read(i, r) for r in (ft.HOMING_OFFSET, ft.MIN_POSITION_LIMIT, ft.MAX_POSITION_LIMIT))
    print(f"{name:14s} {i:2d} {offset:8d} {lo:5d} {hi:5d} {now_deg[j]:8.1f}")
