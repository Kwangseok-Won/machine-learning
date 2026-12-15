# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/%EB%B9%84%EC%A0%84%EC%9E%A5%EB%A9%B4.py
"""Chapter 9: the scene with objects on a table, and camera calculation tools."""
import cv2
import mujoco
import numpy as np

from rotation_tools import Ry

HEIGHT, WIDTH = 480, 640                     # size of the images to capture (pixels)
HEAD_FOVY = 60                               # vertical field of view of the head camera (degrees)
R_BODY_OPTICAL = np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]])   # the axis swap of section 2.3
R_OPTICAL_MJ = np.diag([1, -1, -1])          # MuJoCo camera axes (x right, y up, looks along -z) to optical axes
R_ROBOT_HEAD = Ry(40) @ R_BODY_OPTICAL       # head camera: tilted down 40 degrees to look at the table (optical axes)
HEAD_POS_ROBOT = np.array([0.0, 0.0, 0.45])  # 0.45 m above the robot's base plate

# Ground truth: object name -> (center position in the world frame, radius, MuJoCo geom string)
OBJECTS = {
    "red": ([0.45, 0.12, 0.80], 0.035, 'type="cylinder" size="0.035 0.05" rgba="0.85 0.1 0.1 1"'),
    "green": ([0.55, -0.10, 0.78], 0.03, 'type="box" size="0.03 0.03 0.03" rgba="0.1 0.7 0.2 1"'),
    "blue": ([0.38, -0.06, 0.785], 0.035, 'type="sphere" size="0.035" rgba="0.1 0.3 0.9 1"'),
    "yellow": ([0.62, 0.10, 0.81], 0.025, 'type="cylinder" size="0.025 0.06" rgba="0.95 0.8 0.1 1"'),
}


def transform(R: np.ndarray, p) -> np.ndarray:  # noqa: N803
    """Pack a rotation R and a translation p into a 4x4 homogeneous transform matrix (section 2.8)."""
    T = np.eye(4)  # noqa: N806
    T[:3, :3] = R
    T[:3, 3] = p
    return T


def look_at(position, target) -> np.ndarray:
    """R_world_optical of a camera at position that looks at target. The bottom of the image points down in the world."""
    z = np.asarray(target, float) - position
    z /= np.linalg.norm(z)
    x = np.cross(z, [0, 0, 1])
    x /= np.linalg.norm(x)
    return np.column_stack([x, np.cross(z, x), z])


def xyaxes_text(R_optical: np.ndarray) -> str:  # noqa: N803
    """Write an optical-frame rotation as the six numbers of a MuJoCo camera's xyaxes."""
    R_mj = R_optical @ R_OPTICAL_MJ  # noqa: N806
    return " ".join(f"{v:.6f}" for v in np.concatenate([R_mj[:, 0], R_mj[:, 1]]))


def scene_xml(extra: str = "", assets: str = "") -> str:
    """A table (top face at 0.75 m), the robot's base plate, a head camera and four colored objects."""
    objects_xml = "\n".join(f'<body name="{name}" pos="{" ".join(map(str, p))}"><geom name="{name}" {g}/></body>'
                            for name, (p, _, g) in OBJECTS.items())
    return f"""
<mujoco>
  <visual><global offwidth="{WIDTH}" offheight="{HEIGHT}"/></visual>
  <asset>
    <texture name="grid" type="2d" builtin="checker" rgb1="0.3 0.3 0.35" rgb2="0.5 0.5 0.55" width="64" height="64"/>
    <material name="floor" texture="grid" texrepeat="8 8"/>
    {assets}
  </asset>
  <worldbody>
    <light pos="0.5 0 2.5" dir="0 0 -1" diffuse="0.7 0.7 0.7"/>
    <light pos="-0.5 0 1.8" dir="1 0 -1" diffuse="0.4 0.4 0.4" castshadow="false"/>
    <geom type="plane" size="3 3 0.1" material="floor"/>
    <geom name="table" type="box" pos="0.55 0 0.375" size="0.35 0.5 0.375" rgba="0.85 0.85 0.82 1"/>
    <body name="robot" pos="0 0 0.75">
      <geom type="cylinder" size="0.08 0.02" pos="0 0 0.02" rgba="0.2 0.2 0.25 1"/>
      <camera name="head" pos="{" ".join(map(str, HEAD_POS_ROBOT))}" xyaxes="{xyaxes_text(R_ROBOT_HEAD)}" fovy="{HEAD_FOVY}"/>
    </body>
    {objects_xml}
    {extra}
  </worldbody>
</mujoco>"""


def make_K(fovy_deg: float, height: int = HEIGHT, width: int = WIDTH) -> np.ndarray:  # noqa: N802
    """Build the intrinsic matrix K from the vertical field of view. OpenCV convention: pixel centers are integer coordinates."""
    f = (height / 2) / np.tan(np.deg2rad(fovy_deg) / 2)
    return np.array([[f, 0, (width - 1) / 2],
                     [0, f, (height - 1) / 2],
                     [0, 0, 1]])


def T_world_camera(data: mujoco.MjData, name: str) -> np.ndarray:  # noqa: N802
    """Return the pose of a MuJoCo camera as an optical frame (x right, y down, z forward)."""
    camera = data.camera(name)
    return transform(camera.xmat.reshape(3, 3) @ R_OPTICAL_MJ, camera.xpos)


def capture(model: mujoco.MjModel, data: mujoco.MjData, camera: str) -> tuple[np.ndarray, np.ndarray]:
    """Capture a color image (RGB, uint8) and a depth image (m, float32) together."""
    mujoco.mj_forward(model, data)
    with mujoco.Renderer(model, HEIGHT, WIDTH) as renderer:
        renderer.update_scene(data, camera=camera)
        color = renderer.render()
        renderer.enable_depth_rendering()
        renderer.update_scene(data, camera=camera)
        depth = renderer.render()
    return color, depth


def png_bytes(image: np.ndarray) -> bytes:
    """Build the contents of a PNG file in memory, to hand to MuJoCo as a texture."""
    return cv2.imencode(".png", image)[1].tobytes()
