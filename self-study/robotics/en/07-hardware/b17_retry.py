# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/b17_retry.py
import feetech as ft
from fake_servo import FakeBus, FakeServo, VirtualClock
from servo_bus import CommError, ServoBus

# A bad cable: 10% of the replies vanish and 5% have one bit broken
for retries in [0, 1, 2]:
    fake = FakeBus([FakeServo(1)], VirtualClock(), loss_rate=0.10, corrupt_rate=0.05, seed=1)
    bus = ServoBus(fake.port_name, baudrate=115_200, retries=retries)
    failures = 0
    for _ in range(1000):
        try:
            bus.read(1, ft.PRESENT_POSITION)
        except CommError:
            failures += 1
    print(f"Retries {retries}: of 1000 reads, {failures:3d} failed "
          f"(timeouts {bus.stats['timeout']}, checksum errors {bus.stats['checksum error']})")
