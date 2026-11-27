# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b13_pose_read.py
import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

from rotation_tools import Rz, clean

xml = """
<mujoco>
  <worldbody>
    <body name="door" pos="1 0 0">
      <joint name="hinge" type="hinge" axis="0 0 1"/>
      <geom type="box" pos="0.4 0 1" size="0.4 0.02 1"/>
      <site name="knob" pos="0.7 -0.05 1"/>
    </body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)

# Two ways to find an id from a name
body_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "door")
print("mj_name2id:", body_id, "/ model.body('door').id:", model.body("door").id)
print("for a missing name:", mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "window"))

data.joint("hinge").qpos[0] = np.deg2rad(30)    # open the door 30 degrees
mujoco.mj_forward(model, data)

door = data.body("door")
print("door xpos :", clean(door.xpos))
print("door xquat:", clean(door.xquat, 4), "(w x y z)")
print("xmat == Rz(30)?", np.allclose(door.xmat.reshape(3, 3), Rz(30)))
print("xquat == scipy?", np.allclose(door.xquat, Rotation.from_matrix(Rz(30)).as_quat(scalar_first=True)))

knob_in_room = data.site("knob").xpos
knob_in_door = model.site("knob").pos             # position written relative to the door (blueprint)
by_hand = door.xpos + door.xmat.reshape(3, 3) @ knob_in_door     # chapter 2's T_room_door @ knob_in_door
print("knob site xpos:", clean(knob_in_room), "/ computed by hand:", clean(by_hand))
