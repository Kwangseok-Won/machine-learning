# English rewrite of the course repository file src/07-hardware/lab24c_imu.py (instructor lab file, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
"""Session 24 hands-on run 2: tilt the chip to roll -30 degrees, pitch 15 degrees."""
import numpy as np

# A fake IMU: from register 0x3B on, the accelerations x, y, z sit in 2 bytes each, high byte first, as 2's complement.
# The address and layout were made up for this example. A real chip follows the register table of its datasheet
_SENSITIVITY = 16384                               # putting +-2g into 16 bits makes 1g = 32768 / 2
_TILT = np.deg2rad([-30.0, 15.0])                  # the angles the chip is really tilted by (roll, pitch)
_TRUE_ACCEL = np.array([-np.sin(_TILT[1]),
                        np.sin(_TILT[0]) * np.cos(_TILT[1]),
                        np.cos(_TILT[0]) * np.cos(_TILT[1])])   # at rest it measures only gravity (g)
_memory = bytearray(0x80)
for i, value in enumerate(np.round(_TRUE_ACCEL * _SENSITIVITY).astype(int)):
    _memory[0x3B + 2 * i:0x3D + 2 * i] = int(value).to_bytes(2, "big", signed=True)


def read_registers(start: int, count: int) -> bytes:
    """Imitates the I2C request 'read this many bytes from this address'."""
    return bytes(_memory[start:start + count])


raw = read_registers(0x3B, 6)
print("Bytes received:", raw.hex(" "))
accel = np.array([int.from_bytes(raw[i:i + 2], "big", signed=True) for i in (0, 2, 4)]) / _SENSITIVITY
print("Acceleration (g):", np.round(accel, 4))

# At rest, the direction of gravity gives the tilt (chapter 8 combines it with the gyro)
roll = np.arctan2(accel[1], accel[2])
pitch = np.arctan2(-accel[0], np.hypot(accel[1], accel[2]))
print(f"Roll {np.rad2deg(roll):.2f} deg, pitch {np.rad2deg(pitch):.2f} deg")
