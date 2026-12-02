# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/%EB%A1%9C%EB%B4%87%ED%8C%94%EC%9E%A5%EB%A9%B4.py
"""Chapter 10 hands-on: a vertical planar two-link arm on a wall (0.4 m and 0.3 m from chapter 3's two_link.py) and a see-through arm that shows the target."""
from two_link import FOREARM, UPPER_ARM


def arm_body(name: str, rgba: str, solid: bool) -> str:
    """Joint axes are -y: seen from the front (the -y side) the joints turn counterclockwise in the plane with x right and z up."""
    contact = "" if solid else ' contype="0" conaffinity="0"'
    return f"""
    <body name="{name}_upper_arm" pos="0 0 1.2" gravcomp="1">
      <joint name="{name}_shoulder" type="hinge" axis="0 -1 0" damping="0.5"/>
      <geom type="capsule" fromto="0 0 0 {UPPER_ARM} 0 0" size="0.035" rgba="{rgba}"{contact}/>
      <body name="{name}_forearm" pos="{UPPER_ARM} 0 0" gravcomp="1">
        <joint name="{name}_elbow" type="hinge" axis="0 -1 0" damping="0.5"/>
        <geom type="capsule" fromto="0 0 0 {FOREARM} 0 0" size="0.03" rgba="{rgba}"{contact}/>
      </body>
    </body>"""


XML = f"""
<mujoco>
  <option timestep="0.002"/>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.95 0.95 1" rgb2="0.6 0.7 0.8" width="256" height="256"/>
  </asset>
  <worldbody>
    <light pos="0 -2 3" dir="0 0.5 -1"/>
    <camera name="front" pos="0.2 -1.7 1.45" xyaxes="1 0 0 0 0 1"/>
    <geom type="box" pos="-0.06 0.05 1.0" size="0.04 0.04 0.3" rgba="0.4 0.4 0.4 1"/>
    {arm_body("robot", "0.2 0.5 0.9 1", True)}
    {arm_body("target", "1 0.55 0.1 0.45", False)}
  </worldbody>
  <actuator>
    <position joint="robot_shoulder" kp="100" dampratio="1"/>
    <position joint="robot_elbow" kp="100" dampratio="1"/>
  </actuator>
</mujoco>"""
