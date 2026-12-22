# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EC%8B%A4%EC%8A%B5%EC%9E%A5%EB%A9%B4.py
"""Chapter 13 lab: a planar 3-joint arm on a table where three pillars stand. The arm scene of chapter 4, section 4.10, with one more link."""
import mujoco
import numpy as np

LINK_LENGTHS = (0.30, 0.25, 0.15)    # link lengths (m)
ARM_HEIGHT = 0.45                    # height of the plane the arm moves in (5 cm above the 0.4 m table top)
PILLARS = [(0.40, 0.12, 0.045),      # (x, y, radius) m, measured from the base
           (0.12, 0.40, 0.045),
           (0.42, -0.24, 0.045)]
JOINT_LIMITS = np.deg2rad([[-170, 170], [-150, 150], [-150, 150]])
START_POSE = np.deg2rad([-70.0, 25.0, 35.0])
GOAL_POSE = np.deg2rad([100.0, -115.0, 45.0])


def XML(kp: float = 50) -> str:
    L1, L2, L3 = LINK_LENGTHS
    pillar_xml = "".join(
        f'<geom name="pillar{i}" type="cylinder" pos="{x} {y} 0.5" size="{r} 0.1" rgba="0.8 0.45 0.3 1"/>'
        for i, (x, y, r) in enumerate(PILLARS))
    ranges = [" ".join(f"{v:.0f}" for v in np.rad2deg(limits)) for limits in JOINT_LIMITS]   # MJCF angles are in degrees by default
    return f"""
<mujoco model="3-joint arm between pillars">
  <option timestep="0.002" integrator="implicitfast"/>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.95 0.95 1" rgb2="0.6 0.7 0.8" width="256" height="256"/>
    <texture name="grid" type="2d" builtin="checker" rgb1="0.25 0.3 0.35" rgb2="0.75 0.75 0.75"
             width="256" height="256"/>
    <material name="floor_mat" texture="grid" texrepeat="8 8"/>
  </asset>
  <default>
    <joint type="hinge" axis="0 0 1" damping="0.05" limited="true"/>
    <position kp="{kp}" dampratio="1"/>
  </default>
  <worldbody>
    <light pos="0.3 -0.5 2.5" dir="0 0.2 -1"/>
    <camera name="top" pos="0.1 0 2.1" xyaxes="1 0 0 0 1 0"/>
    <camera name="overview" pos="1.0 -0.9 1.15" xyaxes="0.67 0.74 0 -0.37 0.34 0.87"/>
    <geom name="floor" type="plane" size="2 2 0.1" material="floor_mat"/>
    <geom name="table" type="box" pos="0.15 0 0.2" size="0.55 0.55 0.2" rgba="0.75 0.6 0.45 1"/>
    {pillar_xml}
    <body name="base" pos="0 0 {ARM_HEIGHT}">
      <geom type="cylinder" pos="0 0 -0.025" size="0.04 0.025" rgba="0.3 0.3 0.3 1" contype="0" conaffinity="0"/>
      <body name="link1">
        <joint name="j1" range="{ranges[0]}"/>
        <geom name="arm1" type="capsule" fromto="0 0 0 {L1} 0 0" size="0.02" mass="0.3" rgba="0.2 0.5 0.9 1"/>
        <body name="link2" pos="{L1} 0 0">
          <joint name="j2" range="{ranges[1]}"/>
          <geom name="arm2" type="capsule" fromto="0 0 0 {L2} 0 0" size="0.018" mass="0.2" rgba="0.2 0.7 0.5 1"/>
          <body name="link3" pos="{L2} 0 0">
            <joint name="j3" range="{ranges[2]}"/>
            <geom name="arm3" type="capsule" fromto="0 0 0 {L3} 0 0" size="0.016" mass="0.1" rgba="0.9 0.6 0.2 1"/>
            <site name="tip" pos="{L3} 0 0" size="0.012" rgba="1 0.2 0.2 1"/>
          </body>
        </body>
      </body>
    </body>
  </worldbody>
  <actuator>
    <position joint="j1"/><position joint="j2"/><position joint="j3"/>
  </actuator>
</mujoco>
"""


class CollisionChecker:
    """Ask MuJoCo for distances to see whether a pose is safe. Closer than the margin counts as a collision."""

    def __init__(self, margin: float = 0.03) -> None:
        self.model = mujoco.MjModel.from_xml_string(XML())
        self.data = mujoco.MjData(self.model)
        self.margin = margin
        arm = [self.model.geom(f"arm{i}").id for i in (1, 2, 3)]
        pillars = [self.model.geom(f"pillar{i}").id for i in range(len(PILLARS))]
        self.pairs = [(a, b) for a in arm for b in pillars] + [(arm[0], arm[2])]   # arm-pillar, upper arm-wrist
        self.n_checks = 0

    def distance(self, q: np.ndarray) -> float:
        """The shortest distance (m) between the pairs at pose q."""
        self.n_checks += 1
        self.data.qpos[:] = q
        mujoco.mj_kinematics(self.model, self.data)        # compute positions only (forces and contacts are skipped)
        return min(mujoco.mj_geomDistance(self.model, self.data, a, b, 1.0, None) for a, b in self.pairs)

    def in_collision(self, q: np.ndarray) -> bool:
        return self.distance(q) < self.margin

    def segment_in_collision(self, q1: np.ndarray, q2: np.ndarray, resolution: float = 0.03) -> bool:
        """Check the straight line in joint space every resolution (rad) (the same way as arm_cspace.py of section 13.1)."""
        count = int(np.ceil(np.linalg.norm(q2 - q1) / resolution)) + 1
        return any(self.in_collision(q1 + t * (q2 - q1)) for t in np.linspace(0, 1, count))
