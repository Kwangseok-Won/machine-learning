# English rewrite of the course repository file src/04-mujoco-basics/test_v03_v05.py (instructor supplement, commit 8f282a7; not in the textbook repository)
"""Test scenarios for the v03 to v05 supplementary examples (pytest). They must match the numbers on the slides.

1. v03 skeleton: after 2 s joints [30, 60] deg, tip (0.26, 0.40, 0.45).            (slide 21)
2. v04 joints only: after 1 s the arm sags to shoulder -28.7 deg, elbow -35.4 deg.  (slide 35)
3. v04 actuators: after 1 s shoulder -2.9 deg, elbow -1.6 deg (sags only a little). (slide 35)
4. v05 pendulum: ball at (0, 0, 0.5) at 0 deg, (-0.5, 0, 1) at 90 deg, 67.5 deg after 0.2 s. (slide 8)
"""
import numpy as np

from v03_skeleton import run_skeleton
from v04_joint_vs_actuator import measure_sag
from v05_pendulum_numbers import ball_position, release_and_step


def test_v03_skeleton_output():
    joints_deg, tip = run_skeleton()
    assert np.allclose(joints_deg, [30, 60], atol=0.1)
    assert np.allclose(tip, [0.26, 0.40, 0.45], atol=0.005)


def test_v04_joints_only_sag():
    angles = measure_sag(motors=False)
    assert np.allclose(angles, [-28.7, -35.4], atol=0.1)


def test_v04_actuators_hold():
    angles = measure_sag(motors=True)
    assert np.allclose(angles, [-2.9, -1.6], atol=0.1)


def test_v05_pendulum_numbers():
    assert np.allclose(ball_position(0), [0, 0, 0.5], atol=1e-6)
    assert np.allclose(ball_position(90), [-0.5, 0, 1], atol=1e-6)
    angle, _ = release_and_step()
    assert abs(angle - 67.5) < 0.1
