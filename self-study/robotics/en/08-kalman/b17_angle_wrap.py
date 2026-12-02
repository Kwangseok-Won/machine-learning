# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b17_angle_wrap.py
import numpy as np

from wheel_robot import LANDMARK_R, landmark_jacobian, observe_landmark, wrap_angle

# The robot is at (0, 0) facing east, and the landmark is almost straight behind it
x = np.array([0.0, 0.0, 0.0])
P = np.diag([0.05**2, 0.05**2, np.deg2rad(3.0) ** 2])
landmark = np.array([-2.0, 0.03])
expected = observe_landmark(x, landmark)
z = np.array([2.0, np.deg2rad(-179.5)])              # the sensor reports bearings from -180 to 180 degrees
print(f"Expected bearing {np.rad2deg(expected[1]):+.1f} deg, measured bearing {np.rad2deg(z[1]):+.1f} deg")

H = landmark_jacobian(x, landmark)
K = P @ H.T @ np.linalg.inv(H @ P @ H.T + LANDMARK_R)
for wrap in [False, True]:
    innovation = z - expected
    if wrap:
        innovation[1] = wrap_angle(innovation[1])
    new_x = x + K @ innovation
    print(f"Wrapping {'on ' if wrap else 'off'}: bearing innovation {np.rad2deg(innovation[1]):+7.1f} deg -> corrected heading "
          f"{np.rad2deg(wrap_angle(new_x[2])):+7.1f} deg, position ({new_x[0]:+.2f}, {new_x[1]:+.2f}) m")
