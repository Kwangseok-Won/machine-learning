# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b05_geom_mass.py
import mujoco

xml = """
<mujoco>
  <worldbody>
    <body name="box"><geom type="box" size="0.1 0.1 0.1"/></body>
    <body name="ball"><geom type="sphere" size="0.1"/></body>
    <body name="rod"><geom type="capsule" fromto="0 0 0 0 0 0.5" size="0.02"/></body>
    <body name="foam_box"><geom type="box" size="0.1 0.1 0.1" density="20"/></body>
    <body name="steel_ball"><geom type="sphere" size="0.1" mass="30"/></body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
for name in ["box", "ball", "rod", "foam_box", "steel_ball"]:
    print(f"mass {model.body(name).mass[0]:7.3f} kg <- {name}")
print("box geom size:", model.geom(0).size, "-> side", 2 * model.geom(0).size[0], "m")
