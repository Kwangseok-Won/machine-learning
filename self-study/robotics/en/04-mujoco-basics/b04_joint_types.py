# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b04_joint_types.py
import mujoco

xml = """
<mujoco>
  <worldbody>
    <body name="door" pos="0 0 1">
      <joint name="hinge" type="hinge" axis="0 0 1"/><geom type="box" size="0.3 0.02 0.5"/></body>
    <body name="drawer" pos="1 0 1">
      <joint name="rail" type="slide" axis="1 0 0"/><geom type="box" size="0.2 0.2 0.1"/></body>
    <body name="eyeball" pos="2 0 1">
      <joint name="ball_joint" type="ball"/><geom type="sphere" size="0.1"/></body>
    <body name="die" pos="3 0 1">
      <freejoint name="free"/><geom type="box" size="0.05 0.05 0.05"/></body>
    <body name="shelf" pos="4 0 1"><geom type="box" size="0.3 0.1 0.02"/></body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
for j in range(model.njnt):
    joint = model.joint(j)
    kind = mujoco.mjtJoint(int(joint.type[0])).name          # e.g. 'mjJNT_HINGE'
    start = int(joint.qposadr[0])
    end = int(model.jnt_qposadr[j + 1]) if j + 1 < model.njnt else model.nq
    print(f"{kind:12s} qpos[{start}:{end}] ({end - start} slots), qvel from index {int(joint.dofadr[0])} <- {joint.name}")
print("total nq =", model.nq, "/ nv =", model.nv)
print("joints on the shelf:", int(model.body("shelf").jntnum[0]))
