# English rewrite of the course repository file src/07-hardware/첫연결.py (class file, untracked in the course repository, file time 2026-11-18; not in the textbook repository)
"""Section 7.12: turn on the group's myCobot 280 for the first time, only read it, then move one joint by a few degrees and release the servos.

Usage (on the computer the arm is plugged into, from the top folder of the repository):
  uv run --project examples/vol3 --with pymycobot==4.0.7 python build-src/vol3/v3c07/first_connection.py /dev/ttyACM0
On a Mac the port name looks like /dev/cu.usbserial-... or /dev/cu.wchusbserial...
"""
import sys
import time

JOINT = 6                  # wrist roll. Turning it a few degrees leaves the arm's pose almost as it is, so it is the safest joint to move first
STEP_DEG = 5.0             # only this much at first
SPEED = 20                 # pymycobot speed (1 to 100). Low at first
WAIT_S = 2.0               # from sending a command to reading again
LIMIT_DEG = (-180.0, 180.0)  # limits of joint 6 (the table in section 6.10)
READ_ATTEMPTS = 5


def read_angles(arm) -> list[float]:
    """Read get_angles again, a few times at most. A failure returns -1 (section 7.12: there is no checksum either)."""
    for _ in range(READ_ATTEMPTS):
        angles = arm.get_angles()
        if isinstance(angles, list) and len(angles) == 6:
            return angles
        time.sleep(0.1)
    raise RuntimeError("Could not read the angles. Check the power, the port name and the USB cable")


def first_connection(arm, ask=input, wait: float = WAIT_S) -> None:
    initial = read_angles(arm)
    print("1) Read only:", initial)
    target = initial[JOINT - 1] + STEP_DEG
    if not LIMIT_DEG[0] <= target <= LIMIT_DEG[1]:
        target = initial[JOINT - 1] - STEP_DEG          # near a limit: turn the other way
    ask(f"2) Turning joint {JOINT} from {initial[JOINT - 1]:.2f} deg to {target:.2f} deg. "
        "With the space around the arm clear and a hand on the power switch, press Enter (Ctrl+C to stop) ")
    arm.send_angle(JOINT, target, SPEED)
    time.sleep(wait)
    print(f"   Sent {target:.2f} deg, read {read_angles(arm)[JOINT - 1]:.2f} deg")
    arm.send_angle(JOINT, initial[JOINT - 1], SPEED)
    time.sleep(wait)
    print(f"3) Back: read {read_angles(arm)[JOINT - 1]:.2f} deg")
    ask("4) Releasing the servos lets the arm sag under its own weight. With the arm held up by hand, press Enter ")
    arm.release_all_servos()
    print("   Servos released. Lay the arm down in its rest pose")


if __name__ == "__main__":
    from pymycobot import MyCobot280              # needed only with a real arm
    first_connection(MyCobot280(sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyACM0", 115200))
