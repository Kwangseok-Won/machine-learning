# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/%EC%83%81%EC%9E%90%EC%9E%A5%EB%A9%B4.py (the course repository keeps this file as src/01-what-is-a-robot/box_scene.py, the same text at commit 5a0a40f)
"""Chapter 1's first taste of MuJoCo: one box that falls from 1 m above the floor."""
BOX_XML = """
<mujoco>
  <option timestep="0.002"/>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.7 0.8 0.95" rgb2="1 1 1" width="256" height="256"/>
    <texture name="grid" type="2d" builtin="checker" rgb1="0.9 0.9 0.9" rgb2="0.75 0.75 0.75"
             width="256" height="256"/>
    <material name="grid" texture="grid" texrepeat="20 20"/>
  </asset>
  <worldbody>
    <light pos="0 -1 3" dir="0 0.3 -1"/>
    <geom name="floor" type="plane" size="5 5 0.1" material="grid"/>
    <body name="box" pos="0 0 1">
      <freejoint/>
      <geom type="box" size="0.1 0.1 0.1" rgba="0.9 0.5 0.1 1"/>
    </body>
    <camera name="side" pos="0 -2 0.55" xyaxes="1 0 0 0 0.05 1"/>
  </worldbody>
</mujoco>
"""
