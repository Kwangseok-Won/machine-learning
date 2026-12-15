# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EB%B0%A9%EC%9E%A5%EB%A9%B4.py (the same file as chapter 11's; this rewrite is ../11-slam/room_scene.py line for line)
"""Chapter 11: a room with walls and pillars, and a 2D lidar imitated with MuJoCo ray casting."""
import mujoco
import numpy as np

# A room 10 m x 8 m on the inside. The robot drives one lap around the island in the middle
ROOM_XML = """
<mujoco>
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
    <geom type="cylinder" pos="0.7 0.7 0.5" size="0.25 0.5" rgba="0.8 0.45 0.3 1"/>
    <geom type="cylinder" pos="5 0.6 0.5" size="0.2 0.5" rgba="0.8 0.45 0.3 1"/>
    <geom type="cylinder" pos="9.2 4.3 0.5" size="0.3 0.5" rgba="0.8 0.45 0.3 1"/>
    <geom type="cylinder" pos="0.7 5.3 0.5" size="0.2 0.5" rgba="0.8 0.45 0.3 1"/>
    <geom type="box" pos="2.6 7.6 0.4" size="0.6 0.3 0.4" rgba="0.6 0.5 0.35 1"/>
    <geom type="box" pos="8.9 0.5 0.4" size="0.4 0.4 0.4" rgba="0.6 0.5 0.35 1"/>
    <geom type="box" pos="7.4 7.7 0.4" size="0.3 0.2 0.4" rgba="0.6 0.5 0.35 1"/>
    <body name="robot" mocap="true">
      <geom type="cylinder" size="0.2 0.1" pos="0 0 0.1" rgba="0.2 0.6 0.3 1"/>
      <geom type="box" size="0.08 0.04 0.03" pos="0.14 0 0.22" rgba="0.95 0.95 0.95 1"/>
    </body>
  </worldbody>
</mujoco>
"""

N_RAYS = 180                                    # default: one full turn measured at 2-degree spacing
MAX_RANGE = 8.0                                 # m. Walls farther than this do not return
LIDAR_HEIGHT = 0.3                              # m. Rays are cast parallel to the floor


def make_room() -> tuple[mujoco.MjModel, mujoco.MjData]:
    model = mujoco.MjModel.from_xml_string(ROOM_XML)
    return model, mujoco.MjData(model)


def place_robot(model: mujoco.MjModel, data: mujoco.MjData, pose) -> None:
    """Move the robot, a mocap body, to the pose (x, y, θ)."""
    x, y, angle = pose
    data.mocap_pos[0] = [x, y, 0.0]
    data.mocap_quat[0] = [np.cos(angle / 2), 0.0, 0.0, np.sin(angle / 2)]   # rotation about z, [w x y z]
    mujoco.mj_forward(model, data)


def ray_angles(count: int) -> np.ndarray:
    """Ray directions (rad): start at the robot's front (+x) and go counterclockwise at equal spacing."""
    return np.arange(count) * 2 * np.pi / count


def lidar_scan(model: mujoco.MjModel, data: mujoco.MjData, pose,
               rng: np.random.Generator | None = None, noise: float = 0.0,
               count: int = N_RAYS) -> np.ndarray:
    """Ranges (m) of one full turn measured at the pose (x, y, θ). A ray that does not return is nan."""
    place_robot(model, data, pose)
    x, y, angle = pose
    angles = angle + ray_angles(count)
    directions = np.stack([np.cos(angles), np.sin(angles), np.zeros(count)], axis=1)
    ranges = np.zeros(count)
    geom_ids = np.zeros(count, dtype=np.int32)              # receives the id of the geom each ray hit
    mujoco.mj_multiRay(model, data, np.array([x, y, LIDAR_HEIGHT]), directions.ravel(), None, True,
                       model.body("robot").id, geom_ids, ranges, None, count, MAX_RANGE)
    ranges[(ranges < 0) | (ranges > MAX_RANGE)] = np.nan    # -1 comes back when the ray hit nothing
    if rng is not None and noise > 0:
        ranges = ranges + rng.normal(0, noise, count)
    return ranges


def scan_points(ranges: np.ndarray) -> np.ndarray:
    """Range array to a point cloud (Nx2) of (x, y) in the robot frame. Rays that did not return are left out."""
    angles = ray_angles(len(ranges))
    valid = ~np.isnan(ranges)
    return np.stack([ranges[valid] * np.cos(angles[valid]), ranges[valid] * np.sin(angles[valid])], axis=1)
