# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/b10_packets.py
import feetech as ft


def show(packet: bytes) -> str:
    return packet.hex(" ").upper()


# Compare with the expected bytes written in the tests of a public implementation (rustypot)
tests = [
    ("PING ID 1", ft.instruction_packet(1, ft.PING), "FF FF 01 02 01 FB"),
    ("READ ID 1, address 0x2B, 1 byte", ft.instruction_packet(1, ft.READ, bytes([0x2B, 1])), "FF FF 01 04 02 2B 01 CC"),
    ("SYNC_WRITE ID 11 and 12, address 30, 2 bytes",
     ft.instruction_packet(ft.BROADCAST_ID, ft.SYNC_WRITE, bytes([30, 2, 11, 0x00, 0x00, 12, 0x0A, 0x14])),
     "FF FF FE 0A 83 1E 02 0B 00 00 0C 0A 14 1F"),
]
for name, packet, expected in tests:
    print(f"{name}: {show(packet)} {'[O]' if show(packet) == expected else '[X]'}")

# The two this chapter uses most: writing the goal position, reading the present position
print("ID 1 goal position <- 2388:", show(ft.instruction_packet(1, ft.WRITE, bytes([42]) + ft.encode_value(ft.GOAL_POSITION, 2388))))
print("ID 1 read present position:", show(ft.instruction_packet(1, ft.READ, bytes(ft.PRESENT_POSITION))))

# Parse a servo's reply: ID 1, error 0, 2 bytes of parameters (the present position)
reply = bytes.fromhex("FF FF 01 04 00 50 08 A2")
servo_id, error, data = ft.parse_status(reply)
print(f"Reply: ID {servo_id}, error {error}, present position {ft.decode_value(ft.PRESENT_POSITION, data)}")
