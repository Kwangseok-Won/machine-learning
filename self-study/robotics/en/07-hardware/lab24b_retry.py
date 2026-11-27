# English rewrite of the course repository file src/07-hardware/lab24b_retry.py (instructor lab file, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
"""Session 24 hands-on run 3: raise the loss rate to 0.20 (about 36 seconds)."""
import feetech as ft
from fake_servo import FakeBus, FakeServo, VirtualClock
from servo_bus import CommError, ServoBus

# A bad cable: 10% of the replies vanish and 5% have one bit broken
for retries in [0, 1, 2]:
    fake = FakeBus([FakeServo(1)], VirtualClock(), loss_rate=0.20, corrupt_rate=0.05, seed=1)
    bus = ServoBus(fake.port_name, baudrate=115_200, retries=retries)
    failures = 0
    for _ in range(1000):
        try:
            bus.read(1, ft.PRESENT_POSITION)
        except CommError:
            failures += 1
    print(f"Retries {retries}: of 1000 reads, {failures:3d} failed "
          f"(timeouts {bus.stats['timeout']}, checksum errors {bus.stats['checksum error']})")
