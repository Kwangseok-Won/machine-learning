# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/%ED%8C%94%EC%9E%A5%EB%A9%B4.py
"""Chapter 4 lab: a planar 2-joint arm on a table, and a small box."""
import numpy as np

L1, L2 = 0.30, 0.25                 # upper arm and forearm lengths (m)
ARM_HEIGHT = 0.45                   # height of the plane the arm moves in (5 cm above the 0.4 m table top)

XML = f"""
<mujoco model="planar 2-joint arm">
  <option timestep="0.002" integrator="implicitfast"/>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.95 0.95 1" rgb2="0.6 0.7 0.8" width="256" height="256"/>
    <texture name="grid" type="2d" builtin="checker" rgb1="0.25 0.3 0.35" rgb2="0.75 0.75 0.75"
             width="256" height="256"/>
    <material name="floor_mat" texture="grid" texrepeat="8 8"/>
  </asset>
  <default>
    <joint type="hinge" axis="0 0 1" damping="0.05"/>
    <geom friction="0.6 0.005 0.0001"/>
    <position kp="50" dampratio="1" ctrlrange="-3.14 3.14"/>
  </default>
  <worldbody>
    <light pos="0.3 -0.5 2.5" dir="0 0.2 -1"/>
    <camera name="overview" pos="1.0 1.1 1.05" xyaxes="-0.785 0.62 0 -0.31 -0.393 0.866"/>
    <geom name="floor" type="plane" size="2 2 0.1" material="floor_mat"/>
    <geom name="table" type="box" pos="0.3 0 0.2" size="0.4 0.35 0.2" rgba="0.75 0.6 0.45 1"/>
    <body name="base" pos="0 0 {ARM_HEIGHT}">
      <geom type="cylinder" pos="0 0 -0.025" size="0.04 0.025" rgba="0.3 0.3 0.3 1" contype="0" conaffinity="0"/>
      <body name="upper">
        <joint name="shoulder"/>
        <geom type="capsule" fromto="0 0 0 {L1} 0 0" size="0.02" mass="0.3" rgba="0.2 0.5 0.9 1"/>
        <body name="lower" pos="{L1} 0 0">
          <joint name="elbow"/>
          <geom type="capsule" fromto="0 0 0 {L2} 0 0" size="0.018" mass="0.2" rgba="0.2 0.7 0.5 1"/>
          <site name="tip" pos="{L2} 0 0" size="0.012" rgba="1 0.2 0.2 1"/>
        </body>
      </body>
    </body>
    <body name="block" pos="0.4 0.15 0.43">
      <freejoint name="block"/>
      <geom name="block" type="box" size="0.03 0.03 0.03" mass="0.1" rgba="0.95 0.75 0.1 1"/>
    </body>
  </worldbody>
  <actuator>
    <position name="shoulder" joint="shoulder"/>
    <position name="elbow" joint="elbow"/>
  </actuator>
</mujoco>
"""


def tip_position(shoulder: float, elbow: float) -> np.ndarray:
    """Chapter 3 forward kinematics: tip (x, y) from the joint angles (rad), relative to the arm base."""
    return np.array([L1 * np.cos(shoulder) + L2 * np.cos(shoulder + elbow),
                     L1 * np.sin(shoulder) + L2 * np.sin(shoulder + elbow)])
