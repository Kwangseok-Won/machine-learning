# English rewrite of the course repository file src/14-navigation/lab21b_mujoco_cmd.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 21 hands-on run 3, answer: how does the body move when the MuJoCo robot gets the command (v, ω) = (0.2, -0.8)?

From the chapter folder: uv run python lab21b_mujoco_cmd.py  (a 2 s MuJoCo simulation)
"""
import mujoco
import numpy as np

from drive_scene import make_scene, robot_pose
from motion_tools import velocity_from_wheels, wheels_from_velocity

for v_cmd, omega_cmd in [(0.3, 0.5), (0.2, -0.8)]:          # one original command and the changed one
    model, data = make_scene((2.0, 2.0, 0.0))
    data.ctrl[:] = wheels_from_velocity(v_cmd, omega_cmd)    # wheel angular velocity command
    lateral_speeds = []
    while data.time < 2.0:
        mujoco.mj_step(model, data)
        theta = robot_pose(data)[2]
        vx, vy = data.qvel[0:2]
        lateral_speeds.append(-np.sin(theta) * vx + np.cos(theta) * vy)   # component toward the body's left = lateral speed
    forward_speed, body_omega = np.round([np.cos(theta) * vx + np.sin(theta) * vy, data.qvel[5]], 3) + 0.0
    print(f"command v {v_cmd:.1f}, ω {omega_cmd:.1f} -> body v {forward_speed:.3f}, ω {body_omega:.3f}, "
          f"max lateral speed {np.max(np.abs(lateral_speeds)):.4f} m/s, wheel command {np.round(wheels_from_velocity(v_cmd, omega_cmd), 2)} rad/s")
