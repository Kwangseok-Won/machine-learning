# English rewrite of the course repository file src/07-hardware/lab22_packets.py (instructor lab file, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
"""Session 22 hands-on run: build and parse packets with feetech.py. Predict by hand first, then run it and check."""
import feetech as ft

# 1) The packet that writes goal position 1000 to servo ID 3
print("1)", ft.instruction_packet(3, ft.WRITE, bytes([42]) + ft.encode_value(ft.GOAL_POSITION, 1000)).hex(" "))
# 2) The packet that reads the present position of servo ID 2
print("2)", ft.instruction_packet(2, ft.READ, bytes(ft.PRESENT_POSITION)).hex(" "))
# 3) Parsing the reply FF FF 02 04 00 E8 03 0E gives
servo_id, error, params = ft.parse_status(bytes.fromhex("FF FF 02 04 00 E8 03 0E"))
print("3)", f"ID {servo_id}, error {error}, present position {ft.decode_value(ft.PRESENT_POSITION, params)}")
# 4) The two bytes of homing offset -100 (the sign bit is bit 11)
print("4)", ft.encode_value(ft.HOMING_OFFSET, -100).hex(" "))
