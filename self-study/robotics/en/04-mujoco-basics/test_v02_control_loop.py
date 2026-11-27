# English rewrite of the course repository file src/04-mujoco-basics/test_v02_control_loop.py (instructor supplement, commit 8f282a7; not in the textbook repository)
"""Test scenarios for v02_control_loop.py (pytest).

Scenarios (must match the numbers on slide 33, "control loop design")
1. Scene: 1 joint, 1 motor actuator, starting angle 0 deg (level).
2. In the first few steps the error is large, so the torque is large (about 42 Nm = 40 x 60 deg).
3. After 2 s the angle is near 56.1 deg: 3.9 deg below the 60 deg target.
4. After 2 s the torque is about 2.74 Nm = the torque from the weight (1 x 9.81 x 0.5 x cos 56.1 deg).
5. A larger kp reduces the sag (same scene, kp 400).
"""
import numpy as np

from v02_control_loop import control_loop, make_scene


def test_scene_setup():
    model, data = make_scene()
    assert model.njnt == 1 and model.nu == 1
    assert data.qpos[0] == 0.0


def test_initial_torque_is_large():
    record = control_loop(seconds=0.01)
    assert abs(record["torque"][0] - 40 * np.deg2rad(60)) < 0.1      # 41.9 Nm


def test_sag_after_2s():
    record = control_loop(seconds=2.0)
    assert abs(record["angle_deg"][-1] - 56.1) < 0.15


def test_torque_after_2s_equals_weight_torque():
    record = control_loop(seconds=2.0)
    weight_torque = 1.0 * 9.81 * 0.5 * np.cos(np.deg2rad(record["angle_deg"][-1]))
    assert abs(record["torque"][-1] - weight_torque) < 0.05
    assert abs(record["torque"][-1] - 2.74) < 0.03


def test_larger_kp_sags_less():
    weak = control_loop(seconds=2.0, kp=40)
    strong = control_loop(seconds=2.0, kp=400, kd=12)
    assert (60 - strong["angle_deg"][-1]) < (60 - weak["angle_deg"][-1]) / 5
