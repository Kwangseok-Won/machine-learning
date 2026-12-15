# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/%EC%A7%84%EC%9E%90%EC%9E%A5%EB%A9%B4.py
"""Chapter 12: a pendulum turned by a single motor. Angle 0 is straight down; the units are rad and N·m."""
from collections.abc import Callable

import mujoco
import numpy as np

XML = """
<mujoco>
  <option timestep="0.001"/>
  <worldbody>
    <body pos="0 0 1">
      <joint name="pivot" type="hinge" axis="0 1 0" damping="0.02"/>
      <geom type="capsule" fromto="0 0 0 0 0 -0.5" size="0.01" mass="0.01"/>
      <geom type="sphere" pos="0 0 -0.5" size="0.04" mass="1"/>
    </body>
  </worldbody>
  <actuator><motor name="motor" joint="pivot" ctrlrange="-50 50"/></actuator>
</mujoco>
"""


def run(controller: Callable, target: float | Callable[[float], float], duration: float = 3.0,
        period: float = 0.01, noise: float = 0.0, torque_limit: float = 50.0,
        seed: int = 0) -> dict[str, np.ndarray]:
    """Every period, measure the angle, ask controller(target, measured_angle) and hold its torque until the next period."""
    model = mujoco.MjModel.from_xml_string(XML)
    model.actuator_ctrlrange[0] = [-torque_limit, torque_limit]     # the range of torque the motor can produce
    data = mujoco.MjData(model)
    rng = np.random.default_rng(seed)
    steps_per_period = round(period / model.opt.timestep)
    log = {"time": [], "target": [], "angle": [], "measured_angle": [], "request": [], "torque": []}
    for k in range(round(duration / period)):
        t = k * period
        target_value = target(t) if callable(target) else target
        angle = data.qpos[0]
        measured_angle = angle + rng.normal(0, noise) if noise > 0 else angle
        request = controller(target_value, measured_angle)
        data.ctrl[0] = request                 # MuJoCo clips the part beyond the limit with ctrlrange
        actual = float(np.clip(request, -torque_limit, torque_limit))
        for name, value in zip(log, [t, target_value, angle, measured_angle, request, actual]):
            log[name].append(value)
        for _ in range(steps_per_period):
            mujoco.mj_step(model, data)
    return {name: np.array(values) for name, values in log.items()}
