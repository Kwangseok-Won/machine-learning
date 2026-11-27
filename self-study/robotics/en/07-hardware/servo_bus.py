# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/%EC%84%9C%EB%B3%B4%ED%86%B5%EC%8B%A0.py
"""A small client that talks to a Feetech servo bus through pyserial."""
import serial

import feetech as ft


class CommError(Exception):
    """No reply came back even after all the retries."""


class ServoBus:
    def __init__(self, port: str, baudrate: int = 1_000_000, timeout: float = 0.05, retries: int = 2) -> None:
        self.port = serial.Serial(port, baudrate, timeout=timeout)
        self.retries = retries
        self.stats = {"timeout": 0, "checksum error": 0}

    def _receive(self, servo_id: int) -> bytes:
        head = self.port.read(4)                         # FF FF ID length
        rest = self.port.read(head[3]) if len(head) == 4 else b""
        if len(head) < 4 or len(rest) < head[3]:
            self.stats["timeout"] += 1
            raise CommError("timeout")
        try:
            reply_id, _, data = ft.parse_status(head + rest)
        except ft.PacketError:
            self.stats["checksum error"] += 1
            raise
        if reply_id != servo_id:
            raise ft.PacketError("a reply from another servo")
        return data

    def _transact(self, servo_ids: list[int], packet: bytes) -> list[bytes]:
        """Send the packet and receive one reply from each servo. If any one is wrong, send it all again."""
        for _ in range(self.retries + 1):
            self.port.reset_input_buffer()               # throw away leftovers from last time
            self.port.write(packet)
            try:
                return [self._receive(i) for i in servo_ids]
            except (CommError, ft.PacketError):
                continue
        raise CommError(f"ID {servo_ids}: sent {self.retries + 1} times but no reply")

    def ping(self, servo_id: int) -> bool:
        try:
            self._transact([servo_id], ft.instruction_packet(servo_id, ft.PING))
            return True
        except CommError:
            return False

    def read(self, servo_id: int, register: tuple[int, int]) -> int:
        [data] = self._transact([servo_id], ft.instruction_packet(servo_id, ft.READ, bytes(register)))
        return ft.decode_value(register, data)

    def write(self, servo_id: int, register: tuple[int, int], value: int) -> None:
        params = bytes([register[0]]) + ft.encode_value(register, value)
        self._transact([servo_id], ft.instruction_packet(servo_id, ft.WRITE, params))

    def sync_write(self, register: tuple[int, int], values: dict[int, int]) -> None:
        """SYNC_WRITE: write to several servos in one packet. The servos do not reply."""
        params = bytes(register) + b"".join(bytes([i]) + ft.encode_value(register, v) for i, v in values.items())
        self.port.write(ft.instruction_packet(ft.BROADCAST_ID, ft.SYNC_WRITE, params))

    def sync_read(self, register: tuple[int, int], servo_ids: list[int]) -> dict[int, int]:
        """SYNC_READ: ask once and the servos answer in the order of their IDs."""
        packet = ft.instruction_packet(ft.BROADCAST_ID, ft.SYNC_READ, bytes(register) + bytes(servo_ids))
        replies = self._transact(servo_ids, packet)
        return {i: ft.decode_value(register, reply) for i, reply in zip(servo_ids, replies)}
