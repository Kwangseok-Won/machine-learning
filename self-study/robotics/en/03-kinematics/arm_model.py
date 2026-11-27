# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/%ED%8C%94%EB%AA%A8%EB%8D%B8.py
"""Turn EXAMPLE_ARM from arm_tools.py into a MuJoCo model text (MJCF). Chapter 4 covers MJCF syntax in detail."""
from arm_tools import EXAMPLE_ARM, TIP_POSITION


def fmt(vector) -> str:
    return " ".join(str(float(value)) for value in vector)


def MJCF(arm=EXAMPLE_ARM, tip=TIP_POSITION) -> str:  # noqa: N802
    """One body per joint: position relative to the parent (pos), rotation axis (joint), rod to the next joint (geom)."""
    bodies = []
    for i, (_, position, axis) in enumerate(arm):
        next_position = arm[i + 1][1] if i + 1 < len(arm) else tip
        bodies.append(f'<body name="link{i + 1}" pos="{fmt(position)}">'
                      f'<joint name="joint{i + 1}" type="hinge" axis="{fmt(axis)}"/>'
                      f'<geom type="capsule" fromto="0 0 0 {fmt(next_position)}" size="0.02" rgba="0.8 0.5 0.2 1"/>')
    tip_site = f'<site name="tip" pos="{fmt(tip)}" size="0.015" rgba="0.1 0.3 0.9 1"/>'
    return f"""
<mujoco>
  <worldbody>
    <light pos="0 -1 2" dir="0 0.5 -1"/>
    <geom type="plane" size="1 1 0.1" rgba="0.9 0.9 0.9 1"/>
    <geom type="cylinder" fromto="0 0 0 {fmt(arm[0][1])}" size="0.05" rgba="0.3 0.3 0.3 1"/>
    {"".join(bodies)}{tip_site}{"</body>" * len(arm)}
  </worldbody>
</mujoco>"""
