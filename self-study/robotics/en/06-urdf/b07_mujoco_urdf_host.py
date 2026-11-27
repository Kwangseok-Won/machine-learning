# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b07_mujoco_urdf_host.py
from pathlib import Path

import mujoco

text = Path(__file__).with_name("two_link_arm.urdf").read_text()
model = mujoco.MjModel.from_xml_string(text)               # MuJoCo reads URDF directly too
print("Bodies:", [model.body(i).name for i in range(model.nbody)])
print("Joints:", [model.joint(i).name for i in range(model.njnt)], "/ range (rad):", model.jnt_range[1].round(3))
print("Number of geoms:", model.ngeom, "/ masses (kg):", model.body_mass.round(3))

# Slip in MuJoCo-only settings that say: do not throw away visual, and do not merge fixed bodies
settings = '<robot name="two_link_arm">\n  <mujoco><compiler discardvisual="false" fusestatic="false"/></mujoco>'
model2 = mujoco.MjModel.from_xml_string(text.replace('<robot name="two_link_arm">', settings))
print("Bodies with the settings:", [model2.body(i).name for i in range(model2.nbody)], "/ number of geoms:", model2.ngeom)

# What if the upper arm's inertial is left out?
stripped = text.split("<inertial>", 1)[0] + text.split("</inertial>", 1)[1]
model3 = mujoco.MjModel.from_xml_string(stripped)
upper_arm = model3.body("upper_arm")
print(f"Upper arm without inertial -> mass {upper_arm.mass[0]:.3f}kg, inertia {upper_arm.inertia.round(5)}")
