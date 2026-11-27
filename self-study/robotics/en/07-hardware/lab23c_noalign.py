# English rewrite of the course repository file src/07-hardware/lab23c_noalign.py (instructor lab file, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
"""Session 23 hands-on run 2: delete the line "before turning the torque on, set the goal to the present position"."""
import feetech as ft
from fake_servo import FakeBus, FakeServo, VirtualClock
from servo_bus import ServoBus

clock = VirtualClock()
fake = FakeBus([FakeServo(1, actual_position=1500)], clock)    # on real hardware: one servo plugged into USB
bus = ServoBus(fake.port_name, baudrate=115_200)              # on real hardware: a name like '/dev/ttyACM0'

print("ID 1 ping:", bus.ping(1), "/ ID 2 ping:", bus.ping(2))
print("Model number:", bus.read(1, ft.MODEL_NUMBER))
print("Present position:", bus.read(1, ft.PRESENT_POSITION))

bus.write(1, ft.GOAL_POSITION, 2500)
clock.advance(0.2)
print("Goal 2500 sent with the torque off, 0.2 s later:", bus.read(1, ft.PRESENT_POSITION))

bus.write(1, ft.TORQUE_ENABLE, 1)
bus.write(1, ft.GOAL_POSITION, 2500)
for step in range(1, 6):
    clock.advance(0.1)
    print(f"  {step * 0.1:.1f} s after the torque went on: {bus.read(1, ft.PRESENT_POSITION)}")
