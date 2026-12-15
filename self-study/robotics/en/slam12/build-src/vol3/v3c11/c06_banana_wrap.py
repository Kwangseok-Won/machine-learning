# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c06_banana_wrap.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 6, run it yourself: how wrong is the EKF's straight ellipse as the heading gets less certain, and what happens when angles are simply subtracted?
import numpy as np

from pose_tools import wrap_angle


def move(state: np.ndarray, distance: float) -> np.ndarray:
    """Go straight by the distance along the heading θ (no turn). Same as move in v3c08/wheel_robot.py."""
    x, y, theta = state
    return np.array([x + distance * np.cos(theta), y + distance * np.sin(theta), theta])


print("1) Change the heading std and move 1 m forward (5000 points vs EKF)")
print("  heading std | points mean x | EKF mean x | points x std | EKF x std")
rng = np.random.default_rng(0)
for heading_std_deg in [5, 15, 30, 60]:                                 # 30 is the book's value in b15_banana.py
    P = np.diag([0.02**2, 0.02**2, np.deg2rad(heading_std_deg) ** 2])
    points = np.array([move(p, 1.0) for p in rng.multivariate_normal(np.zeros(3), P, 5000)])
    F = np.array([[1, 0, 0], [0, 1, 1.0], [0, 0, 1]])                   # Jacobian taken at the mean (heading 0)
    EKF_P = F @ P @ F.T
    print(f"  {heading_std_deg:6d} deg  |   {points[:, 0].mean():.3f} m     |   1.000 m  |    "
          f"{points[:, 0].std():.3f} m   |   {np.sqrt(EKF_P[0, 0]):.3f} m")

print("\n2) Difference between expected +179.1 deg and measured -179.5 deg")
expected, measured = np.deg2rad(179.1), np.deg2rad(-179.5)
print(f"  plain subtraction: {np.rad2deg(measured - expected):7.1f} deg")
print(f"  with wrap_angle:   {np.rad2deg(wrap_angle(measured - expected)):7.1f} deg")
print(f"  350 deg and -10 deg: plain {350 - (-10)} deg, wrapped {np.rad2deg(wrap_angle(np.deg2rad(360))):.1f} deg")
