# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/%EC%A3%BC%ED%96%89%EC%9E%A5%EB%A9%B4.py
"""Chapter 14: a MuJoCo scene with a two-wheeled robot in a room like chapter 11's, and a 2D lidar."""
import mujoco
import numpy as np

from motion_tools import WHEEL_BASE, WHEEL_RADIUS

# Objects with group="1" appeared after the map was made, so the map does not have them (a person walking by, a box someone left)
ROOM_XML = f"""
<mujoco>
  <option timestep="0.002" integrator="implicitfast"/>
  <visual><headlight ambient="0.3 0.3 0.3" diffuse="0.3 0.3 0.3" specular="0 0 0"/></visual>
  <default><geom rgba="0.55 0.57 0.62 1"/></default>
  <worldbody>
    <light pos="5 4 10" dir="0 0 -1" directional="true" diffuse="0.45 0.45 0.45" specular="0 0 0"/>
    <geom type="plane" pos="5 4 0" size="5.6 4.6 0.1" rgba="0.92 0.92 0.88 1"/>
    <geom type="box" pos="5 -0.1 0.5" size="5.2 0.1 0.5"/>
    <geom type="box" pos="5 8.1 0.5" size="5.2 0.1 0.5"/>
    <geom type="box" pos="-0.1 4 0.5" size="0.1 4 0.5"/>
    <geom type="box" pos="10.1 4 0.5" size="0.1 4 0.5"/>
    <geom type="box" pos="5 4 0.5" size="2 1 0.5" rgba="0.45 0.5 0.6 1"/>
    <geom type="box" pos="1.1 4 0.5" size="1.1 0.05 0.5"/>
    <geom type="cylinder" pos="0.7 0.7 0.5" size="0.25 0.5" rgba="0.8 0.45 0.3 1"/>
    <geom type="cylinder" pos="5 0.6 0.5" size="0.2 0.5" rgba="0.8 0.45 0.3 1"/>
    <geom type="cylinder" pos="9.2 6.2 0.5" size="0.3 0.5" rgba="0.8 0.45 0.3 1"/>
    <geom type="box" pos="2.6 7.6 0.4" size="0.6 0.3 0.4" rgba="0.6 0.5 0.35 1"/>
    <geom type="box" pos="8.9 0.5 0.4" size="0.4 0.4 0.4" rgba="0.6 0.5 0.35 1"/>
    <geom type="box" pos="7.4 7.7 0.4" size="0.3 0.2 0.4" rgba="0.6 0.5 0.35 1"/>
    <geom name="box" type="box" pos="8.5 4 0.3" size="1.5 0.25 0.3" group="1" rgba="0.85 0.2 0.2 1"/>
    <body name="person" mocap="true" pos="5.6 2 0">
      <geom type="cylinder" size="0.2 0.8" pos="0 0 0.8" group="1" rgba="0.3 0.4 0.9 1"/>
    </body>
    <body name="robot" pos="1.5 1.5 0.05">
      <freejoint/>
      <geom type="cylinder" size="0.18 0.03" pos="0 0 0.03" mass="2" rgba="0.2 0.6 0.3 1"/>
      <geom type="box" size="0.05 0.03 0.02" pos="0.12 0 0.08" mass="0.01" rgba="0.95 0.95 0.95 1"/>
      <geom type="sphere" size="0.02" pos="0.13 0 -0.026" condim="1" mass="0.02"/>
      <geom type="sphere" size="0.02" pos="-0.13 0 -0.026" condim="1" mass="0.02"/>
      <body name="left_wheel" pos="0 {WHEEL_BASE / 2} 0">
        <joint name="left" type="hinge" axis="0 1 0" armature="0.001"/>
        <geom type="cylinder" size="{WHEEL_RADIUS} 0.01" euler="90 0 0" mass="0.2" rgba="0.2 0.2 0.2 1"/>
      </body>
      <body name="right_wheel" pos="0 {-WHEEL_BASE / 2} 0">
        <joint name="right" type="hinge" axis="0 1 0" armature="0.001"/>
        <geom type="cylinder" size="{WHEEL_RADIUS} 0.01" euler="90 0 0" mass="0.2" rgba="0.2 0.2 0.2 1"/>
      </body>
    </body>
  </worldbody>
  <actuator>
    <velocity name="left" joint="left" kv="2" ctrlrange="-12 12" forcerange="-3 3"/>
    <velocity name="right" joint="right" kv="2" ctrlrange="-12 12" forcerange="-3 3"/>
  </actuator>
</mujoco>
"""

LIDAR_HEIGHT = 0.3       # m. fire above the robot body (0.11 m high)
LIDAR_MAX_RANGE = 6.0    # m


def make_scene(robot_pose=(1.5, 1.5, 0.0), extra_xml: str = "") -> tuple[mujoco.MjModel, mujoco.MjData]:
    """extra_xml: to place more objects that are not on the map (with group="1")."""
    model = mujoco.MjModel.from_xml_string(ROOM_XML.replace("</worldbody>", extra_xml + "</worldbody>"))
    data = mujoco.MjData(model)
    x, y, theta = robot_pose
    data.qpos[:7] = [x, y, 0.05, np.cos(theta / 2), 0, 0, np.sin(theta / 2)]
    mujoco.mj_forward(model, data)
    return model, data


def robot_pose(data: mujoco.MjData) -> np.ndarray:
    """The true pose (x, y, θ) that MuJoCo knows."""
    w, x, y, z = data.qpos[3:7]
    return np.array([data.qpos[0], data.qpos[1], np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))])


def lidar_points(model: mujoco.MjModel, data: mujoco.MjData, count: int = 120) -> np.ndarray:
    """Measure one full turn around the robot and return the hit points in the room frame (Nx2)."""
    x, y, theta = robot_pose(data)
    angles = theta + np.arange(count) * 2 * np.pi / count
    directions = np.stack([np.cos(angles), np.sin(angles), np.zeros(count)], axis=1)
    ranges = np.zeros(count)
    geom_ids = np.zeros(count, dtype=np.int32)
    mujoco.mj_multiRay(model, data, np.array([x, y, LIDAR_HEIGHT]), directions.ravel(), None, True,
                       model.body("robot").id, geom_ids, ranges, None, count, LIDAR_MAX_RANGE)
    hit = (ranges > 0) & (ranges <= LIDAR_MAX_RANGE)
    return np.column_stack([x + ranges[hit] * np.cos(angles[hit]), y + ranges[hit] * np.sin(angles[hit])])
