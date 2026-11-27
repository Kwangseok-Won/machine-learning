# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/b13_units.py
import numpy as np

TICKS_PER_TURN = 4096         # ticks in one turn of the STS3215 (12-bit encoder)
CENTER = 2047                 # the tick that becomes the middle of the joint after calibration


def rad_to_ticks(angle_rad: float, direction: int = 1) -> int:
    return round(CENTER + direction * angle_rad * TICKS_PER_TURN / (2 * np.pi))


def ticks_to_rad(ticks: int, direction: int = 1) -> float:
    return direction * (ticks - CENTER) * 2 * np.pi / TICKS_PER_TURN


print(f"One tick = {360 / TICKS_PER_TURN:.4f} deg")
for angle_deg in [-90, 0, 30, 90]:
    ticks = rad_to_ticks(np.deg2rad(angle_deg))
    back = np.rad2deg(ticks_to_rad(ticks))
    print(f"{angle_deg:4d} deg -> ticks {ticks:4d} -> {back:8.3f} deg")
print("30 deg on a joint with the opposite direction ->", rad_to_ticks(np.deg2rad(30), direction=-1))

# The error from rounding is never more than half a tick
angles = np.deg2rad(np.linspace(-90, 90, 10001))
error_deg = np.rad2deg([abs(ticks_to_rad(rad_to_ticks(a)) - a) for a in angles])
print(f"Largest rounding error: {error_deg.max():.4f} deg")
