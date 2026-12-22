# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b18_joint_dof.py
import mujoco

# A body fitted with each of the four joint types in turn. nq is how many numbers write the pose, nv how many directions it can move in (degrees of freedom)
JOINT_TYPES = {"hinge (revolute)": '<joint type="hinge"/>', "slide (prismatic)": '<joint type="slide"/>',
               "ball (spherical)": '<joint type="ball"/>', "free (floating)": "<freejoint/>"}
for name, joint in JOINT_TYPES.items():
    xml = f"""<mujoco><worldbody><body>{joint}
              <geom type="sphere" size="0.1"/></body></worldbody></mujoco>"""
    model = mujoco.MjModel.from_xml_string(xml)
    print(f"{name}: numbers nq={model.nq}, degrees of freedom nv={model.nv}")
