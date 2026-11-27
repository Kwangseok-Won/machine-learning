# English rewrite of the course repository file src/07-hardware/b22_mycobot_frames.py (class file, untracked in the course repository, file time 2026-11-18; not in the textbook repository)
import mycobot_protocol as mc
from feetech import PacketError, parse_status

# The bytes pymycobot 4.0.7 really sent when attached to a virtual port (values printed separately in this book's build)
PYMYCOBOT_SENT = {
    "send_angles([0, 10, -20.5, 30, 0, 0], 50)": "fe fe 0f 22 00 00 03 e8 f7 fe 0b b8 00 00 00 00 32 fa",
    "set_gripper_value(100, 50)": "fe fe 04 67 64 32 fa",
    "stop()": "fe fe 02 29 fa",
    "get_angles()": "fe fe 02 20 fa",
}
ours = [mc.send_angles_frame([0, 10, -20.5, 30, 0, 0], 50), mc.gripper_frame(100, 50),
        mc.frame(mc.STOP), mc.frame(mc.GET_ANGLES)]
for (call, expected), made in zip(PYMYCOBOT_SENT.items(), ours):
    print(f"{'same' if made.hex(' ') == expected else 'different'}  {call:42s} {made.hex(' ')}")

reply = mc.frame(mc.GET_ANGLES, mc.angles_to_bytes([1.5, -90, 45.25, 0, 12, -180]))
print("\nThe arm's reply:", reply.hex(" "))
command, data = mc.parse_frame(reply)
print("Parsed angles:", mc.bytes_to_angles(data))

damaged = bytearray(reply)
damaged[6] ^= 0x01                                   # one bit flipped in the high byte of the second joint (256 x 0.01 degrees)
print("\nReply with one bit flipped:", mc.bytes_to_angles(mc.parse_frame(bytes(damaged))[1]), "<- parsed without an error")
try:
    parse_status(bytes([0xFF, 0xFF, 0x01, 0x04, 0x00, 0x50, 0x08 ^ 0x01, 0xA2]))   # the same thing done to the Feetech reply of section 7.4
except PacketError as error:
    print("With the Feetech reply:", error)
