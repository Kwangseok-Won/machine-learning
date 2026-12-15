# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/b02_mujoco_check.py
import mujoco
import numpy as np

from drive_scene import make_scene, robot_pose
from motion_tools import velocity_from_wheels, wheels_from_velocity

# In the middle of the empty floor (far from the person and the box) give only wheel commands and measure how the body really moves
for v_cmd, omega_cmd in [(0.3, 0.0), (0.3, 0.5), (0.0, 1.0)]:
    model, data = make_scene((2.0, 2.0, 0.0))
    data.ctrl[:] = wheels_from_velocity(v_cmd, omega_cmd)
    lateral_speeds = []
    while data.time < 2.0:
        mujoco.mj_step(model, data)
        theta = robot_pose(data)[2]
        vx, vy = data.qvel[0:2]                               # the freejoint's linear velocity is in the room frame
        lateral_speeds.append(-np.sin(theta) * vx + np.cos(theta) * vy)  # component toward the body's left
    # Round for printing, and turn -0.0 into 0.0 with + 0.0
    forward_speed, body_omega = np.round([np.cos(theta) * vx + np.sin(theta) * vy, data.qvel[5]], 3) + 0.0
    wheel_v, wheel_omega = np.round(velocity_from_wheels(data.qvel[6], data.qvel[7]), 3) + 0.0
    print(f"command v {v_cmd:.1f}, ω {omega_cmd:.1f} -> body v {forward_speed:.3f}, ω {body_omega:.3f}"
          f" (from the wheels v {wheel_v:.3f}, ω {wheel_omega:.3f}), max lateral speed {np.max(np.abs(lateral_speeds)):.4f} m/s")
