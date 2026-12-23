# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/%EC%A7%84%EC%9E%90%EC%9E%A5%EB%A9%B4.py
"""Chapter 16: the pendulum of chapter 4 (1 kg at the end of a 0.5 m rod) with a weak motor. Angle 0 hangs, +-pi is upright."""
import mujoco
import numpy as np

TORQUE_LIMIT = 2.0                  # N·m. Holding the weight out to the side alone takes about 4.9 N·m
xml = f"""
<mujoco>
  <option timestep="0.01"/>
  <worldbody>
    <light pos="0 -1 3" dir="0 0.3 -1"/>
    <camera name="side" pos="0 -1.7 1" xyaxes="1 0 0 0 0 1"/>
    <geom type="plane" pos="0 0.15 1" zaxis="0 -1 0" size="1 1 0.1" rgba="0.9 0.9 0.88 1" contype="0" conaffinity="0"/>
    <geom type="box" pos="0 0.05 1" size="0.04 0.02 0.04" rgba="0.3 0.3 0.3 1" contype="0" conaffinity="0"/>
    <body pos="0 0 1">
      <joint name="pivot" type="hinge" axis="0 1 0" damping="0.05"/>
      <geom type="capsule" fromto="0 0 0 0 0 -0.5" size="0.01" mass="0.01"/>
      <geom type="sphere" pos="0 0 -0.5" size="0.04" mass="1" rgba="0.9 0.4 0.1 1"/>
    </body>
  </worldbody>
  <actuator><motor joint="pivot" ctrlrange="-{TORQUE_LIMIT} {TORQUE_LIMIT}"/></actuator>
</mujoco>
"""


def make_scene() -> tuple[mujoco.MjModel, mujoco.MjData]:
    model = mujoco.MjModel.from_xml_string(xml)
    return model, mujoco.MjData(model)


def upright_error(angle: np.ndarray) -> np.ndarray:
    """The angle away from the upright pose (pi), wrapped to -pi to pi (rad)."""
    return (angle - np.pi + np.pi) % (2 * np.pi) - np.pi
