# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/%EC%84%B8%EB%A1%9C%ED%8C%94.py
"""Chapter 12 practice: a planar two-joint arm that stands upright. Angle 0 is level, and positive lifts it up."""
from collections.abc import Callable

import mujoco
import numpy as np

L1, L2 = 0.30, 0.25                      # upper arm and forearm lengths (m), the same as the chapter 4 practice arm
TORQUE_LIMIT = np.array([20.0, 8.0])     # torque that the shoulder and elbow motors can produce (N·m)


def scene(payload: float = 0.0) -> str:
    """MJCF of the arm holding a payload (kg) at its tip. The base cylinder has collisions off so that the arm cannot hit it."""
    return f"""
<mujoco model="vertical two-joint arm">
  <option timestep="0.001" integrator="implicitfast"/>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.95 0.95 1" rgb2="0.6 0.7 0.8" width="256" height="256"/>
  </asset>
  <default><joint type="hinge" axis="0 -1 0" damping="0.5"/></default>
  <worldbody>
    <light pos="0 -1.5 2" dir="0 0.6 -1"/>
    <camera name="side" pos="0.1 -1.6 0.75" xyaxes="1 0 0 0 0 1"/>
    <geom type="plane" size="1 1 0.1" rgba="0.85 0.85 0.85 1"/>
    <body name="base" pos="0 0 0.8">
      <geom type="cylinder" fromto="0 0.06 0 0 0.03 0" size="0.04" rgba="0.3 0.3 0.3 1"
            contype="0" conaffinity="0"/>
      <body name="upper">
        <joint name="shoulder"/>
        <geom type="capsule" fromto="0 0 0 {L1} 0 0" size="0.025" mass="1.0" rgba="0.2 0.5 0.9 1"/>
        <body name="lower" pos="{L1} 0 0">
          <joint name="elbow"/>
          <geom type="capsule" fromto="0 0 0 {L2} 0 0" size="0.02" mass="0.6" rgba="0.2 0.7 0.5 1"/>
          <geom type="sphere" pos="{L2} 0 0" size="0.035" mass="{0.4 + payload}" rgba="0.9 0.3 0.2 1"/>
          <site name="tip" pos="{L2} 0 0"/>
        </body>
      </body>
    </body>
  </worldbody>
  <actuator>
    <motor name="shoulder" joint="shoulder" ctrlrange="-{TORQUE_LIMIT[0]} {TORQUE_LIMIT[0]}"/>
    <motor name="elbow" joint="elbow" ctrlrange="-{TORQUE_LIMIT[1]} {TORQUE_LIMIT[1]}"/>
  </actuator>
</mujoco>
"""


def run(controllers: list[Callable], target: Callable[[float], np.ndarray], duration: float,
        gravity_comp: bool = False, payload: float = 0.0, period: float = 0.01,
        start: tuple[float, float] = (-np.pi / 2, 0.0)) -> dict[str, np.ndarray]:
    """Give each joint its own controller(target, measured_angle, feedforward) and set the torques every period.

    If gravity_comp is true, qfrc_bias computed with an arm model that does not know the payload is added as feedforward.
    """
    model = mujoco.MjModel.from_xml_string(scene(payload))        # the real arm (it may be holding a payload)
    data = mujoco.MjData(model)
    known_model = mujoco.MjModel.from_xml_string(scene())         # the arm that the controller knows
    known_data = mujoco.MjData(known_model)
    data.qpos[:] = start
    mujoco.mj_forward(model, data)
    log = {"time": [], "target": [], "angle": [], "torque": [], "tip": []}
    for k in range(round(duration / period)):
        t = k * period
        target_value = target(t)
        feedforward = np.zeros(2)
        if gravity_comp:
            known_data.qpos[:], known_data.qvel[:] = data.qpos, data.qvel
            mujoco.mj_forward(known_model, known_data)
            feedforward = known_data.qfrc_bias.copy()
        torque = [controller(target_value[i], data.qpos[i], feedforward[i]) for i, controller in enumerate(controllers)]
        data.ctrl[:] = torque
        for name, value in zip(log, [t, target_value, data.qpos.copy(), np.clip(torque, -TORQUE_LIMIT, TORQUE_LIMIT),
                                     data.site("tip").xpos[[0, 2]].copy()]):
            log[name].append(value)
        for _ in range(round(period / model.opt.timestep)):
            mujoco.mj_step(model, data)
        mujoco.mj_forward(model, data)         # bring the tip position in line with the state after the steps
    return {name: np.array(values) for name, values in log.items()}
