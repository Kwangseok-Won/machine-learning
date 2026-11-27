# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/%EA%B0%80%EC%A7%9C%EC%84%9C%EB%B3%B4.py
"""A fake Feetech servo bus that runs at the far end of a virtual serial port (pty). Runs the chapter 7 examples without a kit."""
import os
import select
import threading
import time

import numpy as np

import feetech as ft

PHYSICS_DT = 0.001                    # move the fake motors 1ms at a time


class VirtualClock:
    """A clock that moves only when the control loop calls advance(). So every run gives the same result."""

    def __init__(self) -> None:
        self.now = 0.0
        self.buses: list["FakeBus"] = []

    def advance(self, seconds: float) -> None:
        for bus in self.buses:
            bus.catch_up(seconds)
        self.now += seconds


class FakeServo:
    """Register memory + a motor that follows the goal slowly (first-order lag and a speed limit, example values)."""

    def __init__(self, servo_id: int, actual_position: float = 2048.0,
                 time_constant: float = 0.05, max_speed: float = 3000.0) -> None:
        self.id = servo_id
        self.memory = bytearray(70)
        self.actual_position = actual_position          # where the shaft really is (ticks). The homing offset does not change it
        self.time_constant, self.max_speed = time_constant, max_speed   # seconds, ticks/second
        self.write(ft.MODEL_NUMBER, 777)          # the STS3215 model number in LeRobot's table
        self.write(ft.ID, servo_id)
        self.write(ft.MAX_POSITION_LIMIT, 4095)
        self.update_present()
        self.write(ft.GOAL_POSITION, self.read(ft.PRESENT_POSITION))

    def read(self, register: tuple[int, int]) -> int:
        address, size = register
        return ft.decode_value(register, self.memory[address:address + size])

    def write(self, register: tuple[int, int], value: int) -> None:
        address, size = register
        self.memory[address:address + size] = ft.encode_value(register, value)

    def update_present(self) -> None:
        # the position the servo reports = actual position - homing offset (wrapped into one turn of 4096 ticks)
        self.write(ft.PRESENT_POSITION, round(self.actual_position - self.read(ft.HOMING_OFFSET)) % 4096)

    def step(self, dt: float) -> None:
        if self.read(ft.TORQUE_ENABLE):
            goal = np.clip(self.read(ft.GOAL_POSITION), self.read(ft.MIN_POSITION_LIMIT), self.read(ft.MAX_POSITION_LIMIT))
            remaining = goal + self.read(ft.HOMING_OFFSET) - self.actual_position
            speed = np.clip(remaining / self.time_constant, -self.max_speed, self.max_speed)
            self.actual_position += speed * dt
        self.update_present()

    def turn_by_hand(self, actual_position: float) -> None:
        """Imitates a person turning a servo by hand while its torque is off."""
        assert not self.read(ft.TORQUE_ENABLE), "a servo with its torque on cannot be turned by hand"
        self.actual_position = actual_position
        self.update_present()


class FakeBus:
    """Takes packets at one end of the pty, hands them to the servos and sends the replies back."""

    def __init__(self, servos: list[FakeServo], clock: VirtualClock, loss_rate: float = 0.0,
                 corrupt_rate: float = 0.0, outage: tuple[float, float] | None = None, seed: int = 0) -> None:
        self.servos = {servo.id: servo for servo in servos}
        self.clock = clock
        clock.buses.append(self)
        self.loss_rate, self.corrupt_rate, self.outage = loss_rate, corrupt_rate, outage
        self.rng = np.random.default_rng(seed)
        self._master_fd, self._slave_fd = os.openpty()      # a pair of virtual serial ports
        self.port_name = os.ttyname(self._slave_fd)  # the Python program opens this name
        self._lock = threading.Lock()
        self._received = bytearray()
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self) -> None:
        while True:
            select.select([self._master_fd], [], [])
            with self._lock:
                self._received += os.read(self._master_fd, 4096)
                while len(self._received) >= 4 and len(self._received) >= 4 + self._received[3]:
                    length = 4 + self._received[3]
                    packet, self._received = bytes(self._received[:length]), self._received[length:]
                    if reply := self._handle(packet):
                        os.write(self._master_fd, reply)          # the replies go out in one write

    def _handle(self, packet: bytes) -> bytes:
        if self.outage and self.outage[0] <= self.clock.now < self.outage[1]:
            return b""                                # the cable is out: nothing gets through
        servo_id, instruction, params = packet[2], packet[4], packet[5:-1]
        reply = b""
        if instruction == ft.SYNC_WRITE:                       # address, size, (ID, data...)...
            address, size = params[0], params[1]
            for i in range(2, len(params), size + 1):
                if params[i] in self.servos:
                    self.servos[params[i]].memory[address:address + size] = params[i + 1:i + 1 + size]
        elif instruction == ft.SYNC_READ:                      # address, size, ID...: answer in the order of the IDs
            for i in params[2:]:
                if i in self.servos:
                    reply += self._reply(i, self.servos[i].memory[params[0]:params[0] + params[1]])
        elif servo_id in self.servos:                   # nobody answers an ID that is not on the bus
            servo = self.servos[servo_id]
            if instruction == ft.READ:
                return self._reply(servo_id, servo.memory[params[0]:params[0] + params[1]])
            if instruction == ft.WRITE:
                servo.memory[params[0]:params[0] + len(params) - 1] = params[1:]
            reply = self._reply(servo_id, b"")                # PING and WRITE get an empty reply
        for servo in self.servos.values():
            servo.update_present()                            # a new homing offset shows at once
        return reply

    def _reply(self, servo_id: int, data: bytes) -> bytes:
        reply = bytearray(ft.instruction_packet(servo_id, 0, data))   # the same shape, with the error byte 0 where the instruction goes
        dice = self.rng.random()
        if dice < self.loss_rate:
            return b""                                # the reply was lost
        if dice < self.loss_rate + self.corrupt_rate:
            reply[-2] ^= 0x10                           # noise flipped one bit
        return bytes(reply)

    def catch_up(self, seconds: float) -> None:
        """Handle every command that has arrived, then move the servos by 'seconds'."""
        while True:
            with self._lock:
                if not select.select([self._master_fd], [], [], 0)[0]:
                    for _ in range(round(seconds / PHYSICS_DT)):
                        for servo in self.servos.values():
                            servo.step(PHYSICS_DT)
                    return
            time.sleep(0.0002)                         # a command is still unread: give way for a moment
