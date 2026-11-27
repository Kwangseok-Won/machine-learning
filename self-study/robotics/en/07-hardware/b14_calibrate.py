# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/b14_calibrate.py
import feetech as ft
from fake_servo import FakeBus, FakeServo, VirtualClock
from servo_bus import ServoBus

# This joint happened to be assembled so that the servo shaft sits at tick 3100 when the joint is in the middle
JOINT_CENTER_ACTUAL = 3100
clock = VirtualClock()
servo = FakeServo(1, actual_position=2600)
fake = FakeBus([servo], clock)
bus = ServoBus(fake.port_name, baudrate=115_200)

# 1) Turn the torque off, and a person puts the joint in the middle
bus.write(1, ft.TORQUE_ENABLE, 0)
servo.turn_by_hand(JOINT_CENTER_ACTUAL)
reading = bus.read(1, ft.PRESENT_POSITION)
offset = reading - 2047                              # subtract this much and the middle becomes 2047
bus.write(1, ft.HOMING_OFFSET, offset)
print(f"Read in the middle {reading} -> homing offset {offset} -> read again {bus.read(1, ft.PRESENT_POSITION)}")

# 2) While a person turns the joint to both ends, keep the smallest and largest readings
history = []
for actual in range(JOINT_CENTER_ACTUAL - 1100, JOINT_CENTER_ACTUAL + 1201, 100):
    servo.turn_by_hand(actual)
    history.append(bus.read(1, ft.PRESENT_POSITION))
lo, hi = min(history), max(history)
bus.write(1, ft.MIN_POSITION_LIMIT, lo)
bus.write(1, ft.MAX_POSITION_LIMIT, hi)
print(f"Range it moved through: {lo} ~ {hi}")

# 3) What if a goal outside the limits is sent?
bus.write(1, ft.GOAL_POSITION, bus.read(1, ft.PRESENT_POSITION))
bus.write(1, ft.TORQUE_ENABLE, 1)
bus.write(1, ft.GOAL_POSITION, 4000)
clock.advance(1.0)
print("Sent goal 4000, and it stopped at:", bus.read(1, ft.PRESENT_POSITION))

negative_offset_packet = ft.instruction_packet(1, ft.WRITE, bytes([31]) + ft.encode_value(ft.HOMING_OFFSET, -300))
print("Packet that writes homing offset -300:", negative_offset_packet.hex(" "))
