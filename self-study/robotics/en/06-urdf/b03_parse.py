# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b03_parse.py
from pathlib import Path

import numpy as np
from urdf_parser_py.urdf import URDF

robot = URDF.from_xml_file(str(Path(__file__).with_name("two_link_arm.urdf")))
print("Root link:", robot.get_root())
print("Chain base -> tip:", robot.get_chain(robot.get_root(), "tip"))

for link in robot.links:
    present = [name for name, value in [("visual", link.visual), ("collision", link.collision),
                                        ("inertial", link.inertial)] if value is not None]
    mass = f", mass {link.inertial.mass}kg" if link.inertial else ""
    print(f"Link {link.name:9s}: {', '.join(present) or '(empty link)'}{mass}")

for joint in robot.joints:
    line = f"Joint {joint.name:9s}: {joint.type:8s} position {joint.origin.xyz}"
    if joint.limit and joint.type != "fixed":
        limits_deg = np.round(np.rad2deg([joint.limit.lower, joint.limit.upper]), 1)
        line += f", axis {joint.axis}, range {limits_deg[0]}~{limits_deg[1]} deg"
    print(line)
