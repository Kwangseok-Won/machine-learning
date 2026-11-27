# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b15_ik_newton2.py
import numpy as np

from two_link import forward_kinematics2, jacobian2

target = np.array([0.5, 0.3])

for start_deg in [(90.0, -30.0), (0.0, 30.0)]:
    q = np.deg2rad(start_deg)
    print(f"start (shoulder, elbow) = {start_deg} deg")
    for iteration in range(8):
        error = target - forward_kinematics2(q)                # distance the tip still has to go
        print(f"  iteration {iteration}: remaining distance {np.linalg.norm(error):.2e}m")
        if np.linalg.norm(error) < 1e-9:
            break
        q = q + np.linalg.pinv(jacobian2(q)) @ error          # assume a straight line and take one step
    print(f"  -> shoulder {np.rad2deg(q[0]):.1f} deg, elbow {np.rad2deg(q[1]):.1f} deg")
