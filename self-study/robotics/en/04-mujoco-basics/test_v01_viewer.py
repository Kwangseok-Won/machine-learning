# English rewrite of the course repository file src/04-mujoco-basics/test_v01_viewer.py (instructor supplement, commit 8f282a7; not in the textbook repository)
"""Test scenarios for v01_viewer_pendulum.py (pytest).

Scenarios
1. Pendulum scene: starting angle 90 deg, 1 joint, 0 actuators.
2. The pendulum angle after 1 s equals the output of the textbook's b01_hello.py (-75.3 deg) -> same physics.
3. Arm scene: 2 actuators (shoulder, elbow); after 2 s the control function sets the shoulder target to 100 deg.
4. After 2.5 s in the arm scene the box has fallen onto the floor (z ~ 0.03 m) -> same as the textbook's b24 result.
"""
import mujoco
import numpy as np

from v01_viewer_pendulum import control, make_scene


def _advance(model, data, arm, seconds):
    """Repeat control + step until `seconds`."""
    while data.time < seconds - 1e-9:
        control(model, data, arm)
        mujoco.mj_step(model, data)


def test_pendulum_initial_state():
    model, data = make_scene(arm=False)
    assert model.njnt == 1 and model.nu == 0
    assert np.isclose(np.rad2deg(data.qpos[0]), 90.0)


def test_pendulum_after_1s_matches_textbook():
    model, data = make_scene(arm=False)
    _advance(model, data, False, 1.0)
    assert abs(np.rad2deg(data.qpos[0]) - (-75.3)) < 0.1


def test_arm_control_target():
    model, data = make_scene(arm=True)
    assert model.nu == 2
    data.time = 3.0
    control(model, data, True)
    assert np.isclose(np.rad2deg(data.ctrl[0]), 100.0) and data.ctrl[1] == 0.0


def test_arm_drops_box():
    model, data = make_scene(arm=True)
    _advance(model, data, True, 2.5)
    mujoco.mj_forward(model, data)
    box = data.body("block").xpos
    assert abs(box[2] - 0.03) < 0.005 and box[1] > 0.35   # on the floor, outside the table (y <= 0.35)
