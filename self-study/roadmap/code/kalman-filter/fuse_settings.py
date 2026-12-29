"""Which variables to fuse, how much noise to state: robot_localization reduced to the plane."""
import numpy as np

X, Y, YAW, VX, VY, YAW_RATE, AX, AY = range(8)
DEFAULT_Q = np.diag([0.05, 0.05, 0.06, 0.025, 0.025, 0.02, 0.01, 0.01])  # added per second


def predict(x: np.ndarray, P: np.ndarray, dt: float, Q: np.ndarray) -> tuple:
    """The robot keeps its velocity and acceleration, in any direction, also sideways."""
    c, s, h = np.cos(x[YAW]), np.sin(x[YAW]), dt**2 / 2
    A = np.eye(8)
    A[X, [VX, VY, AX, AY]] = c * dt, -s * dt, c * h, -s * h
    A[Y, [VX, VY, AX, AY]] = s * dt, c * dt, s * h, c * h
    A[YAW, YAW_RATE] = A[VX, AX] = A[VY, AY] = dt
    F = A.copy()  # the Jacobian: turning the robot turns the step
    F[X, YAW] = -s * (x[VX] * dt + x[AX] * h) - c * (x[VY] * dt + x[AY] * h)
    F[Y, YAW] = c * (x[VX] * dt + x[AX] * h) - s * (x[VY] * dt + x[AY] * h)
    return A @ x, F @ P @ F.T + Q * dt


def update(x: np.ndarray, P: np.ndarray, i: int, z: float, variance: float) -> tuple:
    """One measured variable. A variance of (almost) zero is raised to 1e-9, as the package does."""
    R = max(variance, 1e-9)
    K = P[:, i] / (P[i, i] + R)
    return x + K * (z - x[i]), P - np.outer(K, P[i])


WHEELS = [(VX, 0.5, 0.05**2), (YAW_RATE, 0.0, 0.1**2)]  # variable, value, variance
SIDEWAYS, GYRO = (VY, 0.0, 0.05**2), (YAW_RATE, 0.0, 0.01**2)


def drive(seconds: float, sensors: list, Q: np.ndarray, silent_from: float = 1e9) -> tuple:
    x, P = np.zeros(8), np.eye(8) * 1e-9
    x[VX] = 0.5
    for k in range(1, round(seconds * 10) + 1):  # 10 messages per second
        x, P = predict(x, P, 0.1, Q)
        for sensor in sensors if k <= silent_from * 10 else []:
            x, P = update(x, P, *sensor)
    return x, P


print("sigma after 60 s at 0.5 m/s | ahead (m) | sideways (m) | yaw (deg)")
for name, sensors, Q in (
    ("wheels: vx, yaw rate", WHEELS, DEFAULT_Q),
    ("and vy = 0", [*WHEELS, SIDEWAYS], DEFAULT_Q),
    ("and the gyro", [*WHEELS, SIDEWAYS, GYRO], DEFAULT_Q),
    ("the same, Q / 100", [*WHEELS, SIDEWAYS, GYRO], DEFAULT_Q / 100),
):
    sigma = np.sqrt(np.diag(drive(60, sensors, Q)[1]))
    print(f"{name:27s} | {sigma[X]:9.2f} | {sigma[Y]:12.1f} | {np.degrees(sigma[YAW]):9.1f}")

x, P = drive(20, [*WHEELS, SIDEWAYS], DEFAULT_Q, silent_from=10)
print(f"\nwheels silent from 10 s: at 20 s the filter says x = {x[X]:.1f} m, "
      f"speed {x[VX]:.1f} m/s, sigma {np.sqrt(P[X, X]):.1f} m")

print("\nturning for 5 s at 0.50 rad/s; the wheels slip and report 0.60")
print("gyro alone 2.50 rad, wheels alone 3.00 rad, the filter:")
for steps in (10, 1):  # the gyro sends 100 messages per second, the wheels 10 or 100
    for variance in (0.1**2, 0.0):
        x, P = np.zeros(8), np.eye(8) * 1e-9
        x[YAW_RATE] = 0.50
        for k in range(1, 501):
            x, P = predict(x, P, 0.01, DEFAULT_Q)
            x, P = update(x, P, YAW_RATE, 0.50, 0.01**2)
            if k % steps == 0:
                x, P = update(x, P, YAW_RATE, 0.60, variance)
        print(f"  {100 // steps:3d} wheel messages per second, variance {variance:.2f}: {x[YAW]:.2f} rad")
