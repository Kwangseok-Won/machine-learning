# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b06_inertia.py
from pathlib import Path

from urdf_parser_py.urdf import URDF

robot = URDF.from_xml_file(str(Path(__file__).with_name("two_link_arm.urdf")))


def cylinder_inertia(mass: float, radius: float, length: float) -> tuple[float, float]:
    """Inertia of a solid cylinder about its center of mass: (about the long axis, about an axis perpendicular to it)."""
    return mass * radius**2 / 2, mass * (3 * radius**2 + length**2) / 12


for name in ["upper_arm", "forearm"]:
    link = robot.link_map[name]
    geometry = link.collision.geometry                     # size of the collision shape (a cylinder)
    inertia = link.inertial.inertia
    axial, transverse = cylinder_inertia(link.inertial.mass, 0.02, geometry.length)   # rod radius 0.02 m
    print(f"{name}: mass {link.inertial.mass}kg, center of mass {link.inertial.origin.xyz}")
    print(f"  formula ixx {axial:.5f}, iyy=izz {transverse:.5f}")
    print(f"  URDF    ixx {inertia.ixx:.5f}, iyy=izz {inertia.iyy:.5f}")
