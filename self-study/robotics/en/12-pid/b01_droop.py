# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b01_droop.py
import numpy as np
from scipy.optimize import brentq

TARGET = np.deg2rad(60)


def gravity_torque(angle: float) -> float:
    """Gravity torque (N·m) that tries to turn the chapter 4 pendulum (1 kg weight on a 0.5 m rod, rod 0.01 kg) down."""
    return 9.81 * (1.0 * 0.5 + 0.01 * 0.25) * np.sin(angle)


for kp, measured_deg in [(5, 30.9), (20, 49.3), (100, 57.6)]:
    # find the angle where the spring push kp x (target - angle) and the gravity torque balance
    stop_angle = brentq(lambda angle: kp * (TARGET - angle) - gravity_torque(angle), 0, TARGET)
    print(f"kp={kp:3d}: by the formula {np.rad2deg(stop_angle):4.1f} deg, measured in chapter 4 {measured_deg} deg"
          f" -> droop {60 - np.rad2deg(stop_angle):4.1f} deg, motor torque there {gravity_torque(stop_angle):.2f} N·m")
