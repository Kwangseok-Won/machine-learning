# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/b11_checksum.py
import feetech as ft

reply = bytes.fromhex("FF FF 01 04 00 50 08 A2")


def passes(packet: bytes) -> bool:
    try:
        ft.parse_status(packet)
        return True
    except ft.PacketError:
        return False


# 1) One bit flipped: flip every bit after the header, one at a time
missed = 0
for pos in range(2, len(reply)):
    for bit in range(8):
        corrupted = bytearray(reply)
        corrupted[pos] ^= 2 ** bit
        missed += passes(bytes(corrupted))
print(f"Of {(len(reply) - 2) * 8} one-bit errors, the checksum missed: {missed}")

# 2) Two bytes swapped: position 0x0850 (2128) becomes 0x5008
swapped = bytearray(reply)
swapped[5], swapped[6] = swapped[6], swapped[5]
print("Two bytes swapped, passes?", passes(bytes(swapped)),
      "-> position read", ft.decode_value(ft.PRESENT_POSITION, bytes(swapped[5:7])))

# 3) One byte +1 and the other byte -1
offsetting = bytearray(reply)
offsetting[5] += 1
offsetting[6] -= 1
print("Errors of +1 and -1 together, passes?", passes(bytes(offsetting)))
