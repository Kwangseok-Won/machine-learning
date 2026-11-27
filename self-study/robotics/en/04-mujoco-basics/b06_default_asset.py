# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b06_default_asset.py
import mujoco

xml = """
<mujoco>
  <default>
    <geom friction="0.8 0.005 0.0001" rgba="0.6 0.6 0.6 1"/>
    <default class="ice">
      <geom friction="0.05 0.005 0.0001" rgba="0.7 0.9 1 1"/>
    </default>
  </default>
  <asset>
    <texture name="grid" type="2d" builtin="checker" rgb1="0.2 0.3 0.4" rgb2="0.8 0.8 0.8" width="256" height="256"/>
    <material name="floor_mat" texture="grid" texrepeat="4 4"/>
  </asset>
  <worldbody>
    <geom name="floor" type="plane" size="2 2 0.1" material="floor_mat"/>
    <body name="wood_box" pos="0 0 0.1"><geom name="wood" type="box" size="0.1 0.1 0.1"/></body>
    <body name="ice_box" pos="0.5 0 0.1"><geom name="ice" class="ice" type="box" size="0.1 0.1 0.1"/></body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
for name in ["floor", "wood", "ice"]:
    g = model.geom(name)
    print(f"{name}: friction {g.friction[0]:.2f}, color {g.rgba.round(2)}, material id {int(g.matid[0])}")
