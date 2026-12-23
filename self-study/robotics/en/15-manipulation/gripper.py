# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c15/%EC%A7%91%EA%B2%8C.py
"""Chapter 15: build a two-finger parallel gripper as MJCF fragments."""

FINGER_TRAVEL = 0.04     # how far one finger can open from the middle (m). The largest width is 8 cm
TCP = 0.06               # distance from the palm to the grasp point (TCP) (m): the middle of the finger tips


def gripper_body(position: str = "0 0 0", friction: float = 1.0) -> str:
    """The gripper (hand), reaching along +z of its parent body. The fingers face each other and slide along the y axis."""
    finger = """
      <body name="finger_{0}" pos="0 {1}0.006 0.02" gravcomp="1">
        <joint name="finger_{0}" type="slide" axis="0 {1}1 0" range="0 {2}" damping="10" armature="0.01"/>
        <geom name="pad_{0}" type="box" pos="0 0 0.03" size="0.01 0.006 0.03" friction="{3} 0.005 0.0001"
              mass="0.02" rgba="0.2 0.2 0.25 1"/>
        <site name="touch_{0}" type="box" pos="0 {4}0.006 0.03" size="0.011 0.002 0.031" rgba="0 0 0 0"/>
      </body>"""
    return f"""
    <body name="hand" pos="{position}" gravcomp="1">
    <geom name="palm" type="box" pos="0 0 0.01" size="0.02 0.05 0.01" mass="0.1" rgba="0.3 0.3 0.35 1"/>
    <site name="tcp" pos="0 0 {TCP}" size="0.006" rgba="1 0.2 0.2 1"/>
    <site name="wrist_ft" pos="0 0 0"/>{finger.format("l", "", FINGER_TRAVEL, friction, "-")}{finger.format("r", "-", FINGER_TRAVEL, friction, "")}
    </body>"""


def gripper_parts(grip_force: float = 10.0) -> str:
    """The constraint that couples the two fingers, the tendon that measures the opening width, the actuator and the sensors."""
    return f"""
  <equality><joint joint1="finger_l" joint2="finger_r"/></equality>
  <tendon>
    <fixed name="width"><joint joint="finger_l" coef="1"/><joint joint="finger_r" coef="1"/></fixed>
  </tendon>
  <actuator>
    <position name="grip" tendon="width" kp="2000" dampratio="1" ctrlrange="0 {2 * FINGER_TRAVEL}"
              forcelimited="true" forcerange="-{grip_force} {grip_force}"/>
  </actuator>
  <sensor>
    <touch name="touch_l" site="touch_l"/>
    <touch name="touch_r" site="touch_r"/>
    <tendonpos name="width" tendon="width"/>
    <force name="wrist_force" site="wrist_ft"/>
    <torque name="wrist_torque" site="wrist_ft"/>
  </sensor>"""
