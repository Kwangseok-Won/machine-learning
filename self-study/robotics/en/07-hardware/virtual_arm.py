# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/%EA%B0%80%EC%83%81%ED%8C%94.py (class version: its docstring says section 7.13 where the textbook file says 7.12)
"""Section 7.13 hands-on: a virtual bus imitating the 6 servos of the SO-101 follower arm, and tools for calibration and conversion."""
import numpy as np

import feetech as ft
from fake_servo import FakeBus, FakeServo, VirtualClock
from servo_bus import ServoBus

JOINT_NAMES = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]
IDS = [1, 2, 3, 4, 5, 6]                    # the same numbers as LeRobot's SO-101
DIRECTIONS = [1, -1, 1, 1, 1, 1]            # for practice, say servo 2 was mounted the other way round
TICKS_PER_DEG = 4096 / 360
REST_POSE = [0, -95, 90, 70, 0, 0]          # the pose the arm lies in when the power comes on (degrees)

# Values unknown on a real arm: the servo shaft's actual tick with each joint in the middle, and how far each joint moves (degrees)
_ASSEMBLED_CENTER = [1980, 2210, 1830, 2105, 2048, 2390]
_JOINT_RANGE_DEG = [110, 100, 95, 100, 180, 50]


def _actual_ticks(j: int, angle_deg: float) -> float:
    return _ASSEMBLED_CENTER[j] + DIRECTIONS[j] * angle_deg * TICKS_PER_DEG


def make(**faults) -> tuple[VirtualClock, FakeBus, ServoBus]:
    """The virtual arm just after the power comes on, and a ServoBus connected to it."""
    clock = VirtualClock()
    servos = [FakeServo(i, actual_position=_actual_ticks(j, REST_POSE[j])) for j, i in enumerate(IDS)]
    fake = FakeBus(servos, clock, **faults)
    return clock, fake, ServoBus(fake.port_name, baudrate=115_200)


def true_angles(fake: FakeBus) -> np.ndarray:
    """The real joint angles (degrees) that only the fake arm knows. For checking."""
    return np.array([(fake.servos[i].actual_position - _ASSEMBLED_CENTER[j]) * DIRECTIONS[j] / TICKS_PER_DEG
                     for j, i in enumerate(IDS)])


def place_by_hand(fake: FakeBus, angles_deg: list[float]) -> None:
    for j, i in enumerate(IDS):
        fake.servos[i].turn_by_hand(_actual_ticks(j, angles_deg[j]))


def calibrate(bus: ServoBus, fake: FakeBus) -> None:
    """Calibration in the same order as LeRobot. place_by_hand imitates the person who moves the joints."""
    for i in IDS:
        bus.write(i, ft.TORQUE_ENABLE, 0)
        bus.write(i, ft.HOMING_OFFSET, 0)
    place_by_hand(fake, [0] * 6)                       # 1) every joint in the middle
    for i, reading in bus.sync_read(ft.PRESENT_POSITION, IDS).items():
        bus.write(i, ft.HOMING_OFFSET, reading - 2047)
    lo, hi = {i: 4095 for i in IDS}, {i: 0 for i in IDS}
    for fraction in np.linspace(-1, 1, 21):            # 2) turn the joints from one end to the other
        place_by_hand(fake, [fraction * joint_range for joint_range in _JOINT_RANGE_DEG])
        for i, reading in bus.sync_read(ft.PRESENT_POSITION, IDS).items():
            lo[i], hi[i] = min(lo[i], reading), max(hi[i], reading)
    lo[5], hi[5] = 0, 4095                             # wrist_roll uses the whole turn
    for i in IDS:                                      # 3) write the ranges into the servos
        bus.write(i, ft.MIN_POSITION_LIMIT, lo[i])
        bus.write(i, ft.MAX_POSITION_LIMIT, hi[i])
    place_by_hand(fake, REST_POSE)                     # calibration done: lay the arm down


def angles_to_ticks(angles_deg: np.ndarray) -> dict[int, int]:
    return {i: round(2047 + DIRECTIONS[j] * angles_deg[j] * TICKS_PER_DEG) for j, i in enumerate(IDS)}


def ticks_to_angles(reading: dict[int, int]) -> np.ndarray:
    return np.array([DIRECTIONS[j] * (reading[i] - 2047) / TICKS_PER_DEG for j, i in enumerate(IDS)])
