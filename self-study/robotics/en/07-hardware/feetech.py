# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/%ED%8E%98%ED%85%8C%ED%81%AC.py
"""Feetech STS servo protocol: building and parsing packets, and the main registers of the STS3215."""

# Instruction numbers
PING, READ, WRITE, SYNC_READ, SYNC_WRITE = 0x01, 0x02, 0x03, 0x82, 0x83
BROADCAST_ID = 0xFE               # the ID for sending to every servo on the bus

# STS3215 registers: (address, number of bytes)
MODEL_NUMBER = (3, 2)
ID = (5, 1)
MIN_POSITION_LIMIT = (9, 2)
MAX_POSITION_LIMIT = (11, 2)
HOMING_OFFSET = (31, 2)           # Homing_Offset
TORQUE_ENABLE = (40, 1)
GOAL_POSITION = (42, 2)
LOCK = (55, 1)
PRESENT_POSITION = (56, 2)

# Registers that write negative numbers as 'sign-magnitude', and the number of their sign bit
SIGN_BITS = {HOMING_OFFSET: 11, GOAL_POSITION: 15, PRESENT_POSITION: 15}


class PacketError(Exception):
    """A packet whose header or checksum does not match."""


def checksum(body: bytes) -> int:
    """Add everything from the ID to the last parameter and invert the low 8 bits."""
    return ~sum(body) & 0xFF


def instruction_packet(servo_id: int, instruction: int, params: bytes = b"") -> bytes:
    """FF FF | ID | length | instruction | params... | checksum. length = number of params + 2."""
    body = bytes([servo_id, len(params) + 2, instruction]) + bytes(params)
    return b"\xff\xff" + body + bytes([checksum(body)])


def parse_status(packet: bytes) -> tuple[int, int, bytes]:
    """Take (ID, error byte, params) out of a servo's reply (status packet)."""
    if len(packet) < 6 or packet[:2] != b"\xff\xff":
        raise PacketError("bad header")
    if checksum(packet[2:-1]) != packet[-1]:
        raise PacketError("bad checksum")
    return packet[2], packet[4], bytes(packet[5:-1])


def encode_value(register: tuple[int, int], value: int) -> bytes:
    """An integer as bytes of the register's size. The low byte comes first (little-endian)."""
    bit = SIGN_BITS.get(register)
    if bit is not None and value < 0:
        value = -value | 2 ** bit                   # sign-magnitude: set only the sign bit, keep the size as it is
    return int(value).to_bytes(register[1], "little")


def decode_value(register: tuple[int, int], data: bytes) -> int:
    """The reverse of encode_value."""
    value = int.from_bytes(data, "little")
    bit = SIGN_BITS.get(register)
    if bit is not None and value & 2 ** bit:
        value = -(value & (2 ** bit - 1))
    return value
