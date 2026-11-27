# English rewrite of the course repository file src/07-hardware/b23_mycobot_first_dry.py (class file, untracked in the course repository, file time 2026-11-18; not in the textbook repository)
from first_connection import first_connection


class FakeArm:
    """Imitates only the functions of pymycobot's MyCobot280 that first_connection calls. The first read fails (-1)."""

    def __init__(self):
        self.angles = [0.0, -10.0, -120.0, 40.0, 0.0, 178.0]   # joint 6 is close to its limit (180 degrees)
        self.read_count = 0

    def get_angles(self):
        self.read_count += 1
        return -1 if self.read_count == 1 else list(self.angles)

    def send_angle(self, id: int, degree: float, speed: int) -> None:
        print(f"   [sent] send_angle({id}, {degree:.2f}, {speed})")
        self.angles[id - 1] = degree

    def release_all_servos(self) -> None:
        print("   [sent] release_all_servos()")


arm = FakeArm()
first_connection(arm, ask=lambda message: print(message + "[Enter]"), wait=0.0)
print("Read attempts:", arm.read_count, "(the first one failed)")
