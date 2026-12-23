# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c15/%EC%A7%91%EA%B2%8C%EC%8B%9C%ED%97%98%EC%9E%A5%EB%A9%B4.py
"""Chapter 15: a test bench where only the gripper moves up and down. Pick up the box on the table."""
import mujoco

from gripper import FINGER_TRAVEL, gripper_body, gripper_parts

TABLE_HEIGHT = 0.4
BOX_HEIGHT = 0.05


def bench_xml(grip_force: float = 10.0, box_mass: float = 0.2, box_x: float = 0.0, box_y: float = 0.0,
              option: str = 'cone="elliptic" impratio="10"', coupled: bool = True, lift_kp: float = 2000) -> str:
    """The gripper goes up and down on one vertical slide joint (lift). At lift = 0 the TCP is at the height of the box center."""
    parts = gripper_parts(grip_force)
    if not coupled:
        parts = parts.replace('<equality><joint joint1="finger_l" joint2="finger_r"/></equality>', "")
    tcp_start = TABLE_HEIGHT + BOX_HEIGHT / 2
    return f"""
<mujoco>
  <option timestep="0.002" integrator="implicitfast" {option}/>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.95 0.95 1" rgb2="0.6 0.7 0.8" width="256" height="256"/>
  </asset>
  <worldbody>
    <light pos="-0.6 -0.3 1.2" dir="0.6 0.3 -0.8"/>
    <geom name="table" type="box" pos="0 0 0.2" size="0.3 0.3 0.2" friction="0.5 0.005 0.0001" rgba="0.75 0.6 0.45 1"/>
    <body name="lifter" pos="0 0 {tcp_start + 0.06}" quat="0 1 0 0" gravcomp="1">
      <joint name="lift" type="slide" axis="0 0 -1"/>
      {gripper_body()}
    </body>
    <body name="box" pos="{box_x} {box_y} {tcp_start}">
      <freejoint/>
      <geom name="box" type="box" size="0.04 0.025 {BOX_HEIGHT / 2}" mass="{box_mass}" friction="0.5 0.005 0.0001"
            rgba="0.95 0.75 0.1 1"/>
    </body>
  </worldbody>
  <actuator><position name="lift" joint="lift" kp="{lift_kp}" dampratio="1"/></actuator>
  {parts}
</mujoco>"""


def make_bench(**settings) -> tuple[mujoco.MjModel, mujoco.MjData]:
    """Build the bench and start with the gripper wide open."""
    model = mujoco.MjModel.from_xml_string(bench_xml(**settings))
    data = mujoco.MjData(model)
    for finger in ("finger_l", "finger_r"):
        data.joint(finger).qpos = FINGER_TRAVEL
    data.ctrl[model.actuator("grip").id] = 2 * FINGER_TRAVEL
    mujoco.mj_forward(model, data)
    return model, data


def run_for(model, data, seconds: float, every_step=None) -> None:
    """Let the simulation run for the given seconds. If every_step(data) is given, call it at every step."""
    t_end = data.time + seconds
    while data.time < t_end - 1e-9:
        if every_step is not None:
            every_step(data)
        mujoco.mj_step(model, data)


def lift(model, data, height: float, seconds: float = 1.0) -> None:
    """Move the gripper smoothly (3s² - 2s³) from its present height to 'height' (m) in the given seconds, then wait 0.5 s."""
    start_time, start_height = data.time, data.ctrl[model.actuator("lift").id]

    def one_step(d) -> None:
        s = min((d.time - start_time) / seconds, 1.0)
        d.ctrl[model.actuator("lift").id] = start_height + (height - start_height) * (3 * s**2 - 2 * s**3)

    run_for(model, data, seconds + 0.5, one_step)
