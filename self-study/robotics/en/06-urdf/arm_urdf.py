# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/%ED%8C%94URDF.py
"""Turn EXAMPLE_ARM from arm_tools.py into URDF text. The URDF version of chapter 3's arm_model.py (MJCF)."""
from arm_tools import EXAMPLE_ARM, TIP_POSITION

RADIUS = 0.02         # radius of the link rods (m)
LINEAR_DENSITY = 2.0          # mass per metre of link (kg/m). A value chosen for the example


def cylinder_inertia(mass: float, length: float) -> tuple[float, float, float]:
    """Inertia (ixx, iyy, izz) about the center of mass of a solid cylinder along the z axis."""
    transverse = mass * (3 * RADIUS**2 + length**2) / 12
    return transverse, transverse, mass * RADIUS**2 / 2


def link(name: str, length: float) -> str:
    """A rod link that extends length along the z axis. Writes the visual shape, the collision shape and the mass together."""
    mass = LINEAR_DENSITY * length
    ixx, iyy, izz = cylinder_inertia(mass, length)
    center = f'<origin xyz="0 0 {length / 2:g}"/>'
    geometry = f'<geometry><cylinder radius="{RADIUS}" length="{length:g}"/></geometry>'
    return (f'  <link name="{name}">\n'
            f'    <visual>{center}{geometry}</visual>\n'
            f'    <collision>{center}{geometry}</collision>\n'
            f'    <inertial>{center}<mass value="{mass:g}"/>\n'
            f'      <inertia ixx="{ixx:.6g}" ixy="0" ixz="0" iyy="{iyy:.6g}" iyz="0" izz="{izz:.6g}"/></inertial>\n'
            f'  </link>')


def joint(name: str, parent: str, child: str, position, axis=None) -> str:
    """A revolute joint if there is an axis, otherwise a fixed joint."""
    xyz = " ".join(f"{value:g}" for value in position)
    lines = [f'  <joint name="{name}" type="{"revolute" if axis else "fixed"}">',
             f'    <parent link="{parent}"/><child link="{child}"/>',
             f'    <origin xyz="{xyz}" rpy="0 0 0"/>']
    if axis:
        lines += [f'    <axis xyz="{" ".join(f"{value:g}" for value in axis)}"/>',
                  '    <limit lower="-3.14159" upper="3.14159" effort="10" velocity="2"/>']
    return "\n".join(lines + ["  </joint>"])


def URDF(arm=EXAMPLE_ARM, tip=TIP_POSITION) -> str:  # noqa: N802
    """base (base_link) -> link1 ... link6 -> tip. Joint i connects link(i-1) and link(i)."""
    lengths = [position[2] for _, position, _ in arm] + [tip[2]]     # every link of this arm points along z
    parts = [link("base_link", lengths[0])]
    for i, (_, position, axis) in enumerate(arm, start=1):
        parent = "base_link" if i == 1 else f"link{i - 1}"
        parts += [joint(f"joint{i}", parent, f"link{i}", position, axis), link(f"link{i}", lengths[i])]
    parts += [joint("tip_joint", f"link{len(arm)}", "tip", tip), '  <link name="tip"/>']
    return '<?xml version="1.0"?>\n<robot name="arm6">\n' + "\n".join(parts) + "\n</robot>\n"
