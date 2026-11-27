# English rewrite of the course repository file src/07-hardware/lab21c_pwm.py (instructor lab file, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
"""Session 21 hands-on run 3: switch to a servo that turns 270 degrees over 0.5 to 2.5ms, and put in 135 degrees."""
# A common convention for hobby servos (it differs between products, so check the datasheet):
# one pulse every 20ms (50Hz), width 1.0ms = 0 degrees, 1.5ms = 90 degrees, 2.0ms = 180 degrees
PERIOD_MS = 20.0
MIN_WIDTH_MS, MAX_WIDTH_MS, ANGLE_RANGE_DEG = 0.5, 2.5, 270.0


def pulse_width(angle_deg: float) -> float:
    """Angle to pulse width (ms)."""
    return MIN_WIDTH_MS + (MAX_WIDTH_MS - MIN_WIDTH_MS) * angle_deg / ANGLE_RANGE_DEG


for angle in [0, 135, 270]:
    width = pulse_width(angle)
    print(f"{angle:3d} deg -> pulse {width:.3f}ms, duty {width / PERIOD_MS:.1%}")

# If the microcontroller's timer sets the width in steps of 1us, what is the angle resolution?
print(f"1us difference = {ANGLE_RANGE_DEG / ((MAX_WIDTH_MS - MIN_WIDTH_MS) * 1000):.2f} deg")
