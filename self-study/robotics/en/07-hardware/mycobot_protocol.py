# English rewrite of the course repository file src/07-hardware/마이코봇프로토콜.py (class file, untracked in the course repository, file time 2026-11-18; not in the textbook repository)
"""Section 7.12: build and parse the serial frames of the myCobot 280 (Atom firmware). The same shape as the 280 frames of pymycobot (MIT)."""

HEADER, FOOTER = 0xFE, 0xFA
# Command numbers (from pymycobot common.ProtocolCode)
GET_ANGLES, SEND_ANGLES, STOP = 0x20, 0x22, 0x29
GET_GRIPPER_VALUE, SET_GRIPPER_VALUE = 0x65, 0x67


class FrameError(Exception):
    """A frame whose header, length or footer does not match."""


def frame(command: int, data: bytes = b"") -> bytes:
    """FE FE | length | command | data... | FA. length = number of data bytes + 2. There is no checksum."""
    return bytes([HEADER, HEADER, len(data) + 2, command]) + bytes(data) + bytes([FOOTER])


def angles_to_bytes(angles: list[float]) -> bytes:
    """Angles (degrees) times 100 as signed 2-byte integers, high byte first (big-endian)."""
    return b"".join(round(angle * 100).to_bytes(2, "big", signed=True) for angle in angles)


def send_angles_frame(angles: list[float], speed: int) -> bytes:
    return frame(SEND_ANGLES, angles_to_bytes(angles) + bytes([speed]))


def gripper_frame(value: int, speed: int) -> bytes:
    return frame(SET_GRIPPER_VALUE, bytes([value, speed]))


def parse_frame(received: bytes) -> tuple[int, bytes]:
    """Take (command, data) out of one frame."""
    if len(received) < 5 or received[0] != HEADER or received[1] != HEADER or received[-1] != FOOTER or received[2] != len(received) - 3:
        raise FrameError(f"bad shape: {received.hex(' ')}")
    return received[3], received[4:-1]


def bytes_to_angles(data: bytes) -> list[float]:
    return [int.from_bytes(data[i:i + 2], "big", signed=True) / 100 for i in range(0, len(data), 2)]
