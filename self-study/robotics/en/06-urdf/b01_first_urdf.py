# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b01_first_urdf.py
from urdf_parser_py.urdf import URDF

# Two links and one revolute joint between them: only the first joint (waist) of chapter 3's example arm
text = """
<robot name="waist_only">
  <link name="base_link"/>
  <link name="link1"/>
  <joint name="joint1" type="revolute">
    <parent link="base_link"/>
    <child link="link1"/>
    <origin xyz="0 0 0.1" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-3.14" upper="3.14" effort="10" velocity="2"/>
  </joint>
</robot>
"""
robot = URDF.from_xml_string(text)
joint = robot.joints[0]
print("Robot name:", robot.name)
print("Links:", [link.name for link in robot.links])
print(f"Joint {joint.name}: {joint.type}, {joint.parent} -> {joint.child}")
print("  fixed position xyz:", joint.origin.xyz, "/ rotation axis:", joint.axis)
print("The same joint in chapter 3: ('waist', [0, 0, 0.10], [0, 0, 1])")
